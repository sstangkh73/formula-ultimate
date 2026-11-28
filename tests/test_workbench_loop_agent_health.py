"""Regression test for the workbench loop agent-health check (Work 301).

Bug report: docs/problem_reports/2026-11-28_301_workbench-loop-ignores-agent-login-failure.md
The runner kept iterating while `claude -p` failed to log in. The helper
`Get-AgentFailureReason` in auto-loop-workbench/tools/agent-health.ps1 must
recognise that output so the runner can stop.
"""

from __future__ import annotations

import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HELPER = ROOT / "auto-loop-workbench" / "tools" / "agent-health.ps1"
PWSH = shutil.which("pwsh")


def failure_reason(output: str, exit_code: int) -> str:
    script = (
        f". '{HELPER}'; "
        "$o = [Console]::In.ReadToEnd(); "
        f"Get-AgentFailureReason -Output $o -ExitCode {exit_code}"
    )
    result = subprocess.run(
        [PWSH, "-NoProfile", "-NonInteractive", "-Command", script],
        input=output,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
        check=False,
    )
    if result.returncode != 0:
        raise AssertionError(f"pwsh failed: {result.stderr}")
    return result.stdout.strip()


@unittest.skipIf(PWSH is None, "pwsh is not installed")
class AgentHealthTest(unittest.TestCase):
    def test_helper_exists(self) -> None:
        self.assertTrue(HELPER.is_file(), HELPER)

    def test_observed_oauth_failure_is_detected(self) -> None:
        line = "Failed to authenticate: OAuth session expired and could not be refreshed\n"
        self.assertIn("login", failure_reason(line, 1).lower())
        # The observed runs may also have exited 0; the text alone must be enough.
        self.assertIn("login", failure_reason(line, 0).lower())

    def test_other_login_messages_are_detected(self) -> None:
        for text in ("Invalid API key · Please run /login", "Not logged in. Please run /login"):
            with self.subTest(text=text):
                self.assertNotEqual(failure_reason(text, 1), "")

    def test_usage_limit_is_detected(self) -> None:
        self.assertNotEqual(failure_reason("Claude usage limit reached. Your limit will reset at 3am.", 1), "")

    def test_nonzero_exit_is_detected(self) -> None:
        self.assertIn("exit", failure_reason("", 1).lower())

    def test_normal_output_is_healthy(self) -> None:
        self.assertEqual(failure_reason("OK\n", 0), "")
        self.assertEqual(failure_reason("Committed Work 302: package skeleton.\n", 0), "")


if __name__ == "__main__":
    unittest.main()
