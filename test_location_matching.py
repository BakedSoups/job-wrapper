import unittest

from job_analysis import matches_location


class LocationMatchingTests(unittest.TestCase):
    TARGET_CITIES = ("san_francisco", "oakland", "new_york", "boston")

    def test_matches_each_target_city(self):
        for location in (
            "San Francisco, CA",
            "Oakland, CA",
            "New York City, NY",
            "Boston, MA",
        ):
            with self.subTest(location=location):
                self.assertTrue(matches_location(location, self.TARGET_CITIES))

    def test_matches_multi_city_listing_when_a_target_is_present(self):
        self.assertTrue(
            matches_location(
                "Seattle, WA; San Francisco, CA; New York, NY",
                self.TARGET_CITIES,
            )
        )

    def test_accepts_common_new_york_variants(self):
        for location in ("NYC", "New-York, NY", "NewYork, NY"):
            with self.subTest(location=location):
                self.assertTrue(matches_location(location, "new_york"))

    def test_excludes_south_san_francisco(self):
        self.assertFalse(matches_location("South San Francisco, CA", "san_francisco"))

    def test_rejects_non_target_and_missing_locations(self):
        self.assertFalse(matches_location("Seattle, WA", self.TARGET_CITIES))
        self.assertFalse(matches_location(None, self.TARGET_CITIES))


if __name__ == "__main__":
    unittest.main()
