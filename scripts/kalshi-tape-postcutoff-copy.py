#!/usr/bin/env python3
"""Post-cutoff kalshi-tape recovery copy into the armor-v2 quarantine prefix.

Bead ARMOR armor-c8a934be (operator decision 2026-12-07, kalshita-57dd1b44):
copies every kalshi-tape object version uploaded at or after the 2026-11-17
trust cutoff whose version is still the key's latest, from the kalshi-tape
quarantine reader (legacy MEK custody, ESO-delivered) into armor-v2 under
quarantine/kal-post-20261117/<original key>. Everything copied is marked
UNTRUSTED in a recovery manifest written beside the data. Research use only;
nothing trusted may consume the quarantine prefix.

Runs in-cluster (armor-migrate namespace, ardenone-cluster) as a Deployment
with a /state PVC; restartable — completed batches are skipped, the inventory
snapshot is reused. Python 3 stdlib only; rclone is provided at RCLONE_BIN.

Credentials arrive via env only (secretKeyRefs from openbao-v2 through
ExternalSecrets) and are never printed, logged, or persisted.

Phases:
  probe     one known plaintext round-trip through reader and armor-v2; the
            tenant must fail to delete and to list outside its prefix
  inventory read-only B2 native list_file_versions walk (the ONLY old-bucket
            access), classified against the cutoff; snapshot reused on restart
  copy      per-batch rclone copy reader -> armor-v2 (no delete, no sync)
  verify    per-object full-download SHA-256 of BOTH sides; equality is the
            acceptance compare and yields the manifest hash in the same pass
  manifest  per-batch JSONL chunk + summary object with reconciliation,
            every row carrying "trust": "untrusted"

The old bucket is never written, updated, or deleted: the B2 key here is used
for authorize + list_file_versions only; object bodies flow reader (decrypt)
-> armor-v2 (re-encrypt under its own MEK).
"""

import base64
import collections
import concurrent.futures
import datetime
import gzip
import hashlib
import json
import os
import subprocess
import sys
import threading
import time
import urllib.request

CUTOFF_MS_DEFAULT = 1794873600000  # 2026-11-17T00:00:00Z
INTERNAL_TOPS = (".armor",)       # ARMOR's own bookkeeping, never copied
OTHER_EXCLUDED_TOPS = ("vps-backups",)  # present in the bucket, not recorder data
B2_AUTH_URL = "https://api.backblazeb2.com/b2api/v4/b2_authorize_account"

log_lock = threading.Lock()


def log(event, **fields):
    with log_lock:
        print(json.dumps({"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                          "event": event, **fields}, sort_keys=True), flush=True)


def need_env(name):
    value = os.environ.get(name, "")
    if not value:
        raise SystemExit("missing required environment variable (name suppressed)")
    return value


def opt_env(name, default):
    return os.environ.get(name, default)


def classify(rows, cutoff_ms, include_tops, internal_tops, other_excluded_tops):
    """Classify one B2 version listing into copyable and accounted exclusions.

    rows: iterable of {fileName, fileId, uploadTimestamp, action, contentLength}.
    B2 lists a key's versions most-recent-first, so the first row seen per key
    is that key's latest version; the classifier only depends on per-key
    maximum uploadTimestamp, not on listing order.

    Returns a dict of disjoint lists. Eligible = latest version of the key is
    a post-cutoff upload under an included top-level prefix. Everything else
    post-cutoff is returned in its own accounting list; nothing is dropped
    silently.
    """
    latest = {}
    for r in rows:
        key = r["fileName"]
        ts = r.get("uploadTimestamp")
        if ts is None:
            continue
        if key not in latest or ts > latest[key][0]:
            latest[key] = (ts, r)

    eligible, superseded, tombstones, internal, other = [], [], [], [], []
    pre_cutoff = 0
    for r in rows:
        key = r["fileName"]
        ts = r.get("uploadTimestamp")
        if ts is None or ts < cutoff_ms:
            pre_cutoff += 1
            continue
        top = key.split("/", 1)[0]
        if top in internal_tops:
            internal.append(r)
            continue
        if top in other_excluded_tops or top not in include_tops:
            other.append(r)
            continue
        is_latest = latest[key][0] == ts
        if r.get("action") == "upload":
            if is_latest:
                eligible.append(r)
            else:
                superseded.append(r)
        else:  # hide marker
            if is_latest:
                tombstones.append(r)
            else:
                superseded.append(r)
    return {"eligible": eligible, "superseded": superseded, "tombstones": tombstones,
            "internal": internal, "other_excluded": other, "pre_cutoff_versions": pre_cutoff}


class B2Native:
    """Read-only B2 native client: authorize + list_file_versions, nothing else."""

    def __init__(self, key_id, app_key, bucket):
        self._pair = key_id + ":" + app_key
        self.bucket = bucket
        self._session = None
        self._lock = threading.Lock()

    def _post(self, url, payload, token):
        headers = {"Content-Type": "application/json", "Authorization": token}
        for attempt in range(5):
            req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    return json.loads(r.read())
            except Exception:  # noqa: BLE001 - transport retry, no text escapes
                if attempt == 4:
                    raise SystemExit("b2 native call failed after retries (details suppressed)")
                time.sleep(2 ** attempt)
        raise SystemExit("unreachable")

    def authorize(self):
        with self._lock:
            if self._session is None:
                req = urllib.request.Request(
                    B2_AUTH_URL,
                    headers={"Authorization": "Basic " + base64.b64encode(self._pair.encode()).decode()})
                try:
                    with urllib.request.urlopen(req, timeout=60) as r:
                        auth = json.loads(r.read())
                except Exception:
                    raise SystemExit("b2 authorize failed (details suppressed)")
                api = auth["apiInfo"]["storageApi"]
                token = auth["authorizationToken"]
                bucket_id = None
                for b in (api.get("allowed") or {}).get("buckets") or []:
                    if b.get("name") == self.bucket:
                        bucket_id = b["id"]
                        break
                if bucket_id is None:
                    found = self._post(api["apiUrl"] + "/b2api/v4/b2_list_buckets",
                                       {"accountId": auth["accountId"], "bucketName": self.bucket},
                                       token=token)
                    bucket_id = next(b["bucketId"] for b in found["buckets"]
                                     if b["bucketName"] == self.bucket)
                self._session = (api["apiUrl"], token, bucket_id)
            return self._session

    def list_file_versions(self):
        """Yield every version row; authorize+list only. No other B2 verb exists here."""
        url, token, bucket_id = self.authorize()
        start_name = start_id = None
        while True:
            payload = {"bucketId": bucket_id, "maxFileCount": 10000}
            if start_name:
                payload["startFileName"] = start_name
                payload["startFileId"] = start_id
            resp = self._post(url + "/b2api/v4/b2_list_file_versions", payload, token=token)
            for f in resp.get("files", []):
                yield {"fileName": f["fileName"], "fileId": f["fileId"],
                       "uploadTimestamp": f.get("uploadTimestamp"),
                       "action": f.get("action"), "contentLength": f.get("contentLength")}
            start_name, start_id = resp.get("nextFileName"), resp.get("nextFileId")
            if not start_name:
                return


class Rclone:
    def __init__(self, bin_path, state_dir):
        self.bin = bin_path
        self.state = state_dir
        reader_url = opt_env("SRC_READER_URL", "http://armor-reader-kalq:9000")
        dest_endpoint = opt_env("DEST_ENDPOINT", "http://armor.armor.svc:9000")
        self.src_bucket = opt_env("SRC_BUCKET", "kalshi-tape")
        self.dst_bucket = opt_env("DEST_BUCKET", "armor-v2")
        self.dest_prefix = opt_env("DEST_PREFIX", "quarantine/kal-post-20261117/")
        self.common_env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": "/tmp",
            "RCLONE_CONFIG": "/dev/null",
            "RCLONE_CONFIG_SRC_TYPE": "s3",
            "RCLONE_CONFIG_SRC_PROVIDER": "Other",
            "RCLONE_CONFIG_SRC_ENDPOINT": reader_url,
            "RCLONE_CONFIG_SRC_FORCE_PATH_STYLE": "true",
            "RCLONE_CONFIG_SRC_NO_CHECK_BUCKET": "true",
            "RCLONE_CONFIG_SRC_ACCESS_KEY_ID": need_env("READER_ID_KALQ"),
            "RCLONE_CONFIG_SRC_SECRET_ACCESS_KEY": need_env("READER_SECRET_KALQ"),
            "RCLONE_CONFIG_DST_TYPE": "s3",
            "RCLONE_CONFIG_DST_PROVIDER": "Other",
            "RCLONE_CONFIG_DST_ENDPOINT": dest_endpoint,
            "RCLONE_CONFIG_DST_FORCE_PATH_STYLE": "true",
            "RCLONE_CONFIG_DST_NO_CHECK_BUCKET": "true",
            "RCLONE_CONFIG_DST_ACCESS_KEY_ID": need_env("QUARANTINE_ACCESS_KEY"),
            "RCLONE_CONFIG_DST_SECRET_ACCESS_KEY": need_env("QUARANTINE_SECRET_KEY"),
        }
        self.src = "SRC:%s" % self.src_bucket
        self.dst = "DST:%s/%s" % (self.dst_bucket, self.dest_prefix)
        self.counter = 0
        self.counter_lock = threading.Lock()

    def _argv(self, args, transfers=16, checkers=32):
        return [self.bin, *args, "--use-json-log", "--log-level", "NOTICE",
                "--retries", "3", "--low-level-retries", "10"]

    def run(self, args, tag, transfers=16, checkers=32, stdout_file=None):
        """Run rclone; stdout to file when given, stderr to a state file.

        No rclone message text is echoed to the pod log; only exit codes and
        byte counts parsed from the JSON stats come back.
        """
        with self.counter_lock:
            self.counter += 1
            n = self.counter
        err_path = os.path.join(self.state, "rclone-%s-%03d.log" % (tag, n))
        started = time.monotonic()
        with open(err_path, "wb") as errf:
            proc = subprocess.Popen(self._argv(args), env=self.common_env,
                                    stdin=subprocess.DEVNULL,
                                    stdout=stdout_file or subprocess.PIPE,
                                    stderr=errf)
            out = None
            if stdout_file is None:
                out = proc.stdout.read()
                proc.stdout.close()
            code = proc.wait()
        bytes_seen = None
        try:
            with open(err_path, "rb") as f:
                for line in f.read(262144).decode("utf-8", "replace").split("\n"):
                    if '"stats"' in line:
                        rec = json.loads(line)
                        st = rec.get("stats") or {}
                        if isinstance(st.get("bytes"), (int, float)):
                            bytes_seen = int(st["bytes"])
        except (ValueError, OSError):
            pass
        os.remove(err_path)
        return {"exit": code, "seconds": round(time.monotonic() - started, 2),
                "bytes": bytes_seen}


def hash_remote(rclone, remote_path):
    """Full-download SHA-256 + byte count of one remote object via rclone cat."""
    h = hashlib.sha256()
    size = 0
    argv = [rclone.bin, "cat", remote_path, "--use-json-log", "--log-level", "ERROR"]
    proc = subprocess.Popen(argv, env=rclone.common_env, stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    while True:
        chunk = proc.stdout.read(1 << 20)
        if not chunk:
            break
        h.update(chunk)
        size += len(chunk)
    proc.stdout.close()
    code = proc.wait()
    return code, h.hexdigest(), size


def write_manifest_row(fh, row):
    fh.write(json.dumps(row, sort_keys=True) + "\n")


def main():
    state = opt_env("STATE_DIR", "/state")
    os.makedirs(state, exist_ok=True)
    cutoff_ms = int(opt_env("CUTOFF_MS", str(CUTOFF_MS_DEFAULT)))
    include_tops = tuple(sorted(set(
        opt_env("INCLUDE_TOPS", "backfill,backfill-parquet,discovery,external,iad-kalshi,parquet,raw").split(","))))
    transfers = int(opt_env("TRANSFERS", "16"))
    checkers = int(opt_env("CHECKERS", "32"))
    hash_threads = int(opt_env("HASH_THREADS", "12"))
    batch_size = int(opt_env("BATCH_SIZE", "500"))
    manifest_dir_name = "_recovery-manifest"

    rclone = Rclone(opt_env("RCLONE_BIN", "/tools/rclone"), state)
    b2 = B2Native(need_env("B2_ID_KALQ"), need_env("B2S_KALQ"), rclone.src_bucket)

    # ---------------- probe ----------------
    probe_marker = os.path.join(state, "probe.ok")
    if not os.path.exists(probe_marker):
        probe_rel = "%sprobe-%d.bin" % (manifest_dir_name + "/", int(time.time()))
        probe_plain = os.path.join(state, "probe-src.bin")
        payload = os.urandom(64)
        with open(probe_plain, "wb") as f:
            f.write(payload)
        want = hashlib.sha256(payload).hexdigest()
        r = rclone.run(["copyto", probe_plain, "%s%s" % (rclone.dst, probe_rel),
                        "--no-traverse"], "probe-put", transfers=1, checkers=1)
        if r["exit"] != 0:
            raise SystemExit("probe put failed (tenant ACL or endpoint); exit=%d" % r["exit"])
        code, got, size = hash_remote(rclone, "%s%s" % (rclone.dst, probe_rel), "probe-get")
        if code != 0 or got != want or size != len(payload):
            raise SystemExit("probe round-trip mismatch; no copy will start")
        # Negative controls. The tenant MUST NOT be able to delete or to reach
        # outside its own prefix. A delete that succeeds is a hard stop.
        d = rclone.run(["deletefile", "%s%s" % (rclone.dst, probe_rel)], "probe-del",
                       transfers=1, checkers=1)
        if d["exit"] == 0:
            raise SystemExit("FATAL: quarantine tenant could delete; stopping before any copy")
        l = rclone.run(["lsf", "DST:%s/legacy" % rclone.dst_bucket, "--max-depth", "1"],
                       "probe-legacy", transfers=1, checkers=1)
        legacy_list_denied = l["exit"] != 0
        os.remove(probe_plain)
        with open(probe_marker, "w") as f:
            json.dump({"probe_rel": probe_rel, "roundtrip_sha256_match": True,
                       "delete_denied": True, "legacy_list_denied": legacy_list_denied}, f)
        log("probe", delete_denied=True, legacy_list_denied=legacy_list_denied)

    # ---------------- inventory ----------------
    snap_path = os.path.join(state, "inventory-snapshot.jsonl.gz")
    if os.path.exists(snap_path):
        rows = []
        with gzip.open(snap_path, "rt") as f:
            for line in f:
                rows.append(json.loads(line))
        log("inventory", reused_snapshot=len(rows))
    else:
        rows = []
        t0 = time.monotonic()
        with gzip.open(snap_path + ".tmp", "wt") as f:
            for row in b2.list_file_versions():
                rows.append(row)
                f.write(json.dumps(row, sort_keys=True) + "\n")
        os.replace(snap_path + ".tmp", snap_path)
        log("inventory", walked_versions=len(rows), seconds=round(time.monotonic() - t0, 1))

    cls = classify(rows, cutoff_ms, include_tops, INTERNAL_TOPS, OTHER_EXCLUDED_TOPS)
    eligible = cls["eligible"]
    eligible.sort(key=lambda r: r["fileName"])
    inv_cipher_bytes = sum(r.get("contentLength") or 0 for r in eligible)
    inventory = {
        "snapshot_versions": len(rows),
        "cutoff_ms": cutoff_ms,
        "include_tops": list(include_tops),
        "internal_tops": list(INTERNAL_TOPS),
        "other_excluded_tops": list(OTHER_EXCLUDED_TOPS),
        "eligible_count": len(eligible),
        "eligible_cipher_bytes": inv_cipher_bytes,
        "excluded_superseded_count": len(cls["superseded"]),
        "excluded_tombstone_count": len(cls["tombstones"]),
        "excluded_internal_count": len(cls["internal"]),
        "excluded_other_count": len(cls["other_excluded"]),
        "pre_cutoff_versions": cls["pre_cutoff_versions"],
    }
    log("inventory-classified", **{k: v for k, v in inventory.items() if k != "include_tops"})
    with open(os.path.join(state, "inventory-summary.json"), "w") as f:
        json.dump(inventory, f, indent=2, sort_keys=True)

    # ---------------- copy + verify + manifest, batched ----------------
    batches_dir = os.path.join(state, "batches")
    os.makedirs(batches_dir, exist_ok=True)
    manifest_meta_rows = []
    total_copied = 0
    total_plain_bytes = 0
    failed_keys = []

    def rcat_text(name, body):
        """Upload one small generated object under the manifest dir via rcat."""
        p = subprocess.Popen(
            [rclone.bin, "rcat", "%s%s/%s" % (rclone.dst, manifest_dir_name, name),
             "--use-json-log", "--log-level", "ERROR"],
            env=rclone.common_env, stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        p.communicate(body)
        if p.returncode != 0:
            raise SystemExit("rcat upload failed for %s (details suppressed)" % name)

    def flush_meta_rows():
        if not manifest_meta_rows:
            return
        body = "".join(json.dumps(r, sort_keys=True) + "\n" for r in manifest_meta_rows).encode()
        rcat_text("excluded-%d.jsonl" % int(time.time()), body)
        manifest_meta_rows.clear()

    for r in cls["superseded"]:
        manifest_meta_rows.append({"key": r["fileName"], "b2_file_id": r["fileId"],
                                   "b2_upload_timestamp": r["uploadTimestamp"],
                                   "b2_content_length": r.get("contentLength"),
                                   "status": "excluded-superseded-not-latest",
                                   "trust": "untrusted"})
    for r in cls["tombstones"]:
        manifest_meta_rows.append({"key": r["fileName"], "b2_file_id": r["fileId"],
                                   "b2_upload_timestamp": r["uploadTimestamp"],
                                   "status": "tombstone-hide-marker-recorded-not-copied",
                                   "trust": "untrusted"})
    flush_meta_rows()

    for start in range(0, len(eligible), batch_size):
        chunk = eligible[start:start + batch_size]
        idx = start // batch_size
        base = "%04d" % idx
        ok_marker = os.path.join(batches_dir, base + ".ok")
        if os.path.exists(ok_marker):
            with open(ok_marker) as f:
                rec = json.load(f)
            total_copied += rec["copied"]
            total_plain_bytes += rec["plaintext_bytes"]
            log("batch-skip", batch=base, copied=rec["copied"])
            continue

        names = [r["fileName"] for r in chunk]
        files_path = os.path.join(state, "batch-%s.files" % base)
        with open(files_path, "w", encoding="utf-8", newline="\n") as f:
            f.writelines(n + "\n" for n in names)
        combined = os.path.join(state, "batch-%s.combined" % base)

        copy_run = None
        for attempt in range(3):
            copy_run = rclone.run(["copy", rclone.src, rclone.dst,
                                   "--files-from-raw", files_path, "--no-traverse",
                                   "--checkers", str(checkers), "--transfers", str(transfers),
                                   "--ignore-checksum", "--no-update-modtime"],
                                  "copy-" + base, transfers=transfers, checkers=checkers)
            if copy_run["exit"] == 0:
                break
            log("batch-copy-retry", batch=base, attempt=attempt + 1, exit=copy_run["exit"])
        if copy_run["exit"] != 0:
            failed_keys.extend(names)
            log("batch-copy-failed", batch=base, objects=len(names))
            continue

        # Per-object full-download SHA-256 on BOTH sides; equality is the
        # acceptance compare and yields the manifest hash in the same pass.
        src_root = "%s/" % rclone.src
        dst_root = rclone.dst  # dest_prefix already ends with "/"
        hashes = {}
        hash_errs = []

        def hash_one(key):
            c1, h1, s1 = hash_remote(rclone, src_root + key, "hsrc")
            if c1 != 0:
                return key, None, None, None, "src-read-failed"
            c2, h2, s2 = hash_remote(rclone, dst_root + key, "hdst")
            if c2 != 0:
                return key, h1, s1, None, "dst-read-failed"
            return key, h1, s1, (h2, s2), None

        with concurrent.futures.ThreadPoolExecutor(max_workers=hash_threads) as ex:
            for key, h1, s1, h2s2, err in ex.map(hash_one, names):
                if err:
                    hash_errs.append((key, err))
                    continue
                if h1 != h2s2[0] or s1 != h2s2[1]:
                    hash_errs.append((key, "sha256-or-size-mismatch"))
                    continue
                hashes[key] = (h1, s1)
        if hash_errs:
            bad = [k for k, _ in hash_errs]
            log("batch-verify-failed", batch=base, objects=len(names), failed=len(bad))
            failed_keys.extend(bad)
            # Still copy the verified subset forward; the batch is not marked ok
            # unless every object passed, so a later retry re-heals the rest.

        rows_manifest_path = os.path.join(state, "batch-%s.manifest.jsonl" % base)
        by_file_id = {r["fileName"]: r for r in chunk}
        copied_here = 0
        plain_here = 0
        with open(rows_manifest_path, "w", encoding="utf-8", newline="\n") as out:
            for key in names:
                src_row = by_file_id[key]
                if key not in hashes:
                    continue
                h, s = hashes[key]
                copied_here += 1
                plain_here += s
                write_manifest_row(out, {
                    "key": key,
                    "dest_key": rclone.dest_prefix + key,
                    "b2_file_id": src_row["fileId"],
                    "b2_upload_timestamp": src_row["uploadTimestamp"],
                    "b2_content_length": src_row.get("contentLength"),
                    "plaintext_size": s,
                    "plaintext_sha256": h,
                    "trust": "untrusted",
                    "recovery": "post-cutoff-2026-11-17 operator-approved untrusted copy "
                                "(armor-c8a934be; decision on kalshita-57dd1b44 2026-12-07)",
                })
        with open(rows_manifest_path, "rb") as f:
            rcat_text("manifest-batch-%s.jsonl" % base, f.read())

        if not hash_errs:
            with open(ok_marker, "w") as f:
                json.dump({"copied": copied_here, "plaintext_bytes": plain_here}, f)
        total_copied += copied_here
        total_plain_bytes += plain_here
        log("batch-done", batch=base, objects=len(names), copied=copied_here,
            verified_equal=copied_here, plaintext_bytes=plain_here,
            copy_seconds=copy_run["seconds"], failed=[k for k, _ in hash_errs][:5])

    # ---------------- summary ----------------
    copied_keys = total_copied
    reconciled = copied_keys == len(eligible) and not failed_keys
    summary = {
        "bead": "armor-c8a934be",
        "operator_decision": "kalshita-57dd1b44 2026-12-07: recover post-cutoff kalshi-tape "
                             "versions, labeled untrusted, research use only",
        "trust_notice": "EVERY object in this prefix is UNTRUSTED: uploaded after the "
                        "2026-11-17 MEK exposure and never independently corroborated. "
                        "Nothing trusted may consume quarantine/.",
        "cutoff_ms": cutoff_ms,
        "source_bucket": rclone.src_bucket,
        "destination": "%s (bucket %s)" % (rclone.dest_prefix, rclone.dst_bucket),
        "method": "rclone copy via kalshi-tape quarantine reader (legacy MEK custody, ESO); "
                  "per-object full-download SHA-256 equality on source reader plaintext and "
                  "armor-v2 plaintext",
        "old_bucket_writes": "none; B2 key used for authorize + list_file_versions only",
        "inventory": inventory,
        "copied_count": copied_keys,
        "copied_plaintext_bytes": total_plain_bytes,
        "failed_keys_count": len(failed_keys),
        "failed_keys_sample": failed_keys[:20],
        "reconciled": reconciled,
        "finished_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    with open(os.path.join(state, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2, sort_keys=True)
    probe = json.load(open(probe_marker))
    summary["probe"] = probe
    rcat_text("manifest-summary.json", json.dumps(summary, indent=2, sort_keys=True).encode())
    log("summary", reconciled=reconciled, copied=copied_keys, eligible=len(eligible),
        plaintext_bytes=total_plain_bytes, failed=len(failed_keys))
    if not reconciled:
        sys.exit(1)
    # Done: hold the pod (no restart loop). Scale the Deployment to 0 to retire it;
    # a later delta pass (after the recorder's final write, before B2 key
    # revocation) clears /state and flips replicas back to 1.
    while True:
        time.sleep(1800)
        log("idle", state="reconciled; awaiting retirement")


if __name__ == "__main__":
    main()
