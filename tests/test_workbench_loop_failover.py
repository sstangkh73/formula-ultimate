"""Tests for the workbench loop agent failover helpers (Work 307).

Owner request: when Claude or Codex runs out of quota the other takes over, and
when both are out the loop waits for a reset and continues. The runner relies on
Get-AgentFailureKind, Get-AgentRetryAt, Get-OutputTail (tools/agent-health.ps1)
and Test-CodexCommitRequest (tools/codex-lead.ps1).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "auto-loop-workbench" / "tools"
PWSH = shutil.which("pwsh")


def find_bash(path: str | None = None) -> str | None:
    """Bash that can run the repository's scripts.

    Work 321 (problem report 308): on Windows the first ``bash`` on PATH can be
    the WSL launcher in WindowsApps, which cannot open Windows paths. Prefer the
    Git for Windows bash next to ``git``; never return the WindowsApps launcher.
    """
    if os.name != "nt":
        return shutil.which("bash", path=path)
    git = shutil.which("git", path=path)
    if git:
        for parent in Path(git).resolve().parents:
            for candidate in (parent / "usr" / "bin" / "bash.exe", parent / "bin" / "bash.exe"):
                if candidate.is_file():
                    return str(candidate)
    found = shutil.which("bash", path=path)
    if found and "windowsapps" not in found.lower():
        return found
    return None


BASH = find_bash()


def pwsh_json(body: str, payload: object) -> object:
    script = (
        f". '{TOOLS / 'agent-health.ps1'}'; . '{TOOLS / 'codex-lead.ps1'}'; "
        "$in = [Console]::In.ReadToEnd() | ConvertFrom-Json; "
        f"$out = & {{ {body} }}; ConvertTo-Json -InputObject $out -Depth 5 -Compress"
    )
    result = subprocess.run(
        [PWSH, "-NoProfile", "-NonInteractive", "-Command", script],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
        check=False,
    )
    if result.returncode != 0:
        raise AssertionError(f"pwsh failed: {result.stderr}")
    return json.loads(result.stdout)


@unittest.skipIf(PWSH is None, "pwsh is not installed")
class FailureKindTest(unittest.TestCase):
    def test_kinds(self) -> None:
        cases = [
            ["You've hit your session limit · resets 12:40am (Asia/Bangkok)", 1, "limit"],
            ["Claude usage limit reached. Your limit will reset at 3am.", 1, "limit"],
            ["ERROR: You've hit your usage limit. Try again in 2 hours 15 minutes.", 1, "limit"],
            ["stream error: 429 Too Many Requests", 1, "limit"],
            ["Failed to authenticate: OAuth session expired and could not be refreshed", 1, "login"],
            ["Error: Not logged in", 1, "login"],
            ["something broke", 2, "crash"],
            ["OK", 0, ""],
        ]
        body = (
            ",@($in | ForEach-Object { "
            "$k = Get-AgentFailureKind -Output $_[0] -ExitCode $_[1]; if ($k) { $k } else { 'none' } })"
        )
        got = pwsh_json(body, cases)
        self.assertEqual(got, [c[2] or "none" for c in cases])

    def test_tail_keeps_only_last_lines(self) -> None:
        text = "\n".join(f"line {n}" for n in range(1, 41))
        got = pwsh_json("Get-OutputTail -Output $in.text -Lines 3", {"text": text})
        self.assertEqual(got, "line 38\nline 39\nline 40")


@unittest.skipIf(PWSH is None, "pwsh is not installed")
class RetryAtTest(unittest.TestCase):
    def retry(self, text: str, now: str = "2026-11-29T00:04:00") -> str:
        body = (
            "$now = [datetime]::ParseExact($in.now.Replace('T', ' '), 'yyyy-MM-dd HH:mm:ss', [Globalization.CultureInfo]::InvariantCulture); "
            "(Get-AgentRetryAt -Output $in.text -Now $now).ToString('s', [Globalization.CultureInfo]::InvariantCulture)"
        )
        # Space instead of 'T' so ConvertFrom-Json keeps it a string.
        return pwsh_json(body, {"text": text, "now": now.replace("T", " ")})

    def test_claude_clock_reset_is_next_occurrence_plus_margin(self) -> None:
        self.assertEqual(
            self.retry("You've hit your session limit · resets 12:40am (Asia/Bangkok)"),
            "2026-11-29T00:42:00",
        )

    def test_clock_reset_earlier_today_rolls_to_tomorrow(self) -> None:
        self.assertEqual(self.retry("resets 9pm", now="2026-11-29T22:00:00"), "2026-11-30T21:02:00")

    def test_try_again_in_duration(self) -> None:
        self.assertEqual(
            self.retry("You've hit your usage limit. Try again in 2 hours 15 minutes."),
            "2026-11-29T02:21:00",
        )
        self.assertEqual(self.retry("try again in 3 days 4 hours"), "2026-12-02T04:06:00")

    def test_try_again_at_clock(self) -> None:
        self.assertEqual(self.retry("try again at 3:05 PM"), "2026-11-29T15:07:00")

    def test_unknown_format_uses_thirty_minute_default(self) -> None:
        self.assertEqual(self.retry("Claude usage limit reached."), "2026-11-29T00:34:00")


@unittest.skipIf(PWSH is None, "pwsh is not installed")
class CommitRequestTest(unittest.TestCase):
    def problems(self, **kw: list[str]) -> list[str]:
        body = (
            ",@(Test-CodexCommitRequest -Files @($in.files) -Changed @($in.changed) "
            "-Protected @($in.protected) -Ignored @($in.ignored))"
        )
        payload = {k: kw.get(k, []) for k in ("files", "changed", "protected", "ignored")}
        return pwsh_json(body, payload)

    def test_clean_request_is_accepted(self) -> None:
        self.assertEqual(
            self.problems(files=["src/a.py", "tests\\test_a.py"], changed=["src/a.py", "tests/test_a.py"]),
            [],
        )

    def test_bad_requests_are_rejected(self) -> None:
        got = self.problems(
            files=["src/a.py", "tests/old.py", "artifacts/x.json", "../evil", ".git/config", "src/unchanged.py"],
            changed=["src/a.py", "tests/old.py", "artifacts/x.json"],
            protected=["tests/old.py"],
            ignored=["artifacts/x.json"],
        )
        text = " | ".join(got)
        for expected in (
            "protected file: tests/old.py",
            "ignored file: artifacts/x.json",
            "not repository-relative: ../evil",
            "inside .git: .git/config",
            "no change to commit: src/unchanged.py",
        ):
            self.assertIn(expected, text)
        self.assertNotIn("src/a.py", text)

    def test_empty_request_is_rejected(self) -> None:
        self.assertEqual(self.problems(files=[]), ["files.txt lists no files"])

    def test_lead_addendum_tells_codex_how_to_commit(self) -> None:
        text = pwsh_json("Get-CodexLeadAddendum -Rel 'auto-loop-workbench' -Feedback 'x'", {})
        self.assertIn(".loop/codex-commit/files.txt", text)
        self.assertIn("message.txt", text)
        self.assertIn("Runner feedback", text)


@unittest.skipIf(BASH is None, "bash is not installed")
class CodexBridgeTest(unittest.TestCase):
    def test_bridge_has_quota_exit_code(self) -> None:
        text = (TOOLS / "codex.sh").read_text(encoding="utf-8")
        self.assertIn("exit 75", text)
        self.assertIn("codex-limit.txt", text)
        result = subprocess.run(
            [BASH, "-n", "auto-loop-workbench/tools/codex.sh"],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipIf(os.name != "nt", "WindowsApps launcher exists only on Windows")
    def test_windowsapps_launcher_first_on_path_is_not_used(self) -> None:
        # Regression for problem report 308: the runner's PATH resolved the WSL launcher.
        entries = os.environ.get("PATH", "").split(os.pathsep)
        apps = [e for e in entries if "windowsapps" in e.lower()]
        if not apps or not shutil.which("bash", path=os.pathsep.join(apps)):
            self.skipTest("no WindowsApps bash launcher on this machine")
        reordered = os.pathsep.join(apps + [e for e in entries if e not in apps])
        self.assertIn("windowsapps", shutil.which("bash", path=reordered).lower())
        chosen = find_bash(reordered)
        self.assertIsNotNone(chosen)
        self.assertNotIn("windowsapps", chosen.lower())


@unittest.skipIf(PWSH is None, "pwsh is not installed")
class RunnerParseTest(unittest.TestCase):
    def test_runner_parses_and_wires_failover(self) -> None:
        path = ROOT / "auto-loop-workbench" / "run-loop.ps1"
        body = (
            "$e = $null; [void][System.Management.Automation.Language.Parser]::ParseFile("
            "$in.path, [ref]$null, [ref]$e); @($e).Count"
        )
        self.assertEqual(pwsh_json(body, {"path": str(path)}), 0)
        text = path.read_text(encoding="utf-8")
        for needle in ("codex exec --sandbox workspace-write -", "Invoke-CodexCommitRequest",
                       "MaxWaitHours", "WAIT: both agents", "tools/codex-lead.ps1"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
