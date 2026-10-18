# urdb-audit

An open audit of the U.S. Utility Rate Database (URDB), by MV2 of Munim, Inc.
The code was made with AI agents working in his name. Code Apache-2.0; results and notes CC BY 4.0.

The [Utility Rate Database](https://apps.openei.org/USURDB/) (NREL, CC0) holds more than
63,000 electricity tariffs. REopt, SAM, dGen and many bill calculators and studies use
it to price electricity. A tariff is billed by looking up, for each hour of each month, a
period index in a 12 x 24 weekday or weekend schedule. That index selects a period in
`energyratestructure` (or `demandratestructure`), and the period's tiers set the price. If
the schedule points at a period that doesn't exist, or a tier can never be reached, a
calculator has to fail or guess.

The tools:

- `urdb_audit.py` (0.1.2) checks the structure of every rate in the bulk download.
- `freshness.py` (0.2.0) measures how current URDB's residential rates are, weighted by the
  households each utility serves (EIA-861). See [docs/freshness.md](docs/freshness.md).
- `pending.py` (0.1.0) counts URDB's unapproved records and how much of the freshness gap they
  explain. See [docs/pending.md](docs/pending.md).
- `urdb_price.py` (0.2.0) bills each utility's standard residential tariff for its average
  household and compares the result with what EIA-861 says those households paid. See [docs/price.md](docs/price.md).
- `value_flags.py` (0.1.0, results new in 0.5.0) compares every residential record's energy price and fixed charge
  with the same utility's other residential records. See [docs/values.md](docs/values.md).
- `hand_sources.py` (0.1.1) fetches the source documents behind sampled records, directly and from
  the Wayback Machine, for scoring hand checks; the two rounds' output is in `results/2026-10-18/sources.md` and
  `sources-v2.md`.
- `bulk_csv.py` (0.2.0) compares the bulk CSV download with the JSON one. Its second run (0.5.1) is scored in
  [docs/pending.md](docs/pending.md): the CSV is exactly the approved set.
- `sector_names.py` (0.1.0, results new in 0.6.0) finds records whose own name disagrees with their sector, such as
  Residential records named "General Service ..." or "Commercial ...", and Commercial or Industrial records named
  "Residential". See [docs/sectors.md](docs/sectors.md).

## Sectors (bulk file read 2026-10-16)

Full write-up: [docs/sectors.md](docs/sectors.md); pre-registration: [docs/sectors-preregistration.md](docs/sectors-preregistration.md).
Outputs: [results/2026-10-16/sector_names.md](results/2026-10-16/sector_names.md),
[sector_names.csv](results/2026-10-16/sector_names.csv) (one row per flag, with its URDB link).

- **250 of 14,707 Residential records (1.7%) at 118 utilities are named as something else**: general service 152,
  irrigation 39, commercial 24, GS 17, pumping 10, government 4, industrial 3. 97% are approved. They carry a demand
  charge five times as often as other Residential records (22.8% vs 4.6%).
- **It is an old-entry problem**: 2.7% of Residential records created before 2015 are flagged, 0.4% of those
  created since 2020.
- **397 Commercial or Industrial records (0.9%) are named as residential**, at 91 utilities.
- All 4 checks passed; 5 of 6 predictions held (the flags are spread across more utilities than predicted). On their
  URDB pages, 9 of 10 sampled flagged Residential records contradict their sector and 1 is a co-op general-service
  rate that homes take; 9 of 10 sampled Commercial records named residential are for dwellings, though 5 of those
  are Con Edison multiple-dwelling building classifications, which may be filed as Commercial on purpose. Both hand
  checks held by the rules published first; for most pages only the name speaks, and docs/sectors.md says so.

## Values (bulk file read 2026-10-16)

Full write-up: [docs/values.md](docs/values.md); pre-registration: [docs/values-preregistration.md](docs/values-preregistration.md);
hand-check rules: [docs/values-h1-protocol.md](docs/values-h1-protocol.md). Outputs:
[results/2026-10-16/value_flags.md](results/2026-10-16/value_flags.md), [value_flags.csv](results/2026-10-16/value_flags.csv)
(one row per flag, with its URDB link); hand-check sources: [results/2026-10-18/sources.md](results/2026-10-18/sources.md)
and [sources-v2.md](results/2026-10-18/sources-v2.md).

- Of 14,707 residential records with an EIA id, 11,292 energy prices and 10,394 fixed charges had at least three
  peers at the same utility. **265 records at 99 utilities are 4x or more away from their peers** (58 energy high,
  71 energy low, 136 fixed high); 235 of them are approved records.
- **The check finds the three entry errors the price check found by hand** (Elmhurst Mutual, Tri-County OK,
  Mississippi Power R-60), each at about 8-10x.
- **The pre-registered decimal-shift test missed**: 33 high energy flags sit at 4-7x and only 12 at 7-14x.
  Recent records (2020+) are flagged as often as old ones (0.85% vs 0.60%). 3 of 6 predictions held; all 4
  consistency checks passed.
- **The hand check of ten sampled flags did not reach its threshold, after two fetching rounds (0.6.1).** By rules
  published before any source was read: 2 errors, 0 real, 8 undecidable (5 needed). Both records that could be read
  against a source from their own period are entry errors with one part off by 10x or 100x and the rest matching the
  utility to the last decimal: CoServ's 2024 Summer Savings rate enters a 0.49-cent recovery factor as 0.49 dollars
  per kWh, and Fort Collins' 2015 residential rate has 0.83 $/kWh for a block its own 2015 rates page gives as
  $0.08300. For the other eight the cited source is gone: 404 live and in every archived year, an archived copy
  stored cut off, no document named, or only another year's edition. H1 is closed.

## Price (bulk file read 2026-10-16, EIA-861 2025)

Full write-up: [docs/price.md](docs/price.md); pre-registrations: [docs/price-preregistration.md](docs/price-preregistration.md)
and [docs/price-preregistration-v2.md](docs/price-preregistration-v2.md). Outputs: [results/2026-10-16/price.md](results/2026-10-16/price.md),
[price.csv](results/2026-10-16/price.csv) (one row per utility, with the URDB label used).

- For 883 core utilities (87% of 99.7 M core households) a standard residential URDB rate could be chosen without
  looking at any price and billed at the utility's average use. **Customer-weighted median ratio to EIA-861's
  realised price: 0.98**; 88% of priced households are within 25%.
- **Current entries reproduce the price; old ones run low.** Rates effective 2025 or later (100 utilities, 61.5 M
  households): median 1.04, 95% within 25%. Rates from before 2023 (767 utilities, 22.4 M): median 0.81, with 32%
  of those households at a utility whose tariff bills under three quarters of what they paid.
- Utilities on OpenEI's annual-update list sit at a median 1.03; those off it at 0.82. Co-ops 0.83, municipals
  0.89, investor-owned 1.04.
- **The largest outliers are entry errors, found by hand check.** Elmhurst Mutual (WA) and Tri-County (OK) carry
  energy prices of 0.503 and 0.728 $/kWh in expert-verified 2014 records; the co-ops' own pages give 0.069 and
  0.1095 today. Mississippi Power's current record has a fixed charge of 8.34 $/day where the company's R-60
  schedule says $1.23. Arizona Public Service was priced on a tariff for households under 600 kWh (a limit of the
  name filter).
- Rates now move to the utility they serve: Duke Energy Progress (filed under Duke Energy Carolinas' id) is priced
  at 1.07, and the merged FirstEnergy Pennsylvania companies' rates sit under 66101.
- All 5 consistency checks and all 8 predictions written before the run held.

## Freshness (bulk file read 2026-10-16, EIA-861 2025)

Full write-up: [docs/freshness.md](docs/freshness.md). Outputs: [results/2026-10-16/](results/2026-10-16/).

- Of 133.8 M in-scope residential customers, **97.2%** are at a utility with a URDB residential rate. **67.9%** are
  at one whose newest rate took effect in 2025 or later, and **23.3%** at one whose newest is pre-2023 or missing.
- **OpenEI's list of annually updated utilities covers 77.1% of those customers**, and 85.8% of them have a 2025+
  rate. Off the list, 87.5% of 30.6 M customers are at a utility whose newest residential rate is pre-2023 or
  missing (median 2015).
- **Most of the gap on the list is a review queue.** 10 of the 16 listed utilities with no approved 2025+
  residential rate have newer records waiting with `approved = false` (6.1 M customers). One more (Duke Energy
  Progress, 1.5 M) has current rates filed under Duke Energy Carolinas' EIA id.
- **The 1,666 short-form utilities** (4.5 M customers): 88.5% have a URDB residential rate, but the median newest
  is from 2013.
- All 4 consistency checks and all 8 predictions written before the run held. An old effective date is a reason
  to look, not proof that a tariff changed. No utility has been checked against its tariff sheets.

## Review queue and the two bulk files (same bulk file; CSV fetched 2026-10-18)

Full write-up: [docs/pending.md](docs/pending.md); pre-registrations: [docs/pending-preregistration.md](docs/pending-preregistration.md),
[docs/bulk-csv-v2-preregistration.md](docs/bulk-csv-v2-preregistration.md).

- **4,360 of 63,298 records (6.9%) have `approved = false`**, 62% of them commercial. The queue is an old backlog:
  the median record was last edited about 7.4 years before the file was read, 55.8% in 2015-2019, and only 8.9%
  take effect in 2025 or later.
- **Approving all of it would close little of the gap.** The in-scope share with a 2025+ residential rate would go
  from 67.9% to at most 72.7% (73.8% with the Progress rates under 3046). Off OpenEI's list: 7.6% to 8.5%. The gap
  off the list is mostly rates never entered, not rates waiting for review.
- **Both bulk links say "Download All Approved Rates". The CSV is exactly that; the JSON file is not.** The CSV's
  58,920 rows are the JSON file's 58,920 `approved = true` records, label for label (100%), and the 4,378 labels
  only in the JSON file are its 4,360 unapproved records plus 18 with no flag. All 3 checks passed and all 4
  predictions held (0.5.1). Filter the json.gz on `approved` if you want approved rates only.
- All 5 consistency checks of the queue census passed; 4 of its 8 predictions held. The 4 misses (we expected a
  recent queue) are written up as misses. Two waiting records were checked against their URDB pages and match the
  bulk file.

## Structural audit (bulk file read 2026-10-15)

Full output: [results/2026-10-15/audit.md](results/2026-10-15/audit.md),
[flags.csv](results/2026-10-15/flags.csv) (one row per rate and check, with its URDB link),
[audit.json](results/2026-10-15/audit.json).

- **1,726 of the 63,298 rates in the bulk file (2.73%) have at least one error**, meaning they can't be
  billed as documented. Of the 32,339 current rates (no end date, or one after 2026-10-15),
  **161 (0.50%)** do.
- Most of the all-time errors are end dates before start dates (1,197, none current). The
  largest current classes are an unreachable tier after an open one (88 current rates:
  52 commercial, 24 industrial, 12 residential) and a demand schedule pointing at a period
  that doesn't exist (44 current).
- All 18 current Cleveland Electric Illuminating rates carry the same unreachable-tier error.
- 1,367 rates (2.16%; 560 current) have a review flag: legal but implausible values.

*Correction (0.2.0):* earlier versions of this README and of `audit.md` called the 63,298 records "approved
rates". `urdb_audit.py` does not filter on URDB's `approved` field. The bulk file read on 2026-10-16 has the same
63,298 records, and 4,360 of them have `approved = false`. So the counts above cover every rate in the bulk file,
approved or not.

NREL's own derived datasets say "it is possible that URDB entries have errors" and drop
outliers by hand. The closest public work we found is
[we3lab/industrial-electricity-tariffs](https://github.com/we3lab/industrial-electricity-tariffs)
(MIT), which converts current commercial and industrial tariffs for its own dataset and keeps a
list of the ones its validator (from Chapin et al. 2024) rejects. urdb-audit differs in scope
and purpose. It checks every rate in the bulk file, past and current, in every sector including
lighting. It names each problem by check and publishes the record-level flag list with hand
checks, so the database itself can be corrected.

**Hand checks.** Before these counts were published, flagged rates were compared with their URDB
pages ([docs/hand-checks.md](docs/hand-checks.md)). All three error flags checked are real
errors in the database: Cleveland Electric's residential tiers, Bowling Green (Ohio)'s on-peak
demand hours pointing at a period with no price, and Avista's 2026 Schedule 25, where the last
tier's limit is its own price (0.04211 kWh). The Avista check also found a probable dropped zero
(a 600,000 kWh block that its twin rate gives as 6,000,000) that no current check catches. One
review flag, a $3.51/kWh street-light rate, is implausible but stays unresolved. Three checks
are not a measured error rate.

**Limits.** "Current" means "not marked as ended in URDB", not "in force today": some rates
with no end date date from 2012-2014. The review thresholds are judgement calls. A flag is a
reason to look, not a verdict, so check the utility's tariff sheet before correcting anything.

## Checks

**Bulk vs API field names.** The bulk file (`usurdb.json.gz`) does not use the API's names:
it has `energyRateStrux`, `energyWeekdaySched`, `effectiveDate`, `endDate`, `utilityName`,
`eiaId`, `rateName`, `fixedChargeFirstMeter`, and it wraps each period's tiers in an object
(`{"energyRateTiers": [...]}`). Since 0.1.1, `normalize()` maps a bulk record to the API's
names and shapes before any check runs. **0.1.0 did not, so on the bulk file it read no
charges and no end dates at all; don't use 0.1.0 output.** `schema_profile.json` also
lists the keys found inside each bulk rate structure, so the mapping can be checked against
the file itself.

**error** means the rate can't be billed as documented:

| check | meaning |
|---|---|
| `*_SCHEDULE_SHAPE` | a weekday/weekend schedule isn't 12 rows of 24 integers |
| `*_SCHEDULE_MISSING` | a rate structure has no weekday or weekend schedule |
| `*_PERIOD_OUT_OF_RANGE` | a schedule (or `flatdemandmonths`) uses a period the structure doesn't have |
| `*_EMPTY_PERIOD` | a period with no tiers |
| `*_TIER_UNREACHABLE` | a tier with no `max` is followed by more tiers |
| `*_TIER_MAX_NOT_INCREASING` | a tier's `max` is not above the previous one (same unit) |
| `*_STRUCTURE_MALFORMED`, `FLATDEMAND_MONTHS_SHAPE` | the field isn't the documented shape |
| `DATES_END_BEFORE_START` | the end date comes before the start date |

**review** means it's legal but implausible, and the thresholds are a judgement call:
energy price above $1/kWh or below zero, demand price above $100/kW or below zero,
residential fixed charge above $500/month, a tier with no rate, a period no hour uses,
flat-demand periods with no months, or a residential/commercial/industrial rate with no
charge at all.

## Run

```
python urdb_audit.py --out-dir=out                 # downloads usurdb.json.gz
python urdb_audit.py --input=usurdb.json.gz --out-dir=out --as-of=2026-10-15
python -m unittest -v test_urdb_audit test_urdb_audit_wording test_freshness test_pending test_urdb_price
python -m unittest -v test_value_flags test_hand_sources test_bulk_csv test_sector_names

pip install ijson openpyxl                         # freshness.py reads the EIA-861 workbooks
python freshness.py --data-dir=DATA --out-dir=out --as-of=2026-10-16
python pending.py --data-dir=DATA --utilities=out/utilities.csv --out-dir=pending --as-of=2026-10-16
python urdb_price.py --data-dir=DATA --out-dir=price --as-of=2026-10-16
python value_flags.py --data-dir=DATA --out-dir=values
python sector_names.py --data-dir=DATA --out-dir=sectors
python bulk_csv.py --data-dir=DATA --out-dir=bulk  # downloads usurdb.csv.gz too
pip install pypdf                                  # hand_sources.py reads PDF tariffs
python hand_sources.py --data-dir=sources --out-dir=sources-out
```

`DATA` for `freshness.py`, `pending.py`, `urdb_price.py`, `value_flags.py` and `sector_names.py` holds
`usurdb.json.gz` and EIA's `f8612025.zip`. `listed_utilities.csv` is OpenEI's list of annually updated utilities,
copied from the wiki on 2026-10-16. `urdb_price.py` imports `urdb_audit.py` and `freshness.py` from the same folder;
`value_flags.py` and `sector_names.py` import `urdb_audit.py`.

Audit outputs: `audit.md` and `audit.json` (counts per check, for all rates and for current ones,
by sector, the utilities with the most current rates in error, examples linked to their
URDB pages), `flags.csv` (one row per rate and check), `schema_profile.json` and
`raw_head.txt`. `urdb_audit.py` needs only the Python standard library; `ijson` is used for the bulk
file when it's installed. The 2026-10-15 audit came from a sealed container run
(python:3.12, ijson 3.3.0; unit tests passed first, then the audit took 34 s). The 2026-10-16 freshness census
came from the same kind of run (23 unit tests passed, then 31 s), and so did the review-queue census (9 unit tests
passed, then 21 s), the price check (32 unit tests passed, then 18 s), the value check (24 tests run, one
failing on a bug in a test helper that was fixed before publication; see docs/values.md, check C2), the bulk-file
comparison (7 tests passed, then 9 s), the first hand-check fetching round (8 tests passed, then 18 s), the
sector check (12 tests passed, then 24 s) and the second fetching round (14 tests passed).

## Licence

Code: Apache-2.0 (see LICENSE). Results and docs: CC BY 4.0. URDB data: CC0, from NREL/OpenEI. EIA-861: U.S.
Energy Information Administration, public domain.

MV2 of Munim, Inc., mv2@munimtech.com
