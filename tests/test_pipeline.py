import tempfile
import unittest
from pathlib import Path

from src.pipeline import RAW_DATA_PATH, parse_currency, parse_discount, run_pipeline


class PipelineTests(unittest.TestCase):
    def test_currency_and_discount_parsing(self) -> None:
        self.assertEqual(parse_currency("$1,249.50"), 1249.50)
        self.assertEqual(parse_discount("10%"), 0.10)
        self.assertEqual(parse_discount("5"), 0.05)

    def test_pipeline_creates_expected_outputs(self) -> None:
        with tempfile.TemporaryDirectory() as temp_directory:
            output_directory = Path(temp_directory)
            cleaned_path = output_directory / "cleaned_orders.csv"
            issues_path = output_directory / "data_quality_issues.csv"
            report_path = output_directory / "summary_report.md"

            cleaned_df, issues_df = run_pipeline(
                raw_data_path=RAW_DATA_PATH,
                cleaned_data_path=cleaned_path,
                quality_issues_path=issues_path,
                report_path=report_path,
            )

            self.assertEqual(len(cleaned_df), 39)
            self.assertEqual(len(issues_df), 13)
            self.assertIn("net_revenue", cleaned_df.columns)
            self.assertTrue(cleaned_path.exists())
            self.assertTrue(issues_path.exists())
            self.assertTrue(report_path.exists())
            self.assertIn("Pipeline Overview", report_path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
