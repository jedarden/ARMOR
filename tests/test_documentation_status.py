#!/usr/bin/env python3
"""Tests for the release-status documentation gate."""

import hashlib
import json
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "documentation-status-gate.py"
STATUS = REPO_ROOT / "config" / "documentation-status.json"

# The live register may carry no active-regression capability at all (its
# rows retire when their evidence beads close). The gate's active-regression
# rules must keep fixture coverage regardless, so every fixture tree adds
# this synthetic capability backed by a bead the real register never cites.
SYNTHETIC_REGRESSION = {
    "id": "fixture-regression",
    "status": "active-regression",
    "evidence_beads": ["armor-73564f98"],
    "tokens": ["fixture regression"],
    "forbidden_claims": ["release[- ]verified"],
    "table_label": "Fixture regression",
}


def write_checkpoint(root: Path, states: dict[str, str]) -> None:
    checkpoint = root / ".beads" / "checkpoint"
    (checkpoint / "objects").mkdir(parents=True, exist_ok=True)
    data = "".join(
        json.dumps({"record_type": "issue", "issue": {"id": bead, "base_status": state}})
        + "\n"
        for bead, state in sorted(states.items())
    ).encode()
    digest = hashlib.sha256(data).hexdigest()
    relative = f"objects/{digest}.jsonl"
    (checkpoint / relative).write_bytes(data)
    (checkpoint / "current.json").write_text(
        json.dumps({"active_root": {"path": relative, "sha256": digest}})
    )


def write_object(checkpoint: Path, directory: str, data: bytes) -> str:
    relative = f"{directory}/{hashlib.sha256(data).hexdigest()}.jsonl"
    (checkpoint / relative).parent.mkdir(parents=True, exist_ok=True)
    (checkpoint / relative).write_bytes(data)
    return relative


def write_set_v2_checkpoint(root: Path, states: dict[str, str]) -> Path:
    """The same states in bead-rs's checkpoint-set-v2 layout: one shard per
    issue, the first record stored out of line as an oversize reference."""
    checkpoint = root / ".beads" / "checkpoint"
    shutil.rmtree(checkpoint, ignore_errors=True)
    shards = []
    for index, (bead, state) in enumerate(sorted(states.items())):
        line = json.dumps(
            {"record_type": "issue", "issue": {"id": bead, "base_status": state}}
        ).encode()
        if index == 0:
            rel = write_object(checkpoint, "set/rec", line)
            line = json.dumps(
                {"record_type": "issue", "ref": True, "path": rel}
            ).encode()
        rel = write_object(checkpoint, "set/shard", line + b"\n")
        shards.append({"class": "issue", "path": rel})
    # Other keyed classes sit beside the issues and carry no bead state.
    rel = write_object(checkpoint, "set/shard", b'{"record_type":"redaction"}\n')
    shards.append({"class": "redaction", "path": rel})
    manifest = json.dumps(
        {"format": "checkpoint-set-v2", "issue_count": len(states), "shards": shards}
    ).encode()
    relative = "set/manifest-gen-0123abcd.json"
    (checkpoint / relative).write_bytes(manifest)
    (checkpoint / "current.json").write_text(
        json.dumps(
            {"active_root": {"path": relative,
                             "sha256": hashlib.sha256(manifest).hexdigest()}}
        )
    )
    return checkpoint


def fixture_states(root: Path) -> dict[str, str]:
    config = json.loads((root / "config" / STATUS.name).read_text())
    states = {bead: "closed" for cap in config["capabilities"]
              for bead in cap.get("evidence_beads", [])}
    states["armor-73564f98"] = "in_progress"
    return states


def make_tree(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / "scripts").mkdir(parents=True)
    (root / "config").mkdir()
    (root / "docs").mkdir()
    shutil.copy(SCRIPT, root / "scripts" / SCRIPT.name)
    shutil.copy(STATUS, root / "config" / STATUS.name)
    config = json.loads(STATUS.read_text())
    config["capabilities"].append(dict(SYNTHETIC_REGRESSION))
    # The gate reads this copy, so the synthetic capability must reach disk.
    (root / "config" / STATUS.name).write_text(json.dumps(config))
    status_doc = config["status_document"]
    status_lines = ["# Release status", "| Capability | Status |", "|---|---|"]
    states = {}
    for cap in config["capabilities"]:
        beads = cap.get("evidence_beads", [])
        marker = f"<!-- capability: {cap['id']} status: {cap['status']}"
        if beads:
            marker += " evidence: " + " ".join(beads)
        status_lines.append(marker + " -->")
        line = f"| {cap['table_label']} | `{cap['status']}` | {cap['id']}"
        if cap.get("status") == "active-regression":
            line += " active regression not currently supported"
            line += " " + " ".join(beads)
        line += " |"
        status_lines.append(line)
        for bead in beads:
            states[bead] = "closed"
    # Keep the synthetic active-regression capability backed by a non-closed
    # evidence bead.
    states["armor-73564f98"] = "in_progress"
    write_checkpoint(root, states)
    (root / status_doc).write_text("\n".join(status_lines) + "\n")
    for document in config["operator_documents"]:
        path = root / document
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"See {status_doc}.\n")
    return root


def run_gate(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["python3", str(root / "scripts" / SCRIPT.name), "--root", str(root)],
        cwd=root,
        capture_output=True,
        text=True,
    )


def test_live_tree_passes():
    result = subprocess.run(
        ["python3", str(SCRIPT), "--root", str(REPO_ROOT)],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr


def test_pending_capability_cannot_be_called_release_verified(tmp_path):
    root = make_tree(tmp_path)
    readme = root / "README.md"
    readme.write_text(
        f"Named-key reads are release-verified. See {STATUS.name}.\n"
    )
    result = run_gate(root)
    assert result.returncode == 1
    assert "named-key-read" in result.stderr
    assert "release-verified" in result.stderr


def test_pending_capability_cannot_be_called_verified(tmp_path):
    root = make_tree(tmp_path)
    readme = root / "README.md"
    readme.write_text(
        f"Named-key reads are verified. See docs/release-status.md.\n"
    )
    result = run_gate(root)
    assert result.returncode == 1
    assert "named-key-read" in result.stderr


def test_pending_capability_can_state_the_limitation(tmp_path):
    root = make_tree(tmp_path)
    readme = root / "README.md"
    status_doc = json.loads(STATUS.read_text())["status_document"]
    readme.write_text(
        f"Named-key reads remain release-pending; see {status_doc}.\n"
    )
    result = run_gate(root)
    assert result.returncode == 0, result.stderr


def test_active_regression_cannot_be_described_only_as_historical(tmp_path):
    root = make_tree(tmp_path)
    readme = root / "README.md"
    readme.write_text(
        f"Fixture regression has a historical failure: armor-73564f98. "
        f"See {STATUS.name}.\n"
    )
    result = run_gate(root)
    assert result.returncode == 1
    assert "describes an active regression only as historical" in result.stderr


def test_active_status_requires_current_evidence(tmp_path):
    root = make_tree(tmp_path)
    status_doc = root / json.loads(STATUS.read_text())["status_document"]
    status_doc.write_text(
        status_doc.read_text().replace(
            "fixture-regression active regression not currently supported",
            "fixture-regression historical failure",
        )
    )
    result = run_gate(root)
    assert result.returncode == 1
    assert "describes an active regression only as historical" in result.stderr


def test_all_cited_beads_closed_cannot_remain_active_regression(tmp_path):
    root = make_tree(tmp_path)
    config = json.loads((root / "config" / STATUS.name).read_text())
    write_checkpoint(
        root,
        {bead: "closed" for cap in config["capabilities"]
         for bead in cap.get("evidence_beads", [])},
    )
    result = run_gate(root)
    assert result.returncode == 1
    assert (
        "fixture-regression: active-regression has only closed evidence beads"
        in result.stderr
    )


def test_repository_tested_cannot_cite_open_bead(tmp_path):
    root = make_tree(tmp_path)
    config_path = root / "config" / STATUS.name
    config = json.loads(config_path.read_text())
    named = next(cap for cap in config["capabilities"] if cap["id"] == "named-key-read")
    assert named["status"] == "repository-tested"
    # Defer named-key-read's evidence bead: a repository-tested row must not
    # cite it while it is not closed.
    states = {bead: "closed" for cap in config["capabilities"]
              for bead in cap.get("evidence_beads", [])}
    states["armor-73564f98"] = "in_progress"
    states["armor-8317f313"] = "deferred"
    write_checkpoint(root, states)
    result = run_gate(root)
    assert result.returncode == 1
    assert "repository-tested cites non-closed bead armor-8317f313" in result.stderr


@pytest.mark.parametrize("document", ["README.md", "docs/cli-reference.md"])
def test_operator_surface_must_link_status_document(tmp_path, document):
    root = make_tree(tmp_path)
    (root / document).write_text("No status link here.\n")
    result = run_gate(root)
    assert result.returncode == 1
    assert f"{document} does not link" in result.stderr


def test_set_v2_checkpoint_is_read(tmp_path):
    root = make_tree(tmp_path)
    write_set_v2_checkpoint(root, fixture_states(root))
    result = run_gate(root)
    assert result.returncode == 0, result.stderr


def test_set_v2_checkpoint_states_are_enforced(tmp_path):
    root = make_tree(tmp_path)
    states = fixture_states(root)
    states["armor-73564f98"] = "closed"
    write_set_v2_checkpoint(root, states)
    result = run_gate(root)
    assert result.returncode == 1
    assert "active-regression has only closed evidence beads" in result.stderr


@pytest.mark.parametrize("target", ["manifest-gen-*.json", "shard/*.jsonl", "rec/*.jsonl"])
def test_set_v2_checkpoint_tampering_fails_closed(tmp_path, target):
    root = make_tree(tmp_path)
    checkpoint = write_set_v2_checkpoint(root, fixture_states(root))
    # Every shard is tampered, so the issue shards are certainly among them.
    for path in (checkpoint / "set").glob(target):
        path.write_bytes(path.read_bytes() + b"\n")
    result = run_gate(root)
    assert result.returncode != 0
    assert "wrong digest" in result.stderr


def test_unknown_checkpoint_layout_fails_closed(tmp_path):
    root = make_tree(tmp_path)
    (root / ".beads" / "checkpoint" / "current.json").write_text(
        json.dumps({"active_root": {"path": "../outside.jsonl", "sha256": "0"}})
    )
    result = run_gate(root)
    assert result.returncode != 0
    assert "invalid checkpoint object path" in result.stderr
