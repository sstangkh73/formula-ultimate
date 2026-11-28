"""Workbench circuit and corridor catalogues (Work 305).

Catalogue tests need only the standard library. HTTP tests skip when FastAPI
is absent, because CI installs only numpy.
"""

from __future__ import annotations

import importlib.util
import math
import shutil
import tempfile
import unittest
from pathlib import Path

from formula_ultimate.physics.corridor import load_corridors
from formula_ultimate.workbench.catalogues import (
    CORRIDOR_CATALOG_PATH,
    list_circuits,
    list_corridors,
)

HAS_FASTAPI = all(importlib.util.find_spec(name) is not None for name in ("fastapi", "httpx"))


class CircuitCatalogueTests(unittest.TestCase):
    def test_ten_circuits_with_published_distance(self) -> None:
        circuits = list_circuits()
        self.assertEqual(len(circuits), 10)
        self.assertEqual(len({c["circuit_id"] for c in circuits}), 10)
        for c in circuits:
            with self.subTest(circuit=c["circuit_id"]):
                self.assertTrue(c["name"].strip())
                self.assertGreater(c["lap_length_m"], 0.0)
                self.assertGreater(c["race_laps"], 0)
                self.assertGreater(c["race_distance_m"], 0.0)
                self.assertFalse(c["has_centreline"])


class CorridorCatalogueTests(unittest.TestCase):
    def test_polylines_are_dense_finite_and_closed_when_declared(self) -> None:
        corridors = list_corridors()
        self.assertEqual(
            [c["corridor_id"] for c in corridors],
            [c.corridor_id for c in load_corridors(CORRIDOR_CATALOG_PATH)],
        )
        for c in corridors:
            with self.subTest(corridor=c["corridor_id"]):
                points = c["points"]
                self.assertGreaterEqual(len(points), 50)
                self.assertTrue(all(math.isfinite(x) and math.isfinite(y) for x, y in points))
                self.assertIn("Level-0", c["claim_level"])
                self.assertAlmostEqual(c["closure_gap_m"], math.dist(points[0], points[-1]))
                if c["closed_loop"]:
                    self.assertLessEqual(c["closure_gap_m"], 0.5)

    def test_polyline_length_matches_corridor_length(self) -> None:
        for c in list_corridors():
            with self.subTest(corridor=c["corridor_id"]):
                chord = math.fsum(math.dist(a, b) for a, b in zip(c["points"], c["points"][1:]))
                # Chords of a curve are shorter than the arc, never longer.
                self.assertLessEqual(chord, c["length_m"] + 1.0e-9)
                self.assertGreater(chord, 0.999 * c["length_m"])

    def test_circle_radius_matches_curvature(self) -> None:
        circle = next(c for c in list_corridors() if c["corridor_id"] == "synthetic_circle_left_r50")
        xs = [p[0] for p in circle["points"]]
        ys = [p[1] for p in circle["points"]]
        cx, cy = (max(xs) + min(xs)) / 2.0, (max(ys) + min(ys)) / 2.0
        for x, y in circle["points"]:
            self.assertAlmostEqual(math.hypot(x - cx, y - cy), 50.0, delta=0.05)


@unittest.skipUnless(HAS_FASTAPI, "FastAPI and httpx are not installed")
class CatalogueHttpTests(unittest.TestCase):
    def setUp(self) -> None:
        from fastapi.testclient import TestClient

        from formula_ultimate.workbench.app import create_app

        self.data_dir = Path(tempfile.mkdtemp(prefix="fu-workbench-catalogues-"))
        self.client = TestClient(create_app(self.data_dir))

    def tearDown(self) -> None:
        self.client.close()
        shutil.rmtree(self.data_dir, ignore_errors=True)

    def test_endpoints_serve_the_catalogues(self) -> None:
        circuits = self.client.get("/api/circuits")
        self.assertEqual(circuits.status_code, 200)
        self.assertEqual(circuits.json(), list_circuits())
        corridors = self.client.get("/api/corridors")
        self.assertEqual(corridors.status_code, 200)
        self.assertEqual(
            [c["corridor_id"] for c in corridors.json()],
            [c["corridor_id"] for c in list_corridors()],
        )


if __name__ == "__main__":
    unittest.main()
