import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "samples"))

import api_sync  # noqa: E402
import csv_report  # noqa: E402
import scrape_quotes  # noqa: E402


class CsvReportTests(unittest.TestCase):
    def test_parse_date(self):
        self.assertEqual(csv_report.parse_date("2026-01-05").isoformat(), "2026-01-05")

    def test_summarize(self):
        rows = [
            {"date": csv_report.parse_date("2026-01-05"), "region": "North", "amount": 10.0},
            {"date": csv_report.parse_date("2026-01-20"), "region": "North", "amount": 5.0},
            {"date": csv_report.parse_date("2026-02-01"), "region": "South", "amount": 7.5},
        ]
        summary = csv_report.summarize(rows)
        self.assertEqual(
            summary,
            [
                {"month": "2026-01", "region": "North", "total": 15.0, "orders": 2},
                {"month": "2026-02", "region": "South", "total": 7.5, "orders": 1},
            ],
        )

    def test_load_rows_rejects_bad_amount(self):
        path = Path(__file__).resolve().parents[1] / "samples" / "data" / "sales.csv"
        rows = csv_report.load_rows(path)
        self.assertEqual(len(rows), 6)
        self.assertEqual(rows[3]["amount"], 1100.0)


class ScraperTests(unittest.TestCase):
    def test_parse_fixture(self):
        html = (
            '<div class="quote">'
            '<span class="text">“Hello.”</span>'
            '<small class="author">Alice</small>'
            '<a class="tag">life</a>'
            '<a class="tag">truth</a>'
            '</div>'
        )
        parser = scrape_quotes.QuoteParser()
        parser.feed(html)
        self.assertEqual(len(parser.quotes), 1)
        self.assertEqual(parser.quotes[0]["quote"], "“Hello.”")
        self.assertEqual(parser.quotes[0]["author"], "Alice")
        self.assertEqual(parser.quotes[0]["tags"], ["life", "truth"])

    def test_parse_multiple(self):
        html = (
            '<div class="quote"><span class="text">One</span>'
            '<small class="author">A</small></div>'
            '<div class="quote"><span class="text">Two</span>'
            '<small class="author">B</small></div>'
        )
        parser = scrape_quotes.QuoteParser()
        parser.feed(html)
        self.assertEqual([q["author"] for q in parser.quotes], ["A", "B"])


class ApiSyncTests(unittest.TestCase):
    def test_sync(self):
        left = {"1": {"id": 1, "name": "A"}, "2": {"id": 2, "name": "B"}}
        right = {"2": {"id": 2, "name": "B2"}, "3": {"id": 3, "name": "C"}}
        report = api_sync.sync(left, right)
        self.assertEqual(report["only_left"], ["1"])
        self.assertEqual(report["only_right"], ["3"])
        self.assertEqual(len(report["conflicts"]), 1)
        self.assertEqual(report["conflicts"][0]["id"], "2")


if __name__ == "__main__":
    unittest.main()
