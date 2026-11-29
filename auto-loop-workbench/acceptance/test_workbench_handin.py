"""Gate 3: hand-in deliverables of the Formula Ultimate Workbench (Work 327).

Protected acceptance suite, added by the project owner for plan row 319. See
auto-loop-workbench/GOAL.md, "Hand-in".
"""

from __future__ import annotations

import shutil
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "run_workbench.ps1"
GUIDE = ROOT / "docs" / "workbench" / "USER_GUIDE.md"
GUIDE_TH = ROOT / "docs" / "workbench" / "USER_GUIDE.th.md"


class HandInContract(unittest.TestCase):
    def test_one_command_start_script(self) -> None:
        self.assertTrue(SCRIPT.is_file(), SCRIPT)
        text = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("formula_ultimate.workbench", text)
        self.assertIn("127.0.0.1", text)
        self.assertRegex(text, r"npm[^\n]*(run build|build)")
        pwsh = shutil.which("pwsh")
        if pwsh:
            script = (
                "$e = $null; [void][System.Management.Automation.Language.Parser]::ParseFile("
                f"'{SCRIPT}', [ref]$null, [ref]$e); @($e).Count"
            )
            out = subprocess.run([pwsh, "-NoProfile", "-Command", script],
                                 capture_output=True, text=True, timeout=120, check=False)
            self.assertEqual(out.stdout.strip(), "0", out.stderr)

    def test_user_guide_in_both_languages(self) -> None:
        self.assertTrue(GUIDE.is_file(), GUIDE)
        self.assertTrue(GUIDE_TH.is_file(), GUIDE_TH)
        text = GUIDE.read_text(encoding="utf-8")
        self.assertGreater(len(text.splitlines()), 60, "the guide should be a real guide")
        for needle in (
            "scripts/run_workbench.ps1", "Setup", "Circuit", "Simulate", "Results", "AI Tune",
            "Level-0", "FU_ASSISTANT_PROVIDER", "ANTHROPIC_API_KEY", "OPENAI_API_KEY",
            "GEMINI_API_KEY", "FU_ASSISTANT_BASE_URL", "openai_compatible",
        ):
            self.assertIn(needle, text, needle)
        thai = GUIDE_TH.read_text(encoding="utf-8")
        self.assertIn("USER_GUIDE.md", thai)
        self.assertGreater(len(thai.splitlines()), 60)
        self.assertIn("Level-0", thai)


if __name__ == "__main__":
    unittest.main()
