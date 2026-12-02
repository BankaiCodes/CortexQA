"""Project-wide pytest hooks and fixtures for CortexQA."""

from __future__ import annotations

import logging

import pytest

from utils.ai_triage import generate_bug_report

logger = logging.getLogger(__name__)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Send each failed test body (call phase) to the AI triage helper."""
    outcome = yield
    rep = outcome.get_result()

    if rep.when == "call" and rep.failed:
        try:
            generate_bug_report(item.nodeid, rep.longreprtext)
        except Exception:  # noqa: BLE001 - never let triage break a run
            logger.exception("AI triage failed for %s", item.nodeid)