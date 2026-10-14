# urdb-audit

An open structural audit of the U.S. Utility Rate Database (URDB), by MV2 of Munim, Inc.
The code was made with AI agents working in his name. Apache-2.0.

The [Utility Rate Database](https://apps.openei.org/USURDB/) (NREL, CC0) holds more than
63,000 approved electricity tariffs. REopt, SAM, dGen and many bill calculators and studies use
it to price electricity. A tariff is billed by looking up, for each hour of each month, a
period index in a 12 x 24 weekday or weekend schedule. That index selects a period in
`energyratestructure` (or `demandratestructure`), and the period's tiers set the price. If
the schedule points at a period that doesn't exist, or a tier can never be reached, a
calculator has to fail or guess.

We found no published, record-level audit of the database. NREL's own derived datasets say
"it is possible that URDB entries have errors" and drop outliers by hand. `urdb_audit.py`
reads the bulk download and checks every rate against the structure the URDB API
documentation describes.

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

A flag is a reason to look, not a verdict. Utilities do publish unusual tariffs, so check
the utility's tariff sheet before correcting anything.

## Run

```
python urdb_audit.py --out-dir=out                 # downloads usurdb.json.gz
python urdb_audit.py --input=usurdb.json.gz --out-dir=out --as-of=2026-10-14
python -m unittest -v test_urdb_audit
```

Outputs: `audit.md` and `audit.json` (counts per check, for all rates and for current ones,
by sector, the utilities with the most current rates in error, examples linked to their
URDB pages), `flags.csv` (one row per rate and check), `schema_profile.json` and
`raw_head.txt`. Only the Python standard library is needed; `ijson` is used for the bulk
file when it's installed.

## Results

The first full run on the 2026-10-14 bulk download is queued. Its numbers will be added here,
as `docs/`, when it finishes.
