import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.powerplan_reports import export_sample_plan


class PowerPlanReportTests(unittest.TestCase):
    def test_export_sample_plan(self):
        with TemporaryDirectory() as temp_dir:
            output = export_sample_plan(Path(temp_dir) / "plan.csv")

            with output.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["shed_loads"], "TV")
        self.assertIn("Battery", rows[0]["recommendation"])


if __name__ == "__main__":
    unittest.main()
