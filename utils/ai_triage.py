"""AI-assisted failure triage: turns a failed test into a Jira-style report."""

from __future__ import annotations

import logging
import os
import threading
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

logger = logging.getLogger(__name__)

MODEL_NAME = "gemini-2.5-flash"
REPORT_PATH = (
    Path(__file__).resolve().parent.parent / "reports" / "ai_bug_reports.md"
)
REQUEST_TIMEOUT_MS = 30_000
MAX_TRACEBACK_CHARS = 6_000

_WRITE_LOCK = threading.Lock()

_PROMPT_TEMPLATE = """\
You are a senior QA engineer triaging an automated test failure.
Write a concise Jira bug report in Markdown using exactly these sections:

### Title
### Severity
### Root Cause
### Suggested Fix

Rules:
- Severity must be one of: Critical, High, Medium, Low, with a one-line
  justification.
- Root Cause must say whether this looks like a product defect, a test
  defect, a locator/timing issue, or an environment issue, and why.
- Suggested Fix must be specific and actionable.
- Do not invent details that are not supported by the traceback.

Failed test: {test_name}

Traceback:

{error_traceback}
"""


def _append_report(test_name: str, body: str) -> None:
    """Append one report entry; safe against parallel xdist workers."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    entry = (
        f"## `{test_name}`\n"
        f"_Generated: {timestamp}_\n\n"
        f"{body.strip()}\n\n"
        "---\n\n"
    )
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    # One write() call per entry keeps entries intact when several
    # xdist worker processes append to the same file.
    with _WRITE_LOCK, REPORT_PATH.open("a", encoding="utf-8") as report:
        report.write(entry)


def generate_bug_report(test_name: str, error_traceback: str) -> str:
    """Generate a Jira-style bug report for a failed test.

    The report is appended to ``reports/ai_bug_reports.md`` and also
    returned. This function never raises: if the API key is missing, the
    network is unreachable or the model returns nothing, a short fallback
    message is returned and nothing is written.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        message = "AI triage skipped: GEMINI_API_KEY is not set."
        logger.warning(message)
        return message

    try:
        client = genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS),
        )
        # Keep the tail of the traceback: the actual error is at the end.
        prompt = _PROMPT_TEMPLATE.format(
            test_name=test_name,
            error_traceback=error_traceback[-MAX_TRACEBACK_CHARS:],
        )
        response = client.models.generate_content(
            model=MODEL_NAME, contents=prompt
        )
        report = (response.text or "").strip()
        if not report:
            message = "AI triage skipped: the model returned no content."
            logger.warning(message)
            return message

        _append_report(test_name, report)
        return report
    except Exception as exc:  # noqa: BLE001 - triage must never fail a run
        message = f"AI triage unavailable: {type(exc).__name__}: {exc}"
        logger.warning(message)
        return message