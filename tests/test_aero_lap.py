"""Unit tests for the synthetic Level-0 aero lap model."""

from __future__ import annotations

import math
import unittest

from formula_ultimate.physics.aero_lap import (
    AeroLapInputError,
    AeroLapInputs,
    CircuitSegment,
    corner_speed_limit_mps,
    default_circuit,
    discretise_circuit,
    power_limited_top_speed_mps,
    simulate_aero_lap_race,
)


class AeroLapTests(unittest.TestCase):
    def setUp(self) -> None:
        self.reference = AeroLapInputs(750, 1.1, 3.0, 1.6, 4.0e5, 0.012, 0.30, 60, 3.2e7, 0.75, 5, 1.2, 4.0)

    def test_corner_limits(self) -> None:
        for mu, radius in ((1.0, 50.0), (1.6, 120.0), (0.8, 15.0)):
            self.assertAlmostEqual(corner_speed_limit_mps(mass_kg=800, friction_coefficient=mu, downforce_area_m2=0, air_density_kg_per_m3=1.2, radius_m=radius), math.sqrt(mu * 9.80665 * radius), places=12)
        m, mu, cla, rho, r = 800.0, 1.5, 3.0, 1.2, 100.0
        speed = corner_speed_limit_mps(mass_kg=m, friction_coefficient=mu, downforce_area_m2=cla, air_density_kg_per_m3=rho, radius_m=r)
        self.assertAlmostEqual(m * speed**2 / r, mu * (m * 9.80665 + 0.5 * rho * cla * speed**2), delta=1e-9 * m * speed**2 / r)
        self.assertTrue(math.isinf(corner_speed_limit_mps(mass_kg=500, friction_coefficient=2, downforce_area_m2=10, air_density_kg_per_m3=1.2, radius_m=1000)))
        for kwargs in ({"mass_kg": -1}, {"radius_m": -1}):
            args = dict(mass_kg=800, friction_coefficient=1, downforce_area_m2=0, air_density_kg_per_m3=1.2, radius_m=50)
            args.update(kwargs)
            with self.assertRaises(AeroLapInputError):
                corner_speed_limit_mps(**args)

    def test_top_speed(self) -> None:
        speed = power_limited_top_speed_mps(mass_kg=800, power_w=4e5, drag_area_m2=1.1, downforce_area_m2=3, rolling_resistance_coefficient=.012, air_density_kg_per_m3=1.2)
        resistive = .5 * 1.2 * 1.1 * speed**2 + .012 * (800 * 9.80665 + .5 * 1.2 * 3 * speed**2)
        self.assertAlmostEqual(resistive * speed, 4e5, delta=1e-9 * 4e5)
        self.assertLess(power_limited_top_speed_mps(mass_kg=800, power_w=4e5, drag_area_m2=2.2, downforce_area_m2=3, rolling_resistance_coefficient=.012, air_density_kg_per_m3=1.2), speed)
        self.assertAlmostEqual(power_limited_top_speed_mps(mass_kg=800, power_w=4e5, drag_area_m2=0, downforce_area_m2=0, rolling_resistance_coefficient=.012, air_density_kg_per_m3=1.2), 4e5 / (.012 * 800 * 9.80665))
        self.assertEqual(power_limited_top_speed_mps(mass_kg=800, power_w=0, drag_area_m2=0, downforce_area_m2=0, rolling_resistance_coefficient=.012, air_density_kg_per_m3=1.2), 0.0)

    def test_circuit_geometry(self) -> None:
        circuit = default_circuit()
        discrete = discretise_circuit(circuit, 5.0)
        self.assertLess(math.hypot(discrete.x_m[-1] - discrete.x_m[0], discrete.y_m[-1] - discrete.y_m[0]), 1e-6)
        self.assertAlmostEqual(discrete.lap_length_m, sum(segment.length_m for segment in circuit))
        self.assertAlmostEqual(max(discrete.x_m) - min(discrete.x_m), 2800, delta=1)
        self.assertAlmostEqual(max(discrete.y_m) - min(discrete.y_m), 800, delta=1)
        self.assertLessEqual(discrete.step_m, 5)
        self.assertIn(25.0, discrete.radius_m)
        self.assertIn(90.0, discrete.radius_m)

    def test_race_invariants_and_determinism(self) -> None:
        result = simulate_aero_lap_race(self.reference)
        self.assertEqual(result.outcome, "finished")
        self.assertEqual(result.laps_completed, 5)
        self.assertAlmostEqual(result.race_time_s, sum(lap.lap_time_s for lap in result.laps))
        self.assertLess(result.laps[0].lap_time_s, float("inf"))
        self.assertGreater(result.laps[0].lap_time_s, result.best_lap_time_s)
        self.assertTrue(all(abs(lap.energy_residual_j) <= 1e-9 * max(lap.tractive_work_j, 1.0) for lap in result.laps))
        self.assertEqual(result, simulate_aero_lap_race(self.reference))
        lengths = {len(values) for values in result.telemetry.values()}
        self.assertEqual(lengths, {len(result.telemetry["time_s"])})
        self.assertTrue(all(a <= b for a, b in zip(result.telemetry["time_s"], result.telemetry["time_s"][1:])))
        self.assertTrue(all(a <= b for a, b in zip(result.telemetry["distance_m"], result.telemetry["distance_m"][1:])))
        self.assertEqual(max(result.telemetry["speed_mps"]), result.maximum_speed_mps)
        self.assertTrue(all(1 <= lap.fuel_used_l <= 30 for lap in result.laps))

    def test_trends_and_fuel_exhaustion(self) -> None:
        no_downforce = AeroLapInputs(750, 1.1, 0, 1.6, 4e5, .012, .30, 60, 3.2e7, .75, 2, 1.2, 5)
        base = simulate_aero_lap_race(AeroLapInputs(750, 1.1, 3, 1.6, 4e5, .012, .30, 60, 3.2e7, .75, 2, 1.2, 5))
        low = simulate_aero_lap_race(no_downforce)
        self.assertLess(low.minimum_corner_speed_mps, base.minimum_corner_speed_mps)
        self.assertGreaterEqual(low.maximum_speed_mps, base.maximum_speed_mps - 1e-9)
        self.assertNotEqual(low.race_time_s, base.race_time_s)
        half = self.reference.fuel_load_l / 20
        exhausted = simulate_aero_lap_race(AeroLapInputs(750, 1.1, 3, 1.6, 4e5, .012, .30, half, 3.2e7, .75, 5, 1.2, 5))
        self.assertEqual(exhausted.outcome, "fuel_exhausted")
        self.assertEqual(exhausted.laps_completed, 0)
        self.assertEqual(exhausted.fuel_remaining_l, 0.0)
        self.assertIsNone(exhausted.race_time_s)
        self.assertFalse(exhausted.laps[-1].completed)

    def test_input_validation_names_fields(self) -> None:
        cases = (("fuel_load_l", {"fuel_load_l": -1}), ("engine_efficiency", {"engine_efficiency": 0}), ("race_laps", {"race_laps": 2.5}), ("race_laps", {"race_laps": 0}), ("dry_mass_kg", {"dry_mass_kg": math.nan}), ("distance_step_m", {"distance_step_m": 0}))
        for field, change in cases:
            values = self.reference.__dict__ if hasattr(self.reference, "__dict__") else {name: getattr(self.reference, name) for name in self.reference.__dataclass_fields__}
            values.update(change)
            with self.assertRaisesRegex(AeroLapInputError, field):
                AeroLapInputs(**values)


class AeroLapReviewGapTests(unittest.TestCase):
    def setUp(self) -> None:
        self.common = dict(
            dry_mass_kg=750.0,
            drag_area_m2=1.1,
            downforce_area_m2=3.0,
            tyre_friction_coefficient=1.6,
            maximum_power_w=4.0e5,
            rolling_resistance_coefficient=0.012,
            engine_efficiency=0.30,
            fuel_energy_density_j_per_l=3.2e7,
            fuel_density_kg_per_l=0.75,
            air_density_kg_per_m3=1.2,
            distance_step_m=5.0,
        )

    def test_fuel_mass_and_speed_limits(self) -> None:
        inputs = AeroLapInputs(**self.common, fuel_load_l=60.0, race_laps=3.0)
        self.assertEqual(inputs.race_laps, 3)
        result = simulate_aero_lap_race(inputs)
        self.assertEqual(result.outcome, "finished")
        self.assertAlmostEqual(result.fuel_used_l, sum(lap.fuel_used_l for lap in result.laps), delta=1e-9)
        self.assertAlmostEqual(result.fuel_remaining_l, inputs.fuel_load_l - result.fuel_used_l, delta=1e-9)
        self.assertTrue(all(a > b for a, b in zip(
            (lap.start_mass_kg for lap in result.laps),
            (lap.start_mass_kg for lap in result.laps[1:]),
        )))
        for previous, current in zip(result.laps, result.laps[1:]):
            self.assertAlmostEqual(
                previous.start_mass_kg - previous.fuel_used_l * inputs.fuel_density_kg_per_l,
                current.start_mass_kg,
                delta=1e-9,
            )
        masses = result.telemetry["mass_kg"]
        speeds = result.telemetry["speed_mps"]
        laps = result.telemetry["lap"]
        for mass, speed, lap in zip(masses, speeds, laps):
            top_speed = power_limited_top_speed_mps(
                mass_kg=mass,
                power_w=inputs.maximum_power_w,
                drag_area_m2=inputs.drag_area_m2,
                downforce_area_m2=inputs.downforce_area_m2,
                rolling_resistance_coefficient=inputs.rolling_resistance_coefficient,
                air_density_kg_per_m3=inputs.air_density_kg_per_m3,
            )
            self.assertLessEqual(speed, top_speed + 1e-9)
            self.assertEqual(lap, float(int(lap)))

        discrete = discretise_circuit(default_circuit(), inputs.distance_step_m)
        for x, y, mass, speed in zip(
            result.telemetry["x_m"], result.telemetry["y_m"], masses, speeds
        ):
            point = min(
                range(len(discrete.x_m)),
                key=lambda index: (discrete.x_m[index] - x) ** 2 + (discrete.y_m[index] - y) ** 2,
            )
            radius = discrete.radius_m[point]
            if radius is not None:
                corner_limit = corner_speed_limit_mps(
                    mass_kg=mass,
                    friction_coefficient=inputs.tyre_friction_coefficient,
                    downforce_area_m2=inputs.downforce_area_m2,
                    air_density_kg_per_m3=inputs.air_density_kg_per_m3,
                    radius_m=radius,
                )
                self.assertLessEqual(speed, corner_limit + 1e-9)

    def test_more_fuel_is_slower_and_leaves_more_remaining(self) -> None:
        one_lap = simulate_aero_lap_race(AeroLapInputs(**self.common, fuel_load_l=60.0, race_laps=1))
        light_load = 2.0 * one_lap.laps[0].fuel_used_l * 1.2 + 1.0
        light = simulate_aero_lap_race(AeroLapInputs(**self.common, fuel_load_l=light_load, race_laps=2))
        heavy = simulate_aero_lap_race(AeroLapInputs(**self.common, fuel_load_l=light_load + 60.0, race_laps=2))
        self.assertEqual(light.outcome, "finished")
        self.assertEqual(heavy.outcome, "finished")
        self.assertGreater(heavy.laps[0].lap_time_s, light.laps[0].lap_time_s)
        self.assertGreater(heavy.fuel_remaining_l, light.fuel_remaining_l)

    def test_exhaustion_counts_load_and_stops_before_lap_end(self) -> None:
        full_lap = simulate_aero_lap_race(AeroLapInputs(**self.common, fuel_load_l=60.0, race_laps=1))
        load = full_lap.laps[0].fuel_used_l / 2.0
        result = simulate_aero_lap_race(AeroLapInputs(**self.common, fuel_load_l=load, race_laps=3))
        self.assertEqual(result.outcome, "fuel_exhausted")
        self.assertEqual(result.laps_completed, 0)
        self.assertEqual(result.fuel_remaining_l, 0.0)
        self.assertAlmostEqual(result.laps[0].fuel_used_l, load, delta=1e-12)
        self.assertFalse(result.laps[0].completed)
        self.assertLess(result.telemetry["distance_m"][-1], result.lap_length_m)

        zero = simulate_aero_lap_race(AeroLapInputs(**self.common, fuel_load_l=0.0, race_laps=1))
        self.assertEqual(zero.outcome, "fuel_exhausted")

    def test_custom_circle_closes_and_is_named_custom(self) -> None:
        custom = (
            CircuitSegment(100.0 * math.pi, 100.0),
            CircuitSegment(100.0 * math.pi, 100.0),
        )
        discrete = discretise_circuit(custom, 10.0)
        self.assertLess(math.hypot(discrete.x_m[-1] - discrete.x_m[0], discrete.y_m[-1] - discrete.y_m[0]), 1e-6)
        result = simulate_aero_lap_race(AeroLapInputs(**self.common, fuel_load_l=60.0, race_laps=1), custom)
        self.assertEqual(result.circuit_name, "custom synthetic circuit (Level-0, not a real track)")


if __name__ == "__main__":
    unittest.main()
