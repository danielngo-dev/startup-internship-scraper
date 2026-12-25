"""Download a public job board and give every job the same shape."""

import html
import json
import re
import urllib.request

URLS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true",
}


def html_to_text(source):
    """Turn HTML into plain text, with each paragraph or bullet on its own line."""
    text = re.sub(r"</?(p|div|li|ul|ol|br|h[1-6]|tr)\b[^>]*>", "\n", source, flags=re.I)
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    lines = (" ".join(line.split()) for line in text.split("\n"))
    return "\n".join(line for line in lines if line)


def parse_greenhouse(reply):
    for job in reply["jobs"]:
        yield {
            "id": job["id"],
            "title": job["title"],
            "locations": [(job.get("location") or {}).get("name")],
            "url": job["absolute_url"],
            # Greenhouse sends its HTML escaped (&lt;p&gt;), so unescape it first.
            "description": html_to_text(html.unescape(job.get("content") or "")),
            "employment_type": "",
        }


PARSERS = {"greenhouse": parse_greenhouse}


def parse(board_type, board_name, reply):
    """Turn a board's reply into a list of jobs that all have the same keys."""
    jobs = []
    for job in PARSERS[board_type](reply):
        job["id"] = f"{board_type}:{board_name}:{job['id']}"
        job["title"] = " ".join(job["title"].split())
        job["locations"] = [place.strip() for place in job["locations"] if place and place.strip()]
        job["source"] = board_type
        jobs.append(job)
    return jobs


def fetch_jobs(board_type, board_name):
    """Download one board. Raises an error if it does not load."""
    request = urllib.request.Request(
        URLS[board_type].format(board_name), headers={"User-Agent": "internship-finder"}
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return parse(board_type, board_name, json.load(response))
