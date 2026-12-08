# kalshi-tape post-cutoff recovery copy (armor-c8a934be)

Status: latest-version first pass started 2026-12-07; historical-version pass
prepared in source but not yet deployed. Final delta follows the recorder stop.
Operator decision recorded 2026-12-07 on the
kalshi-tape research bead (`kalshita-57dd1b44`, separate repository): RECOVER
the kalshi-tape object versions uploaded at or after the 2026-11-17 trust
cutoff, LABELED UNTRUSTED, rather than dropping them. The migration bead
`armor-5df99d2b` deliberately copies only pre-cutoff versions into
`legacy/`; this recovery is a separate, explicitly admitted copy and does not
change that bead's acceptance.

## What it is

- **Source:** B2 bucket `kalshi-tape`, read-only. Object bodies never leave
  the decrypt path: they flow through the in-cluster quarantine reader
  `armor-reader-kalq` (armor-migrate namespace on ardenone-cluster, legacy
  MEK custody from `openbao-v2 secret/ardenone-cluster/armor-legacy/*`
  via ExternalSecret; no agent ever sees a key value).
- **Destination:** armor-v2 (`k8s/ardenone-cluster/armor/`), prefix
  `quarantine/kal-post-20261117/<original key>` — kept disjoint from
  `legacy/`. Written by a dedicated no-delete tenant `QUARANTINE` with ACL
  `armor-v2:quarantine/kal-post-20261117/*:get+put+list`.
- **Trust:** every copied object is UNTRUSTED. It was uploaded after the MEK
  exposure of 2026-11-17 and has never been independently corroborated. The
  per-object recovery manifest and the summary both carry
  `"trust": "untrusted"`; research use only; nothing trusted may consume
  `quarantine/`. The prefix is a procedural quarantine (layout + manifest
  labels + separate tenant); objects re-encrypt under armor-v2's own MEK on
  upload like any other write.
- **Provenance:** `_recovery-manifest/` beside the data holds per-batch JSONL
  chunks (`key`, `dest_key`, B2 `fileId`, `uploadTimestamp`, B2 ciphertext
  `contentLength`, `plaintext_size`, `plaintext_sha256`) and
  `manifest-summary.json` (inventory, reconciliation, method, exclusions,
  negative-access evidence).

## Eligibility rule

The first in-cluster copier selects object versions with B2
`uploadTimestamp >= 2026-11-17T00:00:00Z` (cutoff ms 1794873600000)
whose version is still the key's latest, under the
recorder data prefixes (`backfill/`, `backfill-parquet/`, `discovery/`,
`external/`, `iad-kalshi/`, `parquet/`, `raw/`). Excluded and recorded, never
silently dropped: post-cutoff uploads superseded by a newer version
(not readable through any ARMOR/S3 read path without direct version-ID body
access and the legacy MEK), post-cutoff hide markers (tombstones), everything
under `.armor/` (ARMOR's own canary/bookkeeping), and `vps-backups/`
(present in the bucket, not recorder data).

Snapshot at walk time 2026-12-07T23:22:44Z: 11007 post-cutoff versions in the
bucket, of which 7780 latest uploads (40,218,691,932 B ciphertext):
`parquet/` 3929 (21.5 GB), `raw/` 3846 (18.7 GB), `discovery/` 5 (3 KB).
`iad-kalshi/` and both `backfill*` prefixes have zero post-cutoff versions.
The recorder was still writing at snapshot time (newest upload 2 minutes
before the walk ended); Spot stop for its cluster is 2026-12-08 23:00Z.

## Historical uploads behind overwritten keys

The operator's every-version boundary also includes post-cutoff uploads that
the latest-key S3 reader cannot address. The same snapshot has 22 such uploads
(236,875,272 B ciphertext): eight under `raw/` (48,959,600 B, including an
earlier `ws.jsonl.gz` generation) and fourteen under `external/` (187,915,672
B). The 13 superseded hide markers and one latest hide marker have no body;
the first copier records them as exclusions. All 22 historical uploads expose
single-PUT ARMOR metadata. Their file IDs must be preserved under separate
destination keys, since writing them to `<original key>` would overwrite the
first copier's latest plaintext.

Run `scripts/kalshi-tape-version-recovery.py` in a GitOps-managed migration pod
with the version-capable `armor` binary and the existing B2, QUARANTINE, and
legacy-MEK ExternalSecret references. It walks B2 versions read-only, selects
superseded post-cutoff uploads, uses `armor decrypt -b2-version-id`, and copies
each version to
`quarantine/kal-post-20261117/_versions/<B2 fileId>/<original key>` through
the no-delete tenant. The script keeps plaintext in memory, then full-downloads
every destination object for SHA-256 and length equality. It writes
`_recovery-manifest/manifest-superseded-versions.jsonl` and a matching summary,
with every row labeled `untrusted`. ESO delivers credentials into the pod
environment; they are never printed or written to local files or argv. The
codinghome OpenBao read identity is denied the legacy MEK by policy, so this
pass must run in-cluster under those references.

Re-run this version pass after the recorder's final write alongside the
first copier's final delta pass. Reconcile the two manifests against a fresh
B2 version walk; the latest and superseded upload sets must be disjoint and
together equal all post-cutoff upload versions under the selected data prefixes.

## The delta pass (still owed)

The copy reconciles against its own in-cluster snapshot; versions uploaded
after that snapshot are not in the first pass. The recorder keeps writing
until the Spot stop, so a final delta pass is owed after 2026-12-08 23:00Z
and before the operator revokes the old kalshi-tape B2 key: scale
`armor-kalq-copier` to `replicas: 0` (a declarative-config push — the first
run ends with the script idling in a completed pod), let ArgoCD prune the pod,
then prune-and-recreate the `armor-kalq-state` PVC through declarative-config
(temporarily remove the PVC from `armor-kalq-copier.yml`, let ArgoCD prune
with its `prune: true` policy, re-add it — this is the only sanctioned way to
clear its contents; `kubectl delete` is prohibited) — then flip replicas back
to 1. The same script re-walks: already-copied keys re-verify, new keys copy,
and the summary re-reconciles against a fresh snapshot. Re-run the historical
version pass above after that snapshot too. The B2 key must NOT
be revoked before that pass.

## Old-bucket safety

The old bucket is only ever READ: the runner's B2 client implements
authorize + `b2_list_file_versions` and nothing else; bodies flow through
the reader, which serves read-only S3 (`kalshi-tape:*:get+list`). Nothing in
the pipeline constructs a write, delete, or hide against `kalshi-tape`. The
pre-cutoff `legacy/` tree is untouched: the QUARANTINE tenant's ACL admits
only `quarantine/kal-post-20261117/*`, and the runner's probe phase proves
it — a delete attempt must fail (hard stop otherwise) and a `legacy/` list
attempt is recorded (denied as expected).

## Components (declarative-config `k8s/ardenone-cluster/`)

- `armor-migrate/armor-reader-kalq.yml` — quarantine reader. Unlike the
  pre-cutoff readers it has no `ARMOR_B2_ENDPOINT` override: it reads B2
  directly instead of through the copier's pre-cutoff guard, because the
  guard's whole job is refusing post-cutoff bodies. Eligibility is enforced
  by the runner's own inventory instead. Same 0.1.2013 read-path workaround
  (`ARMOR_READ_CONCURRENCY=1` + counter ceiling) as every other migration
  pod.
- `armor-migrate/armor-kalq-copier.yml` — the runner (script embedded as a
  ConfigMap, byte-identical to `scripts/kalshi-tape-postcutoff-copy.py`
  here), a 5Gi state PVC for restartable batch markers, and the ExternalSecret
  for its credentials. The pod carries `role: armor-copier` so the existing
  armor-migrate NetworkPolicies admit it to the readers and to armor-v2.
- `armor/externalsecret.yml` + `armor/deployment.yml` — the QUARANTINE
  tenant on armor-v2.

The runner is a stdlib-only Python script; rclone 1.68.2 (pinned digest)
does the S3 transports. Verification is a per-object full-download SHA-256
equality check across the reader's plaintext and armor-v2's plaintext — the
hash doubles as the manifest's `plaintext_sha256`.

## Credentials

All tenant/reader/B2 keys were minted under the write-only OpenBao identity
(`openbao-v2-provision`) or escrowed 1:1 from `rs-manager` earlier in the
migration; values travel by pipe or ESO and never appear in any transcript,
file, argv, commit, or bead. Verification is by metadata (OpenBao version
counts, ExternalSecret `SecretSynced`, pod readiness, probe behavior) only.
