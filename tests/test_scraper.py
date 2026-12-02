import unittest
from unittest import mock

from scraper import api, bestjobs, index
from scraper.config import company_config, scraper_config


class TestConfig(unittest.TestCase):
    def test_company_identity(self):
        self.assertEqual(company_config["id"], "12349323")
        self.assertEqual(company_config["company"], "BLITZ 2000 S.R.L.")
        self.assertEqual(company_config["brand"], "BLITZ")
        self.assertEqual(scraper_config["source"], "bestjobs")

    def test_prefixes_are_bestjobs_job_urls(self):
        for prefix in scraper_config["jobDetailsPrefixes"]:
            self.assertIn("bestjobs", prefix)
            self.assertIn("/loc-de-munca/", prefix)


class TestMapping(unittest.TestCase):
    def test_map_to_job(self):
        job = index.map_to_job(
            {"title": "Test Job", "url": "https://example.com/job",
             "location": ["Sibiu", "Cluj-Napoca"], "workmode": "on-site"},
            "2026-11-30T12:00:00Z",
        )
        self.assertEqual(job["cif"], "12349323")
        self.assertEqual(job["company"], "BLITZ 2000 S.R.L.")
        self.assertEqual(job["title"], "Test Job")
        self.assertEqual(job["status"], "scraped")
        self.assertEqual(job["location"], ["Sibiu", "Cluj-Napoca"])
        self.assertEqual(job["workmode"], "on-site")

    def test_map_to_job_uses_company_location_when_missing(self):
        job = index.map_to_job(
            {"title": "Test", "url": "https://example.com/job", "location": []},
            "2026-11-30T12:00:00Z",
        )
        self.assertEqual(job["location"], ["București"])


class TestParsing(unittest.TestCase):
    def test_json_object(self):
        text = 'x{"a":{"b":1},"c":"}"}y'
        self.assertEqual(bestjobs.json_object(text, 1), '{"a":{"b":1},"c":"}"}')

    def test_find_jobs_none_when_source_unavailable(self):
        with mock.patch.object(bestjobs, "fetch", return_value=None):
            self.assertIsNone(bestjobs.find_jobs())


class TestCleanup(unittest.TestCase):
    def test_stale_urls_only_for_our_source(self):
        existing = [
            {"url": "https://www.bestjobs.eu/loc-de-munca/expirat"},
            {"url": "https://www.9to5.ro/loc-de-munca/test/"},
        ]
        fresh = {"https://www.bestjobs.eu/loc-de-munca/valid"}
        stale = api.stale_urls(existing, fresh, scraper_config["jobDetailsPrefixes"])
        self.assertEqual(stale, ["https://www.bestjobs.eu/loc-de-munca/expirat"])

    def test_cleanup_deletes_only_stale_jobs_from_our_source(self):
        existing = [
            {"url": "https://www.bestjobs.eu/loc-de-munca/1"},
            {"url": "https://www.bestjobs.eu/loc-de-munca/2"},
            {"url": "https://www.9to5.ro/loc-de-munca/test/"},
        ]
        fresh = {"https://www.bestjobs.eu/loc-de-munca/2"}
        with mock.patch.object(api, "query_jobs", return_value=existing), \
                mock.patch.object(api, "delete_job", return_value=True) as delete:
            deleted, failed = api.cleanup_stale(
                company_config["id"], fresh, scraper_config["jobDetailsPrefixes"], verify=False)
        self.assertEqual(deleted, ["https://www.bestjobs.eu/loc-de-munca/1"])
        self.assertEqual(failed, [])
        delete.assert_called_once_with("https://www.bestjobs.eu/loc-de-munca/1")


if __name__ == "__main__":
    unittest.main()
