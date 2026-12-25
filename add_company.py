"""Check that a job board loads, then add the company to companies.csv.

Example: python3 add_company.py "Stripe" fintech greenhouse stripe
"""

import csv
import sys

import boards
import main


def add(company, industry, board_type, board_name, path=main.COMPANIES, fetch=boards.fetch_jobs):
    """Add one company and return its number of jobs. Raises ValueError if it should not be added."""
    if board_type not in boards.URLS:
        raise ValueError(f"The board type must be one of: {', '.join(boards.URLS)}")
    for row in main.read_companies(path):
        same_board = (row["board_type"], row["board_name"].lower()) == (board_type, board_name.lower())
        if same_board or row["company"].lower() == company.lower():
            raise ValueError(f"{row['company']} is already in the list")
    jobs = fetch(board_type, board_name)
    if not jobs:
        raise ValueError("The board loads but has no jobs, so its name may be wrong")
    with open(path, "a", newline="", encoding="utf-8") as file:
        csv.writer(file, lineterminator="\n").writerow([company, industry, board_type, board_name])
    return len(jobs)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    try:
        count = add(*sys.argv[1:])
    except Exception as error:
        sys.exit(f"Not added: {error}")
    print(f"Added {sys.argv[1]} ({count} jobs on its board).")
