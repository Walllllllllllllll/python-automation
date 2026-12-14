# Python Automation Studio

Fixed-price Python automation for small teams: data extraction, spreadsheet
reports, API syncs, and small internal tools. Delivered with tests and a short
README.

## Services

- **Data extraction** — public directories, product pages, and reports into
  clean CSV/JSON, with pagination and polite rate limits.
- **Spreadsheet automation** — clean CSV/Excel exports, reconcile records, and
  generate recurring summaries.
- **API integrations** — sync records between services, handle pagination and
  conflicts, and run on a schedule.
- **Small internal tools** — CLI tools or lightweight dashboards for repetitive
  workflows.

## Pricing

- $150 — one-off script, 2–3 days.
- $300 — small pipeline with validation and tests, 3–5 days.
- $500 — integration + scheduled runs + docs, 5–7 days.

Fixed price agreed before work starts. One revision round included.

## Samples

All samples use the Python standard library only.

- `samples/csv_report.py` — clean a sales CSV, group by month/region, write a
  summary CSV.
- `samples/scrape_quotes.py` — parse a public quote site into CSV; the parser is
  separated from the network call so it can be tested with a local fixture.
- `samples/api_sync.py` — reconcile two JSON feeds by ID and report conflicts.

## Run

```bash
python3 -m unittest discover -s tests -v
python3 samples/csv_report.py
python3 samples/scrape_quotes.py   # requires network access
python3 samples/api_sync.py
```

## Contact

Open an inquiry issue:
<https://github.com/Walllllllllllllll/python-automation/issues/new?title=Project%20inquiry>

Include the input format, the output you need, and your deadline.
