#!/usr/bin/env python3
"""Export the sample PowerPlan Pro report."""

from pathlib import Path

from src.powerplan_reports import export_sample_plan


def main() -> None:
    print(export_sample_plan(Path("reports/sample_power_plan.csv")))


if __name__ == "__main__":
    main()
