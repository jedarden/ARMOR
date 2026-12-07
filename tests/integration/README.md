# ARMOR Integration Tests

These tests verify ARMOR's functionality against a real B2 bucket and Cloudflare CDN.

## Git History Attribution

Recovered from git history on 2026-08-15
- Originally added in commit db45bfb9 (2026-06-20): "Add integration tests for B2 + Cloudflare"
- Deleted in commit c8e0719a (2026-07-13): "chore: ignore Python build artifacts"

## Prerequisites

1. A B2 bucket configured for ARMOR (see main README)
2. Cloudflare domain CNAME'd to the B2 bucket
3. ARMOR server running locally or accessible via network

## Environment Variables

All of these must be set to run the integration tests:

| Variable | Description | Example |
|----------|-------------|---------|
| `ARMOR_INTEGRATION_TEST` | Must be `1` to enable tests | `1` |
| `ARMOR_B2_ACCESS_KEY_ID` | B2 application key ID | `00abcd...` |
| `ARMOR_B2_SECRET_ACCESS_KEY` | B2 application key secret | `K00xyz...` |
| `ARMOR_B2_REGION` | B2 region | `us-east-005` |
| `ARMOR_BUCKET` | B2 bucket name | `my-armor-bucket` |
| `ARMOR_CF_DOMAIN` | Cloudflare domain | `armor-b2.example.com` |
| `ARMOR_MEK` | Master encryption key (hex, 32 bytes) | `a1b2c3...` (64 hex chars) |
| `ARMOR_AUTH_ACCESS_KEY` | ARMOR client access key | `my-access-key` |
| `ARMOR_AUTH_SECRET_KEY` | ARMOR client secret key | `my-secret-key` |
| `ARMOR_ENDPOINT` | ARMOR server endpoint (optional) | `http://localhost:9000` |
| `ARMOR_ADMIN_ENDPOINT` | ARMOR admin endpoint (optional) | `http://localhost:9001` |
| `ARMOR_LARGE_OBJECT_TESTS` | Opt-in for the 7 GiB `TestLargeObjectMigration*` pair (default: skipped) | `1` |

`ARMOR_LARGE_OBJECT_TESTS=1` deserves its own warning: the large-object
migration fixture materializes the full 7 GiB plaintext in memory (plus a
second buffer of the same order while encrypting the legacy V1 form), so a
run needs a host with well above that — a 6 GiB CI pod is OOMKilled before
the first test body finishes. The tests stay skipped unless the variable is
explicitly set; the bounded-memory streaming rewrite of the fixture is
tracked separately.

## Running Tests

### Quick Start

```bash
# Set environment variables
export ARMOR_INTEGRATION_TEST=1
export ARMOR_B2_ACCESS_KEY_ID=your-key-id
export ARMOR_B2_SECRET_ACCESS_KEY=your-key-secret
export ARMOR_B2_REGION=us-east-005
export ARMOR_BUCKET=your-bucket
export ARMOR_CF_DOMAIN=your-cf-domain.example.com
export ARMOR_MEK=$(openssl rand -hex 32)
export ARMOR_AUTH_ACCESS_KEY=test-access-key
export ARMOR_AUTH_SECRET_KEY=test-secret-key

# Start ARMOR (in another terminal)
go run ./cmd/armor

# Run integration tests
go test -tags=integration ./tests/integration/...
```

### Running Specific Tests

```bash
# Run only PutGetRoundtrip test
go test -tags=integration ./tests/integration/... -run TestPutGetRoundtrip

# Run with verbose output
go test -tags=integration ./tests/integration/... -v

# Skip long-running tests
go test -tags=integration ./tests/integration/... -short
```

## Test Coverage

| Test | Description |
|------|-------------|
| `TestPutGetRoundtrip` | Upload and download through ARMOR |
| `TestRangeRead` | Range request handling |
| `TestHeadObject` | HeadObject returns correct plaintext size |
| `TestListObjectsV2` | Listing with size correction |
| `TestDeleteObject` | Delete through ARMOR |
| `TestCopyObject` | Copy with DEK re-wrapping |
| `TestMultipartUpload` | Full multipart upload flow |
| `TestLargeFile` | Files above streaming threshold |
| `TestConditionalRequests` | ETag-based conditionals |
| `TestPresignedURL` | Pre-signed URL sharing |
| `TestHealthEndpoints` | /healthz and /readyz |
| `TestCanaryEndpoint` | Canary integrity check |
| `TestDirectB2Download` | Confirms encryption is working |

## CI Integration

> **iad-ci is retired** (unschedulable since 2026-11-30, hard stop 2026-12-08 17:00 CT).
> ARMOR's CI (`armor-build`, `armor-verify`, `armor-integration` + nightly, the manual
> drift-check workflow) is move-list row 10 (and 39) in
> `declarative-config/docs/spot-exit/ci-move-list.md`: **NEEDS-PORT on ardenone-cluster,
> tracked by `declarat-33d4f455`** (row 10 has its own owner). Until the port lands no
> remote CI runs: the iad-ci paths and commands in this section are historical, so run
> `scripts/definition-of-done.sh` locally. Ported CI runs on the ardenone-cluster Argo Workflows `ci` lane (namespace `ci`; shared `argo-ci-templates` library vendored under `declarative-config/k8s/ardenone-cluster/ci/`, one ci-generic Sensor `declarative-config/k8s/ardenone-cluster/argo-events/ci-generic-sensor.yml`, Forgejo push webhook to `https://webhooks-ardenone-cluster.ardenone.com/ci-push`; porting guide `declarative-config/docs/spot-exit/ci-skeleton.md`);
> watch it read-only with `kubectl --server=http://traefik-ardenone-cluster:8001 -n ci get workflows`.

The suite is executed in CI by the `armor-integration` WorkflowTemplate
(declarative-config
`k8s/iad-ci/argo-workflows/armor-integration-workflowtemplate.yml`), nightly
against `main` via the `armor-integration-nightly` CronWorkflow and per
release per `docs/release-process.md`. Each run builds `./cmd/armor` from
the revision under test, boots it against a real B2 scope with
`ARMOR_PREFIX=integration-tests/` and its own `ARMOR_WRITER_ID` (so its
manifest chain and objects are isolated from any live deployment sharing
the bucket), then runs:

```bash
go test -v -race -tags=integration -timeout 50m \
  -skip '^TestMultipart5GB|^TestListBuckets$|^TestCreateBucket_BucketNaming$|^TestCreateBucket_AlreadyExists$|^TestDeleteBucket_EmptyBucket$|^TestDeleteBucket_NonEmptyBucket$|^TestDeleteBucket_NonExistentBucket$|^TestBucketLocationConstraint$|^TestPutObjectLockConfiguration$|^TestPutObjectWithRetention$|^TestPutObjectWithLegalHold$|^TestPutObjectWithLegalHold_DISABLED$|^TestPutObjectLegalHold$|^TestPutObjectRetention$|^TestGetObjectRetention$|^TestBypassRetentionWithGovernance$|^TestWORMWithComplianceMode$|^TestObjectLockModes$' \
  ./tests/integration/...
```

**No `-short`**: every test in this suite skips under it, so a `-short` run
executes nothing — this was exactly how the suite sat unused until 2026-09
(ADR-002: a test that isn't gating deploys is decorative). The default
`skip-tests` pattern excludes two groups (scope decision recorded in
docs/release-status.md, "Bucket administration and S3 object lock are
outside the release claim"): the opt-in 6 GiB `TestMultipart5GB*` boundary
pair, and the bucket-administration + object-lock families, which the
gate's bucket-scoped B2 credential cannot exercise meaningfully (bucket
create/delete is denied outright by the credential; root `ListBuckets` is
unclaimed, and ARMOR explicitly rejects object-lock requests with
`501 NotImplemented`). Everything else that fails is a
claimed-operation failure and blocks the release. The exact pattern lives
in the workflow template
(`k8s/iad-ci/argo-workflows/armor-integration-workflowtemplate.yml`,
parameter `skip-tests`); submit a manual workflow run with `skip-tests: ""`
to include the boundary pair too.

The workflow env deliberately does **not** set `ARMOR_LARGE_OBJECT_TESTS`, so
the two 7 GiB `TestLargeObjectMigration*` tests skip as well: their in-memory
fixture OOMKills the 6 GiB pod (armor-809557bb). They are host opt-in until
the streaming rewrite lands, not `-skip` regex material.

The equivalent local run is the Quick Start above, minus `-short`.
Credentials for the CI leg reach the workflow through the
`armor-integration` ExternalSecret, which reads the live deployment's
OpenBao paths — values are never committed to either repository.

## Troubleshooting

### "Skipping integration tests: ARMOR_INTEGRATION_TEST not set"

Set the environment variable: `export ARMOR_INTEGRATION_TEST=1`

### "Skipping integration tests: missing environment variables"

Ensure all required environment variables are set.

### "ARMOR_LARGE_OBJECT_TESTS != 1" skip

The 7 GiB large-object migration tests skip unless explicitly opted in with
`export ARMOR_LARGE_OBJECT_TESTS=1` — their fixture holds the whole plaintext
in memory and will OOMKill anything with a normal CI memory limit.

### Connection refused errors

Make sure ARMOR is running and accessible at the endpoint specified by `ARMOR_ENDPOINT`.

### Cloudflare download failures

1. Verify the Cloudflare CNAME is configured correctly
2. Check that the bucket is set to public
3. Ensure SSL mode is "Full (strict)"

### Test cleanup failures

Integration tests attempt to clean up created objects, but may fail if:
- The object was never created
- Network issues during deletion
- B2 rate limiting

Orphaned test objects can be manually removed from the bucket.
