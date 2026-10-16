# urdb-audit

An open structural audit of the U.S. Utility Rate Database (URDB), by MV2 of Munim, Inc.
The code was made with AI agents working in his name. Code Apache-2.0; results and notes CC BY 4.0.

The [Utility Rate Database](https://apps.openei.org/USURDB/) (NREL, CC0) holds more than
63,000 approved electricity tariffs. REopt, SAM, dGen and many bill calculators and studies use
it to price electricity. A tariff is billed by looking up, for each hour of each month, a
period index in a 12 x 24 weekday or weekend schedule. That index selects a period in
`energyratestructure` (or `demandratestructure`), and the period's tiers set the price. If
the schedule points at a period that doesn't exist, or a tier can never be reached, a
calculator has to fail or guess.

NREL's own derived datasets say "it is possible that URDB entries have errors" and drop
outliers by hand. The closest public work we found is
[we3lab/industrial-electricity-tariffs](https://github.com/we3lab/industrial-electricity-tariffs)
(MIT), which converts current commercial and industrial tariffs for its own dataset and keeps a
list of the ones its validator (from Chapin et al. 2024) rejects. urdb-audit differs in scope
and purpose: it checks every approved rate, past and current, in every sector including
lighting, names each problem by check, and publishes the record-level flag list with hand
checks, so the database itself can be corrected. `urdb_audit.py` reads the bulk download and
checks every rate against the structure the URDB API documentation describes.

## Results (bulk file read 2026-10-15)

Full output: [results/2026-10-15/audit.md](results/2026-10-15/audit.md),
[flags.csv](results/2026-10-15/flags.csv) (one row per rate and check, with its URDB link),
[audit.json](results/2026-10-15/audit.json).

- **1,726 of 63,298 approved rates (2.73%) have at least one error**, meaning they can't be
  billed as documented. Of the 32,339 current rates (no end date, or one after 2026-10-15),
  **161 (0.50%)** do.
- Most of the all-time errors are end dates before start dates (1,197, none current). The
  largest current classes are an unreachable tier after an open one (88 current rates:
  52 commercial, 24 industrial, 12 residential) and a demand schedule pointing at a period
  that doesn't exist (44 current).
- All 18 current Cleveland Electric Illuminating rates carry the same unreachable-tier error.
- 1,367 rates (2.16%; 560 current) have a review flag: legal but implausible values.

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
python -m unittest -v test_urdb_audit
```

Outputs: `audit.md` and `audit.json` (counts per check, for all rates and for current ones,
by sector, the utilities with the most current rates in error, examples linked to their
URDB pages), `flags.csv` (one row per rate and check), `schema_profile.json` and
`raw_head.txt`. Only the Python standard library is needed; `ijson` is used for the bulk
file when it's installed. The 2026-10-15 results came from a sealed container run
(python:3.12, ijson 3.3.0; unit tests passed first, then the audit took 34 s).

## Licence

Code: Apache-2.0 (see LICENSE). Results and docs: CC BY 4.0. URDB data: CC0, from NREL/OpenEI.

MV2 of Munim, Inc., mv2@munimtech.com
