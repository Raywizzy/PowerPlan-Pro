"""CSV reporting helpers for PowerPlan Pro."""

from __future__ import annotations

import csv
from pathlib import Path

from .powerplan_calculations import calculate_power_plan, result_as_dict, sample_plan


FIELDNAMES = [
    "total_connected_w",
    "essential_connected_w",
    "required_energy_wh",
    "usable_battery_wh",
    "solar_offset_wh",
    "estimated_runtime_h",
    "inverter_headroom_w",
    "generator_cost",
    "grid_recharge_cost",
    "recommendation",
    "shed_loads",
]


def export_sample_plan(output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    row = result_as_dict(calculate_power_plan(sample_plan()))
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerow(row)
    return output_path
