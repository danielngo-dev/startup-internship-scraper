"""Download a public job board and give every job the same shape."""

import html
import json
import re
import urllib.request

URLS = {
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{}/jobs?content=true",
    "lever": "https://api.lever.co/v0/postings/{}?mode=json",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{}",
}

# Lever gives a country as a two-letter code. Names are clearer: "DE" could also mean Delaware.
COUNTRIES = {
    "US": "United States", "CA": "Canada", "MX": "Mexico", "BR": "Brazil", "GB": "United Kingdom",
    "IE": "Ireland", "FR": "France", "DE": "Germany", "ES": "Spain", "PT": "Portugal", "IT": "Italy",
    "NL": "Netherlands", "BE": "Belgium", "CH": "Switzerland", "AT": "Austria", "SE": "Sweden",
    "NO": "Norway", "DK": "Denmark", "FI": "Finland", "PL": "Poland", "RO": "Romania", "RS": "Serbia",
    "UA": "Ukraine", "IL": "Israel", "AE": "United Arab Emirates", "QA": "Qatar", "IN": "India",
    "CN": "China", "HK": "Hong Kong", "TW": "Taiwan", "JP": "Japan", "KR": "South Korea",
    "SG": "Singapore", "AU": "Australia", "NZ": "New Zealand", "AR": "Argentina", "CO": "Colombia",
    "CL": "Chile", "PE": "Peru", "CR": "Costa Rica", "UY": "Uruguay", "LU": "Luxembourg", "IS": "Iceland",
    "EE": "Estonia", "LV": "Latvia", "LT": "Lithuania", "CZ": "Czechia", "HU": "Hungary", "BG": "Bulgaria",
    "GR": "Greece", "HR": "Croatia", "SI": "Slovenia", "SK": "Slovakia", "TR": "Turkey", "SA": "Saudi Arabia",
    "EG": "Egypt", "NG": "Nigeria", "KE": "Kenya", "ZA": "South Africa", "PK": "Pakistan", "BD": "Bangladesh",
    "LK": "Sri Lanka", "MY": "Malaysia", "ID": "Indonesia", "TH": "Thailand", "VN": "Vietnam", "PH": "Philippines",
}


def html_to_text(source):
    """Turn HTML into plain text, with each paragraph, bullet or table row on its own line."""
    text = re.sub(r"</?(p|div|li|ul|ol|br|hr|h[1-6]|table|tr)\b[^>]*>", "\n", source, flags=re.I)
    text = re.sub(r"</?(td|th)\b[^>]*>", " ", text, flags=re.I)  # keeps "Term" and "Summer 2027" on one line
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    lines = (" ".join(line.split()) for line in text.split("\n"))
    return "\n".join(line for line in lines if line)


def with_country(place, country):
    """Add the country to a location, unless it is already there."""
    if not country or country.lower() in (place or "").lower():
        return place
    return f"{place}, {country}" if place else country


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


def parse_lever(reply):
    for job in reply:
        details = job.get("categories") or {}
        locations = details.get("allLocations") or [details.get("location")]
        if len(locations) == 1:  # Lever's country describes only the main location
            locations = [with_country(locations[0], COUNTRIES.get(job.get("country")))]
        description = [job.get("descriptionPlain")]
        for section in job.get("lists") or []:
            description += [section.get("text"), html_to_text(section.get("content") or "")]
        description.append(job.get("additionalPlain"))
        yield {
            "id": job["id"],
            "title": job["text"],
            "locations": locations,
            "url": job["hostedUrl"],
            "description": "\n".join(part for part in description if part),
            "employment_type": details.get("commitment") or "",
        }


def parse_ashby(reply):
    for job in reply["jobs"]:
        if job.get("isListed") is False:
            continue
        locations = []
        for place in [job, *(job.get("secondaryLocations") or [])]:
            address = (place.get("address") or {}).get("postalAddress") or {}
            locations.append(with_country(place.get("location"), address.get("addressCountry")))
        yield {
            "id": job["id"],
            "title": job["title"],
            "locations": locations,
            "url": job["jobUrl"],
            "description": html_to_text(job.get("descriptionHtml") or ""),
            "employment_type": job.get("employmentType") or "",
        }


PARSERS = {"greenhouse": parse_greenhouse, "lever": parse_lever, "ashby": parse_ashby}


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
