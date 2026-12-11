"""Client for the public JSON endpoints used by Workday career sites."""

from urllib.parse import urlparse

import requests


PAGE_SIZE = 20


def get_jobs(board_url):
    """Return published Workday jobs in the common job-listing shape."""
    endpoint, public_base = _board_endpoints(board_url)
    first_page = _get_page(endpoint, 0)
    total = first_page.get("total", 0)
    postings = first_page.get("jobPostings", [])

    for offset in range(PAGE_SIZE, total, PAGE_SIZE):
        postings.extend(_get_page(endpoint, offset).get("jobPostings", []))

    return [_normalize_job(posting, public_base) for posting in postings]


def get_job(board_url, external_path):
    """Return description, all locations, and posted date for one Workday job."""
    endpoint, _ = _board_endpoints(board_url)
    response = requests.get(f"{endpoint}{external_path}", timeout=10)
    response.raise_for_status()
    info = response.json().get("jobPostingInfo", {})
    locations = [info.get("location", ""), *info.get("additionalLocations", [])]

    return {
        "content": info.get("jobDescription", ""),
        "location": " • ".join(location for location in locations if location),
        "posted_at": info.get("startDate"),
    }


def _board_endpoints(board_url):
    parsed = urlparse(board_url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError("Workday board URL must be an absolute HTTPS URL")

    site_parts = [part for part in parsed.path.split("/") if part]
    if not site_parts:
        raise ValueError("Workday board URL must include a career-site name")

    site = site_parts[-1]
    tenant = parsed.netloc.split(".", 1)[0]
    base = f"https://{parsed.netloc}"
    return f"{base}/wday/cxs/{tenant}/{site}", f"{base}/{'/'.join(site_parts)}"


def _get_page(endpoint, offset):
    response = requests.post(
        f"{endpoint}/jobs",
        json={"appliedFacets": {}, "limit": PAGE_SIZE, "offset": offset, "searchText": ""},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def _normalize_job(posting, public_base):
    external_path = posting["externalPath"]
    return {
        "id": external_path,
        "title": posting.get("title", ""),
        "location": {"name": posting.get("locationsText", "")},
        "absolute_url": f"{public_base}{external_path}",
        "posted_at": posting.get("postedOn"),
        # List results collapse multi-city roles into labels such as "2 Locations".
        "requires_detail_for_location": True,
    }
