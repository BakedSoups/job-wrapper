import unittest
from unittest.mock import Mock, patch

from ashby_api import get_jobs


class AshbyApiTests(unittest.TestCase):
    @patch("ashby_api.requests.get")
    def test_normalizes_public_board_jobs(self, get):
        response = Mock()
        response.json.return_value = {
            "jobs": [
                {
                    "id": "posting-1",
                    "title": "Software Engineer",
                    "location": "Oakland, CA",
                    "jobUrl": "https://jobs.ashbyhq.com/Example/posting-1",
                    "descriptionHtml": "<p>Build software.</p>",
                    "publishedAt": "2026-12-10T09:00:00.000Z",
                }
            ]
        }
        get.return_value = response

        jobs = get_jobs("Example")

        get.assert_called_once_with(
            "https://api.ashbyhq.com/posting-api/job-board/Example", timeout=10
        )
        response.raise_for_status.assert_called_once_with()
        self.assertEqual(
            jobs,
            [
                {
                    "id": "posting-1",
                    "title": "Software Engineer",
                    "location": {"name": "Oakland, CA"},
                    "absolute_url": "https://jobs.ashbyhq.com/Example/posting-1",
                    "content": "<p>Build software.</p>",
                    "posted_at": "2026-12-10T09:00:00.000Z",
                }
            ],
        )

    @patch("ashby_api.requests.get")
    def test_uses_apply_url_and_handles_missing_location(self, get):
        response = Mock()
        response.json.return_value = {
            "jobs": [{"id": "posting-2", "title": "Analyst", "applyUrl": "apply"}]
        }
        get.return_value = response

        job = get_jobs("Example")[0]

        self.assertEqual(job["absolute_url"], "apply")
        self.assertEqual(job["location"], {"name": ""})


if __name__ == "__main__":
    unittest.main()
