import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import peviitor  # noqa: E402
import scraper  # noqa: E402


class TestScraper(unittest.TestCase):
    def test_constants(self):
        self.assertEqual(scraper.CIF, "12349323")
        self.assertTrue(scraper.COMPANY)
        self.assertTrue(scraper.UPLOAD_URL.startswith("https://"))
        self.assertIn("bestjobs.eu", scraper.SOURCE)

    def test_build_job(self):
        job = scraper.build_job(
            {"title": "Test Job", "url": "https://example.com/job",
             "location": ["Sibiu", "Cluj-Napoca"], "workmode": "on-site"},
            "2026-11-30T12:00:00Z",
        )
        self.assertEqual(job["cif"], scraper.CIF)
        self.assertEqual(job["company"], scraper.COMPANY)
        self.assertEqual(job["title"], "Test Job")
        self.assertEqual(job["status"], "scraped")
        self.assertEqual(job["location"], ["Sibiu", "Cluj-Napoca"])
        self.assertEqual(job["workmode"], "on-site")

    def test_json_object(self):
        text = 'x{"a":{"b":1},"c":"}"}y'
        self.assertEqual(scraper.json_object(text, 1), '{"a":{"b":1},"c":"}"}')

    def test_stale_urls_only_for_our_source(self):
        existing = [
            {"url": "https://www.bestjobs.eu/loc-de-munca/expirat"},
            {"url": "https://www.9to5.ro/loc-de-munca/test/"},
        ]
        fresh = {"https://www.bestjobs.eu/loc-de-munca/valid"}
        stale = peviitor.stale_urls(existing, fresh, scraper.PREFIXES)
        self.assertEqual(stale, ["https://www.bestjobs.eu/loc-de-munca/expirat"])


if __name__ == "__main__":
    unittest.main()
