# Residential URDB rates that disagree with the same utility's other rates

MV2 of Munim, Inc. Made with AI agents working in his name. Code Apache-2.0; text and results CC BY 4.0.

**Status (2026-10-18):** the check ran once (job urdb-values-v1, sealed container, bulk file read 2026-10-16).
All 4 consistency checks passed; 3 of the 6 predictions held, and the main one (P3) did not. The hand check (H1)
is not scored yet: its rules were fixed in [values-h1-protocol.md](values-h1-protocol.md) before any source
document was read, and the sources are being fetched by a second job.

## Question

The price check ([price.md](price.md)) found three entry errors by reading its largest outliers by hand: an energy
price ten times too high at Elmhurst Mutual (0.503 $/kWh vs 0.069), another at Tri-County Electric (0.728 vs
0.1095), and a fixed charge entered per day instead of per month at Mississippi Power. A fixed limit
(the structural audit's 1 $/kWh) misses errors like these. Can they be found in every residential record, without
EIA data, by comparing each record with the same utility's other residential records? And are the outliers mostly
misplaced decimals, or real differences between rates?

## Prior art

An OpenEI forum user reports "plenty of data entry errors (e.g. cents/kWh instead of $/kWh)" and suggests
comparing bills with EIA averages; OpenEI says URDB has "automated error checking". We found no published count
of within-utility value outliers in URDB and no test of whether they carry a decimal-shift signature
(searched 2026-10-17).

## Method (pre-registered: [values-preregistration.md](values-preregistration.md), amended 2026-10-18 before the run)

- Every residential record with an EIA id, approved or not, any date. Bulk file read 2026-10-16 (63,298 records).
- Energy level: median over periods of each period's first-tier price (rate + adj), kWh tiers only.
- Fixed charge: `fixedchargefirstmeter` converted to $/month.
- Each record is compared with the median of the same utility's other residential records (at least 3).
  ENERGY_HIGH: at least 4x. ENERGY_LOW: at most 1/4. FIXED_HIGH: at least 4x and at least $20/month above.
- Signatures: x10 (ratio 7-14), x100 (70-140), per day (a $/day charge whose number would sit near the peer median
  if it were $/month).

## Results

Outputs: [results/2026-10-16/value_flags.md](../results/2026-10-16/value_flags.md),
[value_flags.csv](../results/2026-10-16/value_flags.csv) (one row per flag, with its URDB link),
[value_flags.json](../results/2026-10-16/value_flags.json).

- **14,707 residential records with an EIA id at 2,668 utilities; 11,292 energy levels and 10,394 fixed charges
  had at least three peers and were checked.**
- **Flags: 58 ENERGY_HIGH, 71 ENERGY_LOW, 136 FIXED_HIGH (265 records at 99 utilities); 235 of the 265 are
  approved (expert-verified) records.**
- ENERGY_HIGH by ratio: 4-7: 33, 7-14: 12, 14-70: 6, 70-140: 5, 140+: 2.
- ENERGY_HIGH by when the record was created: before 2015 26 of 4,364 (0.60%), 2015-2019 7 of 3,999 (0.18%),
  2020 or later 25 of 2,929 (0.85%). The 25 recent flags sit at nine utilities; 17 of them are three clusters
  (Denton County Electric Coop 7, Southern California Edison 6, Pepco Maryland 4).
- Fixed charges in $/day: 369 of 10,394 checked (3.6%); 9 of 136 FIXED_HIGH (6.6%).

### Consistency checks (all passed)

| check | result |
|---|---|
| C1 records read = 63,298 | 63,298 |
| C2 unit tests | 24 run, exactly one error, in `test_non_residential_and_missing_id_skipped`, raised in the test helper `rate()` (the bug the amendment describes); the fixed test file passed in full before `value_flags.py` was published (commit 13beb18) |
| C3 CSV consistent | 265 rows = 58 + 71 + 136; every row has at least 3 peers; every ENERGY_HIGH and FIXED_HIGH ratio is at least 4 and every ENERGY_LOW ratio at most 0.25; the sample has 10 labels, all ENERGY_HIGH |
| C4 residential records with an EIA id between 12,000 and 14,707 | 14,707 |

### Predictions (3 of 6 held)

| | prediction | result | |
|---|---|---|---|
| P1 | at least 2 of the 3 known errors flagged | all 3: Elmhurst ENERGY_HIGH (10.5x), Tri-County ENERGY_HIGH (8.4x), Mississippi Power R-60 FIXED_HIGH (9.5x, $/day) | **held** |
| P2 | ENERGY_HIGH between 0.2% and 5% of energy-checked records | 58 of 11,292 = 0.51% | **held** |
| P3 | more ENERGY_HIGH in [7, 14) than in [4, 7) (the main test) | 12 vs 33 | **missed** |
| P4 | at least 3 ENERGY_HIGH in [70, 140) | 5 | **held** |
| P5 | ENERGY_HIGH rate for records created before 2015 at least twice that for 2020+ | 0.60% vs 0.85% | **missed** |
| P6 | $/day share among FIXED_HIGH at least twice its share among checked fixed charges | 6.6% vs 3.6% (1.86x) | **missed** |

The pre-registration said what a miss of P3 would mean: "high outliers are mostly genuine spread, and the check
is a review queue, not an error finder." That is the pre-registered reading, and it stands until the hand check
is scored. The reading of the ten URDB pages below points the other way. It is reported here, but it is not H1.

## Reading the ten URDB pages (not the hand check)

On 2026-10-18 the ten sampled records' pages on apps.openei.org were read. This is what each record itself shows.
None of these has yet been compared with its source document, which is what H1 needs.

| label | utility, rate (effective) | ratio | what the URDB page shows |
|---|---|---:|---|
| [539fb469…](https://apps.openei.org/USURDB/rate/view/539fb469ec4f024bc1dbe953) | Clark Electric Coop, Rate 79 (2007) | 10.0 | one price, 0.925 $/kWh, exactly 10x the utility's other residential records (0.0925); the cited tariff sheet's host now fails its certificate check |
| [539f6a63…](https://apps.openei.org/USURDB/rate/view/539f6a63ec4f024411ec8f0f) | Tri-County Electric Coop (OK), Residential SPS (2014) | 8.4 | 0.728 $/kWh; the co-op's own page gives 0.1095 today (price check, 2026-10-17) |
| [56688554…](https://apps.openei.org/USURDB/rate/view/566885545457a3aa10b1cdd4) | City of Fort Collins, Residential (2015) | 5.8 | an inclining-block rate whose first block (0-500 kWh, non-summer) is 0.83 $/kWh while the next blocks are 0.08724 and 0.09657: the first block reads like 0.083 with a dropped zero. Only that block is out of line |
| [539f71a3…](https://apps.openei.org/USURDB/rate/view/539f71a3ec4f024411ece829) | City of Brewster (MN), Rural (2012) | 8.9 | 0.8424 $/kWh; the source is given only as "ISU Archives"; Brewster's 2014 records are 0.095 |
| [66a4067d…](https://apps.openei.org/USURDB/rate/view/66a4067df593cbf4c40cf3c2) | Denton County Elec Coop (CoServ), Summer Savings (2024) | 5.2 | base prices 0.090705 / 0.214317 / 0.126526 (CoServ's page today: 0.087209 / 0.210821 / 0.123030), plus an adjustment of 0.49 $/kWh in every period, which the record says is "Power Cost Recovery Factor + Securitized Charges Recovery Factor"; on CoServ's page those two sum to -0.0085 $/kWh for October 2026. The other six flagged Denton 2024 records sit at 4.7-5.3x too, which would fit the same adjustment (their pages were not read) |
| [539f6dad…](https://apps.openei.org/USURDB/rate/view/539f6dadec4f024411ecb935) | Met-Ed (PA), Residential TOU (2014) | 56.3 | 6.147 and 1.387 $/kWh; read as cents per kWh they would be ordinary distribution charges |
| [5b6cb5e3…](https://apps.openei.org/USURDB/rate/view/5b6cb5e35457a37143571c6d) | Umatilla Electric Coop, Seasonal - Occasional Use (2018; not approved) | 149.9 | 9.55 $/kWh; read as cents it would be ordinary |
| [66d0b734…](https://apps.openei.org/USURDB/rate/view/66d0b7349a60806216040740) | Southern California Edison, TOU-D-PRIME-CPP (2024) | 4.1 | off-peak periods 0.24-0.26 $/kWh, the 4-9 pm periods 1.19-1.41 $/kWh. These may be the critical-peak event prices, which apply only on event days; then the numbers are real and the flag comes from the median-of-periods measure |
| [6619ad0f…](https://apps.openei.org/USURDB/rate/view/6619ad0f37e2699412070e91) | Portland General Electric, Schedule 7 (2022) | 196.5 | rate 7.522 plus adjustments 14.17325 = 21.7 $/kWh; read as cents per kWh (21.7 cents) it would be ordinary |
| [66d0b313…](https://apps.openei.org/USURDB/rate/view/66d0b3138f7ae1a1ba001ff8) | Southern California Edison, TOU-D-5-8PM-CPP (2024) | 5.1 | as TOU-D-PRIME-CPP: 5-8 pm periods 1.36-1.55 $/kWh |

On these pages alone, eight of the ten look like entry errors (three cents typed as dollars, three dropped or
misplaced decimals in the whole price, one in one block, one in the adjustment) and two look like critical-peak
prices. If the sources bear this out, P3 missed because the test was badly designed rather than because the
outliers are real:

- A cents-as-dollars error lands at 100 times the true price, and the true price is not the peer median. Portland
  General Electric's record is 197x its peers because, read as cents, its price (0.217 $/kWh) is twice its peers'
  median (0.110); Met-Ed's is 56x. They fall outside [70, 140).
- An error in one block or in the adjustment moves only part of the price, so Fort Collins (one block of six) and
  Denton (adjustment) sit at 5-6x, inside [4, 7), the bin P3 treated as "genuine spread".
- Many [4, 7) flags are clusters of one utility's records that may share one cause (Denton 7, SCE 6, Pepco 4),
  so the bins may count one cause several times.

This is a hypothesis for the hand check, not a finding.

## Hand check (H1)

Not scored yet. Rules: [values-h1-protocol.md](values-h1-protocol.md). H1 holds if at least 5 of the 10 are
errors by those rules.

## Other things seen in the flag list (not pre-registered, not checked)

- Two of the largest fixed-charge flags are non-residential schedules filed as residential: Baltimore Gas &
  Electric's Schedule T ($2,400/month) and Avista's Schedule 22 "Residential and Farm Large General Service"
  ($490-900/month, 21 records). The charges may be right; the sector may not.
- Some ENERGY_LOW flags are riders filed as rates (Harbor Springs' "Energy Optimization Plan Surcharge", a KCP&L
  time-of-use adjustment rider at 0.0008 $/kWh) or off-peak water-heating rates, which are cheap for real.
- At three small utilities (City of Pratt KS, Riverland Energy Coop, City of Ceylon MN) records at about
  0.001 $/kWh sit next to records at about 0.1: each pair flags the other, so with only three peers a utility's
  median can sit on the wrong side.

## Limits

- A flag is a reason to look, not a verdict. Prices rise over time, so an old record next to new ones can differ
  for real; a utility whose records are all wrong in the same way is not caught; utilities with fewer than four
  residential records are not checked.
- Energy level reads only the first tier of each period. A rate whose first tier is a small block with an
  unusual price can be flagged without an error.
- Ten hand checks give a rough hit rate, not a measured one.
- Nothing here has been corrected in URDB. Check the utility's tariff sheet before correcting anything.

## Files

`value_flags.py` (0.1.0), `test_value_flags.py`; outputs in `results/2026-10-16/value_flags.{md,json,csv}`
(one row per flag, with its URDB link). `hand_sources.py` (0.1.0) fetches the sampled records' sources for H1.

    python value_flags.py --data-dir=DATA --out-dir=out

`DATA` holds `usurdb.json.gz`; `value_flags.py` imports `urdb_audit.py` from the same folder.
