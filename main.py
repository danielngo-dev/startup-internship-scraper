"""Check every company's job board once and save new matching internships."""

import csv
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import boards
import filters
import store

FOLDER = Path(__file__).parent
COMPANIES = FOLDER / "companies.csv"
JOBS = FOLDER / "data" / "jobs.json"


def read_companies(path=COMPANIES):
    with open(path, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def run(companies, path, now, fetch=boards.fetch_jobs, wait=1):
    """Check each board once. Returns False if not a single board loaded."""
    existing = store.load(path)
    matches, loaded = [], {}
    for number, company in enumerate(companies, start=1):
        if number > 1:
            time.sleep(wait)
        progress = f"[{number}/{len(companies)}]"
        board = f"{company['board_type']}:{company['board_name']}"
        try:
            jobs = fetch(company["board_type"], company["board_name"])
        except Exception as error:  # whatever went wrong, one bad board must not stop the rest
            print(f"{progress} SKIPPED  {company['company']}: {type(error).__name__}: {error}")
            continue
        loaded[board] = {job["id"] for job in jobs}
        already_matched = len(matches)
        for job in jobs:
            details, _ = filters.check(job)
            if not details:
                continue
            matches.append({
                "id": job["id"],
                "company": company["company"],
                "industry": company["industry"],
                "title": job["title"],
                "role_type": details["role_type"],
                "location": "; ".join(job["locations"]),
                "url": job["url"],
                "first_seen": now,
                "year_stated": details["year_stated"],
                "open": True,
                "source": job["source"],
            })

        print(f"{progress} {company['company']}: {len(jobs)} jobs, {len(matches) - already_matched} match", flush=True)

    all_jobs, new = store.merge(existing, matches, loaded, now)
    changed = store.save(path, all_jobs)
    for job in new:
        print(f"NEW  {job['company']}: {job['title']} | {job['location']}")
    print(f"{len(loaded)} of {len(companies)} boards loaded.")
    print(f"{len(new)} new, {len(all_jobs)} saved in total. File {'updated' if changed else 'unchanged'}.")
    return bool(loaded)


if __name__ == "__main__":
    utc_now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if not run(read_companies(), JOBS, utc_now):
        sys.exit("No board loaded. Is the internet connection working?")
