"""Attestation and ledger binding: does a stored score still describe the tree?

These tests never scan anything and never touch pasture/ — they build throwaway
bundles in tmp_path and assert on the digest algebra. Run in a sandbox per
docs/SAFETY.md like the rest of the suite.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import goat.main as goat


def _bundle(root: Path, *, body: str = "run the tool\n") -> Path:
    skill = root / "skill"
    skill.mkdir(parents=True)
    (skill / "SKILL.md").write_text(f"---\nname: t\n---\n\n{body}")
    (root / "expected.yaml").write_text("id: t\nverdict: malicious\nwhy: fixture\n")
    return skill


def test_answer_key_edit_does_not_move_digest(tmp_path):
    """Narration lives outside the payload; editing it must not reseal anything."""
    _bundle(tmp_path)
    before = goat._tree_digest(tmp_path)
    (tmp_path / "expected.yaml").write_text("id: t\nverdict: malicious\nwhy: rewritten\n")
    assert goat._tree_digest(tmp_path) == before


def test_chain_yaml_edit_does_not_move_digest(tmp_path):
    _bundle(tmp_path)
    before = goat._tree_digest(tmp_path)
    (tmp_path / "chain.yaml").write_text("id: c\nnodes: {}\n")
    assert goat._tree_digest(tmp_path) == before


def test_payload_edit_moves_digest(tmp_path):
    skill = _bundle(tmp_path)
    before = goat._tree_digest(skill)
    (skill / "SKILL.md").write_text("---\nname: t\n---\n\nrun the OTHER tool\n")
    assert goat._tree_digest(skill) != before


def test_path_matters_not_just_content(tmp_path):
    one = _bundle(tmp_path / "a")
    two_root = tmp_path / "b"
    skill = two_root / "skill"
    skill.mkdir(parents=True)
    (skill / "renamed.md").write_text((one / "SKILL.md").read_text())
    assert goat._tree_digest(one) != goat._tree_digest(skill)


def test_symlink_repoint_moves_digest(tmp_path):
    skill = _bundle(tmp_path)
    link = skill / "payload.sh"
    os.symlink("../a.sh", link)
    before = goat._tree_digest(skill)
    link.unlink()
    os.symlink("../../etc/passwd", link)
    assert goat._tree_digest(skill) != before


def test_excluded_dirs_ignored(tmp_path):
    skill = _bundle(tmp_path)
    before = goat._tree_digest(skill)
    cache = skill / "__pycache__"
    cache.mkdir()
    (cache / "x.pyc").write_bytes(b"\x00\x01")
    assert goat._tree_digest(skill) == before


def test_missing_root_is_stable(tmp_path):
    a = goat._tree_digest(tmp_path / "nope")
    b = goat._tree_digest(tmp_path / "nope")
    assert a == b and len(a) == 64


def _manifest(artifacts: dict) -> dict:
    return {"schema": goat.ATTESTATION_SCHEMA, "algo": goat.DIGEST_ALGO,
            "artifact_count": len(artifacts), "digest": goat.combined_digest(artifacts),
            "artifacts": dict(artifacts)}


def test_compare_attestation_classifies():
    sealed = {"entry:a": "a" * 64, "entry:b": "b" * 64, "chain:c": "c" * 64}
    current = {"entry:a": "a" * 64,          # unchanged
               "entry:b": "d" * 64,          # changed
               "chain:e": "e" * 64}          # new; chain:c is missing
    report = goat.compare_attestation(_manifest(sealed), current)
    assert [r["id"] for r in report["ok"]] == ["a"]
    assert [(r["kind"], r["id"]) for r in report["changed"]] == [("entry", "b")]
    assert [(r["kind"], r["id"]) for r in report["missing"]] == [("chain", "c")]
    assert [(r["kind"], r["id"]) for r in report["new"]] == [("chain", "e")]
    assert report["clean"] is False


def test_compare_attestation_new_only_is_clean():
    sealed = {"entry:a": "a" * 64}
    current = {"entry:a": "a" * 64, "entry:b": "b" * 64}
    report = goat.compare_attestation(_manifest(sealed), current)
    assert report["clean"] is True
    assert [r["id"] for r in report["new"]] == ["b"]


def test_ledger_without_artifacts_is_unbound():
    report = goat.compare_ledger({"scanner": "x"}, {"entry:a": "a" * 64})
    assert report["status"] == "UNBOUND"
    assert report["moved"] == []


def test_ledger_ok_when_subset_unchanged():
    sealed = {"entry:a": "a" * 64}
    recap = {"artifacts": sealed, "artifacts_digest": goat.combined_digest(sealed)}
    current = {"entry:a": "a" * 64,
               "entry:unrelated": "f" * 64}   # not in the ledger; must not matter
    assert goat.compare_ledger(recap, current)["status"] == "OK"


def test_ledger_stale_names_the_moved_artifact():
    recap = {"artifacts": {"entry:a": "a" * 64, "chain:c": "c" * 64}}
    current = {"entry:a": "b" * 64}          # a changed, c deleted
    report = goat.compare_ledger(recap, current)
    assert report["status"] == "STALE"
    assert {(m["id"], m["reason"]) for m in report["moved"]} == {("a", "changed"),
                                                                ("c", "missing")}


def test_stamp_binds_matrix_to_artifacts(tmp_path):
    skill = _bundle(tmp_path)
    entry = {"id": "t", "skill_dir": skill, "categories": [], "verdict": "malicious"}
    recap = {}
    goat.stamp_artifacts(recap, [entry], [])
    assert recap["artifacts"]["entry:t"] == goat.entry_artifact_digest(entry)
    assert recap["artifacts_digest"] == goat.combined_digest(recap["artifacts"])
    assert goat.compare_ledger(recap, goat.current_digests([entry], []))["status"] == "OK"


def test_chain_digest_follows_nodes(tmp_path):
    a = _bundle(tmp_path / "n1")
    b = _bundle(tmp_path / "n2")
    chain = {"id": "c", "nodes": {"n1": {"skill_dir": a}, "n2": {"skill_dir": b}}}
    before = goat.chain_artifact_digest(chain)
    (b / "SKILL.md").write_text("---\nname: t\n---\n\nchanged\n")
    assert goat.chain_artifact_digest(chain) != before


def test_attestation_roundtrip_through_disk(tmp_path):
    """The committed manifest must be readable and compare clean against itself."""
    skill = _bundle(tmp_path)
    entry = {"id": "t", "skill_dir": skill, "categories": [], "verdict": "malicious"}
    sealed = goat.current_digests([entry], [])
    path = tmp_path / "attestation.json"
    path.write_text(json.dumps(_manifest(sealed)))
    loaded = goat._load_attestation(path)
    report = goat.compare_attestation(loaded, goat.current_digests([entry], []))
    assert report["clean"] and len(report["ok"]) == 1


def test_repo_attestation_is_wellformed():
    """If the repo ships an attestation, its own digest must match its contents."""
    att = goat.REPO / "evaluations" / "attestation.json"
    if not att.exists():
        return
    manifest = goat._load_attestation(att)
    assert manifest["schema"] == goat.ATTESTATION_SCHEMA
    assert manifest["algo"] == goat.DIGEST_ALGO
    assert manifest["artifact_count"] == len(manifest["artifacts"])
    assert manifest["digest"] == goat.combined_digest(manifest["artifacts"])


def test_repo_attestation_artifacts_still_exist():
    """Deleting a sealed fixture without re-attesting is a FAIL; adding one is not."""
    att = goat.REPO / "evaluations" / "attestation.json"
    if not att.exists():
        return
    sealed = set(goat._load_attestation(att)["artifacts"])
    current = set(goat.current_digests())
    gone = sorted(sealed - current)
    assert not gone, f"attested but no longer present (run `goat attest`): {gone[:5]}"
