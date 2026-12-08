# ARMOR CLI Command Reference

Operator-facing reference for the `armor` binary's subcommands: what each
command reads, what it writes, which credentials and keys it needs, which exit
code it returns, and where the safe-use boundaries are. The one-paragraph
summary in the [README](../README.md#subcommands) stays short; this document is
the per-command contract. Environment variables are referenced by name only —
the full values reference is [Configuration](configuration.md).

Every claim here is enforced by the executable parity gate
(`scripts/cli-contract-gate.sh`) and the smoke tests in
[`cmd/armor/cli_reference_test.go`](../cmd/armor/cli_reference_test.go) and
[`cmd/armor/cli_secret_safety_test.go`](../cmd/armor/cli_secret_safety_test.go):
the command list, every flag name, and the documented help output are checked
against the binary's own registry, and the binary is then built and exercised
for the documented behaviors — the help and version paths exit 0 with the
documented output, unknown subcommands, undefined flags, missing required
flags, and stray positional arguments exit 2, the commands that need
credentials fail with exit 1 without them, `client-config` accepts exactly
the documented tools and prints their configuration to stdout, the commands'
`-json` modes keep stdout to JSON only, and every `ARMOR_*` variable named here is
read by the implementation. The secret-safety tests plant distinctive MEK
and token values through every documented key source (`-mek`, `-mek-file`,
`ARMOR_MEK`, `ARMOR_ADMIN_TOKEN`), drive the documented failure paths, and
pin that the binary never echoes a credential value into stdout or stderr —
so this page cannot silently drift from the code.

## Release status and known limitations

This reference describes the source-tree command contract. It does not certify
the behavior of an arbitrary published image or deployment. `armor verify` and
`armor decrypt` have repository tests for fingerprinted wrapped DEKs and v3
multipart manifests/sidecars, while named-key reads, wrapped-DEK decoding in
DR inputs, multipart sidecar preservation, SigV4, presigned GET, and range
performance still need release-image or live evidence for the exact rollout.
Run the focused command against the pinned image and record its result before
calling an operator workflow complete. The canonical status and limitation
register is [release-status.md](release-status.md).

## Global behavior

- `armor` with no subcommand runs `serve` — the container entry point relies on
  this default.
- `armor --help` (also `-h`, `-help`) prints the top-level command table and
  exits 0. `armor help` does the same.
- `armor <cmd> --help` prints that command's summary and its flags and exits 0
  without running the command.
- `armor --version` (also `-v`) prints the version line and exits 0.
- An unknown subcommand prints the command table to stderr and exits 2.
- An undefined or malformed flag prints the subcommand's usage to stderr and
  exits 2 without running the command.
- Every command that takes arguments rejects unexpected positional arguments
  with exit 2; `help` deliberately ignores them (asked-for help is never an
  error).

Exit-code conventions used by every command:

| Code | Meaning |
|------|---------|
| 0 | Success (for `check`, warnings still exit 0) |
| 1 | The requested work failed: missing credentials or keys, unreadable input, network or HTTP failure, corrupted objects |
| 2 | Usage error: unknown subcommand, undefined flag, missing required flag, unexpected positional argument |

Two credential conventions recur across the offline commands:

- **MEK sources**, tried in this order: `-mek` (hex, 64 chars), `-mek-file`
  (path to a file holding the hex), `-escrow` (see below), then the `ARMOR_MEK`
  environment variable where the command supports the fallback.
- **Escrow file** (`-escrow`): a self-contained JSON recovery package with
  `mek`, a `mek_ring` array of `{mek, fingerprint}` entries, and a `b2` object
  (`region`, `endpoint`, `access_key`, `secret_key`, `bucket`, `cf_domain`).
  Loading it exports the B2 fields into the process environment, so one file
  arms both the keys and the backend. It is the only multi-key input the CLI
  has. Format and provisioning: [Disaster Recovery](disaster-recovery.md).

## `armor serve`

Run the ARMOR S3-compatible server. This is the default command.

`armor serve --help` points to [Configuration](configuration.md), and
`armor config show` prints the resolved redacted settings for the current environment.

- **Inputs:** no flags; the entire configuration is environmental
  (`ARMOR_LISTEN` for the S3 API, `ARMOR_ADMIN_LISTEN` for the admin API, plus
  backend, encryption, and authentication variables —
  [Configuration](configuration.md)).
- **Outputs:** structured JSON logs on stdout; the S3 API on `ARMOR_LISTEN`;
  the admin API on `ARMOR_ADMIN_LISTEN`.
- **Exit codes:** 0 after a clean shutdown on SIGINT/SIGTERM (in-flight
  requests are drained with a 60-second cap); 1 when configuration loading,
  server construction, or listener binding fails; 2 on unexpected positional
  arguments.
- **Credentials/keys:** the full deployment set — `ARMOR_MEK`, backend
  credentials, client credentials, and `ARMOR_ADMIN_TOKEN` (without it the
  key-management and migration admin endpoints stay disabled, fail-closed).
- **Safe use:** the S3 listener deliberately sets no read/write deadlines so
  multi-gigabyte multipart transfers survive; front it with something that
  tolerates long requests. Keep the admin listener off public interfaces
  (loopback or tailnet) — it controls keys and migration. Restarting with the
  same `ARMOR_MEK` is what keeps existing objects readable.

## `armor demo`

Run a local instance for trying ARMOR with a filesystem backend and generated
dashboard credentials. With `-dir`, its MEK persists in a private file so data
survives a restart; without `-dir`, it uses a disposable temporary directory
and in-memory key.

| Flag | Meaning |
|------|---------|
| `-dir` | Directory for the filesystem backend (default: a temp directory removed on exit) |
| `-mek-file` | File for the persistent MEK (default: `<dir>/.armor-demo-mek` when `-dir` is set; relative custom paths are resolved inside `-dir`) |
| `-listen` | S3 API listen address (default `127.0.0.1:9000`) |
| `-admin-listen` | Admin API listen address (default `127.0.0.1:9001`) |

- **Inputs:** the flags above; everything else is fixed by the command
  (backend `filesystem`, bucket `demo-bucket`, access key `armor`, secret key
  `armor-demo-secret`), except dashboard username/password and admin token,
  which can be supplied through `ARMOR_DASHBOARD_USER`,
  `ARMOR_DASHBOARD_PASS`, and `ARMOR_ADMIN_TOKEN`.
- **Outputs:** JSON startup logs include the listen addresses, dashboard URL,
  dashboard credentials, admin token, and S3 credentials. A ready-to-paste AWS
  CLI configuration follows as a plain-text block on stdout.
- **Exit codes:** 0 on shutdown; 1 on setup failure (temp directory, config);
  2 on unexpected positional arguments.
- **Credentials/keys:** none required — the command generates the dashboard
  credentials and admin token if they are not supplied, then prints them. The
  MEK is generated on first use and saved with mode 0600 when a persistent MEK
  file is selected.
- **Safe use:** never point real clients at a demo. The dashboard and admin
  credentials are printed to the terminal. Back up the MEK file with the demo
  data; losing it makes the stored objects unreadable.

## `armor check`

Verify a deployment's live configuration and connectivity. Read-only.

- **Inputs:** `--json` optionally switches probe output to one newline-delimited
  JSON object per probe (`name`, `status`, `detail`) on stdout. Without it,
  output remains human-readable. Both modes load the same configuration the server would
  (`config.Load`), so run it inside the container or with the deployment's
  environment.
- **Probes:** `config` (required fields, credentials present), `backend`
  (bucket reachable), `cloudflare` (ranged GET of the newest
  `<prefix>.armor/canary/` object through the Cloudflare domain, reporting
  `CF-Cache-Status` and latency), `mek` (unwraps that canary's wrapped DEK
  with the configured MEK), `fingerprint` (scans objects under `.armor/` and
  fails when any object names a MEK fingerprint absent from the active key and
  ring — the retire gate).
- **Outputs:** a redacted configuration dump to stderr (bucket and key
  identifiers render as fingerprints); without `--json`, one
  `[PASS|WARN|FAIL] probe: message` line per probe on stdout; with `--json`,
  one `{"name":"...","status":"...","detail":"..."}` object per probe
  on stdout; a final verdict line remains on stderr.
- **Exit codes:** 0 all probes pass (warnings still pass); 1 when a probe
  fails or the configuration itself fails to load; 2 on an undefined flag or
  unexpected positional argument.
- **Credentials/keys:** the deployment's own environment: `ARMOR_MEK`, backend
  credentials, and the rest of [Configuration](configuration.md). The
  `cloudflare` and `mek` probes need canary objects (the server writes them
  continuously) and only WARN when none exist.
- **Safe use:** read-only — safe against production at any time. A FAIL on
  `fingerprint` means objects exist that a future rotation would orphan; add
  the named fingerprints to the ring before retiring keys.

MEK rotation is an admin API operation, not a CLI command. Follow the
[key-ring runbook](key-rotation-runbook.md): configure and escrow the new
active MEK first, then send `POST /admin/key/rotate` with an empty body.
The endpoint rejects a supplied MEK body with HTTP 400.

## `armor config`

Inspect the resolved configuration offline. Neither nested action touches the
network — both load exactly what `armor serve` would and nothing more, so they
work anywhere the deployment's environment is available and are most useful
before the deployment is reachable.

- **Inputs:** exactly one nested subcommand, `validate` or `show`. The group's
  `--json` flag may sit on either side of it (`armor config --json show` and
  `armor config show --json` are equivalent) and only affects `show`. Any other
  nested name, a missing one, or extra positional arguments are usage errors.
- **Outputs:** `validate` prints `Configuration valid` on stdout, or
  `Configuration invalid: N errors` plus one bullet per validation error on
  stderr. `show` prints every resolved setting on stdout as a three-column
  table (setting, value, source) — or, with `--json`, one JSON array of
  `{name, value, source}` rows — plus any unrecognized-`ARMOR_*` warnings on
  stderr, the same warnings `armor check` prints. Per-credential settings have
  no fixed variable name and appear as `credential/<fingerprint>` rows, sorted
  by fingerprint.
- **Redaction:** secret material — the `ARMOR_MEK` family, client secret keys,
  the admin token — renders only as `<set>`/`<unset>` or, for key material, its
  fingerprint (the same one `armor check`'s fingerprint probe prints).
  Unpublished identifiers (bucket names, bucket aliases, access-key IDs) render
  as fingerprints. Output is safe to paste into a ticket.
- **Sources:** `env` (the environment set the variable), `default` (unset,
  holding its documented default), `derived` (computed from other settings —
  the B2 endpoint composed from the region, the writer ID taken from the
  hostname), `skipped` (a variable this deployment's backend choice never
  reads — the `ARMOR_B2_*` set under `ARMOR_BACKEND=filesystem`, the
  filesystem path under b2). A skipped row carries an empty value: naming it
  "set" would claim an input that has no effect.
- **Exit codes:** 0 the configuration loads (warnings included); 1 `validate`
  finds errors or `show` cannot load; 2 an undefined flag, an unknown or
  missing nested subcommand, or an unexpected positional argument.
- **Credentials/keys:** none beyond the environment being inspected — and none
  are ever echoed. Run with the same environment the deployment runs with
  ([Configuration](configuration.md)).
- **Safe use:** entirely offline, read-only, nothing secret in its output.
  `validate` is the pre-deploy gate (its exit code is the verdict for scripts
  and init containers); `show` answers "what will ARMOR actually read from
  what I set?" without starting a server.

## `armor init`

Create or update a local environment file for a new B2-backed deployment.
Missing MEK and admin-token values are generated independently as 32 random
bytes encoded as 64 lowercase hexadecimal characters. Existing non-empty
values are preserved, so rerunning the command does not rotate live secrets.

| Flag | Meaning |
|------|---------|
| `-env-file` | Environment file to create or update (default `.env`) |
| `-non-interactive` | Do not prompt; leave unspecified service values empty |
| `-region` | B2 region; defaults from `ARMOR_B2_REGION` |
| `-b2-region` | Deprecated alias of `-region` |
| `-bucket` | B2 bucket name; defaults from `ARMOR_BUCKET` |
| `-b2-access-key-id` | B2 application key ID; defaults from `ARMOR_B2_ACCESS_KEY_ID` |
| `-cf-domain` | Cloudflare read hostname; defaults from `ARMOR_CF_DOMAIN` |
| `-auth-access-key` | ARMOR client access key; defaults from `ARMOR_AUTH_ACCESS_KEY` |
| `-b2-secret-access-key-file` | Read the B2 application key from a file instead of prompting or using `ARMOR_B2_SECRET_ACCESS_KEY` |
| `-auth-secret-key-file` | Read the ARMOR client secret from a file instead of prompting or using `ARMOR_AUTH_SECRET_KEY` |

- **Inputs:** when stderr and stdin are terminals, missing service values are
  prompted for; B2 and client secret input is hidden at the terminal. Input
  that arrives before a hidden prompt is shown — a block pasted ahead — is
  discarded, so type or paste each hidden value only after its prompt
  appears. In scripts,
  use `-non-interactive` and provide values through
  the environment or protected input files; raw credential values have no
  command-line flags.
- **Outputs:** a mode-0600 env file and a reminder to back up the MEK. The
  generated MEK, admin token, and supplied credentials are never printed.
- **Exit codes:** 0 after the file is written; 1 on input or filesystem
  failure; 2 on unexpected positional arguments.
- **Credentials/keys:** none are required to generate the two local values.
- **Safe use:** keep the resulting file out of version control and back up the
  MEK before writing objects. The command atomically installs the file and
  enforces mode 0600.

## `armor decrypt`

Decrypt one ARMOR-encrypted object offline — break-glass recovery with no
running server. Reads single-PUT envelopes (any envelope version) and
multipart objects (headerless ciphertext plus HMAC sidecar) through the same
format rules as the server's read path. A successful repository test is not a
substitute for a DR drill against the published image and its escrow package.

| Flag | Meaning |
|------|---------|
| `-mek` | Master encryption key as hex (32 bytes / 64 chars) |
| `-mek-file` | File holding the MEK hex |
| `-mek-ring` | MEK ring: comma-separated `fingerprint:key` entries (16-hex fingerprint : 64-hex MEK — the same grammar restore-verifier takes), or `@file` holding the same list. Bare fingerprints (the old form) still parse for one release but carry no key material, so they can never unwrap |
| `-mek-env` | Allow the `ARMOR_MEK` environment fallback when no MEK flag is set (default true) |
| `-escrow` | Escrow JSON file: MEK, ring, and B2 credentials in one package |
| `-input` | The object: a `b2://bucket/key` URL or a local file path |
| `-b2-version-id` | Read one immutable B2 file ID for a single-PUT object; metadata HEAD and all ciphertext ranges use that version, with direct B2 S3 reads. Historical multipart versions are refused until their matching sidecar generation can be selected |
| `-bucket` | Bucket when `-input` names only a key; defaults from `ARMOR_BUCKET` |
| `-b2-bucket` | Deprecated alias for `-bucket` |
| `-region` | B2 region; defaults from `ARMOR_B2_REGION` |
| `-b2-region` | Deprecated alias for `-region` |
| `-endpoint` | B2 S3 endpoint; defaults from `ARMOR_B2_ENDPOINT` |
| `-b2-endpoint` | Deprecated alias for `-endpoint` |
| `-prefix` | ADR-001 prefix the bucket stores objects under; defaults from `ARMOR_PREFIX` |
| `-b2-prefix` | Deprecated alias for `-prefix` |
| `-key-id` | Expected `x-amz-meta-armor-key-id` for multi-key buckets |
| `-wrapped-dek` | Base64 wrapped DEK — required for local single-PUT files (the `x-amz-meta-armor-wrapped-dek` metadata value) |
| `-sidecar` | JSON HMAC sidecar file for a local multipart object |
| `-iv` | Object IV as hex (16 bytes) — required for a local multipart object (it has no header to read one from) |
| `-envelope-version` | Envelope version (1, 2, or 3) for local multipart sidecars lacking a version field (default 1); `-version` is a deprecated alias that still works and prints a pointer |
| `-output` | Write plaintext here instead of stdout |
| `-verbose` | Verbose progress on stderr; `-v` is a deprecated alias that still works and prints a pointer (the top-level `armor -v` still prints the version) |
| `-read-concurrency` | Maximum concurrent ranged reads (default `ARMOR_READ_CONCURRENCY` or 16) |
| `-json` | Print a JSON result; plaintext is base64 in `plaintext_base64` unless `-output` writes it to a file |

- **Inputs:** one object, from B2 (`-input b2://bucket/key`, or `-input` +
  `-b2-bucket`) or the local filesystem. B2 reads need the backend
  environment: `ARMOR_B2_REGION`, `ARMOR_B2_ENDPOINT`,
  `ARMOR_B2_ACCESS_KEY_ID`, `ARMOR_B2_SECRET_ACCESS_KEY` (optional
  `ARMOR_CF_DOMAIN`) — or an `-escrow` file, which exports them. Access and
  secret keys have no command-line flags on purpose.
  `ARMOR_MEK_RING` supplies retired MEKs from the environment when `-mek-ring`
  is absent, so a recovery process need not put ring material in argv.
- **Outputs:** the plaintext on stdout, or to `-output` (created mode 0644).
  Verbose diagnostics go to stderr.
- **Exit codes:** 0 decrypted and integrity-checked; 1 on any failure — MEK or
  escrow load, missing/unparseable input, backend error, wrong MEK, HMAC or
  plaintext-SHA verification failure, output write error; 2 on unexpected
  positional arguments.
- **Credentials/keys:** the object's MEK (or the ring entry matching its
  fingerprint, from escrow). A fingerprinted wrapped DEK
  (`v2:<fingerprint>:<base64>`) selects its key by fingerprint; legacy values
  trial-unwrap against the active key and then the ring.
- **Safe use:** this is the command that turns ciphertext into plaintext —
  redirect stdout to a file rather than letting it scroll into a terminal or a
  captured session log, and tighten `-output`'s permissions if the content is
  sensitive. Prefer `-mek-file` or `ARMOR_MEK` over `-mek`: a command-line key
  lands in shell history and `ps`. An escrow file is every secret at once —
  keep it mode 600 and delete it after the recovery. Integrity: single-PUT
  objects are checked against the header's whole-object SHA-256; multipart
  objects declare no whole-object digest (ADR-003 gap), so per-block HMACs are
  the guarantee there.

## `armor verify`

Audit stored objects for corruption: unwrap each object's DEK, decrypt, and
check per-block HMACs and digests — the same checks the server's read path
performs, without a running server.

| Flag | Meaning |
|------|---------|
| `-bucket` | Bucket to verify; defaults from `ARMOR_BUCKET` |
| `-mek` | Master encryption key as hex |
| `-mek-file` | File holding the MEK hex |
| `-escrow` | Escrow JSON file — the only way to verify objects written under ring keys other than the active one |
| `-mek-ring` | MEK ring: comma-separated `fingerprint:key` entries, or `@file` |
| `-output` | Write the JSON report here (default stdout) |
| `-verbose` | Verbose output on stderr; `-v` is a deprecated alias that still works and prints a pointer |
| `-prefix` | Only verify keys under this prefix |
| `-keys-file` | Verify exactly these keys: a JSON array or one key per line (`#` comments allowed) |
| `-since` | Skip objects modified before this time (RFC3339 or YYYY-MM-DD) |
| `-quick` | Verify envelope header and DEK unwrap only — skip downloading and HMAC-checking object bodies |
| `-concurrency` | Concurrent verifications (default 10) |
| `-b2-prefix` | ADR-001 prefix the bucket stores objects under (default `ARMOR_PREFIX`) |
| `-region` | B2 region; defaults from `ARMOR_B2_REGION` |
| `-b2-region` | Deprecated alias for `-region` |
| `-endpoint` | B2 S3 endpoint; defaults from `ARMOR_B2_ENDPOINT` |
| `-b2-endpoint` | Deprecated alias for `-endpoint` |
| `-json` | Explicitly request the JSON verification report (the default report format remains JSON for compatibility) |

- **Inputs:** B2 credentials and the keys to check. Backend environment:
  `ARMOR_B2_REGION`, `ARMOR_B2_ENDPOINT`, `ARMOR_B2_ACCESS_KEY_ID`,
  `ARMOR_B2_SECRET_ACCESS_KEY` — or an `-escrow` file, which supplies both the
  credentials and any ring keys. Key selection: the whole bucket by default,
  narrowed by `-prefix`, `-keys-file`, or `-since`. The internal `.armor/`
  namespace and `*.armor-manifest` sidecars are skipped; multipart objects
  whose B2 head carries no metadata resolve it from their ADR-016 manifest.
- **Outputs:** a JSON report (bucket, prefix, totals, and one row per object:
  status `OK`/`CORRUPTED`/`ERROR`, error, details, size, modification time,
  duration), on stdout or `-output`. Progress and every failure line with its
  reason go to stderr. Rows are sorted by key so two runs diff cleanly.
- **Exit codes:** 0 every object verified OK; 1 when any object is CORRUPTED
  or ERROR, when zero keys were selected, or when the MEK, keys file,
  `-since` value, backend, or report write fails; 2 when `-bucket` is missing
  or positional arguments were passed.
- **Credentials/keys:** at minimum the active MEK. Fingerprinted wrapped DEKs
  select their key by fingerprint (active key first, then the escrow ring);
  an object naming a fingerprint this run did not bring is an ERROR row
  (keying gap — the object may be fine), not a corruption verdict.
- **Safe use:** read-only against the bucket. Full mode downloads every
  selected object in its entirety — on a large bucket that is real egress and
  hours; scope with `-prefix`/`-keys-file`/`-since`, or sweep first with
  `-quick` (envelope + DEK only). SIGINT stops scheduling new work and still
  writes the report for what completed. CORRUPTED means assessed-and-damaged
  (HMAC mismatch, broken envelope, unparseable wrapped DEK); ERROR means the
  object could not be assessed at all. Continuous verification — the same
  checks on a schedule — is the restore verifier
  ([deployment guide](restore-verifier-deployment-guide.md)).

## `armor migrate`

Drive the server's format migration: re-encrypt objects written in legacy
envelope versions to the server's configured write format, under fresh
per-object keys. The CLI is a thin client of the admin API
(`POST`/`GET /admin/format/migrate`); the server performs the migration.

| Flag | Meaning |
|------|---------|
| `-admin-url` | Admin API endpoint (defaults from `ARMOR_ADMIN_LISTEN`), e.g. `http://127.0.0.1:9001` |
| `-dry-run` | Verify objects could be migrated without changing anything |
| `-inventory-only` | Classify object metadata without reading bodies or writing migrated objects; implies `-dry-run` |
| `-target` | Target format version (`v3` or `3`); must match the server's configured write version |
| `-include` | Comma-separated source versions to migrate (default: `1,2` for a V3 migration) |
| `-concurrency` | Concurrent workers (default: the server's own default) |
| `-watch` | Poll progress every 2 seconds until the migration completes |
| `-resume` | Attach to an existing durable migration operation by ID; does not start a new operation |
| `-operation-id` | Alias for `-resume` |
| `-json` | Print the completion report as JSON on stdout |

- **Inputs:** the admin URL and a bearer token: `ARMOR_ADMIN_TOKEN` is
  required — the server disables its migration endpoints without it.
- **Outputs:** progress and the human-readable summary (including the
  per-dimension classification report: source layout, size bucket, key
  fingerprint, outcome) on stderr. With `-json`, the server's final state
  document goes to stdout and progress lines move to stderr, so stdout carries
  nothing but JSON.
- **Exit codes:** 0 when the migration was accepted or completed without
  failures; 1 when `ARMOR_ADMIN_TOKEN` is unset, an HTTP request fails, the
  response cannot be parsed, the operation is unavailable, or the migration
  completed with failed or unknown objects; 2 on a missing `-admin-url`,
  conflicting operation IDs, or unexpected positional arguments. Start and
  status requests each have a bounded 30-second timeout; `-watch` reconnects
  to the durable operation rather than holding one synchronous request open.
- **Credentials/keys:** `ARMOR_ADMIN_TOKEN` only. The MEK never travels
  through this command — the server holds it.
- **Safe use:** this mutates objects (re-encryption in place). Always start
  with `-dry-run` and read its classification report; check
  `ARMOR_FORMAT_VERSION` on the server before choosing `-target`. Point
  `-admin-url` at the admin listener, never the public S3 listener. The
  operator procedure — safety gates, monitoring, failure triage, and
  evidence requirements — is the
  [Format Migration Runbook](runbooks/format-migration.md); the full
  per-format technical detail: [V3 Migration
  Reference](research/migration/V3_Migration_Reference.md); rotation context:
  [Key Rotation Runbook](key-rotation-runbook.md).

## `armor client-config`

Print known-good, copy-pasteable configuration for a common S3-compatible
tool: endpoint, path-style addressing, region placeholder, credential
variable names, and the multipart contract currently in force for the
deployment's write format.

| Flag | Meaning |
|------|---------|
| `-for` | Tool to generate for (required): `aws-cli`, `rclone`, `boto3`, `duckdb`, `litestream`, `barman` |
| `-endpoint` | ARMOR endpoint URL (defaults from `ARMOR_LISTEN`), e.g. `http://localhost:9000` |
| `-bucket` | Bucket name to include in the examples (defaults from `ARMOR_BUCKET`) |
| `-credential` | Named credential to reference in the output comments |
| `-json` | Print `{tool, config}` as one JSON object instead of the configuration text |

- **Inputs:** the flags above, plus the optional `ARMOR_FORMAT_VERSION` (2 or
  3). The write format decides whether the emitted multipart block describes
  the v2 uniform-part-size contract or v3's no-contract rule; when it is
  unset, the command assumes v3 without loading or validating server config.
- **Outputs:** the configuration text on stdout; validation errors on stderr.
- **Exit codes:** 0; 2 for a missing `-for`/`-endpoint`, an unknown tool,
  unexpected positional arguments, or an invalid `ARMOR_FORMAT_VERSION`.
- **Credentials/keys:** none — the command never reads a credential and only
  ever prints variable names or `YOUR_ACCESS_KEY_ID`-style placeholders.
- **Safe use:** read-only. Fill the credential placeholders from your
  provisioning workflow — never paste real values into the generated file and
  commit it. Per-client behavior notes and the tested matrix:
  [Multipart Client-Compatibility](multipart-client-compatibility.md);
  walkthroughs: [Connection Guide](connection-guide.md).

## `armor version`

Print build and version information.

| Flag | Meaning |
|------|---------|
| `-json` | Print a single-line JSON object instead of the text line |

- **Inputs:** none. `armor --version` and `armor -v` (handled before
  subcommand dispatch) print the same text line. With `-json`, the reported
  `format_write_version` honors `ARMOR_FORMAT_VERSION` (2 or 3) exactly as the
  server's configuration does.
- **Outputs:** `armor <version> (go<goversion>, <os>/<arch>)` on stdout, or
  the JSON object (`app`, `version`, `go`, `os`, `arch`,
  `format_write_version`, plus VCS `commit`/`dirty` when stamped).
- **Exit codes:** 0; 2 on unexpected positional arguments or an invalid
  `ARMOR_FORMAT_VERSION`; 1 if JSON rendering fails (not expected in
  practice).
- **Credentials/keys:** none.
- **Safe use:** none needed — no network, no filesystem, no secrets.

## `armor help`

Print the top-level help: the command table with one-line summaries and the
per-command help hint.

- **Inputs:** none; extra arguments are ignored — asked-for help is never an
  error.
- **Outputs:** the help text on stdout.
- **Exit codes:** always 0.
- **Credentials/keys:** none.
- **Safe use:** none needed. For a specific command's flags, run
  `armor <cmd> --help`.
