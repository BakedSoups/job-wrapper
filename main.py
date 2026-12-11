import json

from ashby_api import get_jobs as get_ashby_jobs
from greenhouse_api import get_job as get_greenhouse_job
from greenhouse_api import get_jobs as get_greenhouse_jobs
from html_parser import html_to_text
from job_analysis import (
    build_seniority_summary,
    get_experience_matches,
    get_keywords,
    get_seniority_assessment,
    matches_location,
    score_job,
)


# "greenhouse" uses a Greenhouse board token; "ashby" uses the final component
# of its hosted board URL (for example, `Acme` from jobs.ashbyhq.com/Acme).
JOB_SOURCE = "greenhouse"
COMPANY_TOKEN = "figma"
# Keep roles that are available in any of these cities. Multi-city listings are
# retained and their complete location string is preserved in the output.
LOCATION_FILTER = ("san_francisco", "oakland", "new_york", "boston")

JOB_SOURCES = {
    "greenhouse": (get_greenhouse_jobs, get_greenhouse_job),
    "ashby": (get_ashby_jobs, None),
}


def analyze_jobs(company_token, location_keyword=None, source=JOB_SOURCE):
    analyzed_jobs = []
    try:
        get_jobs, get_job = JOB_SOURCES[source]
    except KeyError as error:
        available_sources = ", ".join(JOB_SOURCES)
        raise ValueError(
            f"Unknown job source: {source}. Choose one of: {available_sources}"
        ) from error

    jobs = get_jobs(company_token)
    job_titles = [job["title"] for job in jobs]

    for job in jobs:
        if (
            location_keyword
            and not matches_location(job["location"]["name"], location_keyword)
        ):
            continue

        description_html = job.get("content")
        if description_html is None and get_job:
            description_html = get_job(company_token, job["id"]).get("content", "")
        description = html_to_text(description_html or "")
        # Use title signals first, then description evidence for ambiguous titles.
        engineering_relevance_score = score_job(job["title"], description)
        seniority = get_seniority_assessment(
            job["title"], description, job_titles
        )
        

        analyzed_job = {
            "id": job["id"],
            "title": job["title"],
            "location": job["location"]["name"],
            "url": job["absolute_url"],
            "engineering_relevance_score": engineering_relevance_score,
            "seniority": seniority,
            "experience_matches": get_experience_matches(description),
            "keywords": get_keywords(description),
        }
        analyzed_jobs.append(analyzed_job)

    return analyzed_jobs


def main():
    analyzed_jobs = analyze_jobs(COMPANY_TOKEN, LOCATION_FILTER, JOB_SOURCE)

    analysis = {
        "company": COMPANY_TOKEN,
        "source": JOB_SOURCE,
        "total_matching_jobs": len(analyzed_jobs),
        **build_seniority_summary(analyzed_jobs),
        "jobs": analyzed_jobs,
    }

    with open("job_analysis.json", "w") as file:
        json.dump(analysis, file, indent=4)

    print(json.dumps(analysis, indent=4))


if __name__ == "__main__":
    main()
