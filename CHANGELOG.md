# Changelog

All notable changes to ARMOR, newest first. Each entry is written by
`scripts/cut-release.sh` in the same commit that bumps `VERSION`; CI (the
`armor-build` workflow in declarative-config) then publishes the images, tags
`v<version>`, and copies the entry into the Forgejo and GitHub releases.

The version number is `0.1.<counter>`: the third component only increases and
carries no SemVer meaning. Any release may contain fixes and features, so read
the entry rather than the number. A version cut whose build never published an
image is folded into the next version that did and is noted there.

The 0.1.1976–0.1.1985 entries were reconciled on 2026-10-16 against
authenticated registry images: unpublished cuts are marked in place, while
0.1.1983 carries the first published image and its full accumulated notes.
The 0.1.1989–0.1.1992 cuts were similarly unpublished; 0.1.1993 carries their
accumulated changes.

Entries before 0.1.1958 were written by hand on the Forgejo releases and are
reproduced here; entries from 0.1.1958 on were reconstructed from git history
on 2026-09-18 (bead armor-43ec803f).

## 0.1.2014 (2026-12-03)

- fix(auth): gate mixed delete/multipart POST queries by the operation they dispatch to (armor-c4e4d93f)
- fix(gate): read the bead-rs checkpoint-set-v2 layout in the documentation-status gate (armor-6a4b5e87)
- chore(migration): record supplied inventory and truncation (armor-5df99d2b)
- chore(migration): checkpoint inventory and ACL safety hold (armor-5df99d2b)
- docs(release-status): retire range-reads active-regression on the measured 0.1.2013 verdict (armor-d6de0b60)
- fix(handlers): key the v3 multipart sidecar cache by stored-object generation (armor-a6d3dd64)
- docs(release): record ARMOR 0.1.2013 green on both release gates (armor-d3045e84)

## 0.1.2013 (2026-11-15)

- fix(fleet): a SIGTERM with an unused client connection is a clean stop, not exit 1 (armor-a375f3f2)
- fix(handlers): serve manifest objects with the manifest content type on every backend (armor-e3aaf624)
- fix(handlers): plaintext composite multipart ETag, redacted manifest reads (armor-e3aaf624, armor-dea98da8)
- test(handlers): pin ListParts max-parts and part-number-marker paging (armor-57fbf566)
- fix(handlers): gate the self-describing manifest fall-through on multipart manifests (armor-e3aaf624)
- test(integration): land draft V3 multipart composite-ETag and sidecar clen-parse hunks (armor-e64ee5e4)
- fix(handlers): apply S3 ListParts paging to the multipart state listing (armor-5233adab)
- fix(handlers): serve manifest GET/HEAD passthrough and echo descriptive armor metadata (armor-429a7db2)
- feat(backend): record per-part plaintext MD5s for composite multipart ETag (armor-3ad79b3d)
- fix(rotation): count re-wrap failures and use live-metadata DEK (armor-7a5c1bae)
- docs(release): align green evidence marker (armor-8226b892)
- docs(release): record ARMOR 0.1.2012 green (armor-8226b892)

## 0.1.2012 (2026-11-12)

- fix(server): de-flake ColdLoad degraded-floor Seq snapshot race (armor-6091b634)
- wip(armor-6c053ad8): de-flake concurrency gate tests
- wip(armor-2567256c): split handlers by operation
- chore(armor-43e2062b): publish bead close checkpoint
- perf(armor-43e2062b): pipeline full GET backend reads
- perf(crypto): one v3 block cryptor per request, verify each block once (armor-61a35059)
- fix(armor-31fe90c8): bound inline range HMAC buffering
- wip(armor-31fe90c8): stream range reads block by block
- fix(crypto): locate tiny compressed v3 trailers (armor-fe208b09)
- fix(armor-ebd22a99): isolate release gate scope env
- wip(armor-ebd22a99): isolate release gate control env
- wip(armor-d1a1f8c7): conform GetObject part and range handling
- fix(cli): discard paste-ahead input at init hidden prompts (armor-c4eee05c)
- docs(performance): settle repeated 0.1.2004/2006 check (armor-8bcb1387)
- fix(cli): disable echo before init secret prompt (armor-c4eee05c)
- fix(cli): hide init credential prompts (armor-c4eee05c)
- test(cli): fix data race in migrate JSON reference auth capture (armor-103a2789)
- test(handlers): pin DeleteObjects empty-batch acceptance (armor-3e779498)
- docs(cli): run init from the checkout (armor-c4eee05c)
- feat(cli): add armor init provisioning (armor-c4eee05c)
- test(handlers): pin CopyObject metadata directive and self-copy conformance (armor-116ce8f3)
- revert(ci): remove second red status probe (armor-1b2aea02)
- test(integration): align direct fixture reads with ARMOR_PREFIX namespace (armor-c9ac89ce)
- test(migrate): retry transient state reads in HTTP lifecycle (armor-48cd8d46)
- test(ci): prove deliberate test failure reports red (armor-1b2aea02)
- fix(handlers): refuse .armor/ keys per key in DeleteObjects, cap batch at 1000 (armor-40d9f5fd)
- revert(ci): remove intentional red status probe (armor-1b2aea02)
- fix(cli): default verify prefix from environment (armor-0e72b59f)
- test(ci): exercise intentional red status probe (armor-1b2aea02)
- fix(migrate): use committed admin URL default helper (armor-48cd8d46)
- feat(cli): unify flags and add JSON modes (armor-0e72b59f)
- fix(migrate): restore standalone CLI build (armor-48cd8d46)
- test(migration): durable engine fault-injection, lease and race safety (armor-103a2789)
- feat(migrate): expose durable operation admission over HTTP (armor-48cd8d46)
- wip(armor-48cd8d46): persist V3 migration admission and CLI lifecycle
- wip(armor-8e66f72f): enforce CopyObject source authorization
- fix(cli): readable fatal config errors, plain-text demo banner, ready demo (armor-dac428f1)
- fix(handlers): exclude key==key-marker uploads without upload-id-marker (armor-4e5b7a10)
- fix(armor-48cd8d46): classify unknown migration objects
- test(provenance): pin chain records at the bucket root under ARMOR_PREFIX (armor-8636e2d5)
- feat(server): filesystem-backend readiness does not wait for a manifest flush (armor-dac428f1)
- feat(manifest): prune stale writer shards after a successful cold load (armor-45abc172)
- wip(armor-48cd8d46): durable migration CLI lifecycle
- fix(armor-6b126fd7): satisfy migration engine lint
- wip(armor-6b126fd7): route production migration through durable engine
- test(canary): pin integration-prefix endpoint contract (armor-a9deecfb)
- wip(armor-6b126fd7): add durable streaming migration engine
- docs(plan): open question on whole-object authentication in v3 before migration (armor-d09d1184)
- wip(armor-c95c3ef4): generate migration ciphertext goldens at test time
- docs(guide): add newcomer path and consolidate config (armor-1fc0b279)
- wip(armor-1ec94b6e): expose public admin version route
- wip(armor-f5127f88): reject unsupported object lock requests
- docs(performance): record 0.1.2006 regression and rollback (armor-ebd22a99)
- fix(backend): make buffer pool contract test deterministic (armor-a8a981d8)
- fix(backend): stabilize read buffer pool test (armor-a8a981d8)
- wip(armor-a8a981d8): add read fetch buffer budget and pool
- fix(lint): re-enable handlers package (armor-747eafdf)
- docs(performance): record live CF ceiling evidence (armor-409733e3)
- docs(performance): record 0.1.2004 candidate qualification (armor-ebd22a99)
- test(docs): retarget documentation-status fixtures after named-key-read left active-regression (armor-8317f313)
- docs(release-status): named-key reads are repository-tested now that armor-8317f313 is closed (armor-8317f313)
- fix(tests): remove once-built CLI binary temp dirs after the suite (armor-53f0d650)
- fix(armor-build): skip duplicate image gates in CI (armor-101ae098)
- docs(operations): record multipart cleanup evidence (armor-b8e6b976)
- fix(release): pin consumer image tags to release-status green record (armor-19792903)
- feat(cli): armor config validate/show offline inspection (armor-f07d62cb)
- wip(armor-04ea0564): quiet client-config format lookup
- wip(armor-120be211): run full release suite and unblock readyz tests
- feat(backend): ARMOR_CF_DISABLE_HTTP2 knob + CF read transport matrix (armor-409733e3)
- fix(handlers): bound whole-object compression to the buffered path (armor-cdfa1230)
- feat(config): fail on unparsable ARMOR_* values, unify boolean parsing, warn on unknown ARMOR_* variables (armor-d6299c61)
- wip(armor-56ecc6b7): fix prefixed aws cli listing cursor
- wip(armor-033dd376): preserve prefixed fixture cleanup
- wip(armor-033dd376): repair prefixed integration fixtures
- wip(armor-033dd376): clear integration edge-case failures
- docs(release): scope bucket-admin and object-lock out of the integration gate (armor-be3d322a)
- fix(armor-4c5c03f8): implement object tagging and copy tag directive
- fix(armor-033dd376): honor list start-after cursor
- wip(armor-033dd376): forward prefixed subresource keys
- test(server): attribute list-path CPU at iad-ci census scale, pin index-populated budgets (armor-4ff12061)
- test(manifest): pin iad-ci-scale startup-load budget and zero-HEAD list page (armor-29c23d26)
- docs(armor-769e3d53): refresh 0.1.2004 fleet evidence; record 0.1.2006 half-published state

## 0.1.2010 (2026-11-12)

- wip(armor-6c053ad8): de-flake concurrency gate tests
- wip(armor-2567256c): split handlers by operation
- chore(armor-43e2062b): publish bead close checkpoint
- perf(armor-43e2062b): pipeline full GET backend reads
- perf(crypto): one v3 block cryptor per request, verify each block once (armor-61a35059)
- fix(armor-31fe90c8): bound inline range HMAC buffering
- wip(armor-31fe90c8): stream range reads block by block
- fix(crypto): locate tiny compressed v3 trailers (armor-fe208b09)
- fix(armor-ebd22a99): isolate release gate scope env
- wip(armor-ebd22a99): isolate release gate control env
- wip(armor-d1a1f8c7): conform GetObject part and range handling
- fix(cli): discard paste-ahead input at init hidden prompts (armor-c4eee05c)
- docs(performance): settle repeated 0.1.2004/2006 check (armor-8bcb1387)
- fix(cli): disable echo before init secret prompt (armor-c4eee05c)
- fix(cli): hide init credential prompts (armor-c4eee05c)
- test(cli): fix data race in migrate JSON reference auth capture (armor-103a2789)
- test(handlers): pin DeleteObjects empty-batch acceptance (armor-3e779498)
- docs(cli): run init from the checkout (armor-c4eee05c)
- feat(cli): add armor init provisioning (armor-c4eee05c)
- test(handlers): pin CopyObject metadata directive and self-copy conformance (armor-116ce8f3)
- revert(ci): remove second red status probe (armor-1b2aea02)
- test(integration): align direct fixture reads with ARMOR_PREFIX namespace (armor-c9ac89ce)
- test(migrate): retry transient state reads in HTTP lifecycle (armor-48cd8d46)
- test(ci): prove deliberate test failure reports red (armor-1b2aea02)
- fix(handlers): refuse .armor/ keys per key in DeleteObjects, cap batch at 1000 (armor-40d9f5fd)
- revert(ci): remove intentional red status probe (armor-1b2aea02)
- fix(cli): default verify prefix from environment (armor-0e72b59f)
- test(ci): exercise intentional red status probe (armor-1b2aea02)
- fix(migrate): use committed admin URL default helper (armor-48cd8d46)
- feat(cli): unify flags and add JSON modes (armor-0e72b59f)
- fix(migrate): restore standalone CLI build (armor-48cd8d46)
- test(migration): durable engine fault-injection, lease and race safety (armor-103a2789)
- feat(migrate): expose durable operation admission over HTTP (armor-48cd8d46)
- wip(armor-48cd8d46): persist V3 migration admission and CLI lifecycle
- wip(armor-8e66f72f): enforce CopyObject source authorization
- fix(cli): readable fatal config errors, plain-text demo banner, ready demo (armor-dac428f1)
- fix(handlers): exclude key==key-marker uploads without upload-id-marker (armor-4e5b7a10)
- fix(armor-48cd8d46): classify unknown migration objects
- test(provenance): pin chain records at the bucket root under ARMOR_PREFIX (armor-8636e2d5)
- feat(server): filesystem-backend readiness does not wait for a manifest flush (armor-dac428f1)
- feat(manifest): prune stale writer shards after a successful cold load (armor-45abc172)
- wip(armor-48cd8d46): durable migration CLI lifecycle
- fix(armor-6b126fd7): satisfy migration engine lint
- wip(armor-6b126fd7): route production migration through durable engine
- test(canary): pin integration-prefix endpoint contract (armor-a9deecfb)
- wip(armor-6b126fd7): add durable streaming migration engine
- docs(plan): open question on whole-object authentication in v3 before migration (armor-d09d1184)
- wip(armor-c95c3ef4): generate migration ciphertext goldens at test time
- docs(guide): add newcomer path and consolidate config (armor-1fc0b279)
- wip(armor-1ec94b6e): expose public admin version route
- wip(armor-f5127f88): reject unsupported object lock requests
- docs(performance): record 0.1.2006 regression and rollback (armor-ebd22a99)
- fix(backend): make buffer pool contract test deterministic (armor-a8a981d8)
- fix(backend): stabilize read buffer pool test (armor-a8a981d8)
- wip(armor-a8a981d8): add read fetch buffer budget and pool
- fix(lint): re-enable handlers package (armor-747eafdf)
- docs(performance): record live CF ceiling evidence (armor-409733e3)
- docs(performance): record 0.1.2004 candidate qualification (armor-ebd22a99)
- test(docs): retarget documentation-status fixtures after named-key-read left active-regression (armor-8317f313)
- docs(release-status): named-key reads are repository-tested now that armor-8317f313 is closed (armor-8317f313)
- fix(tests): remove once-built CLI binary temp dirs after the suite (armor-53f0d650)
- fix(armor-build): skip duplicate image gates in CI (armor-101ae098)
- docs(operations): record multipart cleanup evidence (armor-b8e6b976)
- fix(release): pin consumer image tags to release-status green record (armor-19792903)
- feat(cli): armor config validate/show offline inspection (armor-f07d62cb)
- wip(armor-04ea0564): quiet client-config format lookup
- wip(armor-120be211): run full release suite and unblock readyz tests
- feat(backend): ARMOR_CF_DISABLE_HTTP2 knob + CF read transport matrix (armor-409733e3)
- fix(handlers): bound whole-object compression to the buffered path (armor-cdfa1230)
- feat(config): fail on unparsable ARMOR_* values, unify boolean parsing, warn on unknown ARMOR_* variables (armor-d6299c61)
- wip(armor-56ecc6b7): fix prefixed aws cli listing cursor
- wip(armor-033dd376): preserve prefixed fixture cleanup
- wip(armor-033dd376): repair prefixed integration fixtures
- wip(armor-033dd376): clear integration edge-case failures
- docs(release): scope bucket-admin and object-lock out of the integration gate (armor-be3d322a)
- fix(armor-4c5c03f8): implement object tagging and copy tag directive
- fix(armor-033dd376): honor list start-after cursor
- wip(armor-033dd376): forward prefixed subresource keys
- test(server): attribute list-path CPU at iad-ci census scale, pin index-populated budgets (armor-4ff12061)
- test(manifest): pin iad-ci-scale startup-load budget and zero-HEAD list page (armor-29c23d26)
- docs(armor-769e3d53): refresh 0.1.2004 fleet evidence; record 0.1.2006 half-published state

## 0.1.2009 (2026-11-12)

- chore(armor-43e2062b): publish bead close checkpoint
- perf(armor-43e2062b): pipeline full GET backend reads
- perf(crypto): one v3 block cryptor per request, verify each block once (armor-61a35059)
- fix(armor-31fe90c8): bound inline range HMAC buffering
- wip(armor-31fe90c8): stream range reads block by block
- fix(crypto): locate tiny compressed v3 trailers (armor-fe208b09)
- fix(armor-ebd22a99): isolate release gate scope env
- wip(armor-ebd22a99): isolate release gate control env
- wip(armor-d1a1f8c7): conform GetObject part and range handling
- fix(cli): discard paste-ahead input at init hidden prompts (armor-c4eee05c)
- docs(performance): settle repeated 0.1.2004/2006 check (armor-8bcb1387)
- fix(cli): disable echo before init secret prompt (armor-c4eee05c)
- fix(cli): hide init credential prompts (armor-c4eee05c)
- test(cli): fix data race in migrate JSON reference auth capture (armor-103a2789)
- test(handlers): pin DeleteObjects empty-batch acceptance (armor-3e779498)
- docs(cli): run init from the checkout (armor-c4eee05c)
- feat(cli): add armor init provisioning (armor-c4eee05c)
- test(handlers): pin CopyObject metadata directive and self-copy conformance (armor-116ce8f3)
- revert(ci): remove second red status probe (armor-1b2aea02)
- test(integration): align direct fixture reads with ARMOR_PREFIX namespace (armor-c9ac89ce)
- test(migrate): retry transient state reads in HTTP lifecycle (armor-48cd8d46)
- test(ci): prove deliberate test failure reports red (armor-1b2aea02)
- fix(handlers): refuse .armor/ keys per key in DeleteObjects, cap batch at 1000 (armor-40d9f5fd)
- revert(ci): remove intentional red status probe (armor-1b2aea02)
- fix(cli): default verify prefix from environment (armor-0e72b59f)
- test(ci): exercise intentional red status probe (armor-1b2aea02)
- fix(migrate): use committed admin URL default helper (armor-48cd8d46)
- feat(cli): unify flags and add JSON modes (armor-0e72b59f)
- fix(migrate): restore standalone CLI build (armor-48cd8d46)
- test(migration): durable engine fault-injection, lease and race safety (armor-103a2789)
- feat(migrate): expose durable operation admission over HTTP (armor-48cd8d46)
- wip(armor-48cd8d46): persist V3 migration admission and CLI lifecycle
- wip(armor-8e66f72f): enforce CopyObject source authorization
- fix(cli): readable fatal config errors, plain-text demo banner, ready demo (armor-dac428f1)
- fix(handlers): exclude key==key-marker uploads without upload-id-marker (armor-4e5b7a10)
- fix(armor-48cd8d46): classify unknown migration objects
- test(provenance): pin chain records at the bucket root under ARMOR_PREFIX (armor-8636e2d5)
- feat(server): filesystem-backend readiness does not wait for a manifest flush (armor-dac428f1)
- feat(manifest): prune stale writer shards after a successful cold load (armor-45abc172)
- wip(armor-48cd8d46): durable migration CLI lifecycle
- fix(armor-6b126fd7): satisfy migration engine lint
- wip(armor-6b126fd7): route production migration through durable engine
- test(canary): pin integration-prefix endpoint contract (armor-a9deecfb)
- wip(armor-6b126fd7): add durable streaming migration engine
- docs(plan): open question on whole-object authentication in v3 before migration (armor-d09d1184)
- wip(armor-c95c3ef4): generate migration ciphertext goldens at test time
- docs(guide): add newcomer path and consolidate config (armor-1fc0b279)
- wip(armor-1ec94b6e): expose public admin version route
- wip(armor-f5127f88): reject unsupported object lock requests
- docs(performance): record 0.1.2006 regression and rollback (armor-ebd22a99)
- fix(backend): make buffer pool contract test deterministic (armor-a8a981d8)
- fix(backend): stabilize read buffer pool test (armor-a8a981d8)
- wip(armor-a8a981d8): add read fetch buffer budget and pool
- fix(lint): re-enable handlers package (armor-747eafdf)
- docs(performance): record live CF ceiling evidence (armor-409733e3)
- docs(performance): record 0.1.2004 candidate qualification (armor-ebd22a99)
- test(docs): retarget documentation-status fixtures after named-key-read left active-regression (armor-8317f313)
- docs(release-status): named-key reads are repository-tested now that armor-8317f313 is closed (armor-8317f313)
- fix(tests): remove once-built CLI binary temp dirs after the suite (armor-53f0d650)
- fix(armor-build): skip duplicate image gates in CI (armor-101ae098)
- docs(operations): record multipart cleanup evidence (armor-b8e6b976)
- fix(release): pin consumer image tags to release-status green record (armor-19792903)
- feat(cli): armor config validate/show offline inspection (armor-f07d62cb)
- wip(armor-04ea0564): quiet client-config format lookup
- wip(armor-120be211): run full release suite and unblock readyz tests
- feat(backend): ARMOR_CF_DISABLE_HTTP2 knob + CF read transport matrix (armor-409733e3)
- fix(handlers): bound whole-object compression to the buffered path (armor-cdfa1230)
- feat(config): fail on unparsable ARMOR_* values, unify boolean parsing, warn on unknown ARMOR_* variables (armor-d6299c61)
- wip(armor-56ecc6b7): fix prefixed aws cli listing cursor
- wip(armor-033dd376): preserve prefixed fixture cleanup
- wip(armor-033dd376): repair prefixed integration fixtures
- wip(armor-033dd376): clear integration edge-case failures
- docs(release): scope bucket-admin and object-lock out of the integration gate (armor-be3d322a)
- fix(armor-4c5c03f8): implement object tagging and copy tag directive
- fix(armor-033dd376): honor list start-after cursor
- wip(armor-033dd376): forward prefixed subresource keys
- test(server): attribute list-path CPU at iad-ci census scale, pin index-populated budgets (armor-4ff12061)
- test(manifest): pin iad-ci-scale startup-load budget and zero-HEAD list page (armor-29c23d26)
- docs(armor-769e3d53): refresh 0.1.2004 fleet evidence; record 0.1.2006 half-published state

## 0.1.2008 (2026-11-12)

- fix(armor-ebd22a99): isolate release gate scope env
- wip(armor-ebd22a99): isolate release gate control env
- wip(armor-d1a1f8c7): conform GetObject part and range handling
- fix(cli): discard paste-ahead input at init hidden prompts (armor-c4eee05c)
- docs(performance): settle repeated 0.1.2004/2006 check (armor-8bcb1387)
- fix(cli): disable echo before init secret prompt (armor-c4eee05c)
- fix(cli): hide init credential prompts (armor-c4eee05c)
- test(cli): fix data race in migrate JSON reference auth capture (armor-103a2789)
- test(handlers): pin DeleteObjects empty-batch acceptance (armor-3e779498)
- docs(cli): run init from the checkout (armor-c4eee05c)
- feat(cli): add armor init provisioning (armor-c4eee05c)
- test(handlers): pin CopyObject metadata directive and self-copy conformance (armor-116ce8f3)
- revert(ci): remove second red status probe (armor-1b2aea02)
- test(integration): align direct fixture reads with ARMOR_PREFIX namespace (armor-c9ac89ce)
- test(migrate): retry transient state reads in HTTP lifecycle (armor-48cd8d46)
- test(ci): prove deliberate test failure reports red (armor-1b2aea02)
- fix(handlers): refuse .armor/ keys per key in DeleteObjects, cap batch at 1000 (armor-40d9f5fd)
- revert(ci): remove intentional red status probe (armor-1b2aea02)
- fix(cli): default verify prefix from environment (armor-0e72b59f)
- test(ci): exercise intentional red status probe (armor-1b2aea02)
- fix(migrate): use committed admin URL default helper (armor-48cd8d46)
- feat(cli): unify flags and add JSON modes (armor-0e72b59f)
- fix(migrate): restore standalone CLI build (armor-48cd8d46)
- test(migration): durable engine fault-injection, lease and race safety (armor-103a2789)
- feat(migrate): expose durable operation admission over HTTP (armor-48cd8d46)
- wip(armor-48cd8d46): persist V3 migration admission and CLI lifecycle
- wip(armor-8e66f72f): enforce CopyObject source authorization
- fix(cli): readable fatal config errors, plain-text demo banner, ready demo (armor-dac428f1)
- fix(handlers): exclude key==key-marker uploads without upload-id-marker (armor-4e5b7a10)
- fix(armor-48cd8d46): classify unknown migration objects
- test(provenance): pin chain records at the bucket root under ARMOR_PREFIX (armor-8636e2d5)
- feat(server): filesystem-backend readiness does not wait for a manifest flush (armor-dac428f1)
- feat(manifest): prune stale writer shards after a successful cold load (armor-45abc172)
- wip(armor-48cd8d46): durable migration CLI lifecycle
- fix(armor-6b126fd7): satisfy migration engine lint
- wip(armor-6b126fd7): route production migration through durable engine
- test(canary): pin integration-prefix endpoint contract (armor-a9deecfb)
- wip(armor-6b126fd7): add durable streaming migration engine
- docs(plan): open question on whole-object authentication in v3 before migration (armor-d09d1184)
- wip(armor-c95c3ef4): generate migration ciphertext goldens at test time
- docs(guide): add newcomer path and consolidate config (armor-1fc0b279)
- wip(armor-1ec94b6e): expose public admin version route
- wip(armor-f5127f88): reject unsupported object lock requests
- docs(performance): record 0.1.2006 regression and rollback (armor-ebd22a99)
- fix(backend): make buffer pool contract test deterministic (armor-a8a981d8)
- fix(backend): stabilize read buffer pool test (armor-a8a981d8)
- wip(armor-a8a981d8): add read fetch buffer budget and pool
- fix(lint): re-enable handlers package (armor-747eafdf)
- docs(performance): record live CF ceiling evidence (armor-409733e3)
- docs(performance): record 0.1.2004 candidate qualification (armor-ebd22a99)
- test(docs): retarget documentation-status fixtures after named-key-read left active-regression (armor-8317f313)
- docs(release-status): named-key reads are repository-tested now that armor-8317f313 is closed (armor-8317f313)
- fix(tests): remove once-built CLI binary temp dirs after the suite (armor-53f0d650)
- fix(armor-build): skip duplicate image gates in CI (armor-101ae098)
- docs(operations): record multipart cleanup evidence (armor-b8e6b976)
- fix(release): pin consumer image tags to release-status green record (armor-19792903)
- feat(cli): armor config validate/show offline inspection (armor-f07d62cb)
- wip(armor-04ea0564): quiet client-config format lookup
- wip(armor-120be211): run full release suite and unblock readyz tests
- feat(backend): ARMOR_CF_DISABLE_HTTP2 knob + CF read transport matrix (armor-409733e3)
- fix(handlers): bound whole-object compression to the buffered path (armor-cdfa1230)
- feat(config): fail on unparsable ARMOR_* values, unify boolean parsing, warn on unknown ARMOR_* variables (armor-d6299c61)
- wip(armor-56ecc6b7): fix prefixed aws cli listing cursor
- wip(armor-033dd376): preserve prefixed fixture cleanup
- wip(armor-033dd376): repair prefixed integration fixtures
- wip(armor-033dd376): clear integration edge-case failures
- docs(release): scope bucket-admin and object-lock out of the integration gate (armor-be3d322a)
- fix(armor-4c5c03f8): implement object tagging and copy tag directive
- fix(armor-033dd376): honor list start-after cursor
- wip(armor-033dd376): forward prefixed subresource keys
- test(server): attribute list-path CPU at iad-ci census scale, pin index-populated budgets (armor-4ff12061)
- test(manifest): pin iad-ci-scale startup-load budget and zero-HEAD list page (armor-29c23d26)
- docs(armor-769e3d53): refresh 0.1.2004 fleet evidence; record 0.1.2006 half-published state

## 0.1.2007 (2026-11-12)

- docs(performance): settle repeated 0.1.2004/2006 check (armor-8bcb1387)
- fix(cli): disable echo before init secret prompt (armor-c4eee05c)
- fix(cli): hide init credential prompts (armor-c4eee05c)
- test(cli): fix data race in migrate JSON reference auth capture (armor-103a2789)
- test(handlers): pin DeleteObjects empty-batch acceptance (armor-3e779498)
- docs(cli): run init from the checkout (armor-c4eee05c)
- feat(cli): add armor init provisioning (armor-c4eee05c)
- test(handlers): pin CopyObject metadata directive and self-copy conformance (armor-116ce8f3)
- revert(ci): remove second red status probe (armor-1b2aea02)
- test(integration): align direct fixture reads with ARMOR_PREFIX namespace (armor-c9ac89ce)
- test(migrate): retry transient state reads in HTTP lifecycle (armor-48cd8d46)
- test(ci): prove deliberate test failure reports red (armor-1b2aea02)
- fix(handlers): refuse .armor/ keys per key in DeleteObjects, cap batch at 1000 (armor-40d9f5fd)
- revert(ci): remove intentional red status probe (armor-1b2aea02)
- fix(cli): default verify prefix from environment (armor-0e72b59f)
- test(ci): exercise intentional red status probe (armor-1b2aea02)
- fix(migrate): use committed admin URL default helper (armor-48cd8d46)
- feat(cli): unify flags and add JSON modes (armor-0e72b59f)
- fix(migrate): restore standalone CLI build (armor-48cd8d46)
- test(migration): durable engine fault-injection, lease and race safety (armor-103a2789)
- feat(migrate): expose durable operation admission over HTTP (armor-48cd8d46)
- wip(armor-48cd8d46): persist V3 migration admission and CLI lifecycle
- wip(armor-8e66f72f): enforce CopyObject source authorization
- fix(cli): readable fatal config errors, plain-text demo banner, ready demo (armor-dac428f1)
- fix(handlers): exclude key==key-marker uploads without upload-id-marker (armor-4e5b7a10)
- fix(armor-48cd8d46): classify unknown migration objects
- test(provenance): pin chain records at the bucket root under ARMOR_PREFIX (armor-8636e2d5)
- feat(server): filesystem-backend readiness does not wait for a manifest flush (armor-dac428f1)
- feat(manifest): prune stale writer shards after a successful cold load (armor-45abc172)
- wip(armor-48cd8d46): durable migration CLI lifecycle
- fix(armor-6b126fd7): satisfy migration engine lint
- wip(armor-6b126fd7): route production migration through durable engine
- test(canary): pin integration-prefix endpoint contract (armor-a9deecfb)
- wip(armor-6b126fd7): add durable streaming migration engine
- docs(plan): open question on whole-object authentication in v3 before migration (armor-d09d1184)
- wip(armor-c95c3ef4): generate migration ciphertext goldens at test time
- docs(guide): add newcomer path and consolidate config (armor-1fc0b279)
- wip(armor-1ec94b6e): expose public admin version route
- wip(armor-f5127f88): reject unsupported object lock requests
- docs(performance): record 0.1.2006 regression and rollback (armor-ebd22a99)
- fix(backend): make buffer pool contract test deterministic (armor-a8a981d8)
- fix(backend): stabilize read buffer pool test (armor-a8a981d8)
- wip(armor-a8a981d8): add read fetch buffer budget and pool
- fix(lint): re-enable handlers package (armor-747eafdf)
- docs(performance): record live CF ceiling evidence (armor-409733e3)
- docs(performance): record 0.1.2004 candidate qualification (armor-ebd22a99)
- test(docs): retarget documentation-status fixtures after named-key-read left active-regression (armor-8317f313)
- docs(release-status): named-key reads are repository-tested now that armor-8317f313 is closed (armor-8317f313)
- fix(tests): remove once-built CLI binary temp dirs after the suite (armor-53f0d650)
- fix(armor-build): skip duplicate image gates in CI (armor-101ae098)
- docs(operations): record multipart cleanup evidence (armor-b8e6b976)
- fix(release): pin consumer image tags to release-status green record (armor-19792903)
- feat(cli): armor config validate/show offline inspection (armor-f07d62cb)
- wip(armor-04ea0564): quiet client-config format lookup
- wip(armor-120be211): run full release suite and unblock readyz tests
- feat(backend): ARMOR_CF_DISABLE_HTTP2 knob + CF read transport matrix (armor-409733e3)
- fix(handlers): bound whole-object compression to the buffered path (armor-cdfa1230)
- feat(config): fail on unparsable ARMOR_* values, unify boolean parsing, warn on unknown ARMOR_* variables (armor-d6299c61)
- wip(armor-56ecc6b7): fix prefixed aws cli listing cursor
- wip(armor-033dd376): preserve prefixed fixture cleanup
- wip(armor-033dd376): repair prefixed integration fixtures
- wip(armor-033dd376): clear integration edge-case failures
- docs(release): scope bucket-admin and object-lock out of the integration gate (armor-be3d322a)
- fix(armor-4c5c03f8): implement object tagging and copy tag directive
- fix(armor-033dd376): honor list start-after cursor
- wip(armor-033dd376): forward prefixed subresource keys
- test(server): attribute list-path CPU at iad-ci census scale, pin index-populated budgets (armor-4ff12061)
- test(manifest): pin iad-ci-scale startup-load budget and zero-HEAD list page (armor-29c23d26)
- docs(armor-769e3d53): refresh 0.1.2004 fleet evidence; record 0.1.2006 half-published state

## 0.1.2006 (2026-10-30)

- docs(armor-769e3d53): ardenone verifier 9/11, fresh drift and scrape-wire evidence
- docs(armor-769e3d53): record converged 0.1.2004 fleet state and live zero drift
- fix(drift): match running containers via imageID and ignore terminated pods (armor-9a947928)
- docs(armor-769e3d53): refresh fleet rollout evidence
- perf(list): raise ListObjectsV2 HEAD fan-out default to cut page wall time (armor-45abc172)
- docs(armor-769e3d53): record 0.1.2004 fleet pin rollout
- docs(release): record v0.1.2004 publication and correct the 0.1.2002 caveat (armor-fdab65fe)
- wip(armor-59dd441e): gate releases and DoD on golangci-lint
- beads: publish v0.1.2004, correct the 0.1.2002 caveat, unblock the iad-ci roll, file lint-gate and update-step beads
- fix(lint): replace single-case selects in loader concurrency tests (armor-fdab65fe)
- feat(server): bind listeners before the manifest cold load (armor-3b7595b6)
- wip(armor-96b723c5): tolerate renamed filesystem put temps
- wip(armor-f3c27b2b): parallelize manifest cold-load fetches
- fix(manifest): recover delta sequence floor after failed cold load (armor-b1745d47)

## 0.1.2005 (2026-10-29)

- feat(server): bind listeners before the manifest cold load (armor-3b7595b6)
- wip(armor-96b723c5): tolerate renamed filesystem put temps
- wip(armor-f3c27b2b): parallelize manifest cold-load fetches
- fix(manifest): recover delta sequence floor after failed cold load (armor-b1745d47)
- beads: release armor-81ab7826 quarantine after the lint fix; note the 0.1.2004 cut path
- fix(lint): drop unused listPartsV3Serial after the ListPartsV3 fan-out (armor-81ab7826)
- beads: admit five reviewed proposals, close six not admitted, re-point fleet roll armor-769e3d53 behind armor-6d6cfcc4
- beads: close armor-be6e5146 fixtures umbrella (all children closed, regeneration gate green)
- perf(multipart): stream v3 parts from a bounded replayable source (armor-cb2b0731)
- fix(list): retire pages after multipart finalization (armor-2676c464)
- perf(list): bound filesystem pages and benchmark v3 listing (armor-2676c464)
- perf(put): stream replayable encrypted envelopes (armor-213bd392)
- fix(gates): index demo assets and seed known metadata (armor-81ab7826)
- fix(compat): preserve S3 user metadata (armor-81ab7826)
- fix(tests): await faulted overwrite retry (armor-81ab7826)
- test(multipart): benchmark concurrent UploadPart filesystem path (armor-5cf37497)
- perf(multipart): stream HMAC sidecar encoding (armor-5cf37497)
- perf(multipart): use pooled in-place UploadPart body (armor-5cf37497)
- wip(armor-e762561f): load multipart part records concurrently
- wip(armor-5cf37497): add pooled part reader and regression tests
- wip(armor-5cf37497): reduce multipart buffer work
- docs(readme): 60-second demo round trip, published tag, demo GIF (armor-2f577d9f)
- fix(compat): seed restored pg_wal and dump pg_ctl startup logs (armor-81ab7826)
- perf(backend): pre-size readRangeBody buffer instead of io.ReadAll regrowth (armor-2e41d0c2)
- perf(crypto): pool zstd codecs, reuse per-object cipher/HMAC state (armor-2e41d0c2)
- perf(backend): one bounded-bytes LRU for the four metadata caches (armor-a4e5356d)
- perf(handlers): ListObjectsV2 plaintext sizes from index/cache, bounded HEAD fan-out (armor-7d94c42d)
- fix(server): bound /armor/audit with writer, untracked, max_entries, timeout (armor-38fb03d8)
- fix(tests): assert what `aws s3 ls` actually prints (armor-5b4ed6f5)
- perf(handlers): fetch small single-PUT objects in one ciphertext request (armor-98864f12)
- fix(gates): run cli-contract-gate legs with -short so --fast is hermetic (armor-2c918e99)
- fix(server): verify aws-chunked per-chunk signatures against the Authorization seed (armor-3b18e5bc)
- fix(handlers): choose large-upload streaming from the per-object compression decision (armor-09da6b4b)
- fix(tests): pass -v so barman-cloud-backup reports its backup id (armor-81ab7826)
- docs(performance): record valid 2026-10-24 production B2/Cloudflare qualification (armor-68e3d5a9)
- perf(handlers): overlap the ADR-016 manifest probe with the ciphertext HEAD on GetObject (armor-420c15a5)
- docs(status): anchor range-reads active evidence on the open qualification and release beads (armor-272299ca)
- fix(handlers): serve manifest metadata from HeadObject's fallback path (armor-c62898b8)
- fix(handlers): stream v3 multipart full GETs through one pipelined range (armor-272299ca)
- fix(tests): gate 7 GiB large-object migration tests behind ARMOR_LARGE_OBJECT_TESTS (armor-809557bb)
- perf(reads): parquet-footer leg through the real-service harness (armor-c3199f1c)
- feat(backend): retry transient Cloudflare/B2 read failures with bounded jittered backoff (armor-f1791426)
- fix(tests): pin initdb superuser to postgres in the barman compat leg (armor-d3b6bc38)
- perf(handlers): reuse request-local header and one freshness HEAD; generation-keyed v3 table cache (armor-c3199f1c)
- feat(backend): size outbound HTTP idle pools from the read budget (armor-7ad0d7eb)
- feat(handlers): coalesce v3 single-PUT range reads into one bounded span fetch (armor-5694713b)
- feat(backend): direct-S3 Content-Range validation and fetch-window benchmark (armor-73564f97)
- docs(alerting): use shared iad-kalshi Traefik endpoints (declarat-475d202c)
- fix(srvtest): deterministic head-of-line hold in slow-secondary window test (armor-81ab7826)
- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.2004 (2026-10-29)

- beads: release armor-81ab7826 quarantine after the lint fix; note the 0.1.2004 cut path
- fix(lint): drop unused listPartsV3Serial after the ListPartsV3 fan-out (armor-81ab7826)
- beads: admit five reviewed proposals, close six not admitted, re-point fleet roll armor-769e3d53 behind armor-6d6cfcc4
- beads: close armor-be6e5146 fixtures umbrella (all children closed, regeneration gate green)
- perf(multipart): stream v3 parts from a bounded replayable source (armor-cb2b0731)
- fix(list): retire pages after multipart finalization (armor-2676c464)
- perf(list): bound filesystem pages and benchmark v3 listing (armor-2676c464)
- perf(put): stream replayable encrypted envelopes (armor-213bd392)
- fix(gates): index demo assets and seed known metadata (armor-81ab7826)
- fix(compat): preserve S3 user metadata (armor-81ab7826)
- fix(tests): await faulted overwrite retry (armor-81ab7826)
- test(multipart): benchmark concurrent UploadPart filesystem path (armor-5cf37497)
- perf(multipart): stream HMAC sidecar encoding (armor-5cf37497)
- perf(multipart): use pooled in-place UploadPart body (armor-5cf37497)
- wip(armor-e762561f): load multipart part records concurrently
- wip(armor-5cf37497): add pooled part reader and regression tests
- wip(armor-5cf37497): reduce multipart buffer work
- docs(readme): 60-second demo round trip, published tag, demo GIF (armor-2f577d9f)
- fix(compat): seed restored pg_wal and dump pg_ctl startup logs (armor-81ab7826)
- perf(backend): pre-size readRangeBody buffer instead of io.ReadAll regrowth (armor-2e41d0c2)
- perf(crypto): pool zstd codecs, reuse per-object cipher/HMAC state (armor-2e41d0c2)
- perf(backend): one bounded-bytes LRU for the four metadata caches (armor-a4e5356d)
- perf(handlers): ListObjectsV2 plaintext sizes from index/cache, bounded HEAD fan-out (armor-7d94c42d)
- fix(server): bound /armor/audit with writer, untracked, max_entries, timeout (armor-38fb03d8)
- fix(tests): assert what `aws s3 ls` actually prints (armor-5b4ed6f5)
- perf(handlers): fetch small single-PUT objects in one ciphertext request (armor-98864f12)
- fix(gates): run cli-contract-gate legs with -short so --fast is hermetic (armor-2c918e99)
- fix(server): verify aws-chunked per-chunk signatures against the Authorization seed (armor-3b18e5bc)
- fix(handlers): choose large-upload streaming from the per-object compression decision (armor-09da6b4b)
- fix(tests): pass -v so barman-cloud-backup reports its backup id (armor-81ab7826)
- docs(performance): record valid 2026-10-24 production B2/Cloudflare qualification (armor-68e3d5a9)
- perf(handlers): overlap the ADR-016 manifest probe with the ciphertext HEAD on GetObject (armor-420c15a5)
- docs(status): anchor range-reads active evidence on the open qualification and release beads (armor-272299ca)
- fix(handlers): serve manifest metadata from HeadObject's fallback path (armor-c62898b8)
- fix(handlers): stream v3 multipart full GETs through one pipelined range (armor-272299ca)
- fix(tests): gate 7 GiB large-object migration tests behind ARMOR_LARGE_OBJECT_TESTS (armor-809557bb)
- perf(reads): parquet-footer leg through the real-service harness (armor-c3199f1c)
- feat(backend): retry transient Cloudflare/B2 read failures with bounded jittered backoff (armor-f1791426)
- fix(tests): pin initdb superuser to postgres in the barman compat leg (armor-d3b6bc38)
- perf(handlers): reuse request-local header and one freshness HEAD; generation-keyed v3 table cache (armor-c3199f1c)
- feat(backend): size outbound HTTP idle pools from the read budget (armor-7ad0d7eb)
- feat(handlers): coalesce v3 single-PUT range reads into one bounded span fetch (armor-5694713b)
- feat(backend): direct-S3 Content-Range validation and fetch-window benchmark (armor-73564f97)
- docs(alerting): use shared iad-kalshi Traefik endpoints (declarat-475d202c)
- fix(srvtest): deterministic head-of-line hold in slow-secondary window test (armor-81ab7826)
- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.2003 (2026-10-28)

- perf(put): stream replayable encrypted envelopes (armor-213bd392)
- fix(gates): index demo assets and seed known metadata (armor-81ab7826)
- fix(compat): preserve S3 user metadata (armor-81ab7826)
- fix(tests): await faulted overwrite retry (armor-81ab7826)
- test(multipart): benchmark concurrent UploadPart filesystem path (armor-5cf37497)
- perf(multipart): stream HMAC sidecar encoding (armor-5cf37497)
- perf(multipart): use pooled in-place UploadPart body (armor-5cf37497)
- wip(armor-e762561f): load multipart part records concurrently
- wip(armor-5cf37497): add pooled part reader and regression tests
- wip(armor-5cf37497): reduce multipart buffer work
- docs(readme): 60-second demo round trip, published tag, demo GIF (armor-2f577d9f)
- fix(compat): seed restored pg_wal and dump pg_ctl startup logs (armor-81ab7826)
- perf(backend): pre-size readRangeBody buffer instead of io.ReadAll regrowth (armor-2e41d0c2)
- perf(crypto): pool zstd codecs, reuse per-object cipher/HMAC state (armor-2e41d0c2)
- perf(backend): one bounded-bytes LRU for the four metadata caches (armor-a4e5356d)
- perf(handlers): ListObjectsV2 plaintext sizes from index/cache, bounded HEAD fan-out (armor-7d94c42d)
- fix(server): bound /armor/audit with writer, untracked, max_entries, timeout (armor-38fb03d8)
- fix(tests): assert what `aws s3 ls` actually prints (armor-5b4ed6f5)
- perf(handlers): fetch small single-PUT objects in one ciphertext request (armor-98864f12)
- fix(gates): run cli-contract-gate legs with -short so --fast is hermetic (armor-2c918e99)
- fix(server): verify aws-chunked per-chunk signatures against the Authorization seed (armor-3b18e5bc)
- fix(handlers): choose large-upload streaming from the per-object compression decision (armor-09da6b4b)
- fix(tests): pass -v so barman-cloud-backup reports its backup id (armor-81ab7826)
- docs(performance): record valid 2026-10-24 production B2/Cloudflare qualification (armor-68e3d5a9)
- perf(handlers): overlap the ADR-016 manifest probe with the ciphertext HEAD on GetObject (armor-420c15a5)
- docs(status): anchor range-reads active evidence on the open qualification and release beads (armor-272299ca)
- fix(handlers): serve manifest metadata from HeadObject's fallback path (armor-c62898b8)
- fix(handlers): stream v3 multipart full GETs through one pipelined range (armor-272299ca)
- fix(tests): gate 7 GiB large-object migration tests behind ARMOR_LARGE_OBJECT_TESTS (armor-809557bb)
- perf(reads): parquet-footer leg through the real-service harness (armor-c3199f1c)
- feat(backend): retry transient Cloudflare/B2 read failures with bounded jittered backoff (armor-f1791426)
- fix(tests): pin initdb superuser to postgres in the barman compat leg (armor-d3b6bc38)
- perf(handlers): reuse request-local header and one freshness HEAD; generation-keyed v3 table cache (armor-c3199f1c)
- feat(backend): size outbound HTTP idle pools from the read budget (armor-7ad0d7eb)
- feat(handlers): coalesce v3 single-PUT range reads into one bounded span fetch (armor-5694713b)
- feat(backend): direct-S3 Content-Range validation and fetch-window benchmark (armor-73564f97)
- docs(alerting): use shared iad-kalshi Traefik endpoints (declarat-475d202c)
- fix(srvtest): deterministic head-of-line hold in slow-secondary window test (armor-81ab7826)
- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.2002 (2026-10-26)

- docs(readme): 60-second demo round trip, published tag, demo GIF (armor-2f577d9f)
- fix(compat): seed restored pg_wal and dump pg_ctl startup logs (armor-81ab7826)
- perf(backend): pre-size readRangeBody buffer instead of io.ReadAll regrowth (armor-2e41d0c2)
- perf(crypto): pool zstd codecs, reuse per-object cipher/HMAC state (armor-2e41d0c2)
- perf(backend): one bounded-bytes LRU for the four metadata caches (armor-a4e5356d)
- perf(handlers): ListObjectsV2 plaintext sizes from index/cache, bounded HEAD fan-out (armor-7d94c42d)
- fix(server): bound /armor/audit with writer, untracked, max_entries, timeout (armor-38fb03d8)
- fix(tests): assert what `aws s3 ls` actually prints (armor-5b4ed6f5)
- perf(handlers): fetch small single-PUT objects in one ciphertext request (armor-98864f12)
- fix(gates): run cli-contract-gate legs with -short so --fast is hermetic (armor-2c918e99)
- fix(server): verify aws-chunked per-chunk signatures against the Authorization seed (armor-3b18e5bc)
- fix(handlers): choose large-upload streaming from the per-object compression decision (armor-09da6b4b)
- fix(tests): pass -v so barman-cloud-backup reports its backup id (armor-81ab7826)
- docs(performance): record valid 2026-10-24 production B2/Cloudflare qualification (armor-68e3d5a9)
- perf(handlers): overlap the ADR-016 manifest probe with the ciphertext HEAD on GetObject (armor-420c15a5)
- docs(status): anchor range-reads active evidence on the open qualification and release beads (armor-272299ca)
- fix(handlers): serve manifest metadata from HeadObject's fallback path (armor-c62898b8)
- fix(handlers): stream v3 multipart full GETs through one pipelined range (armor-272299ca)
- fix(tests): gate 7 GiB large-object migration tests behind ARMOR_LARGE_OBJECT_TESTS (armor-809557bb)
- perf(reads): parquet-footer leg through the real-service harness (armor-c3199f1c)
- feat(backend): retry transient Cloudflare/B2 read failures with bounded jittered backoff (armor-f1791426)
- fix(tests): pin initdb superuser to postgres in the barman compat leg (armor-d3b6bc38)
- perf(handlers): reuse request-local header and one freshness HEAD; generation-keyed v3 table cache (armor-c3199f1c)
- feat(backend): size outbound HTTP idle pools from the read budget (armor-7ad0d7eb)
- feat(handlers): coalesce v3 single-PUT range reads into one bounded span fetch (armor-5694713b)
- feat(backend): direct-S3 Content-Range validation and fetch-window benchmark (armor-73564f97)
- docs(alerting): use shared iad-kalshi Traefik endpoints (declarat-475d202c)
- fix(srvtest): deterministic head-of-line hold in slow-secondary window test (armor-81ab7826)
- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.2001 (2026-10-25)

- fix(compat): seed restored pg_wal and dump pg_ctl startup logs (armor-81ab7826)
- perf(backend): pre-size readRangeBody buffer instead of io.ReadAll regrowth (armor-2e41d0c2)
- perf(crypto): pool zstd codecs, reuse per-object cipher/HMAC state (armor-2e41d0c2)
- perf(backend): one bounded-bytes LRU for the four metadata caches (armor-a4e5356d)
- perf(handlers): ListObjectsV2 plaintext sizes from index/cache, bounded HEAD fan-out (armor-7d94c42d)
- fix(server): bound /armor/audit with writer, untracked, max_entries, timeout (armor-38fb03d8)
- fix(tests): assert what `aws s3 ls` actually prints (armor-5b4ed6f5)
- perf(handlers): fetch small single-PUT objects in one ciphertext request (armor-98864f12)
- fix(gates): run cli-contract-gate legs with -short so --fast is hermetic (armor-2c918e99)
- fix(server): verify aws-chunked per-chunk signatures against the Authorization seed (armor-3b18e5bc)
- fix(handlers): choose large-upload streaming from the per-object compression decision (armor-09da6b4b)
- fix(tests): pass -v so barman-cloud-backup reports its backup id (armor-81ab7826)
- docs(performance): record valid 2026-10-24 production B2/Cloudflare qualification (armor-68e3d5a9)
- perf(handlers): overlap the ADR-016 manifest probe with the ciphertext HEAD on GetObject (armor-420c15a5)
- docs(status): anchor range-reads active evidence on the open qualification and release beads (armor-272299ca)
- fix(handlers): serve manifest metadata from HeadObject's fallback path (armor-c62898b8)
- fix(handlers): stream v3 multipart full GETs through one pipelined range (armor-272299ca)
- fix(tests): gate 7 GiB large-object migration tests behind ARMOR_LARGE_OBJECT_TESTS (armor-809557bb)
- perf(reads): parquet-footer leg through the real-service harness (armor-c3199f1c)
- feat(backend): retry transient Cloudflare/B2 read failures with bounded jittered backoff (armor-f1791426)
- fix(tests): pin initdb superuser to postgres in the barman compat leg (armor-d3b6bc38)
- perf(handlers): reuse request-local header and one freshness HEAD; generation-keyed v3 table cache (armor-c3199f1c)
- feat(backend): size outbound HTTP idle pools from the read budget (armor-7ad0d7eb)
- feat(handlers): coalesce v3 single-PUT range reads into one bounded span fetch (armor-5694713b)
- feat(backend): direct-S3 Content-Range validation and fetch-window benchmark (armor-73564f97)
- docs(alerting): use shared iad-kalshi Traefik endpoints (declarat-475d202c)
- fix(srvtest): deterministic head-of-line hold in slow-secondary window test (armor-81ab7826)
- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.2000 (2026-10-24)

- perf(backend): pre-size readRangeBody buffer instead of io.ReadAll regrowth (armor-2e41d0c2)
- perf(crypto): pool zstd codecs, reuse per-object cipher/HMAC state (armor-2e41d0c2)
- perf(backend): one bounded-bytes LRU for the four metadata caches (armor-a4e5356d)
- perf(handlers): ListObjectsV2 plaintext sizes from index/cache, bounded HEAD fan-out (armor-7d94c42d)
- fix(server): bound /armor/audit with writer, untracked, max_entries, timeout (armor-38fb03d8)
- fix(tests): assert what `aws s3 ls` actually prints (armor-5b4ed6f5)
- perf(handlers): fetch small single-PUT objects in one ciphertext request (armor-98864f12)
- fix(gates): run cli-contract-gate legs with -short so --fast is hermetic (armor-2c918e99)
- fix(server): verify aws-chunked per-chunk signatures against the Authorization seed (armor-3b18e5bc)
- fix(handlers): choose large-upload streaming from the per-object compression decision (armor-09da6b4b)
- fix(tests): pass -v so barman-cloud-backup reports its backup id (armor-81ab7826)
- docs(performance): record valid 2026-10-24 production B2/Cloudflare qualification (armor-68e3d5a9)
- perf(handlers): overlap the ADR-016 manifest probe with the ciphertext HEAD on GetObject (armor-420c15a5)
- docs(status): anchor range-reads active evidence on the open qualification and release beads (armor-272299ca)
- fix(handlers): serve manifest metadata from HeadObject's fallback path (armor-c62898b8)
- fix(handlers): stream v3 multipart full GETs through one pipelined range (armor-272299ca)
- fix(tests): gate 7 GiB large-object migration tests behind ARMOR_LARGE_OBJECT_TESTS (armor-809557bb)
- perf(reads): parquet-footer leg through the real-service harness (armor-c3199f1c)
- feat(backend): retry transient Cloudflare/B2 read failures with bounded jittered backoff (armor-f1791426)
- fix(tests): pin initdb superuser to postgres in the barman compat leg (armor-d3b6bc38)
- perf(handlers): reuse request-local header and one freshness HEAD; generation-keyed v3 table cache (armor-c3199f1c)
- feat(backend): size outbound HTTP idle pools from the read budget (armor-7ad0d7eb)
- feat(handlers): coalesce v3 single-PUT range reads into one bounded span fetch (armor-5694713b)
- feat(backend): direct-S3 Content-Range validation and fetch-window benchmark (armor-73564f97)
- docs(alerting): use shared iad-kalshi Traefik endpoints (declarat-475d202c)
- fix(srvtest): deterministic head-of-line hold in slow-secondary window test (armor-81ab7826)
- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.1999 (2026-10-24)

- fix(tests): pass -v so barman-cloud-backup reports its backup id (armor-81ab7826)
- docs(performance): record valid 2026-10-24 production B2/Cloudflare qualification (armor-68e3d5a9)
- perf(handlers): overlap the ADR-016 manifest probe with the ciphertext HEAD on GetObject (armor-420c15a5)
- docs(status): anchor range-reads active evidence on the open qualification and release beads (armor-272299ca)
- fix(handlers): serve manifest metadata from HeadObject's fallback path (armor-c62898b8)
- fix(handlers): stream v3 multipart full GETs through one pipelined range (armor-272299ca)
- fix(tests): gate 7 GiB large-object migration tests behind ARMOR_LARGE_OBJECT_TESTS (armor-809557bb)
- perf(reads): parquet-footer leg through the real-service harness (armor-c3199f1c)
- feat(backend): retry transient Cloudflare/B2 read failures with bounded jittered backoff (armor-f1791426)
- fix(tests): pin initdb superuser to postgres in the barman compat leg (armor-d3b6bc38)
- perf(handlers): reuse request-local header and one freshness HEAD; generation-keyed v3 table cache (armor-c3199f1c)
- feat(backend): size outbound HTTP idle pools from the read budget (armor-7ad0d7eb)
- feat(handlers): coalesce v3 single-PUT range reads into one bounded span fetch (armor-5694713b)
- feat(backend): direct-S3 Content-Range validation and fetch-window benchmark (armor-73564f97)
- docs(alerting): use shared iad-kalshi Traefik endpoints (declarat-475d202c)
- fix(srvtest): deterministic head-of-line hold in slow-secondary window test (armor-81ab7826)
- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.1998 (2026-10-23)

- fix(tests): pin initdb superuser to postgres in the barman compat leg (armor-d3b6bc38)
- perf(handlers): reuse request-local header and one freshness HEAD; generation-keyed v3 table cache (armor-c3199f1c)
- feat(backend): size outbound HTTP idle pools from the read budget (armor-7ad0d7eb)
- feat(handlers): coalesce v3 single-PUT range reads into one bounded span fetch (armor-5694713b)
- feat(backend): direct-S3 Content-Range validation and fetch-window benchmark (armor-73564f97)
- docs(alerting): use shared iad-kalshi Traefik endpoints (declarat-475d202c)
- fix(srvtest): deterministic head-of-line hold in slow-secondary window test (armor-81ab7826)
- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.1997 (2026-10-23)

- fix(srvtest): deterministic head-of-line hold in slow-secondary window test (armor-81ab7826)
- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.1996 (2026-10-22)

- fix(docker): ship docs/ in the image build context (armor-81ab7826)
- fix(handlers): 412 for append-only explicit conditional PUT conflicts (armor-46009fe3)
- docs(adr): clarify conditional retry verification and atomicity (armor-d7c45f46)
- docs(adr): record conditional-PUT conflict contract for append-only WARP ingest retries
- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.1995 (2026-10-19)

- fix(drift): shallow-clone quiet checker sources (armor-53ac7ad7)
- test(docsindex): include phantom vars in consumer parity (armor-53ac7ad7)
- docs(dashboard): align access and API examples (armor-53ac7ad7)
- test(server): stop reusing a mutated entry pointer under concurrent writes (armor-81acd635)
- docs(drift+multipart+env): resolve contradictory operator docs (armor-53ac7ad7)
- test(cutover): repair moved multipart manifests (armor-34c41122)
- test(server): restore clean server and release gates (armor-34c41122)
- docs(readme): match install tag claims to the release-status register (armor-977bc620)
- test(compat): guard pg_ctl pipe redirection (armor-4a3a05ba)
- wip(armor-4a3a05ba): prevent barman pg_ctl pipe hang
- docs(rollout): record rs-manager verifier validation (armor-769e3d53)
- wip(armor-769e3d53): record publication and partial live rollout evidence
- wip(armor-769e3d53): record 0.1.1993 fleet roll in release status and plan banner
- docs(release): record 0.1.1994 publication boundary (armor-5f0b4d23)

## 0.1.1994 (2026-10-16)

- fix(release): refuse cuts with stale local tags (armor-5f0b4d23)
- docs(plan): name the release script as VERSION owner (armor-5f0b4d23)
- docs(release): explain conservative sensor admission (armor-5f0b4d23)
- docs(release): record 0.1.1993 publication boundary (armor-5f0b4d23)
- docs(release): fold unpublished cuts into image-backed 0.1.1993 (armor-5f0b4d23)

## 0.1.1993 (2026-10-16)

- test(cli): align MEK diagnostics with lint fix (armor-5f0b4d23)
- fix(lint): clear release-gate staticcheck findings (armor-5f0b4d23)
- docs(error-responses): document client-message catalogue split (armor-a2a75c17)
- docs(agent-guide): add change recipes, env-gate table, fixtures README (armor-12633103)
- fix(config): avoid watcher shutdown deadlock (armor-d7da5b14)
- fix(provenance): surface failed record appends (armor-1fbac49b)
- refactor(server): move error-swarm test scaffolding out of the production package (armor-3aede3d5)
- fix(armor-a2a75c17): keep expectation diff focused
- fix(armor-a2a75c17): align safe error expectations
- fix(armor-a2a75c17): isolate catalogue commit
- wip(armor-a2a75c17): catalog safe S3 error messages
- fix(canary): keep standalone v2 fallback for small test probes (armor-8e3a912e)
- fix(auth): verify payload hash, reject unknown streaming modes (armor-328896ea)
- feat(cli): one flag vocabulary, argv secret rejection (armor-b1e3a56b)
- build(gates): hermetic --fast, per-stage timings, dod-full, single gate inventory (armor-2c918e99)
- fix(canary): exercise configured v3 read and multipart paths (armor-8e3a912e)
- docs(armor-a31eb033): collapse four error docs into docs/error-responses.md
- docs(release): record repaired publication state (armor-5f0b4d23)
- fix(handlers): retire multipart locks after upload lifecycle (armor-e9c41870)
- fix(demo): create configured bucket on startup (armor-147954c9)
- fix(handlers): classify backend HEAD failures (armor-ef22a431)
- wip(armor-147954c9): persist demo keys and expose dashboard credentials
- fix(release): mark unavailable public mirror in release body (armor-5f0b4d23)
- docs(observability): link ARMOR Grafana dashboard (armor-93b7ec4c)
- fix(release): backfill image-backed cuts and dedupe notes (armor-5f0b4d23)
- wip(armor-59799692): fix check exits and add JSON
- fix(backend): encode CopySource key segments (armor-fa1e62c9)
- test(auth): sign bounded admin presign query (armor-dd488efb)
- wip(armor-3a98d0b0): complete scrubber runbook repair
- docs(readme): give operators one production path (armor-977bc620)
- fix(auth): bound S3 presigned URL expiry (armor-dd488efb)
- fix(performance): measure actual v2 and v3 formats (armor-2af339bc)
- fix(server): classify client disconnects (armor-2171d100)
- docs(armor-3a98d0b0): name ARMOR_DASHBOARD_CREDENTIAL for upload/download
- fix(server): preflight create-only PUTs (armor-5b108d4b)
- fix(auth): constant-time credential comparisons (armor-6e741335)
- docs(armor-3a98d0b0): repair scrubber-corrupted commands in runbooks
- test(docsindex): use archive files outside its own git root (armor-f880b45d)
- docs(status): reconcile release evidence with bead state (armor-f880b45d)
- fix(rotation): reject body MEKs and remove dashboard trigger (armor-6b62d076)

## 0.1.1992 (2026-10-16)

- Unpublished cut: no server image exists in the authenticated registry. Its changes are included in 0.1.1993.

## 0.1.1991 (2026-10-16)

- Unpublished cut: no server image exists in the authenticated registry. Its changes are included in 0.1.1993.

## 0.1.1990 (2026-10-16)

- Unpublished cut: no server image exists in the authenticated registry. Its changes are included in 0.1.1993.

## 0.1.1989 (2026-10-16)

- Unpublished cut: no server image exists in the authenticated registry. Its changes are included in 0.1.1993.

## 0.1.1988 (2026-10-15)

- Automatic release of source `368f10745ed4fb51018739a89ae4a53803eccc66`.

## 0.1.1987 (2026-10-10)

- Automatic release of source `2ea1c42443be473369be7f9f5e405a2e47b8c8d5`.

## 0.1.1986 (2026-10-09)

- Automatic release of source `b0421cffe0800424bfd3312b410af146693a11c2`.

## 0.1.1985 (2026-10-08)

- No image was published for this cut; its changes first shipped in 0.1.1986.

## 0.1.1984 (2026-10-08)

- Rebuild of 0.1.1983; no additional source changes. The Docker Hub images published, but the GHCR server mirror did not.

## 0.1.1983 (2026-10-08)

- fix(gates): image build runs only the Go legs of the release gate (armor-c4e2a922)
- fix(gates): cli-contract-gate runs under POSIX sh; golang:alpine has no bash (armor-89d946d8)
- fix(lint): clear the 10 golangci-lint findings that failed armor-build (armor-9547e465)
- docs(plan): add 9.1 stale-CF pinning and 9.3 pipelined reader; close open questions 9-10 (armor-3ea22b41)
- feat(backend): detect stale Cloudflare copies with a per-request version pin (armor-90f1a010)
- docs(plan): add Phase 9 performance program from the 2026-10-04 fleet review (armor-3ea22b41)
- fix(drift): use busybox-extras httpd; Alpine busybox has no httpd applet (armor-6ae42719)
- test(compat): complete boto3 operation coverage (armor-b7d260b0)
- wip(armor-275495e6): fix list cache write invalidation
- docs(restore-verifier): mark image publication blocker (armor-c134cb55)
- docs(restore-verifier): record escalation rollout (armor-c134cb55)
- docs(performance): record blocked live qualification (armor-3b0d924e)
- wip(armor-175b8af7): document alerting activation boundary
- wip(armor-14a2e34c): add ADR-006 failover coverage
- wip(armor-45546b0e): enforce append-only ACL writes
- wip(armor-675250fc): add production B2 Cloudflare benchmark
- wip(armor-e01cb6d4): add V3 counter golden tests
- wip(armor-749804d5): align active capability docs
- wip(armor-f263499c): benchmark large-object range reads
- wip(armor-71f7d4b0): verify every UI entry point
- wip(armor-74e2397e): define canary observability contract
- fix(armor-a48b2e70): make parity smoke archive-safe
- wip(armor-a48b2e70): add CLI contract parity gate
- wip(armor-36cae001): reconcile restore-verifier fleet inventory
- wip(armor-abff8d6e): reconcile operator docs
- wip(armor-d2b9d00e): add tradegraph verifier coverage
- feat(server): export MEK ring with key export (armor-0be2b871)
- docs(armor-c866e4ca): state smoke-test deployment scope
- fix(armor-c866e4ca): validate alert API handoff
- wip(armor-c866e4ca): verify alert delivery handoff
- fix(armor-babc0b2b): make verifier reference build archive-safe
- wip(armor-babc0b2b): harden restore-verifier escalation
- test(verify): make binary contract archive-safe (armor-58ff0267)
- wip(armor-3f35a65d): add ListBuckets prefix regression coverage
- docs(adr): reconcile multipart finalization history (armor-87bd79fe)
- feat(gates): enforce the Dockerfile default image contract (armor-33bc86b9)
- test(perf): pin small-object full-GET backend request counts and latency baseline (armor-50a36688)
- test(agentation): run the browser mount smoke in the full definition of done (armor-80113dcf)
- test(docsindex): hold ARMOR_* consumers to the config reference (armor-6d2aa197)
- docs(server): add HTTP API reference (armor-f51c0191)
- docs(adr): reconcile ADR-004 status with shipped reality (armor-9e600d0f)
- test(release): run the publisher contract suite in the release gate (armor-562d57c9)
- test(compat): pin the real-client matrix to executable legs (armor-e3772451)
- test(release): pin cut-release mutation workflow in isolated repos (armor-8438af77)
- test(gate): pin documented Python gate inventory to the DoD invocation (armor-6d6ca9b1)
- test(server): pin mixed-era provenance namespace resolution (armor-1cc2f6df)
- test(compat): cover multi-key routing lifecycle (armor-92c989cc)
- fix(metrics): make dropped verifier series ingestible and gate rules on stored series (armor-969c909d)
- feat(config): refuse startup on missing prefix for shared-bucket deployments (armor-dd325731)
- test(adr006): pin ranged reads through the promoted replica (armor-5600fabd)
- feat(scripts): prohibited deployment constructs gate (armor-7a6ffd3c)
- feat(restore-verifier): scope-contract validation for declarative-config (armor-300f66f4)
- test(server): repair 14 auth-family test reds since 78af4460 (armor-d1fd297b)
- test(prefix): dual-era ARMOR_MANIFEST_PREFIX containment regression coverage (armor-fd1369c7)
- test(restore-verifier): cover alert lifecycle (armor-7938ec3b)
- test(cli): pin secret-safe output across every documented credential path (armor-e2c2e909)
- test(adr006): exercise failover writes and failback (armor-c42a037d)
- fix(handlers): restore the pinned contracts behind the 9 red unit tests (armor-a2205754)
- test(compat): drop rclone --ignore-checksum now the server emits the composite ETag (armor-e8981148)
- fix(multipart): return the S3 md5(md5s)-N composite ETag for completed multipart uploads (armor-e8981148)
- test(agentation): fail the build when any page ships without the toolbar (armor-4e9c31be)
- test(compat): cover rclone and boto3 real-client legs (armor-9b82b605)
- docs(adr): state Decision 4 as the amended per-bucket-scope topology (armor-5d7e4a62)
- test(prefix): rollback coverage for the ARMOR_PREFIX cutover (armor-b94cd8c1)
- test(config): hold docs/configuration.md to the defaults and validation rules the code enforces (armor-bd9b8027)
- test(compat): pin the S3 wire contract and narrow the client claim to it (armor-9fca25b2)
- test(verify): pin the report and exit-code contract across formats and shapes (armor-5a4f1cdc)
- docs(companions): document and smoke-test the restore-verifier and armor-fleet CLI contracts (armor-c0ed7627)
- fix(migration): encrypt v3 single-PUT migration output with EncryptV3 and the trailer block table (armor-511015d0)
- test(storage): pin the README ciphertext-only storage guarantee (armor-90e6f3b0)
- feat(ui): mount the Agentation toolbar on every web UI entry point (armor-afa5ab34)
- docs(archive): retain 2026-08-07 probe and go-test artifacts from claude-governor (armor-4210d134)
- docs(release): gate the fleet roll on the live-B2 armor-integration leg (armor-d0336387)
- test(compat): gate documented S3 clients (armor-2bbf4a0f)
- docs(fleet): operator guide for the armor-fleet console (armor-fba6cf3a)
- test(adr006): pin secondary failover routing, recovery, and canary alerts (armor-e241f77f)
- test(cli): enforce cli-reference.md behavior claims against the binary (armor-162e5208)
- fix(ci): clear staticcheck release blockers (armor-0373828e)
- fix(metrics): keep Prometheus exposition numeric (armor-c866e4ca)
- fix(alerting): tolerate Prometheus expression formatting (armor-c866e4ca)
- docs(alerting): fleet activation — smoke-test shape knobs, runbook estate table (armor-cb731b20)
- docs(restore-verifier): reconcile fleet topology; inventory pin test (armor-79255e46)
- test(prefix): pin ADR-001 ListBuckets real-bucket behavior; document it (armor-b4818824)
- docs(adr): record per-cluster restore-verifier deployment form as ADR-004 addendum (armor-02a5889c)
- feat(release): cut-release.sh bumps compose.yaml pin; parity gate (armor-3c849ea3)
- test(config): ARMOR_MANIFEST_PREFIX tenant-namespace escape matrix (armor-0d909e77)
- docs(server): publish prefix-aware multipart layout and read-path contract (armor-8ab6625e)
- test(server): mixed-era ARMOR_PREFIX cutover regression suite (armor-93205de7)
- test(client-config): golden + property tests for every tool and write format (armor-4a220505)
- build(toolchain): hard-fail on go.mod/Dockerfile golang pin drift (armor-255e8f31)
- feat(restoreverifier): canonical bead-rs escalation filer + deployment support (armor-babc0b2b)
- docs(alerting): restore-verifier alerting runbook + live-run smoke-test fixes (armor-afe279bd)
- test(verify): binary-level contract suite for armor verify (armor-121caf08)
- test(compat): cover boto3 API against built image (armor-b8f5262d)
- test(restore-verifier): scheduled drill failure signals + no-retry-storm pin (armor-a166a6bc)
- feat(alerting): activation verification for the ARMOR alert set — live smoke test + offline rule unittest (armor-afe279bd)
- docs(prefix): ARMOR_PREFIX cutover and legacy internal-state runbook + both-eras integration tests (armor-a7192841)
- test(restore-verifier): pin scheduled DR-drill execution, reporting, pause (armor-445bcb28)
- docs(multipart): reconcile ADR-003/015 contract scoping; add reader and min-part-size contract tests (armor-96d1a374)
- docs(adr): reconcile ADR-005 with the current V3 write format (armor-56d44708)
- test(observability): contract-pin shipped multipart-canary alerts and endpoint failure semantics (armor-470d6e60)

## 0.1.1982 (2026-10-08)

- No image was published for this cut; its changes first shipped in 0.1.1983.

## 0.1.1981 (2026-10-08)

- No image was published for this cut; its changes first shipped in 0.1.1983.

## 0.1.1980 (2026-10-08)

- No image was published for this cut; its changes first shipped in 0.1.1983.

## 0.1.1979 (2026-10-08)

- No image was published for this cut; its changes first shipped in 0.1.1983.

## 0.1.1978 (2026-10-08)

- No image was published for this cut; its changes first shipped in 0.1.1983.

## 0.1.1977 (2026-09-26)

- No image was published for this cut; its changes first shipped in 0.1.1983.

## 0.1.1976 (2026-09-26)

- No image was published for this cut; its changes first shipped in 0.1.1983.

## 0.1.1975 (2026-09-24)

- fix(metrics): drop unused typeLine struct that fails golangci-lint (armor-b36ec129)
- feat(provenance): group-commit chain appends to remove per-pod PUT serialization (armor-e44b9c0a)
- feat(observability): split PUT latency into backend, provenance lock-wait, and provenance write (armor-69dd394b)
- feat(server): recycle S3 keep-alive connections on request count or age (armor-9a911044)
- docs(observability): publish canary + restore-verifier observability contract (armor-3316f1b0)
- docs(runbooks): add the V1/V2-to-V3 format migration runbook (armor-bfac5f85)
- docs(cli): add operator-facing CLI command reference (armor-16892c14)
- docs(compat): scope unmodified-client claim to the multipart contract; add tested client config examples (armor-01e923f3)
- docs(readme): scope encryption claims to envelope v2/v3, gate on v1 migration (armor-6cb447d9)
- test(migration): assert intended decrypt class before the wrap-defect mask (armor-69bb38c1)
- fix(migration): enforce declared plaintext SHA-256 on multipart decrypt (armor-85bc5a14)
- fix(migration): fail closed on contradicting declared part structure (armor-0637df55)
- fix(migration): reject envelope metadata version mismatch (armor-7203ef90)
- fix(migration): reject unparsable armor version as migration failure (armor-d36c2a36)

## 0.1.1974 (2026-09-24)

- feat(provenance): group-commit chain appends to remove per-pod PUT serialization (armor-e44b9c0a)
- feat(observability): split PUT latency into backend, provenance lock-wait, and provenance write (armor-69dd394b)
- feat(server): recycle S3 keep-alive connections on request count or age (armor-9a911044)
- docs(observability): publish canary + restore-verifier observability contract (armor-3316f1b0)
- docs(runbooks): add the V1/V2-to-V3 format migration runbook (armor-bfac5f85)
- docs(cli): add operator-facing CLI command reference (armor-16892c14)
- docs(compat): scope unmodified-client claim to the multipart contract; add tested client config examples (armor-01e923f3)
- docs(readme): scope encryption claims to envelope v2/v3, gate on v1 migration (armor-6cb447d9)
- test(migration): assert intended decrypt class before the wrap-defect mask (armor-69bb38c1)
- fix(migration): enforce declared plaintext SHA-256 on multipart decrypt (armor-85bc5a14)
- fix(migration): fail closed on contradicting declared part structure (armor-0637df55)
- fix(migration): reject envelope metadata version mismatch (armor-7203ef90)
- fix(migration): reject unparsable armor version as migration failure (armor-d36c2a36)

## 0.1.1973 (2026-09-24)

- fix(lint): clear the six staticcheck findings that failed armor-build lint (armor-359e1dc9)
- test(migration): fixture reproducibility gate (armor-8a72436e)
- test(migration): reconcile golden manifests with fixture tree (armor-73cb73d8)
- test(migration): add nine malformed fixture generators (armor-ce3af135)
- docs(dr): reconcile /admin/key/export doc with the real handler response (armor-bf3887f6)
- docs(armor): record the rs-manager MEK rotation and file its follow-ups (armor-0f01e341)
- test(migration): regenerate drifted fixtures with KWP wraps (armor-d0e65d93)
- fix(check): correct config and fingerprint probe status logic (armor-0f200adb)
- fix(compose): bump ARMOR_VERSION default to 0.1.1972 to match VERSION (armor-359e1dc9)
- feat(migration): expose classification in migrate CLI JSON report and docs (armor-f94e726d)
- feat(migration): classification wired into the countObjects inventory pass (armor-7f1aac2b)
- feat(migration): contradictory metadata category in ClassifyMigrationObject (armor-a20d398c)
- feat(migration): pure deterministic ClassifyMigrationObject classifier (armor-fd3069cf)
- fix(migration): enforce header plaintext SHA in decryptSingleObject (armor-7b39fc12)
- feat(migration): count reporting by source/layout/size/fingerprint/outcome (armor-796944b7)
- docs(readme): swap branch checks badge for a release badge (armor-46181ec8)
- feat(release): prepend the CHANGELOG entry to the release body (armor-4a20c3b3)
- fix(prefix): compose ARMOR_PREFIX into internal state and HMAC-sidecar writers (armor-01f79985)
- fix(verify): current formats, report rows, non-zero exit; delete verify-objects (armor-da67956d)
- fix(gate): verify git archives without VCS metadata (armor-c5d08177)
- feat(drift): deploy continuous fleet checker (armor-c5d08177)
- fix(acl): deny nil credential in CheckACL instead of panicking (armor-b7ace452)
- test(rbac): load armor-test credentials from env, not source (armor-ad708bfd)
- test(restoreverifier): tenant-prefix exclusion coverage for shared-bucket discovery (armor-bf592560)
- test(cmd/verify): re-scope TestVerifyV3CorruptedSidecar to the inline-verify boundary (armor-99447be8)
- fix(cmd/verify): derive test corruption offsets from object layout (armor-83760c9e)
- fix(restoreverifier): single shared discovery walk, bounded runs, drill sample reuse (armor-851dca86)
- test(srvtest): provider-outage restore drill from the secondary alone (armor-307cab32)
- fix(compose): bump ARMOR_VERSION default to 0.1.1971 to match VERSION (armor-0142d10a)
- test(crypto): durable v3 block benchmark harness (armor-aabc02b7)
- perf(crypto): one CTR stream per ARMOR block in EncryptBlockV3 (armor-2164a738)
- perf(crypto): one CTR stream per ARMOR block in both v3 decrypt paths (armor-7b40cb59)
- fix(restoreverifier): verify v3 multipart objects via manifest metadata and per-part decrypt (armor-86a90341)
- test(crypto): pin v3 CTR counter semantics with reference-keystream oracle (armor-eb539cde)

## 0.1.1972 (2026-09-23)

- feat(migration): expose classification in migrate CLI JSON report and docs (armor-f94e726d)
- feat(migration): classification wired into the countObjects inventory pass (armor-7f1aac2b)
- feat(migration): contradictory metadata category in ClassifyMigrationObject (armor-a20d398c)
- feat(migration): pure deterministic ClassifyMigrationObject classifier (armor-fd3069cf)
- fix(migration): enforce header plaintext SHA in decryptSingleObject (armor-7b39fc12)
- feat(migration): count reporting by source/layout/size/fingerprint/outcome (armor-796944b7)
- docs(readme): swap branch checks badge for a release badge (armor-46181ec8)
- feat(release): prepend the CHANGELOG entry to the release body (armor-4a20c3b3)
- fix(prefix): compose ARMOR_PREFIX into internal state and HMAC-sidecar writers (armor-01f79985)
- fix(verify): current formats, report rows, non-zero exit; delete verify-objects (armor-da67956d)
- fix(gate): verify git archives without VCS metadata (armor-c5d08177)
- feat(drift): deploy continuous fleet checker (armor-c5d08177)
- fix(acl): deny nil credential in CheckACL instead of panicking (armor-b7ace452)
- test(rbac): load armor-test credentials from env, not source (armor-ad708bfd)
- test(restoreverifier): tenant-prefix exclusion coverage for shared-bucket discovery (armor-bf592560)
- test(cmd/verify): re-scope TestVerifyV3CorruptedSidecar to the inline-verify boundary (armor-99447be8)
- fix(cmd/verify): derive test corruption offsets from object layout (armor-83760c9e)
- fix(restoreverifier): single shared discovery walk, bounded runs, drill sample reuse (armor-851dca86)
- test(srvtest): provider-outage restore drill from the secondary alone (armor-307cab32)
- fix(compose): bump ARMOR_VERSION default to 0.1.1971 to match VERSION (armor-0142d10a)
- test(crypto): durable v3 block benchmark harness (armor-aabc02b7)
- perf(crypto): one CTR stream per ARMOR block in EncryptBlockV3 (armor-2164a738)
- perf(crypto): one CTR stream per ARMOR block in both v3 decrypt paths (armor-7b40cb59)
- fix(restoreverifier): verify v3 multipart objects via manifest metadata and per-part decrypt (armor-86a90341)
- test(crypto): pin v3 CTR counter semantics with reference-keystream oracle (armor-eb539cde)

## 0.1.1971 (2026-09-19)

- fix(multipart): batch v3 range block fetches per part; int64 part offsets (armor-817d9d92)
- test(prefix): pin internal-writer .armor/ placement under ARMOR_PREFIX (armor-5850c682)
- docs(readme): name all nine armor subcommands in Repository structure (armor-96564423)
- test(drift-check): parent acceptance CLI fixture + tags_behind_version docs (armor-c843c9e7)
- test(drift-check): classify_fleet + mixed-fleet CLI coverage for the VERSION floor (armor-f469fe8d)
- feat(drift-check): VERSION floor for the approved latest (armor-9c1449b0)
- feat(scripts): list the ghcr.io restore-verifier mirror in the release body (armor-1ea3cb50)
- test(migration): encode contradiction failure in golden outcomes, disarm vacuous skips (armor-a4c372f7)
- test(migration): regenerate version_says_v1_layout_v2 as validated multi-block fixture (armor-c7b91d95)
- fix(crypto): commit v3 golden vectors, one authoritative generator, working -update flag (armor-5303ea09)
- docs(readme): rewrite Repository Structure, add contributing block and compose demo (armor-b14976f8)
- docs(release): restore-verifier image is publicly mirrored to GHCR (armor-1ea3cb50)
- docs(tests): one tests/README.md covering every suite; link it from the docs index (armor-75f52683)
- docs(archive): annotate pruned notes/ links as removed (armor-12ca1a63)
- feat(compose): track compose.yaml (demo + production profiles) and exercise it in the demo smoke test (armor-76be93d0)
- docs(config): move the full environment-variable reference to docs/configuration.md (armor-262777b7)
- fix(config): make named-credential errors deterministic and repair the scrubbed test fixtures so internal/config is green again (armor-927879ce)
- build(toolchain): declare go1.25.14 in go.mod, pin Dockerfile builders, add make toolchain-check (armor-2239f5b1)
- refactor(cmd): per-subcommand flag sets, armor help, subcommand list from --help (armor-da6e4721)
- feat(version): fall back to debug.ReadBuildInfo for go-install builds (armor-cd8d4712)
- docs(release): state semver-only image publishing (armor-0d603b24)
- docs(readme): move Authentication/ACL grammar into docs/authentication.md (armor-08246821)
- docs(readme): move offline-decrypt runbook into docs/disaster-recovery.md (armor-126ea386)

## 0.1.1970 (2026-09-18)

- fix(restoreverifier): size the v3 single-PUT trailer with BlockTableEntrySize on the ARMOR path (armor-8d4420fc)
- feat(cmd): add armor version --json with format_write_version (armor-fe7653ef)
- docs(readme): point quick start at the public GHCR image, add Install section (armor-6900d193)
- docs: rewrite the release process as a procedure; truth-up the docs index and plan status (armor-1ed07b10, armor-ac7faf72)
- drift: read release tags from the local checkout first, add --latest-tag, ignore workflow manifests, drop decommissioned clusters (armor-26be2614)
- docs(readme): GHCR-first quick start, subcommand table, complete configuration and endpoint references, current repo map (armor-0c37405f)
- docs: add AGENTS.md and a CLAUDE.md that imports it (armor-5e68c2ec)
- build: repair the Makefile, fix the go-version prefix in 'armor version', ignore local caches (armor-db388027)
- chore(tests): reduce tests/__init__.py to a package marker after the framework removal (armor-c70bb108)
- feat(scripts): publish_release.py, idempotent tag + Forgejo/GitHub release publisher (armor-4a03c2f6, armor-b00ee40c)
- chore: prune misleading clutter that no runner or deployment uses (armor-c70bb108)
- perf(tests): reproducible bounded throughput benchmark harness + runbook (armor-fd19a839)
- test(multipart): back off SDK-shape deferral retries like a real transfer manager (armor-13bf495b)
- feat(scripts): automate fleet version-drift detection with dedup alerts (armor-3d3cfdca)
- docs(client-config): embed multipart contract in every tool config; repair client-config tests (armor-fdbbd145)
- fix(srvtest): tolerate in-flight put temps in Snapshot listings (armor-114138b9)
- feat(metrics): complete restore verification alert signals
- test(replication): pin overwrite convergence and delete non-propagation for ADR-006 (armor-6a46d263)
- test(docker-demo): smoke test replaying the README Docker-only demo workflow (armor-8fb3e996)
- test(srvtest): secondary outage/slow windows never block acks and fully drain with gauge coherence (armor-e32d8c27)
- docs(multipart): client-concurrency compatibility matrix; reconcile README claim with ADR-003 §4 (armor-13bf495b)
- feat(tests): server-level dual-backend harness + primary-ack-to-secondary landing e2e (armor-8e26f4ef)
- feat(adr-006): publish replication queue stats to server metrics + credential-hygiene tests
- test(manifest): pre-prefix coexistence and prefixed provenance delta-walk coverage (armor-8636e2d5)
- feat(docs): enforce documentation-index consistency via internal/docsindex
- docs(dr): correct plaintext SHA metadata header in failover validation steps (armor-cdc2c6a7)
- test(migration): manifest-driven regeneration-set validation harness (armor-b8aa06b2)
- test(migration): deepen omission-variant fixture pins (armor-3aac661d)
- feat(migration): reader-aligned V1 explicit-version fixture (armor-53bcdd78)
- docs(dr): full ADR-006 provider-outage recovery procedure (armor-cdc2c6a7)
- docs(scripts): relabel remaining contract-sense ADR-005 citations to ADR-015 (armor-d8e0f80d)
- test(listing): dual-location internal-namespace filters under ARMOR_PREFIX (armor-0d31cf6e)
- feat(migration): deterministic standalone fixture generator foundation (armor-19065d7e)
- fix(multipart): relabel uniform-part-size contract citations ADR-005 -> ADR-015 (armor-d8e0f80d)
- fix: harden secondary replication configuration and queue
- test(config): confine ARMOR_MANIFEST_PREFIX to the tenant namespace (armor-d69329fe)
- docs(adr): repair ADR numbering and cross-references (armor-0d1596e3)
- feat: implement ADR-006 async secondary replication
- docs(metrics): document the restorability gauges and the declarative-config alert rules
- chore: stop tracking local worker runtime
- fix(beads): rebuild checkpoint from authoritative live store
- fix(checkpoint): repair JSON truncated by the gitleaks-remediation filter-repo pass
- test(migration): align golden harness with malformed/contradictory fixtures (armor-abbddad5)
- docs(migration): record complete-fixture-set golden validation delta (armor-45aeb954)
- docs(migration): document expected V3 outcome for every fixture dir (armor-1b0294b5)
- test(migration): pin fixture matrix with per-fixture pass/fail classes (armor-b47b5435)
- docs(migration): record 2026-09-14 golden fixture validation delta

## 0.1.1969 (2026-09-14)

- fix(decrypt): decrypt v3 multipart objects per part and pin the `cmd/armor` fixtures to the server wire form (armor-2eae59f1)
- fix(config): trim `ARMOR_ADMIN_TOKEN` at load so a provisioned trailing newline cannot silently disable the admin API
- fix(acl): `abort` is its own ACL verb; AbortMultipartUpload is no longer covered only by `delete` (armor-7bee0797)

Also carries the changes of 0.1.1966, 0.1.1967 and 0.1.1968 (cut 2026-09-13), whose builds did not publish an image:

- fix(restoreverifier): continue discovery past backend-filtered empty pages (armor-8290de05)
- fix(server): bound the startup manifest load (`ARMOR_MANIFEST_LOAD_TIMEOUT`, default 480s) so a slow cold start cannot crash-loop the pod
- fix(server): batch `DeleteObjects` reaches per-key ACL enforcement (armor-da872b29)
- fix(keymanager): resolve non-default named keys on an empty-keyID fingerprint lookup (armor-8317f313)
- fix(restore-verify): fetch multipart HMAC sidecars by the client key (armor-7edd1237)
- tooling: the workspace starvation watcher gains an empty-database integrity check

## 0.1.1965 (2026-09-13)

- fix(server): `GET /admin/key/ring` answers from the manifest instead of walking the bucket; `?census=head` keeps the full walk
- feat(server): golden-fixture validation harness for the V3 migration, with a validation report
- docs: consolidated V3 migration reference; catalog of malformed and edge-case fixture handling
- tooling: workspace-local starvation watcher over pluck diagnostics

## 0.1.1964 (2026-09-07)

- fix: serialize create-only B2 writes so two `If-None-Match: *` puts cannot both succeed (armor-1a098fe6)

## 0.1.1963 (2026-09-07)

- feat: honor create-only object puts (`If-None-Match: *`) (armor-1a098fe6)
- docs(mek-rotation): iad-kalshi rotation state recorded

## 0.1.1962 (2026-09-06)

- feat(bucket-alias): serve legacy bucket names from `ARMOR_BUCKET` via `ARMOR_BUCKET_ALIASES` (ADR-001 tenant consolidation)
- fix(manifest): compose the manifest prefix with `ARMOR_PREFIX` (armor-1f07c95f)
- fix(canary): apply the ADR-001 prefix to canary heartbeat keys
- fix(log): fingerprint bucket names and access-key IDs in startup output
- fix(key-rotation): check the LastKey resume skip before per-object inspection
- fix(dashboard): `/dashboard/presign` proxies to `/admin/presign`; `/dashboard` is exempt from the admin-token gate only when it has its own auth
- docs: unified-bucket tenant onboarding runbook; iad-ci MEK re-wrap recorded

## 0.1.1961 (2026-09-04)

- fix(multipart): load the v3 HMAC sidecar by the (hashed) client key, not the prefixed key

## 0.1.1960 (2026-09-04)

- fix(rotation): resume interrupted rotations and checkpoint per object

Also carries the changes of 0.1.1958 and 0.1.1959 (cut 2026-09-04), whose builds did not publish an image:

- feat(admin): manifest repair and quarantine endpoints for stale ciphertext reads (armor-47c72ba1)
- fix(handlers): invert the `verifyCiphertextFreshness` staleness comparison
- fix(config): record the `ARMOR_AUTH_FILE` path so hot-reload actually starts (armor-ed6f9783)
- fix(admin): admin listener read/write timeouts are configurable (`ARMOR_ADMIN_READ_TIMEOUT`, `ARMOR_ADMIN_WRITE_TIMEOUT`) so long rotations survive (armor-84077175)
- feat(migration): explicit target validation, include-parameter normalization, persisted failure records, corrected processed/skipped counters, no state resume across the dry-run/live boundary
- test/docs(migration): V1/V2 fixture generators and V3 conversion catalogs

## 0.1.1957 (2026-09-01)

Fixes production multipart uploads through slow B2 backends by allowing distinct format-v3 parts to reach the backend concurrently. Same-part retries remain serialized, and legacy v2 retains its shared-state lock.

Verified by Argo workflow armor-build-n8hvc: lint, normal and race release gates, integration tests, server/restore-verifier/fleet/GHCR builds, registry checks, and published-image compatibility all succeeded.

## 0.1.1956 (2026-09-01)

Production fix release for multi-gigabyte S3 request lifecycles. Disables the public S3 server global ReadTimeout and WriteTimeout, which terminated valid long-running multipart uploads/completion responses, while retaining 30-second read-header and 2-minute idle connection protections. Includes the multipart manifest finalization and key-ring parser fixes from v0.1.1954 plus subsequent correctness fixes.

## 0.1.1955 (2026-09-01)

Superseded by 0.1.1956. Do not deploy for multi-gigabyte workloads: disabling WriteTimeout alone was insufficient; the remaining global ReadTimeout still allowed a valid long-running S3 upload lifecycle to end with a closed connection.

## 0.1.1954 (2026-09-01)

Superseded by 0.1.1955. Do not deploy for multi-gigabyte workloads: multipart finalization can legitimately exceed the S3 server's hard-coded 30-minute WriteTimeout, closing the client connection before a valid response.

## 0.1.1953 (2026-08-31)

Superseded by 0.1.1954: misclassified `ARMOR_MEK_RING` during startup and is not deployable where that variable is present.

Critical correctness release for large multipart objects:

- Replaces the post-completion whole-object metadata CopyObject with the ADR-016 manifest finalization protocol, removing Backblaze B2's 5 GiB CopyObject ceiling.
- Completes nested filesystem multipart uploads and hardens v3 production read paths.
- Adds logical 5 GiB boundary, timeout, retry, manifest, and client compatibility coverage.
