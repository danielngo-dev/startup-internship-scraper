# Internship Finder

Finds US **summer 2027** internships in software, AI, data and quant for a bachelor's student graduating in **May or June 2028**.

It reads the public job boards of the 60 companies in [companies.csv](companies.csv), keeps the internships that fit, and saves them to [data/jobs.json](data/jobs.json). It only finds jobs. It never applies to anything.

## How it works

1. `main.py` goes through `companies.csv` one company at a time and downloads each board.
2. `boards.py` reads the three kinds of board it knows (Greenhouse, Lever and Ashby) and gives every job the same shape: title, locations, link, plain-text description and job type.
3. `filters.py` checks each job in this order and stops at the first reason to drop it:
   - **Internship:** the title or the board's job type says intern, internship or co-op.
   - **Role:** the title is a software, AI, data or quant role.
   - **Year:** the title and description do not point to another year or season.
   - **Location:** at least one place is in the US, or the location is unclear.
   - **Degree:** it does not require a master's or PhD, and is not for high school students.
   - **Graduation date:** any dates given include May or June 2028.
4. `store.py` compares the matches with the saved file, marks what is new and what has closed, and saves the result.

When a posting is unclear, the filter keeps it.

If one board fails to load, it is skipped and its saved jobs are left alone.

### What is saved

Each job in `data/jobs.json` has its company, industry, title, role type, location and link, plus:

- `first_seen`: when this tool first saw the job, in UTC. It never changes.
- `year_stated`: `2027`, or `year not stated` if the posting does not say.
- `open`: turns `false` when the job is no longer on the company's board.

New jobs are listed first.

## Run it

You need Python 3.12 or newer. There is nothing to install.

```bash
python3 main.py
```

It takes more than a minute, because it waits one second between boards. It prints one line per company, then the new jobs.

The [GitHub workflow](.github/workflows/find-internships.yml) does the same every hour. It runs the tests first, then commits `data/jobs.json` if it changed. You can also start it by hand from the Actions page.

### Add a company

Find the company's job board. The address shows the type and name: `jobs.ashbyhq.com/acme` is `ashby` and `acme`. Then run:

```bash
python3 add_company.py "Acme" robotics ashby acme
```

It adds the company only if the board loads, has jobs and is not already listed.

### Change the year

The target year and graduation months are `YEAR` and `GRADUATION` at the top of `filters.py`. Many tests use 2027 and 2028 dates, so they need updating too.

## Run the tests

```bash
python3 -m venv .venv
.venv/bin/python -m pip install pytest==9.2.0
.venv/bin/python -m pytest -q
```

The tests use made-up jobs and do not contact any job board.

## Known limits

- **Only three kinds of board.** Companies that do not use Greenhouse, Lever or Ashby cannot be added.
- **The filter follows word rules, so odd wording can fool it.** Always read the posting before you apply. Two examples it gets wrong:
  - The location field says only "In-Office" and the description says "Lisbon, PT". The filter checks the location field and the title for places, not the description, so it keeps the job.
  - The description asks for "A PhD student in computer science". The filter looks for a word such as "pursuing", "enrolled" or "required" near the degree, so it keeps the job.
- **Many postings give no year.** They are kept and marked `year not stated`, so some may not be for summer 2027.
- **Greenhouse jobs need "intern" or "co-op" in the title,** because the tool gets no job type from that board.
- **Saved jobs are not removed.** If a posting changes and no longer fits, it stays in the file. It is marked closed only when it leaves the board.
- **A board that keeps failing goes stale.** Its saved jobs stay marked open, so look for `SKIPPED` in the output now and then.
- **`first_seen` is not the posting date.** The company may have posted the job earlier.
- **It does not check** application deadlines, visa or citizenship rules, GPA or required experience.
