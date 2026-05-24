import unittest

from src.powerplan_calculations import (
    LoadItem,
    PowerPlanInput,
    calculate_power_plan,
    result_as_dict,
    sample_plan,
)


class PowerPlanCalculationTests(unittest.TestCase):
    def test_sample_plan_calculates_core_metrics(self):
        result = calculate_power_plan(sample_plan())

        self.assertEqual(result.total_connected_w, 497)
        self.assertEqual(result.essential_connected_w, 257)
        self.assertAlmostEqual(result.usable_battery_wh, 2040)
        self.assertGreater(result.estimated_runtime_h, 10)
        self.assertEqual(result.shed_loads, ("TV",))

    def test_inverter_overload_recommendation(self):
        plan = PowerPlanInput(
            loads=(LoadItem("Pump", 1, 2200, 2, "essential"),),
            battery_capacity_wh=2000,
            inverter_rating_w=1500,
            depth_of_discharge_percent=80,
            outage_duration_h=2,
            solar_input_w=0,
            generator_liters_per_hour=1,
            fuel_cost_per_liter=1,
            grid_cost_per_kwh=0.3,
        )

        result = calculate_power_plan(plan)

        self.assertLess(result.inverter_headroom_w, 0)
        self.assertIn("Reduce connected load", result.recommendation)

    def test_invalid_priority_is_rejected(self):
        plan = PowerPlanInput(
            loads=(LoadItem("Mystery load", 1, 50, 1, "random"),),
            battery_capacity_wh=1000,
            inverter_rating_w=500,
            depth_of_discharge_percent=80,
            outage_duration_h=1,
            solar_input_w=0,
            generator_liters_per_hour=1,
            fuel_cost_per_liter=1,
            grid_cost_per_kwh=0.3,
        )

        with self.assertRaisesRegex(ValueError, "invalid priority"):
            calculate_power_plan(plan)

    def test_result_dict_rounds_and_includes_recommendation(self):
        data = result_as_dict(calculate_power_plan(sample_plan()))

        self.assertIsInstance(data["estimated_runtime_h"], float)
        self.assertIn("recommendation", data)
        self.assertEqual(data["shed_loads"], "TV")


if __name__ == "__main__":
    unittest.main()
