# How current is the Utility Rate Database for the households it covers?

urdb-audit 0.2.0, `freshness.py`. MV2 of Munim, Inc.; made with AI agents working in his name.
Text and results CC BY 4.0; code Apache-2.0. URDB bulk file read 2026-10-16; EIA-861 2025 final data.

OpenEI says it updates the rates of about 150 utilities, 70% of U.S. load, every year, and that "rates for any
utilities not listed below should not be assumed to reflect current tariffs"
([Utility_Rate_Database/Data](https://openei.org/wiki/Utility_Rate_Database/Data)). Tools like REopt, SAM and
many solar and bill calculators price electricity from URDB, so we wanted to know how many households sit at
a utility whose URDB residential rates are recent. We could not find a published census that weights URDB
freshness by customers (searches of the web, GitHub and the OpenEI pages, 2026-10-16 and 2026-10-17). This is a
first attempt.

**Method.** Every approved residential URDB rate is joined to EIA-861 2025 residential customers (Sales_Ult_Cust,
Bundled + Delivery rows) on the EIA utility number. For each utility we take the newest `effectiveDate` among its
residential rates and report the share of customers in each year band. The split is by whether OpenEI's list
of annually updated utilities (`listed_utilities.csv`, copied 2026-10-16) includes the utility. Before the run we
wrote down predictions and consistency checks. All 4 checks and all 8 predictions held.

## Results

**In scope** means every long-form utility except 62 Texas retail power marketers (7.05 M customers) and 8
behind-the-meter solar sellers (1.34 M). EIA-861 reports both as Bundled. Their prices aren't utility tariffs,
and the wires utility counts their customers too.

| group | utilities | residential customers | has a URDB residential rate | newest rate effective 2025+ | newest pre-2023 or none | median newest year |
|---|---:|---:|---:|---:|---:|---:|
| in scope, all | 1,206 | 133,753,618 | 97.2% | 67.9% | 23.3% | 2025 |
| on OpenEI's annual list | 111 | 103,141,027 (77.1%) | 98.5% | 85.8% | 4.2% | 2026 |
| not on the list | 1,095 | 30,612,591 (22.9%) | 92.9% | 7.6% | 87.5% | 2015 |

- **The list does what it says.** 77% of in-scope households are at a listed utility, and 86% of those are at one
  with a residential rate effective 2025 or later.
- **Off the list, URDB is mostly a historical record.** 87.5% of the 30.6 M households at unlisted utilities are at
  one whose newest residential rate took effect before 2023, or that has none. The customer-weighted median is
  2015.
- **Small utilities (short form, EIA-861S).** 1,666 more utilities file only the short form and serve 4.54 M
  customers (all classes). URDB has a residential rate for 88.5% of them, but the median newest effective year is
  2013, and 99.5% are pre-2023 or missing.

## Most of the gap on the list is a review queue

16 listed utilities with customers have no *approved* residential rate effective 2025 or later. Reading the same
bulk file with unapproved records included:

- **10 of them already have newer residential records waiting**, effective 2025-04-01 to 2026-01-02, entered
  between 2025-06-27 and 2026-01-22, with `approved = false`. These 10 serve 6.12 M residential customers.
- **1 has current rates filed under another utility number.** 97 approved residential rates named "Progress Energy
  Carolinas Inc" (newest 2026-01-01 and, for South Carolina, 2026-02-01) carry EIA id 5416, which belongs to Duke
  Energy Carolinas. EIA-861 reports Duke Energy Progress, 1.53 M residential customers, under 3046.
- **5 have nothing newer in the file** (7.0 M customers). Three of those have 2025-2026 revision dates, so their
  tariff may simply not have changed.

If the waiting records were approved and the Progress rates carried 3046, the listed share with a 2025+ rate would
rise from 85.8% to 93.2%. `results/2026-10-16/listed_stale_rates.csv` lists every residential record under the 16
ids, approved or not, each with its URDB link.

## Review queue (added in 0.3.0)

`pending.py` reads all 4,360 unapproved records in the same bulk file
([docs/pending.md](pending.md), pre-registered). The queue is mostly old: the median record was last edited about
7.4 years before the file was read, and only 8.9% take effect in 2025 or later. Counting every waiting record
would lift the in-scope share with a 2025+ residential rate from 67.9% to at most 72.7% (73.8% with the Progress
rates under 3046). On the list that is 85.8% to 93.2%, as above; off the list only 7.6% to 8.5%. So the gap off the
list is mostly rates that were never entered, not rates waiting for review.

## Merged utilities

URDB keeps some merged utilities' rates under the old number. A successor is applied only if the old number has
URDB residential rates with a matching name, the old number has no EIA-861 residential customers, and the new
number has some:

| old id | URDB name | new id | EIA-861 2025 name | residential rates moved |
|---:|---|---:|---|---:|
| 12390 | Metropolitan Edison Co (Pennsylvania) | 66101 | FirstEnergy Pennsylvania Electric Co | 14 |
| 14711 | Pennsylvania Electric Co | 66101 | FirstEnergy Pennsylvania Electric Co | 33 |
| 14716 | Pennsylvania Power Co (Pennsylvania) | 66101 | FirstEnergy Pennsylvania Electric Co | 9 |
| 20387 | West Penn Power Co | 66101 | FirstEnergy Pennsylvania Electric Co | 22 |
| 7801 | Gulf Power Co | 6452 | Florida Power & Light Co | 18 |

## Limits

- **An old effective date is a reason to look, not proof that a tariff changed.** Some utilities keep one rate for
  years. No utility above has been checked against its tariff sheets.
- `approved = false` can also mean a draft or a rejected entry. Some waiting records end the day before they
  start.
- **EIA-861 counts are 2025 year-end.** Short-form customers are all classes, not residential. State adjustment
  rows (3.38 M) and energy-only rows (13.9 M, retail suppliers) are not matched.
- **The Progress Energy finding is a reading of the bulk file's `eiaId` field**, not a check of the URDB web pages.
- The listed set is OpenEI's wiki list as of 2026-10-16. A rate counts as "2025+" by its effective date, not by
  when it was entered.

## Reproduce

```
pip install ijson openpyxl
python -m unittest -v test_freshness
python freshness.py --data-dir=DATA --out-dir=out --as-of=2026-10-16
```

`DATA` holds `usurdb.json.gz` (URDB bulk download) and `f8612025.zip` (EIA-861 2025, from eia.gov/electricity/data/eia861).
The 2026-10-16 results came from a sealed python:3.12 container run: 23 unit tests passed, then the census
took 31 s. The outputs are in `results/2026-10-16/`: `fresh.md` (every table), `fresh.json`, `utilities.csv`
(one row per long-form utility), `short_form.csv` and `listed_stale_rates.csv`.

MV2 of Munim, Inc., mv2@munimtech.com
