"""Circuit and corridor catalogues for the workbench.

Circuits come from the published real-circuit catalogue (race distance and
laps only, no centreline). Corridors are the synthetic Level-0 corridors,
integrated into planar polylines with the corridor model's own station
integration so the UI can draw them.
"""

from __future__ import annotations

import math
from typing import Any

from formula_ultimate.workbench.studies import CIRCUIT_CATALOG_PATH, REPOSITORY_ROOT

CORRIDOR_CATALOG_PATH = (
    REPOSITORY_ROOT / "config" / "circuits" / "closed_loop_controller_corridors_v1.json"
)
MINIMUM_CORRIDOR_POINTS = 50
MAXIMUM_STATION_SPACING_M = 2.0


def list_circuits() -> list[dict[str, Any]]:
    from formula_ultimate.physics.circuit import load_circuit_catalog

    return [
        {
            "circuit_id": c.circuit_id,
            "name": c.name,
            "country": c.country,
            "layout_reference": c.layout_reference,
            "circuit_type": c.circuit_type,
            "direction": c.direction,
            "lap_length_m": c.lap_length_m,
            "race_laps": c.race_laps,
            "race_distance_m": c.race_distance_m,
            "turns": c.turns,
            "has_centreline": False,
        }
        for c in load_circuit_catalog(CIRCUIT_CATALOG_PATH)
    ]


def _corridor_summary(corridor) -> dict[str, Any]:
    from formula_ultimate.physics.corridor import integrate_corridor

    length_m = math.fsum(s.length_m for s in corridor.segments)
    spacing_m = min(MAXIMUM_STATION_SPACING_M, length_m / (MINIMUM_CORRIDOR_POINTS - 1))
    stations = integrate_corridor(corridor, maximum_station_spacing_m=spacing_m)
    points = [[s.x_m, s.y_m] for s in stations]
    return {
        "corridor_id": corridor.corridor_id,
        "circuit_id": corridor.circuit_id,
        "layout_reference": corridor.layout_reference,
        "closed_loop": corridor.closed_loop,
        "length_m": length_m,
        "start_heading_rad": corridor.start_heading_rad,
        "station_spacing_m": spacing_m,
        "points": points,
        "closure_gap_m": math.dist(points[0], points[-1]),
        "minimum_width_left_m": min(s.width_left_m for s in corridor.segments),
        "minimum_width_right_m": min(s.width_right_m for s in corridor.segments),
        "evidence_class": corridor.evidence.evidence_class,
        "source_title": corridor.evidence.source_title,
        "claim_level": "Level-0 synthetic corridor; not real-circuit geometry",
    }


def list_corridors() -> list[dict[str, Any]]:
    from formula_ultimate.physics.corridor import load_corridors

    return [_corridor_summary(c) for c in load_corridors(CORRIDOR_CATALOG_PATH)]


__all__ = ["CORRIDOR_CATALOG_PATH", "list_circuits", "list_corridors"]
