"""Checks for the one-command workbench start script (Work 332)."""

import shutil
import subprocess
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "run_workbench.ps1"


class WorkbenchStartScriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.script_text = SCRIPT.read_text(encoding="utf-8")

    def test_file_exists_and_starts_workbench(self):
        self.assertTrue(SCRIPT.exists())
        self.assertIn("formula_ultimate.workbench", self.script_text)
        self.assertIn("--host 127.0.0.1", self.script_text)
        self.assertIn("--static-dir", self.script_text)

    def test_contains_install_and_build_commands(self):
        self.assertIn("npm --prefix ui run build", self.script_text)
        self.assertIn("npm --prefix ui ci", self.script_text)

    def test_does_not_bind_to_all_interfaces(self):
        self.assertNotIn("0.0.0.0", self.script_text)

    def test_checks_last_exit_code_after_external_invocations(self):
        self.assertGreaterEqual(self.script_text.count("$LASTEXITCODE"), 4)

    def test_declares_expected_parameters(self):
        self.assertIn("param(", self.script_text)
        for parameter in ("$Port", "$DataDir", "$SkipInstall", "$SkipBuild"):
            self.assertIn(parameter, self.script_text)

    def test_does_not_contain_api_key_names_or_values(self):
        for forbidden in ("ANTHROPIC_API_KEY", "OPENAI_API_KEY", "sk-"):
            self.assertNotIn(forbidden, self.script_text)

    def test_error_exits_keep_their_exit_codes(self):
        # With ErrorActionPreference Stop, Write-Error throws and the script
        # would exit 1 instead of the documented code.
        self.assertIn("$ErrorActionPreference = 'Stop'", self.script_text)
        self.assertNotIn("Write-Error", self.script_text)

    def test_app_mode_opens_edge_app_window_on_loopback(self):
        # Work 333: -App opens a standalone Edge window on the local server.
        self.assertIn("[switch]$App", self.script_text)
        self.assertIn("--app=$Url", self.script_text)
        self.assertIn('$Url = "http://127.0.0.1:$Port/"', self.script_text)
        self.assertIn("edge-app-profile", self.script_text)
        self.assertIn("--user-data-dir=", self.script_text)

    def test_app_mode_waits_for_health_and_stops_server_on_close(self):
        self.assertIn("api/health", self.script_text)
        self.assertIn("finally", self.script_text)
        self.assertIn("taskkill.exe /PID $Server.Id /T /F", self.script_text)
        self.assertIn("Get-AppEdgeProcesses", self.script_text)

    def test_app_mode_documents_new_exit_codes(self):
        self.assertRegex(self.script_text, r"(?m)Stop-Workbench .*msedge.*['\"] 6$")
        self.assertRegex(self.script_text, r"(?m)Stop-Workbench .*server.*['\"] 7$")

    def test_powershell_parse(self):
        pwsh = shutil.which("pwsh")
        if pwsh is None:
            self.skipTest("pwsh is not available")
        result = subprocess.run(
            [
                pwsh,
                "-NoProfile",
                "-Command",
                "$e = $null; [void][System.Management.Automation.Language.Parser]::ParseFile('<path>', [ref]$null, [ref]$e); @($e).Count".replace(
                    "<path>", str(SCRIPT)
                ),
            ],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        self.assertEqual(result.stdout.strip(), "0")

    def test_invalid_port_exits_before_dependencies(self):
        pwsh = shutil.which("pwsh")
        if pwsh is None:
            self.skipTest("pwsh is not available")
        result = subprocess.run(
            [pwsh, "-NoProfile", "-File", str(SCRIPT), "-Port", "0"],
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
