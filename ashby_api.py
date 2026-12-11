"""Client for Ashby's public job-posting feed."""

import requests


ASHBY_JOB_BOARD_URL = "https://api.ashbyhq.com/posting-api/job-board/{board_name}"


def get_jobs(board_name):
    """Return an Ashby board's published jobs in the app's common job shape.

    ``board_name`` is the final path component of the hosted Ashby board URL;
    for example, ``Acme`` for ``https://jobs.ashbyhq.com/Acme``.
    """
    url = ASHBY_JOB_BOARD_URL.format(board_name=board_name)
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    return [_normalize_job(job) for job in response.json().get("jobs", [])]


def _normalize_job(job):
    """Adapt an Ashby posting to the shape consumed by ``analyze_jobs``."""
    location = job.get("location") or ""
    if isinstance(location, dict):
        location = location.get("name", "")

    normalized_job = {
        "id": job["id"],
        "title": job.get("title", ""),
        "location": {"name": location},
        "absolute_url": job.get("jobUrl") or job.get("applyUrl", ""),
        # Ashby's public board feed includes the description, unlike the
        # Greenhouse list endpoint, so no per-job request is needed.
        "content": job.get("descriptionHtml", ""),
    }
    if job.get("publishedAt"):
        normalized_job["posted_at"] = job["publishedAt"]
    return normalized_job
