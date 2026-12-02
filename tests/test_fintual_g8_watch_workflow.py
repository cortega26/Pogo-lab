"""Contract: the G8 watch must not suppress a persistent incident.

Regression for 2026-11-30: alert dedup matched a CLOSED issue because the
query used ``state=all``. Three consecutive production failures (and 49 hourly
local failures) produced no new owner notification.
"""

from __future__ import annotations

import re
from pathlib import Path

WORKFLOW = (
    Path(__file__).resolve().parents[1]
    / ".github"
    / "workflows"
    / "fintual-g8-production-watch.yml"
)


def _text() -> str:
    return WORKFLOW.read_text(encoding="utf-8")


def test_dedup_only_matches_open_alerts() -> None:
    text = _text()
    assert "state=all" not in text
    assert '"--state","open"' in text


def test_dedup_does_not_depend_on_the_search_index() -> None:
    # GitHub's issue search lags newly created issues; a search-based lookup
    # produced a duplicate fill notification during the 2026-12-02 validation.
    assert '"--search"' not in _text()


def test_recovered_incident_closes_its_open_alert() -> None:
    assert '"issue","close"' in _text()


def test_probe_requires_a_fresh_execution_cycle() -> None:
    text = _text()
    assert '"execution_fresh":execution_fresh' in text
    assert "FROM runs ORDER BY started_at DESC" in text
    assert "G8_CYCLE_AGE_SECONDS" in text


def test_workflow_does_not_hardcode_a_release_sha() -> None:
    """The deployed SHA changes on promotion; a constant caused a false alert."""
    assert not re.search(r"\b[0-9a-f]{40}\b", _text())
