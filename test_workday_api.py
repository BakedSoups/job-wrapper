import unittest
from unittest.mock import Mock, patch

from workday_api import get_job, get_jobs


class WorkdayApiTests(unittest.TestCase):
    BOARD_URL = "https://clorox.wd1.myworkdayjobs.com/en-US/clorox"
    ENDPOINT = "https://clorox.wd1.myworkdayjobs.com/wday/cxs/clorox/clorox"

    @patch("workday_api.requests.post")
    def test_paginates_and_normalizes_jobs(self, post):
        first_page = Mock()
        first_page.json.return_value = {
            "total": 21,
            "jobPostings": [
                {
                    "title": "Engineer",
                    "externalPath": "/job/Oakland/Engineer_JR1",
                    "locationsText": "Oakland, CA",
                    "postedOn": "Posted Today",
                }
            ],
        }
        second_page = Mock()
        second_page.json.return_value = {"jobPostings": []}
        post.side_effect = (first_page, second_page)

        jobs = get_jobs(self.BOARD_URL)

        self.assertEqual(post.call_count, 2)
        self.assertEqual(jobs[0]["id"], "/job/Oakland/Engineer_JR1")
        self.assertEqual(jobs[0]["location"], {"name": "Oakland, CA"})
        self.assertEqual(jobs[0]["absolute_url"], self.BOARD_URL + "/job/Oakland/Engineer_JR1")
        self.assertTrue(jobs[0]["requires_detail_for_location"])

    @patch("workday_api.requests.get")
    def test_fetches_detail_with_all_locations_and_start_date(self, get):
        response = Mock()
        response.json.return_value = {
            "jobPostingInfo": {
                "jobDescription": "<p>Build software.</p>",
                "location": "Oakland, CA",
                "additionalLocations": ["New York, NY"],
                "startDate": "2026-12-10",
            }
        }
        get.return_value = response

        detail = get_job(self.BOARD_URL, "/job/Oakland/Engineer_JR1")

        get.assert_called_once_with(
            self.ENDPOINT + "/job/Oakland/Engineer_JR1", timeout=10
        )
        self.assertEqual(detail["location"], "Oakland, CA • New York, NY")
        self.assertEqual(detail["posted_at"], "2026-12-10")


if __name__ == "__main__":
    unittest.main()
