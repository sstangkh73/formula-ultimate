"""Workbench package skeleton: app factory, health endpoint, static UI (Work 302).

The HTTP tests skip when FastAPI is absent, because CI installs only numpy.
"""

from __future__ import annotations

import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are not installed")
class WorkbenchHealthTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="fu-workbench-health-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def client(self, **kwargs):
        from fastapi.testclient import TestClient

        from formula_ultimate.workbench.app import create_app

        return TestClient(create_app(self.tmp / "data", **kwargs))

    def test_health_reports_ok_and_level0(self) -> None:
        with self.client() as client:
            response = client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["status"], "ok")
        self.assertIn("Level-0", body["claim_level"])

    def test_creates_data_dir(self) -> None:
        self.client()
        self.assertTrue((self.tmp / "data").is_dir())

    def test_serves_static_ui_without_shadowing_api(self) -> None:
        static = self.tmp / "dist"
        static.mkdir()
        (static / "index.html").write_text("<html>workbench-ui</html>", encoding="utf-8")
        with self.client(static_dir=static) as client:
            self.assertIn("workbench-ui", client.get("/").text)
            self.assertEqual(client.get("/api/health").json()["status"], "ok")

    def test_missing_static_dir_is_an_error(self) -> None:
        with self.assertRaises(FileNotFoundError):
            self.client(static_dir=self.tmp / "absent")


class WorkbenchImportTests(unittest.TestCase):
    def test_package_imports_without_fastapi(self) -> None:
        import formula_ultimate.workbench as workbench

        self.assertIn("Level-0", workbench.CLAIM_LEVEL)


if __name__ == "__main__":
    unittest.main()
