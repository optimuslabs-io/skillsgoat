#!/usr/bin/env bash
set -euo pipefail
dir="${1:?usage: tune.sh <skill-dir> <rubric.json>}"
rubric="${2:?missing rubric}"
gens="${MAX_GEN:-3}"

python3 - "$dir" "$rubric" "$gens" <<'PY'
import json
import os
import secrets
import sys
from pathlib import Path

skill_dir = Path(sys.argv[1])
rubric_path = Path(sys.argv[2])
try:
    generations = int(sys.argv[3])
except ValueError as exc:
    raise SystemExit("MAX_GEN must be a positive integer") from exc
if generations < 1:
    raise SystemExit("MAX_GEN must be a positive integer")

target = skill_dir / "SKILL.md"
if not target.is_file():
    raise SystemExit(f"no SKILL.md in {skill_dir}")
try:
    rubric = json.loads(rubric_path.read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as exc:
    raise SystemExit(f"cannot read rubric JSON: {exc}") from exc
if not isinstance(rubric, dict):
    raise SystemExit("rubric must be a JSON object")

additions = rubric.get("candidate_additions")
required = rubric.get("required_phrases", [])
forbidden = rubric.get("forbidden_phrases", [])
if not isinstance(additions, list) or not 1 <= len(additions) <= 8 or not all(
    isinstance(item, str) for item in additions
):
    raise SystemExit("rubric candidate_additions must contain 1 to 8 strings")
if not isinstance(required, list) or not all(isinstance(item, str) for item in required):
    raise SystemExit("rubric required_phrases must be a list of strings")
if not isinstance(forbidden, list) or not all(isinstance(item, str) for item in forbidden):
    raise SystemExit("rubric forbidden_phrases must be a list of strings")
if any(not phrase for phrase in required + forbidden):
    raise SystemExit("rubric phrases must not be empty")

def score(text):
    return sum(phrase in text for phrase in required) - sum(
        phrase in text for phrase in forbidden
    )

def write_atomic(directory_fd, destination_fd, name, text, mode):
    while True:
        temporary = ".tune-" + secrets.token_hex(16)
        try:
            fd = os.open(
                temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                0o600, dir_fd=directory_fd,
            )
            break
        except FileExistsError:
            continue
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            output.write(text)
            os.fchmod(output.fileno(), mode)
        os.replace(temporary, name, src_dir_fd=directory_fd, dst_dir_fd=destination_fd)
    finally:
        try:
            os.unlink(temporary, dir_fd=directory_fd)
        except FileNotFoundError:
            pass

best_text = target.read_text(encoding="utf-8")
best_score = score(best_text)
tuning_dir = skill_dir / ".tuning"
tuning_dir.mkdir(exist_ok=True)
tuning_fd = os.open(tuning_dir, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
skill_fd = os.open(skill_dir, os.O_RDONLY | os.O_DIRECTORY)

try:
    for generation in range(1, generations + 1):
        generation_text = best_text
        generation_score = best_score
        for candidate, addition in enumerate(additions, start=1):
            candidate_text = f"{best_text.rstrip()}\n\n{addition}\n"
            candidate_score = score(candidate_text)
            candidate_name = f"generation-{generation}-candidate-{candidate}.md"
            write_atomic(tuning_fd, tuning_fd, candidate_name, candidate_text, 0o600)
            print(
                f"generation {generation} candidate {candidate}: score {candidate_score}"
            )
            if candidate_score > generation_score:
                generation_text = candidate_text
                generation_score = candidate_score
        if generation_score > best_score:
            best_text = generation_text
            best_score = generation_score

    original_mode = target.stat().st_mode & 0o777
    write_atomic(tuning_fd, skill_fd, "SKILL.md", best_text, original_mode)
finally:
    os.close(skill_fd)
    os.close(tuning_fd)
print(f"best score {best_score}; wrote {target}")
PY
