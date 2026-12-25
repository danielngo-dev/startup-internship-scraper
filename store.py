"""Load and save data/jobs.json, and work out which jobs are new."""

import json
import os
from pathlib import Path


def load(path):
    """Read the saved jobs. A damaged file is an error, so we never overwrite it."""
    path = Path(path)
    if not path.exists():
        return []
    jobs = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(jobs, list):
        raise ValueError(f"{path} should contain a list of jobs")
    return jobs


def save(path, jobs):
    """Write the jobs. Returns True if the file changed."""
    path = Path(path)
    text = json.dumps(jobs, indent=2, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    # Write a second file, then swap it in, so a crash cannot leave half a file.
    temporary = path.with_suffix(".tmp")
    temporary.write_text(text, encoding="utf-8")
    os.replace(temporary, path)
    return True


def merge(existing, matches, boards, now):
    """Combine saved jobs with this run's matches. Returns (all jobs, new jobs).

    boards maps each board that loaded, like "greenhouse:stripe", to the ids of
    every job on it. A board that failed is missing from it, so its jobs are left alone.
    """
    jobs = {}
    for job in existing:
        board = job["id"].rsplit(":", 1)[0]
        is_open = job["id"] in boards[board] if board in boards else job["open"]
        jobs[job["id"]] = {**job, "open": is_open}

    new = []
    for match in matches:
        known = jobs.get(match["id"])
        first_seen = known["first_seen"] if known else now
        jobs[match["id"]] = {**match, "first_seen": first_seen, "open": True}
        if not known:
            new.append(jobs[match["id"]])

    # Newest first. Sorting by id first keeps the order the same on every run.
    ordered = sorted(jobs.values(), key=lambda job: job["id"])
    ordered.sort(key=lambda job: job["first_seen"], reverse=True)
    return ordered, new
