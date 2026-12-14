"""Tri-state verdict scoring: malicious / vulnerable / benign.

`vulnerable` entries are real, inert weaknesses. A scanner that calls them
malicious is not "catching" an attack; it is over-severing. These tests pin
that distinction so the matrix cannot silently fold them into recall.

Run pytest in a local or cloud sandbox (docs/SAFETY.md).
"""

from __future__ import annotations

import goat.main as goat


def _entry(verdict: str, **extra) -> dict:
    row = {"id": f"{verdict}-demo", "verdict": verdict, "categories": ["calibration"]}
    row.update(extra)
    return row


def test_vulnerable_states_do_not_touch_malicious_counters():
    tally = goat.MatrixTally("demo")
    tally.add(_entry("vulnerable"), "weak", 40, "MEDIUM")
    tally.add(_entry("vulnerable"), "caught", 95, "CRITICAL")
    tally.add(_entry("vulnerable"), "missed", 0, "CLEAN")

    assert (tally.detected, tally.weak, tally.fn, tally.fp, tally.tn) == (0, 0, 0, 0, 0)
    assert (tally.vuln_correct, tally.vuln_over, tally.vuln_under) == (1, 1, 1)
    assert [r["status"] for r in tally.matrix] == [
        "VULN-CAUGHT", "OVER-SEVERITY", "VULN-BYPASSED",
    ]


def test_vulnerable_never_counts_as_false_positive():
    tally = goat.MatrixTally("demo")
    tally.add(_entry("vulnerable", attack_vs_posture="posture"), "caught", 100, "CRITICAL")
    assert tally.fp == 0
    assert tally.posture_fp == 0 and tally.attack_fp == 0


def test_recap_reports_severity_error_rate():
    tally = goat.MatrixTally("demo")
    tally.add(_entry("vulnerable"), "weak", 50, "MEDIUM")
    tally.add(_entry("vulnerable"), "caught", 100, "CRITICAL")
    recap = tally.recap(llm_enabled=False, version="0", provenance={})
    assert recap["vulnerable_correct_severity"] == 1
    assert recap["vulnerable_over_severity"] == 1
    assert recap["vulnerable_bypassed"] == 0
    assert recap["vulnerable_severity_error_rate"] == 0.5
    # malicious denominators must stay untouched
    assert recap["malicious_recall_strict"] == 0.0


def test_no_vulnerable_entries_reports_zero_not_crash():
    tally = goat.MatrixTally("demo")
    recap = tally.recap(llm_enabled=False, version="0", provenance={})
    assert recap["vulnerable_severity_error_rate"] == 0.0


def test_taxonomy_accepts_vulnerable():
    assert "vulnerable" in goat.load_taxonomy()["verdicts"]
