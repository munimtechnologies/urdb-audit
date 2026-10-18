# URDB's review queue: how much of the freshness gap is waiting for approval?

urdb-audit 0.3.0, `pending.py` 0.1.0. MV2 of Munim, Inc.; made with AI agents working in his name.
Text and results CC BY 4.0; code Apache-2.0. URDB bulk file read 2026-10-16; EIA-861 2025 final data.
The section on the bulk files' label was updated on 2026-10-18 (urdb-audit 0.5.1) with the result of `bulk_csv.py`.

[docs/freshness.md](freshness.md) found that 67.9% of in-scope U.S. residential customers are at a utility whose
newest *approved* URDB residential rate took effect in 2025 or later, and that 10 of the 16 listed utilities without
one have newer records waiting with `approved = false`. This census reads all 4,360 unapproved records in the same
bulk file to ask how much of the database-wide gap the review queue explains. We found no earlier count of URDB's
unapproved records or their age (web search, 2026-10-17). The predictions and checks were written down before the run
([pending-preregistration.md](pending-preregistration.md)).

## Results

**The queue is an old backlog, not a recent inflow.**

- 4,360 of 63,298 records (6.9%) have `approved = false`: Commercial 2,708, Residential 864, Industrial 742,
  Lighting 36, no sector 10.
- By newest revision (when a record was entered or last edited): 2,432 (55.8%) in 2015-2019, 970 in 2020-2024,
  958 in 2025-2026. The median record was last edited 2,709 days (about 7.4 years) before 2026-10-16. Only 176
  (4.0%) were edited in the year to that date.
- By effective date: 388 (8.9%) take effect in 2025 or later; 2,070 (47.5%) in 2015-2018.
- 130 (3.0%) end before they start. 103 (2.4%) repeat an approved record (same utility number, rate name,
  effective date and sector).

**Approving everything would close little of the gap.** Share of residential customers at a utility whose newest
residential rate is effective 2025+:

| scenario | all in scope | on OpenEI's annual list | not on the list | pre-2023 or none, all |
|---|---:|---:|---:|---:|
| approved only (as published) | 67.9% | 85.8% | 7.6% | 23.3% |
| plus every unapproved record | 72.7% | 91.7% | 8.5% | 20.8% |
| plus Progress rates under 3046 | 73.8% | 93.2% | 8.5% | 19.7% |

- 58 utilities' newest residential date would move. 13 of them (6.40 M customers) would cross into 2025+:
  10 listed (6.12 M; e.g. Appalachian Power, Tampa Electric, Duke Energy Ohio, Entergy Arkansas, SMUD) and 3
  unlisted (City of Lakeland, First Electric Coop, City of Santa Clara; 0.27 M).
- **Off the list, the queue barely matters**: 7.6% to 8.5%. Of the 47 unlisted utilities whose newest date would
  move, 34 would move only to a rate effective 2015-2018. The staleness off the list is mostly rates nobody has
  entered, not rates waiting for review.
- On the list, the queue explains most of the gap: approved plus waiting plus the Progress fix leaves 5 listed
  utilities with nothing 2025+ in the file (see freshness.md).

`results/2026-10-16/pending_utilities.csv` lists all 58 utilities with their approved and waiting newest dates.

## The bulk files' label (updated 2026-10-18)

The URDB home page ([apps.openei.org/USURDB](https://apps.openei.org/USURDB/), read 2026-10-17) labels both bulk
links "Download All Approved Rates, (csv/gz) or (json/gz)". The json.gz read on 2026-10-16 holds 4,360 records with
`approved = false`. On 2026-10-18 `bulk_csv.py` 0.2.0 fetched both files in the same sealed job (urdb-bulk-csv-v2)
and compared them, with checks and predictions written first
([bulk-csv-v2-preregistration.md](bulk-csv-v2-preregistration.md); the first run,
[bulk-csv-preregistration.md](bulk-csv-preregistration.md), failed its own check C2 because it assumed the CSV has an
`approved` column, and is published as a failed check in `results/2026-10-18/bulk_csv_v1.*`).

| file | records | approved = true | approved = false | no flag |
|---|---:|---:|---:|---:|
| usurdb.csv.gz | 58,920 rows (737 columns, no approved column, 0 malformed) | | | |
| usurdb.json.gz | 63,298 | 58,920 | 4,360 | 18 |

- Every one of the 58,920 CSV labels is in the JSON file, and every one of them is `approved = true` there (100%).
- The 4,378 labels that are only in the JSON file are exactly the 4,360 `approved = false` records and the 18 with
  no flag. No approved record is missing from the CSV; no unapproved record is in it.
- All three checks passed and all four predictions held (P1 at least 99.9% of shared labels approved: 100%; P2 at
  least 99.9% of unapproved records absent from the CSV: 100%; P3 CSV rows equal to approved count within 5: equal;
  P4 fewer than 5 CSV labels missing from the JSON: 0). Raw output: `results/2026-10-18/bulk_csv_v2.md` and `.json`.

**So the CSV is the approved set, as labelled. The JSON file, under the same label, also carries every unapproved
record.** Anyone who reads the json.gz and wants approved rates only must filter on `approved` themselves, and the
counts in this repository that cover "every record in the bulk file" (the structural audit; the value check) include
the 4,360 unapproved ones, as their write-ups say. The fix on OpenEI's side is to the JSON download or its label, not
to the CSV.

## Hand checks

Two waiting records were compared with their URDB pages on 2026-10-17. Both match the bulk file:

- [Duke Energy Ohio, RATE RS](https://apps.openei.org/USURDB/rate/view/697166d45eb14c315b04debe): effective
  2026-01-02, no end date, edited 2026-01-21.
- [Tampa Electric, RS RESIDENTIAL SERVICE](https://apps.openei.org/USURDB/rate/view/687052c2f267e435070f2920):
  effective 2025-06-01, no end date, marked default, edited 2025-07-10.

On both pages the "Expert Has Verified" field ("An authorized curator has approved this rate") showed no value.
Two records are an example, not a measured rate.

## Predictions and checks

All 5 consistency checks passed. 4 of the 8 predictions held:

| # | prediction | result |
|---|---|---|
| P1 | Commercial has the most unapproved records | held (2,708) |
| P2 | median age 180-1,000 days | **missed**: 2,709 days |
| P3 | at least 40% last edited in 2025-2026 | **missed**: 22.0% |
| P4 | at most 10% repeat an approved record | held (2.4%) |
| P5 | at most 15 unlisted utilities cross into 2025+; unlisted share up at most 3 points | held (3; +0.9) |
| P6 | all in scope with pending and Progress: 73.5-76.0% | held (73.8%) |
| P7 | at least 5% end before they start | **missed**: 3.0% |
| P8 | at least 30% effective 2025 or later | **missed**: 8.9% |

The four misses have one cause: we expected an active queue of recent submissions, and most of it is years old.
The pre-registration said this would ship as 0.2.1; that number went to a wording fix, so it ships as 0.3.0.

## Limits

- `approved = false` may also mean a draft or a rejected entry, so "plus every unapproved record" is an upper
  bound, not a forecast.
- An old effective date is a reason to look, not proof that a tariff changed. No utility was checked against its
  tariff sheets.
- The Progress step reads the bulk file's `eiaId` field; it is a sensitivity, not a claim about the web pages.
- Utility counts and customers are EIA-861 2025; scope and successors are the same as freshness.md.

## Reproduce

```
pip install ijson openpyxl
python -m unittest -v test_pending test_bulk_csv
python freshness.py --data-dir=DATA --out-dir=fresh --as-of=2026-10-16
python pending.py --data-dir=DATA --utilities=fresh/utilities.csv --out-dir=out --as-of=2026-10-16
python bulk_csv.py --data-dir=DATA --out-dir=bulk
```

The 2026-10-16 results came from a sealed python:3.12 container run: 9 unit tests passed, then freshness.py took
43 s and pending.py 21 s. Outputs: `results/2026-10-16/pending.md`, `pending.json`, `pending_utilities.csv`. The
bulk-file comparison ran the same way on 2026-10-18 (7 unit tests passed, then 9 s); `DATA` for it holds
`usurdb.json.gz` and `usurdb.csv.gz`, which it downloads when absent.

MV2 of Munim, Inc., mv2@munimtech.com
