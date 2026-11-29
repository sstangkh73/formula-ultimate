"""Regression test for concurrent first calls to workbench catalogues."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = r'''
import json
import threading

from formula_ultimate.workbench import catalogues

errors = []
counts = {"circuits": 0, "corridors": 0}
barrier = threading.Barrier(8)


def worker(index):
    try:
        barrier.wait()
        if index % 2 == 0:
            result = catalogues.list_corridors()
            counts["corridors"] = len(result)
        else:
            result = catalogues.list_circuits()
            counts["circuits"] = len(result)
    except BaseException as exc:
        errors.append(repr(exc))


threads = [threading.Thread(target=worker, args=(index,)) for index in range(8)]
for thread in threads:
    thread.start()
for thread in threads:
    thread.join()

print("ERRORS=" + json.dumps(errors))
print("COUNTS=" + json.dumps(counts, sort_keys=True))
'''


class CatalogueConcurrencyTest(unittest.TestCase):
    def test_concurrent_first_calls_do_not_deadlock(self) -> None:
        env = os.environ.copy()
        source_path = str(ROOT / "src")
        existing_path = env.get("PYTHONPATH")
        env["PYTHONPATH"] = (
            source_path
            if not existing_path
            else source_path + os.pathsep + existing_path
        )

        for trial in range(3):
            with self.subTest(trial=trial + 1):
                result = subprocess.run(
                    [sys.executable, "-c", SCRIPT],
                    cwd=ROOT,
                    env=env,
                    capture_output=True,
                    text=True,
                    timeout=120,
                )
                self.assertEqual(
                    result.returncode,
                    0,
                    msg=f"child stderr: {result.stderr}",
                )
                output_lines = result.stdout.splitlines()
                errors_line = next(
                    line for line in output_lines if line.startswith("ERRORS=")
                )
                counts_line = next(
                    line for line in output_lines if line.startswith("COUNTS=")
                )
                self.assertEqual(json.loads(errors_line.removeprefix("ERRORS=")), [])
                counts = json.loads(counts_line.removeprefix("COUNTS="))
                self.assertGreater(counts["circuits"], 0)
                self.assertGreater(counts["corridors"], 0)


if __name__ == "__main__":
    unittest.main()
