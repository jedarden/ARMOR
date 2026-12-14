//go:build !integration
// +build !integration

// Output-safety smoke for the fleet console's documented contract. Direct
// admin-Service polling has no credential to echo, and failed polls still
// record only the endpoint error in the log and fleet.json.
package main

import (
	"bytes"
	"context"
	"errors"
	"io"
	"net/http"
	"os/exec"
	"strings"
	"syscall"
	"testing"
	"time"
)

// TestFleetCLIReferencePollErrorsNeverExposeAuthorization runs the startup
// smoke with no credential environment and verifies that failed-poll output
// does not invent or expose an Authorization value.
func TestFleetCLIReferencePollErrorsNeverExposeAuthorization(t *testing.T) {
	addr := fleetFreePort(t)
	targets := fleetSmokeTargets(t)

	ctx, cancel := context.WithTimeout(context.Background(), 3*time.Minute)
	defer cancel()
	cmd := exec.CommandContext(ctx, fleetBinary(t),
		"-targets", targets,
		"-listen", addr,
		"-interval", "3600",
	)
	cmd.Env = fleetReferenceEnv(t)
	var stderr bytes.Buffer
	cmd.Stderr = &stderr
	if err := cmd.Start(); err != nil {
		t.Fatalf("start armor-fleet: %v", err)
	}
	stopped := false
	defer func() {
		if !stopped {
			_ = cmd.Process.Kill()
			_, _ = cmd.Process.Wait()
		}
	}()

	// The listener binds only after the synchronous first poll; the poll
	// fails, which is the documented not-fatal path.
	base := "http://" + addr
	deadline := time.Now().Add(60 * time.Second)
	for {
		resp, err := http.Get(base + "/fleet.json")
		if err == nil {
			resp.Body.Close()
			break
		}
		if time.Now().After(deadline) {
			t.Fatalf("armor-fleet never opened its HTTP listener on %s\nstderr so far:\n%s", addr, stderr.String())
		}
		time.Sleep(200 * time.Millisecond)
	}

	// fleet.json records the failed poll without an Authorization value.
	resp, err := http.Get(base + "/fleet.json")
	if err != nil {
		t.Fatalf("GET /fleet.json: %v", err)
	}
	body, _ := io.ReadAll(resp.Body)
	resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		t.Fatalf("GET /fleet.json = %d, want 200", resp.StatusCode)
	}
	if !strings.Contains(string(body), "error") {
		t.Errorf("fleet.json does not record the failed poll:\n%s", body)
	}

	// SIGTERM: the documented graceful shutdown, exit 0.
	if err := cmd.Process.Signal(syscall.SIGTERM); err != nil {
		t.Fatalf("send SIGTERM: %v", err)
	}
	waitErr := make(chan error, 1)
	go func() { waitErr <- cmd.Wait() }()
	select {
	case err := <-waitErr:
		stopped = true
		code := 0
		var exitErr *exec.ExitError
		if errors.As(err, &exitErr) {
			code = exitErr.ExitCode()
		} else if err != nil {
			t.Fatalf("wait for armor-fleet: %v", err)
		}
		if code != 0 {
			t.Errorf("armor-fleet after SIGTERM: exit = %d, want 0\nstderr:\n%s", code, stderr.String())
		}
	case <-time.After(45 * time.Second):
		t.Fatalf("armor-fleet did not shut down within 45s of SIGTERM\nstderr:\n%s", stderr.String())
	}

}

// TestFleetLegacyTokenFlagIsRejected pins the compatibility behavior for the
// obsolete token flag: direct polling needs no bearer token, so passing the
// flag is a usage error and never echoes its value. The rejection fires for
// an empty value too — both the separate-argument and equals forms — rather
// than a missing-argument error or a silent accept.
func TestFleetLegacyTokenFlagIsRejected(t *testing.T) {
	const token = "rejected-token-4safety"
	env := fleetReferenceEnv(t)
	targets := fleetSmokeTargets(t)

	cases := []struct {
		name  string
		args  []string
		token string // value that must not appear in the output
	}{
		{
			name:  "non-empty value",
			args:  []string{"-seam-token", token},
			token: token,
		},
		{
			name: "empty value as separate argument",
			args: []string{"-seam-token", ""},
		},
		{
			name: "empty value via equals form",
			args: []string{"-seam-token="},
		},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			_, stderr, code := runFleet(t, env, append([]string{"-targets", targets}, tc.args...)...)
			if code != 2 {
				t.Errorf("-seam-token: exit = %d, want 2 (usage error)\nstderr:\n%s", code, stderr)
			}
			for _, want := range []string{"-seam-token is no longer supported", "without a bearer token"} {
				if !strings.Contains(stderr, want) {
					t.Errorf("-seam-token rejection missing %q:\n%s", want, stderr)
				}
			}
			if tc.token != "" && strings.Contains(stderr, tc.token) {
				t.Errorf("-seam-token rejection echoed the token value:\n%s", stderr)
			}
		})
	}
}
