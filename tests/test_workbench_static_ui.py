"""Static UI mounting and API route separation for the workbench."""

from __future__ import annotations

import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are not installed")
class WorkbenchStaticUiTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="fu-workbench-static-ui-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def test_static_assets_do_not_shadow_api(self) -> None:
        from fastapi.testclient import TestClient
        from formula_ultimate.workbench.app import create_app

        static = self.tmp / "static"
        (static / "assets").mkdir(parents=True)
        (static / "index.html").write_text("<html><body>workbench-ui</body></html>", encoding="utf-8")
        (static / "assets" / "app.js").write_text("console.log('ui')", encoding="utf-8")
        with TestClient(create_app(self.tmp / "data", static_dir=static)) as client:
            index = client.get("/")
            self.assertEqual(index.status_code, 200)
            self.assertIn("workbench-ui", index.text)
            self.assertIn("text/html", index.headers["content-type"])
            self.assertEqual(client.get("/assets/app.js").status_code, 200)
            self.assertEqual(client.get("/api/health").json()["status"], "ok")
            self.assertIsInstance(client.get("/api/studies").json(), list)

    def test_missing_static_dir_raises(self) -> None:
        from formula_ultimate.workbench.app import create_app

        with self.assertRaises(FileNotFoundError):
            create_app(self.tmp / "data", static_dir=self.tmp / "missing")


if __name__ == "__main__":
    unittest.main()
