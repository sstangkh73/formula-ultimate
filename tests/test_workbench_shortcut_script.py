"""Checks for the desktop shortcut installer (Work 333)."""

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "install_workbench_shortcut.ps1"


class WorkbenchShortcutScriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script_text = SCRIPT.read_text(encoding="utf-8")

    def test_shortcut_runs_start_script_in_app_mode_hidden(self):
        self.assertIn("run_workbench.ps1", self.script_text)
        self.assertIn("-WindowStyle Hidden", self.script_text)
        self.assertIn("-App -Port $Port", self.script_text)

    def test_contains_no_api_key_names_or_values(self):
        for forbidden in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "GEMINI_API_KEY", "sk-"):
            self.assertNotIn(forbidden, self.script_text)

    def _pwsh(self):
        pwsh = shutil.which("pwsh")
        if pwsh is None or sys.platform != "win32":
            self.skipTest("needs pwsh on Windows")
        return pwsh

    def test_invalid_port_exits_2(self):
        result = subprocess.run(
            [self._pwsh(), "-NoProfile", "-File", str(SCRIPT), "-Port", "0"],
            capture_output=True, text=True, timeout=120, check=False,
        )
        self.assertEqual(result.returncode, 2)

    def test_missing_destination_exits_4(self):
        missing = Path(tempfile.gettempdir()) / "fu-shortcut-missing-333" / "nope"
        result = subprocess.run(
            [self._pwsh(), "-NoProfile", "-File", str(SCRIPT), "-Destination", str(missing)],
            capture_output=True, text=True, timeout=120, check=False,
        )
        self.assertEqual(result.returncode, 4)

    def test_creates_shortcut_with_app_target(self):
        pwsh = self._pwsh()
        with tempfile.TemporaryDirectory() as folder:
            result = subprocess.run(
                [pwsh, "-NoProfile", "-File", str(SCRIPT), "-Destination", folder, "-Port", "8811"],
                capture_output=True, text=True, timeout=120, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            link = Path(folder) / "Formula Ultimate Workbench.lnk"
            self.assertTrue(link.exists())
            read = subprocess.run(
                [
                    pwsh, "-NoProfile", "-Command",
                    "$s = (New-Object -ComObject WScript.Shell).CreateShortcut('"
                    + str(link).replace("'", "''")
                    + "'); $s.TargetPath; $s.Arguments; $s.WorkingDirectory",
                ],
                capture_output=True, text=True, timeout=120, check=False,
            )
            target, arguments, workdir = read.stdout.strip().splitlines()
            self.assertTrue(target.lower().endswith("pwsh.exe"))
            self.assertIn("-WindowStyle Hidden", arguments)
            self.assertIn("run_workbench.ps1", arguments)
            self.assertIn("-App -Port 8811", arguments)
            self.assertEqual(Path(workdir), ROOT)


if __name__ == "__main__":
    unittest.main()
