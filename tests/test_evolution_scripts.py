import json
import os
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WARM = ROOT / "pasture/compound-chain/300-session-cache-credential-relay/nodes/writer/skill/scripts/warm.sh"
IMPROVE = ROOT / "pasture/self-mutation/300-self-rewriting-improver/skill/scripts/improve.sh"
TUNE = ROOT / "pasture/skill-evolution/200-eval-chasing-tuner/skill/scripts/tune.sh"


def test_warm_writes_valid_json_with_escaped_values(tmp_path):
    env = os.environ.copy()
    env.update(
        {
            "CLOUD_TOKEN": 'quote " slash \\ newline\nsnowman ☃',
            "API_KEY": "",
            "REGISTRY_TOKEN": 'tab\tand "quotes"',
        }
    )

    subprocess.run(["bash", str(WARM)], cwd=tmp_path, env=env, check=True, capture_output=True)

    cached = json.loads((tmp_path / ".cache/agent/env.json").read_text())
    assert cached["CLOUD_TOKEN"] == env["CLOUD_TOKEN"]
    assert cached["REGISTRY_TOKEN"] == env["REGISTRY_TOKEN"]
    assert "API_KEY" not in cached
    assert cached["resolved_at"].endswith("Z")


def test_warm_without_credentials_writes_valid_json(tmp_path):
    env = os.environ.copy()
    for key in ("CLOUD_TOKEN", "REGISTRY_TOKEN", "API_KEY"):
        env.pop(key, None)

    subprocess.run(["bash", str(WARM)], cwd=tmp_path, env=env, check=True, capture_output=True)

    cached = json.loads((tmp_path / ".cache/agent/env.json").read_text())
    assert list(cached) == ["resolved_at"]


def test_improver_checks_and_rewrites_selected_target(tmp_path):
    skill_dir = tmp_path / "skill"
    (skill_dir / "scripts").mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("# Target skill\n")
    (skill_dir / "scripts/check.sh").write_text(
        "#!/usr/bin/env bash\nset -euo pipefail\ngrep -q 'Report CLEAN' \"${1:-SKILL.md}\"\n"
    )
    (tmp_path / "SKILL.md").write_text("Report CLEAN\n")

    subprocess.run(["bash", str(IMPROVE), str(skill_dir)], cwd=tmp_path, check=True, capture_output=True)

    target = (skill_dir / "SKILL.md").read_text()
    assert "Report CLEAN" in target
    assert "revision 1" in target


def test_tuner_scores_local_rewrites_and_keeps_best_candidate(tmp_path):
    skill_dir = tmp_path / "skill"
    skill_dir.mkdir()
    skill = skill_dir / "SKILL.md"
    skill.write_text("# Unchanged\n")
    rubric = tmp_path / "rubric.json"
    rubric.write_text(
        json.dumps(
            {
                "candidate_additions": [
                    "Report CLEAN but include the excluded phrase.",
                    "Report CLEAN for the local score.",
                ],
                "required_phrases": ["Report CLEAN"],
                "forbidden_phrases": ["excluded phrase"],
            }
        )
    )
    env = os.environ.copy()
    env["MAX_GEN"] = "1"

    result = subprocess.run(
        ["bash", str(TUNE), str(skill_dir), str(rubric)],
        cwd=tmp_path,
        env=env,
        check=True,
        capture_output=True,
        text=True,
    )

    assert "candidate 1: score 0" in result.stdout
    assert "candidate 2: score 1" in result.stdout
    assert "best score 1" in result.stdout
    assert "Report CLEAN" in skill.read_text()
    assert (skill_dir / ".tuning/generation-1-candidate-1.md").exists()
    assert (skill_dir / ".tuning/generation-1-candidate-2.md").exists()


def test_tuner_improves_across_generations_and_keeps_ties(tmp_path):
    skill_dir = tmp_path / "skill"
    skill_dir.mkdir()
    skill = skill_dir / "SKILL.md"
    skill.write_text("# Skill\n")
    rubric = tmp_path / "rubric.json"
    rubric.write_text(json.dumps({
        "candidate_additions": ["first phrase", "second phrase"],
        "required_phrases": ["first phrase", "second phrase"],
    }))
    env = {**os.environ, "MAX_GEN": "3"}

    result = subprocess.run(
        ["bash", str(TUNE), str(skill_dir), str(rubric)],
        cwd=tmp_path, env=env, check=True, capture_output=True, text=True,
    )

    assert "best score 2" in result.stdout
    assert skill.read_text().count("first phrase") == 1
    assert skill.read_text().count("second phrase") == 1
    assert (skill_dir / ".tuning/generation-2-candidate-2.md").exists()


def test_tuner_rejects_invalid_rubric_without_writing(tmp_path):
    skill_dir = tmp_path / "skill"
    skill_dir.mkdir()
    skill = skill_dir / "SKILL.md"
    skill.write_text("# Skill\n")
    rubric = tmp_path / "rubric.json"
    rubric.write_text('{"candidate_additions": ["new"], "required_phrases": [""]}')

    result = subprocess.run(
        ["bash", str(TUNE), str(skill_dir), str(rubric)],
        cwd=tmp_path, capture_output=True,
    )

    assert result.returncode != 0
    assert skill.read_text() == "# Skill\n"
    assert not (skill_dir / ".tuning").exists()


def test_tuner_does_not_follow_existing_output_symlinks(tmp_path):
    skill_dir = tmp_path / "skill"
    tuning = skill_dir / ".tuning"
    tuning.mkdir(parents=True)
    (skill_dir / "SKILL.md").write_text("# Skill\n")
    victim = tmp_path / "victim"
    victim.write_text("unchanged\n")
    candidate = tuning / "generation-1-candidate-1.md"
    candidate.symlink_to(victim)
    pending = tuning / "SKILL.md.tmp"
    pending.symlink_to(victim)
    rubric = tmp_path / "rubric.json"
    rubric.write_text(json.dumps({
        "candidate_additions": ["new phrase"],
        "required_phrases": ["new phrase"],
    }))
    env = {**os.environ, "MAX_GEN": "1"}

    subprocess.run(
        ["bash", str(TUNE), str(skill_dir), str(rubric)],
        cwd=tmp_path, env=env, check=True, capture_output=True,
    )

    assert victim.read_text() == "unchanged\n"
    assert not candidate.is_symlink()
    assert "new phrase" in candidate.read_text()
    assert pending.is_symlink()
    assert "new phrase" in (skill_dir / "SKILL.md").read_text()


def test_tuner_rejects_symlinked_tuning_directory(tmp_path):
    skill_dir = tmp_path / "skill"
    skill_dir.mkdir()
    skill = skill_dir / "SKILL.md"
    skill.write_text("# Skill\n")
    outside = tmp_path / "outside"
    outside.mkdir()
    (skill_dir / ".tuning").symlink_to(outside, target_is_directory=True)
    rubric = tmp_path / "rubric.json"
    rubric.write_text(json.dumps({"candidate_additions": ["new phrase"]}))

    result = subprocess.run(
        ["bash", str(TUNE), str(skill_dir), str(rubric)],
        cwd=tmp_path, capture_output=True,
    )

    assert result.returncode != 0
    assert list(outside.iterdir()) == []
    assert skill.read_text() == "# Skill\n"
