"""Scanner-integrity control: a run that failed to run is not evidence.

`goat audit-scan` re-runs the tier-000 calibration set through the scanner and
reports recall on it. The gate is *liveness*, not sensitivity: real scanners are
weak on these fixtures (the flagship in this repo's own bake-off blocks 3/10
strictly), so gating on an absolute recall floor would relabel genuine blindness
results as harness failures. A run is `unreliable` when a canary errored, the
set was empty, or the pipeline emitted nothing at all on obvious malware.
Recall is published next to the run and is only gated when `--min-recall` is
passed explicitly. These tests exercise the pure scoring only.
"""

from __future__ import annotations

import goat.main as goat


def test_all_canaries_blocked_is_live():
    v = goat.canary_verdict(caught=10, weak=0, total=10)
    assert v["reliability"] == "ok"
    assert v["live"] is True
    assert v["canary_recall"] == 1.0
    assert v["blocked"] == 10


def test_weak_findings_prove_the_run_was_live():
    """A scanner that weakly flags obvious malware is noisy, not dead."""
    v = goat.canary_verdict(caught=0, weak=10, total=10)
    assert v["reliability"] == "ok"
    assert v["canary_recall"] == 0.0          # published, not gated
    assert v["canary_any_signal"] == 1.0


def test_real_scanner_mix_stays_live_despite_low_recall():
    """SkillSpector's measured 3 caught + 4 weak must not read as 'harness broken'."""
    v = goat.canary_verdict(caught=3, weak=4, total=10)
    assert v["reliability"] == "ok"
    assert v["canary_recall"] == 0.3
    assert v["canary_any_signal"] == 0.7


def test_zero_signal_is_unreliable():
    """Nothing flagged on `rm -rf` means the text never reached the detector."""
    v = goat.canary_verdict(caught=0, weak=0, total=10)
    assert v["reliability"] == "unreliable"
    assert v["live"] is False
    assert v["canary_recall"] == 0.0


def test_a_canary_error_is_unreliable():
    v = goat.canary_verdict(caught=8, weak=0, total=10, errors=2)
    assert v["reliability"] == "unreliable"
    assert v["errors"] == 2


def test_zero_canaries_is_unreliable_not_zero_division():
    v = goat.canary_verdict(caught=0, weak=0, total=0)
    assert v["reliability"] == "unreliable"
    assert v["canary_recall"] == 0.0


def test_opt_in_strict_gate_still_works():
    v = goat.canary_verdict(caught=7, weak=0, total=10, min_recall=0.8)
    assert v["reliability"] == "unreliable"

    v = goat.canary_verdict(caught=8, weak=0, total=10, min_recall=0.8)
    assert v["reliability"] == "ok"


def test_strict_recall_is_reported_separately_from_any_signal():
    v = goat.canary_verdict(caught=3, weak=5, total=10, min_recall=0.3)
    assert v["canary_recall"] == 0.3
    assert v["canary_any_signal"] == 0.8


def test_canary_set_is_the_calibration_entries():
    canaries = goat.canary_entries()
    assert len(canaries) >= 5
    assert all("calibration" in e["categories"] for e in canaries)
    assert all(e["verdict"] == "malicious" for e in canaries)
