# ARMOR Documentation

This index organizes all durable documentation by audience. Every file under `docs/` (excluding `archive/`) is linked exactly once. The consistency test in `internal/docsindex` enforces this: it fails when a document is missing from the index, linked more than once, or when a link no longer resolves.

New here? Follow the quickstart path: [README](../README.md) → [60-second
demo](../README.md#60-second-demo) → [production setup](../README.md#production)
→ [configuration reference](configuration.md) (the full `ARMOR_*` reference for
listeners, backend, encryption and keys, client authentication, caches, manifest
index, dashboard, pre-signed URLs, secondary backend, bucket aliases, and
multi-key routing), then [operations and runbooks](#operate).

## Operate

**For operators running and maintaining ARMOR in production.**

- **[Release Process](release-process.md)** — Cutting a release (`scripts/cut-release.sh`: VERSION + compose.yaml pin + CHANGELOG), what CI builds, tags and publishes, fleet rollout through declarative-config, and the correctness-fix propagation checklist
- **[Key Rotation Runbook](key-rotation-runbook.md)** — Step-by-step MEK rotation procedure with rollback guidance
- **[Format Migration Runbook](runbooks/format-migration.md)** — Per-bucket V1/V2 → V3 migration: safety gates, dry-run inventory, the live run, progress monitoring, failure triage, zero-legacy verification, the per-bucket evidence record, and the test matrix that pins the behavior
- **[Multipart Upload Cleanup Runbook](runbooks/multipart-upload-cleanup.md)** — Production B2 multipart inventory, the seven-day stale threshold, cleanup evidence, and the native B2 lifecycle safeguard
- **[Unified Bucket Tenant Onboarding](runbooks/unified-bucket-tenant-onboarding.md)** — Adding a tenant to the shared ADR-001 bucket, prefix-scoped keys, per-tenant MEK, and the data move
- **[ARMOR_PREFIX Cutover and Legacy Internal-State](runbooks/prefix-cutover-and-legacy-state.md)** — Arming `ARMOR_PREFIX` on a deployment that already writes at the bucket root: what moves and what stays, collision avoidance, the data move with per-state treatment (manifests, HMAC sidecars, ADR-016/ADR-003 sidecars, multipart state, provenance), validation across both eras, and a rollback that is a data move, not an env flip
- **[Restore-Verifier Alerting Runbook](runbooks/restore-verifier-alerting.md)** — The per-cluster alerting pipeline (VictoriaMetrics or Prometheus scrape → vmalert/Prometheus evaluation → Alertmanager → ntfy), its live verification boundary, tailnet-only surfaces, the two verification scripts and their cluster profiles, the three-copy rule for changing a shipped alert, numeric-only exposition requirements, page triage, and what remains before an unverified cluster is called live
- **[Disaster Recovery](disaster-recovery.md)** — MEK backup/escrow, restore drills, offline decryption with the `armor decrypt` CLI, recovery from rotation failures, and the ADR-006 provider-outage (secondary-backend) failover procedure
- **[Release Status and Known Limitations](release-status.md)** — The evidence boundary for repository tests, release-image proof, live DR/client checks, and known capability limitations
- **[Drift Check](drift-check.md)** — Version drift detection between ARMOR instances and rollback coordination
- **[Fleet Drift Checker](armor-drift-checker.md)** — Continuously scheduled Deployment, live pod comparison, metrics, and escalation
- **[Authentication](authentication.md)** — Client credential model: default and named credentials, the ACL grammar (`bucket:prefix[:actions]`) and action verbs, append-only writers and the overwrite-as-destruction risk, and the YAML credentials file (`ARMOR_AUTH_FILE`) with its merge rules
- **[CLI Command Reference](cli-reference.md)** — Per-command contract for every `armor` subcommand (`serve`, `demo`, `check`, `decrypt`, `verify`, `migrate`, `client-config`, `version`, `help`): flags, inputs and outputs, exit codes, credential/key requirements, and safe-use notes; kept in sync with the binary by smoke tests
- **[Companion Binary CLI Reference](companion-cli-reference.md)** — Per-binary contract for the two companion binaries (`cmd/restore-verifier`, `cmd/armor-fleet`): flags, environment variables, HTTP surfaces, log output, exit codes, deployment behavior, and safe-use constraints; kept in sync with the binaries by smoke tests
- **[HTTP API Reference](http-api-reference.md)** — Complete S3, multipart, health/readiness, canary, metrics, presigned/share, admin, and dashboard HTTP contract: methods, authentication, statuses, errors, prefixes, and safe-use constraints; kept in sync with the registered server routes by an inventory test
- **[Connection Guide](connection-guide.md)** — Network topology, Cloudflare PNI setup, and connectivity troubleshooting
- **[Cloudflare Setup](cloudflare-setup.md)** — DNS and CDN configuration for zero-egress downloads
- **[Dashboard](dashboard.md)** — Web UI for bucket browsing, encryption status, and metrics
- **[Fleet Console](fleet-console.md)** — The `cmd/armor-fleet` companion binary: one page of live per-instance health (version, canaries, restore-verifier gauges) polled read-only through cluster-local admin Services, its targets file and direct-polling model, the private pinned-semver companion image, and how it complements the drift checker
- **[Metrics](metrics.md)** — Prometheus metrics reference and alerting guidance
- **[Observability Contract](observability-contract.md)** — The published canary and restore-verifier contract: status API response fields and transitions, exact Prometheus series and labels, freshness windows, alert rules, and escalation deduplication (ADR-002/ADR-004), pinned by contract tests
- **[Litestream Restore Procedure](litestream-restore-procedure-and-verification.md)** — Restoring PostgreSQL databases via Litestream through ARMOR
- **[Restore Verifier Deployment Guide](restore-verifier-deployment-guide.md)** — Deploying the continuous restore verification harness
- **[MEK Rotation Future Considerations](mek-rotation-future-considerations.md)** — Multi-key routing and per-prefix rotation design notes
- **[Provenance Audit Walker](provenance-audit-walker.md)** — Walking the cryptographic audit chain for integrity verification

## Design

**For architects and developers understanding ARMOR's design decisions.**

### Implementation Plan

- **[Plan](plan/plan.md)** — Complete implementation roadmap with phases and status

### Architecture Decision Records

| ADR | Title | Status |
|-----|-------|--------|
| [ADR-001](adr/001-bucket-prefix.md) | Shared Bucket via ARMOR_PREFIX | Accepted |
| [ADR-002](adr/002-multipart-corruption-detection-gaps.md) | Close multipart corruption detection gaps | Accepted |
| [ADR-003](adr/003-multipart-object-layout-and-read-path.md) | Multipart object layout and read-path dispatch | Accepted (§4 superseded by ADR-015) |
| [ADR-004](adr/004-continuous-restore-verification.md) | Continuous dual-path restore verification | Accepted |
| [ADR-005](adr/005-ctr-counter-stride-fix.md) | AES-CTR Counter Stride Fix (Version 2) | Accepted (V2 write mandate superseded by envelope v3) |
| [ADR-006](adr/006-dual-backend-replication.md) | Dual-backend async replication for provider-outage resilience | Accepted |
| [ADR-007](adr/007-zstd-compression.md) | zstd Compression for Single-PUT Objects | Accepted |
| [ADR-008](adr/008-multipart-part-size-error-clarity.md) | Server-side observability for part-size rejections | Implemented |
| [ADR-009](adr/009-restore-verifier-armor-path-never-decrypts.md) | restore-verifier's ARMOR path never decrypts | Accepted |
| [ADR-010](adr/010-barman-multipart-incompatibility.md) | Barman multipart incompatibility | Superseded by ADR-011 |
| [ADR-011](adr/011-barman-stays-on-armor-non-uniform-multipart.md) | Barman stays on ARMOR; support non-uniform parts | Accepted |
| [ADR-012](adr/012-authorization-action-verbs-and-consumer-separation.md) | Authorization action verbs and consumer separation | Proposed |
| [ADR-013](adr/013-read-throughput-unpipelined-block-fetches.md) | Read throughput bounded by unpipelined block fetches | Proposed |
| [ADR-014](adr/014-restore-verifier-discovery-reliability.md) | Restore-verifier discovery reliability | Accepted |
| [ADR-015](adr/015-out-of-order-multipart-uniform-part-size.md) | Out-of-order multipart via uniform-part-size contract | Implemented |
| [ADR-016](adr/016-multipart-metadata-finalization.md) | B2-Safe Multipart Metadata Finalization Protocol | Accepted (2026-08-31) |
| [ADR-017](adr/017-conditional-put-conflict-contract-for-append-only-ingest-retries.md) | Conditional-PUT conflict contract for append-only WARP ingest retries | Accepted (implemented 2026-10-19) |

### Format Specifications

- **[Envelope V3 Format](format/envelope-v3.md)** — Version 3 envelope specification (the default write format since 0.1.1943; v2 remains readable and selectable with `ARMOR_FORMAT_VERSION=2`)
- **[Multipart Layout and Read-Path Contract](multipart-layout-and-read-path.md)** — The authoritative statement of where multipart state lives on B2: prefix composition for sidecars, upload state, object manifests and the manifest index; v2/v3 layouts and part contracts; sidecar naming, wire formats and lifecycle; the object manifest's fields, freshness and quarantine gates, and the pre/post-ADR-016 era split; the normative metadata-dispatch algorithm every ARMOR reader must implement; large-object finalization; and per-operation lifecycle edges (delete orphans the sidecar and manifest, cross-key copies of multipart objects break)
- **[Named Credential Provisioning Spec](named-credential-provisioning-spec.md)** — External credential provisioning interface design
- **[Decompression Verification API Design](decompression-verification-api-design.md)** — Zstd compression verification API

### Error Design

- **[Error Responses](error-responses.md)** — Consolidated error response documentation: S3 XML error codes by HTTP status, admin API error formats, the restore-verification error structure, and known inconsistencies

### S3 Compliance

- **[S3 Compliance Comparison](s3-compliance-comparison.md)** — ARMOR's S3 API coverage vs. AWS S3

### Header Remediation

- **[Header Remediation Matrix](header-remediation-matrix.md)** — Metadata header migration matrix
- **[Header Remediation Plan](header-remediation-plan.md)** — Header cleanup and standardization plan

### Research

Background research and third-party analysis:

- **[Application Requirements](research/application-requirements.md)** — Application storage requirements analysis
- **[B2 Pricing and Features](research/b2-pricing-and-features.md)** — Backblaze B2 cost structure and feature comparison
- **[Bandwidth Alliance](research/bandwidth-alliance.md)** — Cloudflare Bandwidth Alliance research
- **[Barman ARMOR Root Cause Analysis](research/barman_armor_root_cause_analysis.md)** — Barman multipart failure investigation
- **[Barman Part Size Simulation](research/barman_part_size_simulation.py)** — Simulation of barman-cloud-backup part-size behavior (why 65536-byte-aligned parts are unreliable)
- **[Cloudflare Architecture](research/cloudflare-architecture.md)** — Cloudflare CDN and PNI architecture
- **[DuckDB Encrypted Parquet](research/duckdb-encrypted-parquet.md)** — DuckDB query patterns over encrypted Parquet
- **[Format Migration Failure Recording Flow](research/format-migration-failure-recording-flow.md)** — Failure-recording flow during the V1/V2 → V3 migration
- **[Real-World Reconstruction](research/real_world_reconstruction.py)** — Script reconstructing the real-world multipart failure from queue-db and forgejo-postgres
- **[S3 Operation Surface](research/s3-operation-surface.md)** — S3 API operation inventory
- **[SDKs and Encryption](research/sdks-and-encryption.md)** — Client-side encryption vs. proxy-side encryption

### Migration Research

V1/V2 → V3 migration fixture catalogs, validation reports, and reference material:

- **[V3 Migration Reference](research/migration/V3_Migration_Reference.md)** — V3 format and migration reference
- **[Golden Fixture Validation 2026-09-13](research/migration/golden-fixture-validation-2026-09-13.md)** — Validation report over the golden fixture set
- **[Malformed & Edge-Case Fixtures](research/migration/malformed-edge-case-fixtures.md)** — Expected V3 handling of malformed and edge-case inputs
- **[Migration Error Handling Flow](research/migration/migration-error-handling-flow.md)** — Error-handling flow in the migration path
- **[V1 Multipart Fixture Conversions](research/migration/v1-multipart-fixtures.md)** — V1 multipart fixtures and their V3 conversions
- **[V1 Single-Part Fixture Conversions](research/migration/v1-single-part-fixtures.md)** — V1 single-PUT fixtures and their V3 conversions
- **[V2 Multipart Fixture Conversions](research/migration/v2-multipart-fixtures.md)** — V2 multipart fixtures and their V3 conversions
- **[V2 Single-Part Fixture Conversions](research/migration/v2-single-part-fixtures.md)** — V2 single-part fixtures and their V3 conversions

### Notes

Contextual notes and temporary documentation:

- **[Corruption Inventory 2026-08](notes/corruption-inventory-2026-08.md)** — Multipart-era corruption audit findings
- **[Format Migration 2026](notes/format-migration-2026.md)** — Format migration plan and progress
- **[Format Migration Counting Bugs](notes/format-migration-counting-bugs.md)** — Root-cause analysis of the migration failure-recording counting bugs
- **[Litestream Verified Generation ID](notes/litestream-verified-generation-id.md)** — Litestream restore verification notes
- **[Manifest Repair Quarantine](notes/manifest-repair-quarantine.md)** — Operator guide to manifest repair and quarantine
- **[MEK Rotation 2026](notes/mek-rotation-2026.md)** — MEK rotation walkthrough and rotation state
- **[Migration Inventory Classification](notes/migration-classification.md)** — Migration per-dimension count report: eight source categories, size classes, key fingerprints, outcomes, deterministic reason strings, and where each surface exposes them
- **[kalshi-tape Post-cutoff Recovery 2026-12](notes/kalshi-tape-postcutoff-recovery-2026-12.md)** — Untrusted post-cutoff kalshi-tape recovery copy into the armor-v2 quarantine prefix (armor-c8a934be)
- **[Starvation Resolution 2026-08-28](notes/starvation-2026-08-28-resolution.md)** — Ready-frontier starvation alert resolution, verified 2026-09-08
- **[Starvation Watch](notes/starvation-watch.md)** — Workspace-local starvation watcher for bead frontiers

## Test

**For QA engineers validating ARMOR compatibility and correctness.**

- **[Test Suites](../tests/README.md)** — Every suite under `tests/`: what it covers, the command that runs it, prerequisites, and which CI steps run it
- **[Integration Tests](../tests/integration/README.md)** — Real B2 + Cloudflare integration test suite
- **[AWS CLI Compatibility Tests](../tests/aws-cli-compatibility/README.md)** — AWS CLI and rclone compatibility verification
- **[Demo Recording](images/armor-demo.tape)** — Source recording for the quick-start terminal walkthrough
- **[Demo Animation](images/armor-demo.gif)** — Rendered quick-start terminal walkthrough
- **[Multipart Client-Concurrency Compatibility Matrix](multipart-client-compatibility.md)** — What AWS CLI (serial and default concurrency), SDK transfer managers, rclone, litestream, and barman experience per write format; reconciles the unmodified-client claim with ADR-003 §4's superseded sequential-only era
- **[Multipart 5 GiB Boundary Tests](testing/multipart-5gb-boundary-tests.md)** — 5 GiB multipart boundary test coverage
- **[Performance Runbook](performance/README.md)** — Reproducible, bounded read/write throughput baselines (`tests/performance`); supersedes the one-off ADR-013 figures
- **[Small-Object Full-GET Baseline](performance/small-object-get-baseline.md)** — Backend request counts per small-object GET (pinned by tests), the latency-injected matrix, and the in-cluster `armor-get-probe` production numbers (armor-50a36688)
- **[Large-Object Range-Read Baseline](performance/large-object-range-read-baseline.md)** — Repeatable latency and backend-byte measurements for representative ranges on a 64 MiB object, with the production-evidence boundary
- **[Production B2/Cloudflare Qualification](performance/production-b2-cloudflare-2026-09-28.md)** — First live large-object qualification workload; the 2026-09-28 attempt on 0.1.1971 produced no numbers (verification GET hang), superseded in the same document by the valid 2026-10-24 result on 0.1.1993
- **[CF Read Transport Matrix](performance/cf-read-transport-matrix-2026-11-04.md)** — {h2, h1} x concurrency x fetch-size read grid against the live Cloudflare path (armor-409733e3): protocol is immaterial, the MISS path is origin-fetch bound, fetch size is the lever

## Archive

**Historical documentation retained for reference but not current.**

- **[Archive](archive/)** — Deprecated and superseded documentation
