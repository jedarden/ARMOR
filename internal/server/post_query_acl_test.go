package server

// A POST carrying ?delete is DeleteObjects only when nothing else in the
// query claims the request: HandleRoot dispatches ?uploads and a non-empty
// ?uploadId to the multipart handlers first. The ACL middleware used to skip
// its check for ANY POST carrying ?delete, and ActionForRequest labelled such
// a request "delete", so
//
//	POST /bucket/key?uploads&delete             -> CreateMultipartUpload
//	POST /bucket/key?delete&partNumber&uploadId -> UploadPart
//	POST /bucket/key?delete&uploadId            -> CompleteMultipartUpload
//
// let any authenticated credential — get/list only, or scoped to an unrelated
// prefix — create or overwrite any object (armor-c4e4d93f). The multipart
// handlers do no ACL check of their own. These tests pin that the middleware
// exception and the verb follow the dispatch, over the real HTTP stack.

import (
	"bytes"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"encoding/xml"
	"fmt"
	"io"
	"io/fs"
	"net/http"
	"os"
	"path/filepath"
	"sort"
	"strings"
	"testing"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	v4 "github.com/aws/aws-sdk-go-v2/aws/signer/v4"

	"github.com/jedarden/armor/internal/acl"
	"github.com/jedarden/armor/internal/config"
)

const (
	pqBucket       = "test-bucket"
	pqVictimKey    = "data/obj"
	pqPendingKey   = "data/pending"
	pqVictimBody   = "original"
	pqPendingBody  = "writer part"
	pqTenantPrefix = "tenant-a/"
)

// pqSecret returns a throwaway signing secret for a test principal.
func pqSecret(name string) string { return strings.Repeat(strings.ToLower(name[:1]), 32) }

func pqCredential(name, bucket, prefix string, verbs ...string) *config.Credential {
	cred := &config.Credential{AccessKey: name, SecretKey: pqSecret(name)}
	entry := acl.ACLEntry{Bucket: bucket, Prefix: prefix}
	if len(verbs) > 0 {
		entry.Actions = map[string]bool{}
		for _, v := range verbs {
			entry.Actions[v] = true
		}
	}
	cred.ACLs = []acl.ACLEntry{entry}
	return cred
}

// pqCredentials is the writer that seeds state, plus every credential shape
// that must not be able to write outside its grant.
func pqCredentials() map[string]*config.Credential {
	creds := map[string]*config.Credential{
		"WRITER": {AccessKey: "WRITER", SecretKey: pqSecret("WRITER")},
	}
	for _, c := range []*config.Credential{
		pqCredential("READER", pqBucket, "", acl.ActionGet, acl.ActionList),
		// delete (and so abort) on everything, but no put.
		pqCredential("DELETER", pqBucket, "", acl.ActionGet, acl.ActionList, acl.ActionDelete),
		// every verb, but only under its own prefix.
		pqCredential("TENANT", pqBucket, pqTenantPrefix),
		// every verb, but on a different bucket.
		pqCredential("OTHERBUCKET", "other-bucket", ""),
	} {
		creds[c.AccessKey] = c
	}
	return creds
}

func pqDo(t *testing.T, ts *TestServer, who, method, target string, body []byte) (int, string) {
	t.Helper()
	req, err := http.NewRequest(method, ts.baseURL+target, bytes.NewReader(body))
	if err != nil {
		t.Fatalf("new request: %v", err)
	}
	sum := sha256.Sum256(body)
	hash := hex.EncodeToString(sum[:])
	req.Header.Set("X-Amz-Content-Sha256", hash)
	creds := aws.Credentials{AccessKeyID: who, SecretAccessKey: pqSecret(who)}
	if err := v4.NewSigner().SignHTTP(context.Background(), creds, req, hash, "s3", ts.config.B2Region, time.Now()); err != nil {
		t.Fatalf("sign: %v", err)
	}
	resp, err := (&http.Client{Timeout: 10 * time.Second}).Do(req)
	if err != nil {
		t.Fatalf("%s %s: %v", method, target, err)
	}
	defer resp.Body.Close()
	raw, err := io.ReadAll(resp.Body)
	if err != nil {
		t.Fatalf("%s %s: read body: %v", method, target, err)
	}
	return resp.StatusCode, string(raw)
}

func pqMustDo(t *testing.T, ts *TestServer, who, method, target string, body []byte) string {
	t.Helper()
	status, raw := pqDo(t, ts, who, method, target, body)
	if status != http.StatusOK {
		t.Fatalf("%s %s %s: status %d: %s", who, method, target, status, raw)
	}
	return raw
}

func pqCreateUpload(t *testing.T, ts *TestServer, who, target string) string {
	t.Helper()
	raw := pqMustDo(t, ts, who, http.MethodPost, target, nil)
	var out struct {
		UploadID string `xml:"UploadId"`
	}
	if err := xml.Unmarshal([]byte(raw), &out); err != nil || out.UploadID == "" {
		t.Fatalf("no UploadId in %q: %v", raw, err)
	}
	return out.UploadID
}

// pqCompleteBody builds the CompleteMultipartUpload document for every part
// the upload currently holds, so a completion that gets past the ACL would
// actually succeed.
func pqCompleteBody(t *testing.T, ts *TestServer, key, uploadID string) []byte {
	t.Helper()
	raw := pqMustDo(t, ts, "WRITER", http.MethodGet, "/"+pqBucket+"/"+key+"?uploadId="+uploadID, nil)
	var out struct {
		Parts []struct {
			PartNumber int    `xml:"PartNumber"`
			ETag       string `xml:"ETag"`
		} `xml:"Part"`
	}
	if err := xml.Unmarshal([]byte(raw), &out); err != nil || len(out.Parts) == 0 {
		t.Fatalf("no parts in %q: %v", raw, err)
	}
	var b strings.Builder
	b.WriteString("<CompleteMultipartUpload>")
	for _, p := range out.Parts {
		fmt.Fprintf(&b, "<Part><PartNumber>%d</PartNumber><ETag>%s</ETag></Part>", p.PartNumber, p.ETag)
	}
	b.WriteString("</CompleteMultipartUpload>")
	return []byte(b.String())
}

// pqBackendSnapshot fingerprints every path and file content under the
// filesystem backend, including multipart state under .armor/.
func pqBackendSnapshot(t *testing.T, ts *TestServer) string {
	t.Helper()
	root := ts.config.FSPath
	var lines []string
	err := filepath.WalkDir(root, func(p string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		line := strings.TrimPrefix(p, root)
		if !d.IsDir() {
			content, err := os.ReadFile(p)
			if err != nil {
				return err
			}
			line += fmt.Sprintf(" %x", sha256.Sum256(content))
		}
		lines = append(lines, line)
		return nil
	})
	if err != nil {
		t.Fatalf("snapshot backend: %v", err)
	}
	sort.Strings(lines)
	return strings.Join(lines, "\n")
}

// pqSeed starts a server holding one committed object and one pending
// multipart upload with a part, both owned by the writer.
func pqSeed(t *testing.T) (ts *TestServer, uploadID string) {
	t.Helper()
	ts = setupDeleteObjectsTestServer(t, pqCredentials())
	t.Cleanup(func() { TeardownTestServer(t, ts) })

	pqMustDo(t, ts, "WRITER", http.MethodPut, "/"+pqBucket+"/"+pqVictimKey, []byte(pqVictimBody))
	uploadID = pqCreateUpload(t, ts, "WRITER", "/"+pqBucket+"/"+pqPendingKey+"?uploads")
	pqMustDo(t, ts, "WRITER", http.MethodPut,
		"/"+pqBucket+"/"+pqPendingKey+"?partNumber=1&uploadId="+uploadID, []byte(pqPendingBody))
	return ts, uploadID
}

func TestPOSTMixedDeleteQueryCannotBypassACL(t *testing.T) {
	ts, uploadID := pqSeed(t)
	complete := pqCompleteBody(t, ts, pqPendingKey, uploadID)
	object := "/" + pqBucket + "/" + pqVictimKey
	pending := "/" + pqBucket + "/" + pqPendingKey

	requests := []struct {
		name   string
		target string
		body   []byte
	}{
		{"create", object + "?uploads&delete", nil},
		{"create with delete first", object + "?delete=&uploads=", nil},
		{"upload part", pending + "?delete&partNumber=2&uploadId=" + uploadID, []byte("intruder")},
		{"complete", pending + "?delete&uploadId=" + uploadID, complete},
		{"bucket-level create", "/" + pqBucket + "?uploads&delete", nil},
		{"bucket-level upload part", "/" + pqBucket + "?delete&partNumber=1&uploadId=" + uploadID, []byte("intruder")},
		{"bucket-level complete", "/" + pqBucket + "?delete&uploadId=" + uploadID, complete},
		// Keyed POST ?delete is routed to DeleteObjects, but it names a key
		// in the URL, so the URL gate applies to it as well.
		{"keyed bulk delete", object + "?delete", []byte("<Delete><Object><Key>" + pqVictimKey + "</Key></Object></Delete>")},
	}

	for _, who := range []string{"READER", "DELETER", "TENANT", "OTHERBUCKET"} {
		for _, req := range requests {
			// DELETER legitimately holds delete on every key, so a keyed
			// bulk delete is its to make.
			if who == "DELETER" && req.name == "keyed bulk delete" {
				continue
			}
			t.Run(who+"/"+req.name, func(t *testing.T) {
				before := pqBackendSnapshot(t, ts)
				status, raw := pqDo(t, ts, who, http.MethodPost, req.target, req.body)
				if status != http.StatusForbidden || !strings.Contains(raw, "AccessDenied") {
					t.Errorf("POST %s = %d %s, want 403 AccessDenied", req.target, status, raw)
				}
				if after := pqBackendSnapshot(t, ts); after != before {
					t.Errorf("POST %s changed the backend:\n--- before\n%s\n--- after\n%s", req.target, before, after)
				}
			})
		}
	}

	if got := pqMustDo(t, ts, "WRITER", http.MethodGet, object, nil); got != pqVictimBody {
		t.Errorf("victim object = %q, want %q", got, pqVictimBody)
	}
	// The pending upload is intact: its owner can still finish it.
	pqMustDo(t, ts, "WRITER", http.MethodPost, pending+"?uploadId="+uploadID, complete)
	if got := pqMustDo(t, ts, "WRITER", http.MethodGet, pending, nil); got != pqPendingBody {
		t.Errorf("completed object = %q, want %q", got, pqPendingBody)
	}
}

// TestPOSTQueryCombinationsNeverWriteForReader sweeps every combination of the
// query parameters that steer POST dispatch. Whatever HandleRoot does with a
// combination, a get+list credential must end up either refused or in
// DeleteObjects with every key refused, and the backend must not change.
func TestPOSTQueryCombinationsNeverWriteForReader(t *testing.T) {
	ts, uploadID := pqSeed(t)
	complete := pqCompleteBody(t, ts, pqPendingKey, uploadID)
	deleteBody := []byte("<Delete><Object><Key>" + pqVictimKey + "</Key></Object></Delete>")

	params := [][]string{
		{"", "delete", "delete=x"},
		{"", "uploads"},
		{"", "uploadId=", "uploadId=" + uploadID, "uploadId=&uploadId=" + uploadID},
		{"", "partNumber=1"},
		{"", "prefix=" + pqTenantPrefix},
	}
	queries := []string{""}
	for _, choices := range params {
		var next []string
		for _, q := range queries {
			for _, c := range choices {
				next = append(next, strings.Trim(q+"&"+c, "&"))
			}
		}
		queries = next
	}

	before := pqBackendSnapshot(t, ts)
	for _, path := range []string{"/" + pqBucket, "/" + pqBucket + "/", "/" + pqBucket + "/" + pqVictimKey, "/" + pqBucket + "/" + pqPendingKey} {
		for _, query := range queries {
			for _, body := range [][]byte{deleteBody, complete} {
				target := path
				if query != "" {
					target += "?" + query
				}
				status, raw := pqDo(t, ts, "READER", http.MethodPost, target, body)
				if status == http.StatusOK {
					var result deleteResult
					if err := xml.Unmarshal([]byte(raw), &result); err != nil {
						t.Errorf("POST %s = 200 and is not a DeleteResult: %s", target, raw)
					} else if len(result.Deleted) != 0 {
						t.Errorf("POST %s deleted %+v for a get+list credential", target, result.Deleted)
					}
				}
				if after := pqBackendSnapshot(t, ts); after != before {
					t.Fatalf("POST %s changed the backend (status %d)", target, status)
				}
			}
		}
	}
}

// TestPOSTBulkDeleteDispatchStillReachesPerKeyACL pins the other side: every
// query shape that really is a bucket-level DeleteObjects still skips the URL
// gate, so a prefix-scoped credential gets per-key outcomes.
func TestPOSTBulkDeleteDispatchStillReachesPerKeyACL(t *testing.T) {
	for _, target := range []string{
		"/" + pqBucket + "?delete",
		"/" + pqBucket + "/?delete",
		"/" + pqBucket + "?delete=",
		// An empty uploadId does not route to multipart, nor does a stray
		// partNumber.
		"/" + pqBucket + "?delete&uploadId=",
		"/" + pqBucket + "?delete&partNumber=1",
	} {
		t.Run(target, func(t *testing.T) {
			ts, _ := pqSeed(t)
			mine := pqTenantPrefix + "mine"
			pqMustDo(t, ts, "WRITER", http.MethodPut, "/"+pqBucket+"/"+mine, []byte("mine"))

			body := "<Delete><Object><Key>" + mine + "</Key></Object><Object><Key>" + pqVictimKey + "</Key></Object></Delete>"
			raw := pqMustDo(t, ts, "TENANT", http.MethodPost, target, []byte(body))
			var result deleteResult
			if err := xml.Unmarshal([]byte(raw), &result); err != nil {
				t.Fatalf("unmarshal %q: %v", raw, err)
			}
			if len(result.Deleted) != 1 || result.Deleted[0].Key != mine {
				t.Errorf("Deleted = %+v, want only %q", result.Deleted, mine)
			}
			if len(result.Errors) != 1 || result.Errors[0].Key != pqVictimKey || result.Errors[0].Code != "AccessDenied" {
				t.Errorf("Errors = %+v, want AccessDenied for %q", result.Errors, pqVictimKey)
			}
			if status, _ := pqDo(t, ts, "WRITER", http.MethodGet, "/"+pqBucket+"/"+mine, nil); status != http.StatusNotFound {
				t.Errorf("GET deleted key = %d, want 404", status)
			}
			if got := pqMustDo(t, ts, "WRITER", http.MethodGet, "/"+pqBucket+"/"+pqVictimKey, nil); got != pqVictimBody {
				t.Errorf("out-of-prefix object = %q, want %q", got, pqVictimBody)
			}
		})
	}
}

// TestPOSTMixedDeleteQueryHonorsPutGrant verifies the fix narrows nothing that
// a credential's grant allows: a stray ?delete on a multipart request is
// judged as the multipart write it is dispatched as.
func TestPOSTMixedDeleteQueryHonorsPutGrant(t *testing.T) {
	ts, _ := pqSeed(t)
	target := "/" + pqBucket + "/" + pqTenantPrefix + "upload"

	uploadID := pqCreateUpload(t, ts, "TENANT", target+"?uploads&delete")
	pqMustDo(t, ts, "TENANT", http.MethodPost, target+"?delete&partNumber=1&uploadId="+uploadID, []byte("tenant data"))
	complete := pqCompleteBody(t, ts, pqTenantPrefix+"upload", uploadID)
	pqMustDo(t, ts, "TENANT", http.MethodPost, target+"?delete&uploadId="+uploadID, complete)

	if got := pqMustDo(t, ts, "TENANT", http.MethodGet, target, nil); got != "tenant data" {
		t.Errorf("object = %q, want %q", got, "tenant data")
	}
}

// TestActionForRequestPOSTFollowsDispatch pins the verb for mixed queries: it
// names what HandleRoot will run, not merely what the query mentions.
func TestActionForRequestPOSTFollowsDispatch(t *testing.T) {
	for _, tc := range []struct {
		path, query, want string
	}{
		{"/bucket", "delete", ActionDelete},
		{"/bucket", "delete&uploadId=", ActionDelete},
		{"/bucket/key", "delete", ActionDelete},
		{"/bucket/key", "uploads&delete", ActionPut},
		{"/bucket/key", "delete&uploadId=abc", ActionPut},
		{"/bucket/key", "delete&partNumber=1&uploadId=abc", ActionPut},
		{"/bucket", "uploads&delete", ActionPut},
		{"/bucket", "delete&uploadId=abc", ActionPut},
	} {
		if got := ActionForRequest(mustReq(http.MethodPost, tc.path, tc.query, "")); got != tc.want {
			t.Errorf("ActionForRequest(POST %s?%s) = %q, want %q", tc.path, tc.query, got, tc.want)
		}
	}
}
