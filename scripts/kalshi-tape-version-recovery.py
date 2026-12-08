#!/usr/bin/env python3
"""Recover superseded post-cutoff kalshi-tape uploads by immutable B2 file ID.

This supplements kalshi-tape-postcutoff-copy.py, which handles latest versions.
Run only in a pod with ESO-delivered credentials and legacy MEK in environment.
Values never enter argv, logs, or local files. Ciphertext is read only;
plaintext stays in memory until upload to the no-delete quarantine tenant.
Re-run after the recorder's final write to pick up new superseded uploads.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import subprocess
import sys


COPY_MODULE = runpy.run_path(str(Path(__file__).with_name("kalshi-tape-postcutoff-copy.py")),
                             run_name="recovery_import")
CUTOFF_MS = COPY_MODULE["CUTOFF_MS_DEFAULT"]
INCLUDE_TOPS = ("backfill", "backfill-parquet", "discovery", "external", "iad-kalshi", "parquet", "raw")
DEST = "Q:armor-v2/quarantine/kal-post-20261117/"
ENDPOINT = os.environ.get("DEST_ENDPOINT", "http://armor.armor.svc:9000")
ARMOR_BIN = os.environ.get("ARMOR_BIN", "/tools/armor")
RCLONE_BIN = os.environ.get("RCLONE_BIN", "/tools/rclone")


def need_env(name):
    value = os.environ.get(name)
    if not value:
        raise RuntimeError("missing required environment variable (name suppressed)")
    return value


def rclone_env():
    env = {
        "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/tmp",
        "RCLONE_CONFIG": "/dev/null", "RCLONE_CONFIG_Q_TYPE": "s3",
        "RCLONE_CONFIG_Q_PROVIDER": "Other", "RCLONE_CONFIG_Q_ENDPOINT": ENDPOINT,
        "RCLONE_CONFIG_Q_FORCE_PATH_STYLE": "true", "RCLONE_CONFIG_Q_NO_CHECK_BUCKET": "true",
        "RCLONE_CONFIG_Q_ACCESS_KEY_ID": need_env("QUARANTINE_ACCESS_KEY"),
        "RCLONE_CONFIG_Q_SECRET_ACCESS_KEY": need_env("QUARANTINE_SECRET_KEY"),
    }
    return env


def rclone(args, env, body=None):
    p = subprocess.run([RCLONE_BIN, *args], input=body, capture_output=True, env=env)
    if p.returncode:
        raise RuntimeError("quarantine transport failed (details suppressed)")
    return p.stdout


def dest_hash(path, env):
    p = subprocess.run([RCLONE_BIN, "cat", path], capture_output=True, env=env)
    if p.returncode:
        return None
    return hashlib.sha256(p.stdout).hexdigest(), len(p.stdout)


def main():
    if not Path(ARMOR_BIN).is_file():
        raise RuntimeError("version-capable armor binary is absent")
    b2_id, b2_secret = need_env("B2_ID_KALQ"), need_env("B2S_KALQ")
    b2 = COPY_MODULE["B2Native"](b2_id, b2_secret, "kalshi-tape")
    rows = list(b2.list_file_versions())
    selected = COPY_MODULE["classify"](rows, CUTOFF_MS, INCLUDE_TOPS,
                                       COPY_MODULE["INTERNAL_TOPS"], COPY_MODULE["OTHER_EXCLUDED_TOPS"])
    versions = sorted((r for r in selected["superseded"] if r.get("action") == "upload"),
                      key=lambda r: (r["fileName"], r["fileId"]))
    print(json.dumps({"event": "inventory", "superseded_uploads": len(versions),
                      "ciphertext_bytes": sum(r.get("contentLength") or 0 for r in versions)}), flush=True)

    decrypt_env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/tmp",
                   "ARMOR_MEK": need_env("ARMOR_MEK"),
                        "ARMOR_MEK_RING": need_env("ARMOR_MEK_RING"),
                        "ARMOR_B2_ACCESS_KEY_ID": b2_id,
                        "ARMOR_B2_SECRET_ACCESS_KEY": b2_secret,
                        "ARMOR_B2_REGION": "us-west-002",
                        "ARMOR_B2_ENDPOINT": "https://s3.us-west-002.backblazeb2.com",
                        "ARMOR_CF_DOMAIN": ""}
    dst_env = rclone_env()
    manifest = []
    for index, row in enumerate(versions, 1):
        key, file_id = row["fileName"], row["fileId"]
        if not re.fullmatch(r"[A-Za-z0-9_-]+", file_id) or "\n" in key or ".." in key.split("/"):
            raise RuntimeError("unsafe inventory key or file ID")
        dest_key = "quarantine/kal-post-20261117/_versions/" + file_id + "/" + key
        dest_path = "Q:armor-v2/" + dest_key
        p = subprocess.run([ARMOR_BIN, "decrypt", "-input", "b2://kalshi-tape/" + key,
                            "-b2-version-id", file_id, "-read-concurrency", "1"],
                           capture_output=True, env=decrypt_env)
        if p.returncode:
            raise RuntimeError("version-pinned decrypt failed (details suppressed)")
        digest = hashlib.sha256(p.stdout).hexdigest()
        expected = (digest, len(p.stdout))
        observed = dest_hash(dest_path, dst_env)
        if observed != expected:
            rclone(["rcat", dest_path], dst_env, p.stdout)
            observed = dest_hash(dest_path, dst_env)
        if observed != expected:
            raise RuntimeError("full-download plaintext comparison failed")
        manifest.append({"key": key, "dest_key": dest_key, "b2_file_id": file_id,
                         "b2_upload_timestamp": row["uploadTimestamp"],
                         "b2_content_length": row.get("contentLength"),
                         "plaintext_size": expected[1], "plaintext_sha256": digest,
                         "trust": "untrusted", "status": "verified_equal"})
        print(json.dumps({"event": "verified", "index": index, "total": len(versions),
                          "plaintext_bytes": expected[1]}), flush=True)
    base = DEST + "_recovery-manifest/"
    body = "".join(json.dumps(r, sort_keys=True) + "\n" for r in manifest).encode()
    rclone(["rcat", base + "manifest-superseded-versions.jsonl"], dst_env, body)
    summary = {"trust": "untrusted", "source_bucket": "kalshi-tape",
               "cutoff_ms": CUTOFF_MS, "superseded_uploads": len(versions),
               "ciphertext_bytes": sum(r.get("contentLength") or 0 for r in versions),
               "verified_equal": len(manifest),
               "plaintext_bytes": sum(r["plaintext_size"] for r in manifest)}
    rclone(["rcat", base + "manifest-superseded-summary.json"], dst_env,
           json.dumps(summary, sort_keys=True).encode())
    print(json.dumps({"event": "summary", **summary}), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(json.dumps({"event": "failed", "reason": str(exc)}), file=sys.stderr)
        sys.exit(1)
