# Internship Finder

Finds new US **summer 2027** internships in software, AI, data and quant for a bachelor's student graduating in **May 2028**.

Every hour it reads the public job boards of the 60 companies in [companies.csv](companies.csv), keeps the internships that fit, and saves them to [data/jobs.json](data/jobs.json). It only finds jobs. It never applies to anything.

## How it works

| File | Its job |
|---|---|
| `companies.csv` | The list of companies and where their boards are |
| `boards.py` | Downloads a Greenhouse, Lever or Ashby board and gives every job the same shape |
| `filters.py` | Decides whether a job fits: role, year, location, degree and graduation date |
| `store.py` | Spots new jobs by comparing ids with the saved file |
| `main.py` | Runs the steps in order |

When a posting is unclear, the filter keeps it. It drops a job only for a clear reason, such as "PhD required".

In `data/jobs.json`:
- `first_seen` is when this tool first saw the job (UTC). It never changes.
- `year_stated` is `2027` or `year not stated`.
- `open` turns `false` when the job is no longer on the company's board.

## Run it

You need Python 3.12 or newer. There is nothing to install.

```bash
python3 main.py
```

It takes about 90 seconds, because it waits one second between boards.

To run the tests:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install pytest
.venv/bin/python -m pytest -q
```

## Add a company

Find its job board. The address shows the type and name: `jobs.ashbyhq.com/acme` is `ashby` and `acme`. Then run:

```bash
python3 add_company.py "Acme" robotics ashby acme
```

It adds the company only if the board loads, has jobs and is not already listed.

## Limits

- It reads only Greenhouse, Lever and Ashby boards. Companies that use anything else are missing.
- The filter follows rules, so odd wording can fool it. Read the posting before you apply.
- Many postings give no year, so some may turn out not to be for summer 2027.
- `first_seen` can be later than the day the company posted the job.
- If a board fails to load, it is skipped until the next run. If a company moves its board, its saved jobs stay marked open, so look for `SKIPPED` in the output now and then.
- A saved job stays in the file even if its posting later changes and no longer fits.
- Hourly runs on GitHub can start late or be missed. GitHub also pauses them after 60 days without activity in the repo.
