# Residential URDB rates that disagree with the same utility's other rates

MV2 of Munim, Inc. Made with AI agents working in his name. Code Apache-2.0; text and results CC BY 4.0.

**Status (2026-10-18, third update):** the check ran once (job urdb-values-v1, sealed container, bulk file read
2026-10-16). All 4 consistency checks passed; 3 of the 6 predictions held, and the main one (P3) did not. The hand
check (H1) has been scored twice by the rules fixed in [values-h1-protocol.md](values-h1-protocol.md) before any
source was read, the second time after a fetching round with retries and more archived URLs. **It did not reach its
threshold: 2 errors, 0 real, 8 undecidable.** Both records that could be read against a source from their own
period are entry errors (CoServ 2024, Fort Collins 2015). The sources of the other eight could not be read in their
period, mostly because the archive itself does not hold them. H1 is closed; no further fetching rounds will be run.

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
is a review queue, not an error finder." That is the pre-registered reading, and it stands: the hand check below
could not read enough sources to overturn it. It found no flagged record that is real, either.

## Reading the ten URDB pages (not the hand check)

On 2026-10-18 the ten sampled records' pages on apps.openei.org were read. This is what each record itself shows.

| label | utility, rate (effective) | ratio | what the URDB page shows |
|---|---|---:|---|
| [539fb469…](https://apps.openei.org/USURDB/rate/view/539fb469ec4f024bc1dbe953) | Clark Electric Coop, Rate 79 (2007) | 10.0 | one price, 0.925 $/kWh, exactly 10x the utility's other residential records (0.0925); the cited tariff sheet's host now fails its certificate check |
| [539f6a63…](https://apps.openei.org/USURDB/rate/view/539f6a63ec4f024411ec8f0f) | Tri-County Electric Coop (OK), Residential SPS (2014) | 8.4 | 0.728 $/kWh; the co-op's own page gives 0.1095 today (price check, 2026-10-17) |
| [56688554…](https://apps.openei.org/USURDB/rate/view/566885545457a3aa10b1cdd4) | City of Fort Collins, Residential (2015) | 5.8 | an inclining-block rate whose first block (0-500 kWh, non-summer) is 0.83 $/kWh while the next blocks are 0.08724 and 0.09657: the first block reads like 0.083 with a dropped zero. Only that block is out of line |
| [539f71a3…](https://apps.openei.org/USURDB/rate/view/539f71a3ec4f024411ece829) | City of Brewster (MN), Rural (2012) | 8.9 | 0.8424 $/kWh; the source is given only as "ISU Archives"; Brewster's 2014 records are 0.095 |
| [66a4067d…](https://apps.openei.org/USURDB/rate/view/66a4067df593cbf4c40cf3c2) | Denton County Elec Coop (CoServ), Summer Savings (2024) | 5.2 | base prices 0.090705 / 0.214317 / 0.126526, plus an adjustment of 0.49 $/kWh in every period, which the record says is "Power Cost Recovery Factor + Securitized Charges Recovery Factor". The other six flagged Denton 2024 records sit at 4.7-5.3x too, which would fit the same adjustment (their pages were not read) |
| [539f6dad…](https://apps.openei.org/USURDB/rate/view/539f6dadec4f024411ecb935) | Met-Ed (PA), Residential TOU (2014) | 56.3 | 6.147 and 1.387 $/kWh; read as cents per kWh they would be ordinary distribution charges |
| [5b6cb5e3…](https://apps.openei.org/USURDB/rate/view/5b6cb5e35457a37143571c6d) | Umatilla Electric Coop, Seasonal - Occasional Use (2018; not approved) | 149.9 | 9.55 $/kWh; read as cents it would be ordinary |
| [66d0b734…](https://apps.openei.org/USURDB/rate/view/66d0b7349a60806216040740) | Southern California Edison, TOU-D-PRIME-CPP (2024) | 4.1 | off-peak periods 0.24-0.26 $/kWh, the 4-9 pm periods 1.19-1.41 $/kWh. These may be the critical-peak event prices, which apply only on event days; then the numbers are real and the flag comes from the median-of-periods measure |
| [6619ad0f…](https://apps.openei.org/USURDB/rate/view/6619ad0f37e2699412070e91) | Portland General Electric, Schedule 7 (2022) | 196.5 | rate 7.522 plus adjustments 14.17325 = 21.7 $/kWh; read as cents per kWh (21.7 cents) it would be ordinary |
| [66d0b313…](https://apps.openei.org/USURDB/rate/view/66d0b3138f7ae1a1ba001ff8) | Southern California Edison, TOU-D-5-8PM-CPP (2024) | 5.1 | as TOU-D-PRIME-CPP: 5-8 pm periods 1.36-1.55 $/kWh |

On these pages alone, eight of the ten look like entry errors and two look like critical-peak prices. That is a
hypothesis. The hand check is what the sources say.

## Hand check (H1): scored 2026-10-18 after two fetching rounds, threshold not reached

`hand_sources.py` tried each record's cited source directly and as Wayback Machine copies, saved every document and
wrote out every passage containing the URDB value or the rate's name. Round 1 (0.1.0, job urdb-sources-v1,
09:13Z): [results/2026-10-18/sources.md](../results/2026-10-18/sources.md). Round 2 (0.1.1, job urdb-sources-v2,
with retries, truncated-PDF detection and extra archived URLs from each record's period, stated in advance below):
[results/2026-10-18/sources-v2.md](../results/2026-10-18/sources-v2.md). Both list every attempt and every passage,
unedited; the `.json` files beside them hold the same. The scores apply [values-h1-protocol.md](values-h1-protocol.md)
as written. Where the letter of two rules pulls apart, the stricter one is used and the other reading is stated.

| record | source read | what the source states | score |
|---|---|---|---|
| Clark Electric Coop, Rate 79 (2007) | none: Wayback copies of the cited tariff sheet for 2008, 2012, 2014 and 2016, and of its folder, all return 404; the 2008 home page states no rate | | undecidable |
| Tri-County Electric Coop (OK), Residential SPS (effective 2014-01-24) | the cited rules-and-rates PDF, Wayback copy of 2013-09-03 (the 2014, 2015 and 2016 requests all resolve to it; three rate pages tried in round 2 return 404); the edition is marked "Approved: September 28, 2012, Effective: September 28, 2012" | Residential Service, Rates 20 and 21 (areas served under the Southwestern Public Service purchase power agreement, "SPS PPA"): Energy Charge per kWh **$0.065**; service availability charge $20.00 single-phase | **undecidable** by the period rule: the document is from a visibly different period (2012 edition against a 2014 record), states a different value, in the same units. By the 4x rule alone it would be an error (0.728 is 11 times 0.065, and the co-op's 2026 price is 0.1095). No 2014 edition is archived at the cited URL |
| City of Fort Collins, Residential Schedule R (effective 2015-01-01) | round 1: the cited rates page (Wayback 2015-05-03 and 2015-12-28), which states no charge. Round 2: the electric rates page under it, Wayback copy of 2015-06-07, headed "2015 Rates" and "Effective on meter readings on or after Jan. 1, 2015" | Non-summer (Sept-May): first 500 kWh **$0.08300**, next 500 kWh $0.08724, all additional $0.09657 per kWh. Summer (Jun-Aug): $0.0894, $0.10674, $0.14151. Fixed charge $5.37 a month | **error** (round 2): the flagged part is the first non-summer block (protocol: scored on that part). URDB has 0.83, ten times the source, in the flagged direction. The record's other five blocks match the page (0.08936 against the page's $0.0894) |
| City of Brewster (MN), Rural (2012) | none: URDB names only "ISU Archives" | | undecidable (as the protocol said in advance) |
| Denton County Electric Coop (CoServ), Summer Savings (2024) | CoServ's residential rates page, Wayback copy of 2024-07-18 (also 2024-11-07 and 2025-01-13) | Summer Savings: off-peak **$0.090705**, on-peak **$0.214317** per kWh, the same base prices as the URDB record to the sixth decimal; "PLUS/MINUS the PCRF - $0.005 PLUS the SCRF + $0.0054" in July 2024, that is **+$0.0004 per kWh** for the two factors together (June 2024: +$0.0104; November 2024: -$0.0021; January 2025: -$0.0051, with the SCRF at $0.0049) | **error**: the flagged part is the adjustment (protocol: scored on that part); URDB enters the same two factors as 0.49 $/kWh, more than 4 times the source in the flagged direction (about 50 to 1,000 times, depending on the month). 0.49 is the SCRF of 0.49 cents, or the January 2025 SCRF of $0.0049 with the decimal moved two places |
| Metropolitan Edison (PA), Residential TOU (2014) | none: the cited FirstEnergy tariff PDF returns 404 live and in its 2014, 2015 and 2016 Wayback copies, and so do two other archived FirstEnergy tariff URLs | | undecidable |
| Umatilla Electric Coop, Seasonal - Occasional Use (2018) | the 2018 rate-schedule PDF: every Wayback request (2018, 2019 and the exact 2019-09-23 capture) returns the same 1,048,576-byte file with no end-of-file marker (sha256 13427fbe…), so the archive's stored copy is itself cut off; pypdf extracts no text. The live file is 404; the archived rates page (2016 copy) states no charge | | undecidable (source could not be read) |
| Southern California Edison, TOU-D-PRIME-CPP (2024) | none: the archived library.sce.com links redirect to a SharePoint folder listing with no text; the sce.com copies return 404; SCE's archived rates page states no charge | | undecidable |
| Portland General Electric, Schedule 7 (effective 2022) | the cited Sched_007.pdf as served today: Advice No. 23-40, issued 2023-12-19, effective 2024-01-01. In round 2 the 2022 and 2023 Wayback requests were answered, but all resolve to a copy of 2024-03-26 | default plan: Transmission and Related Services **0.678 ¢ per kWh**, Distribution **6.844 ¢ per kWh**, Energy **8.814 ¢ per kWh** (16.3 cents in all) | **undecidable** by the period rule: a 2024 edition against a 2022 record, with different values. The units differ (cents in the schedule, dollars in URDB), and URDB's 7.522 plus 14.173 in adjustments read like cents, but the 2022 figures themselves were not read |
| Southern California Edison, TOU-D-5-8PM-CPP (2024) | none (as above) | | undecidable |

**Score: error 2, real 0, undecidable 8. H1 (at least 5 of 10 errors) is not held.** Round 1 alone gave 1, 0, 9;
round 2 added Fort Collins. Under the 4x rule applied without regard to period, Tri-County and Portland General would
also be errors (4 errors, 0 real, 6 undecidable); H1 would still not be held. No record was scored real under either
reading.

What this does and does not show:

- **The hand check failed on access, not on content.** Round 2 removed the archive refusals that cut round 1 short:
  no attempt in round 2 is recorded as refused. What remains are gaps in the record itself: cited documents that are
  404 live and in every archived year (Clark, Met-Ed, SCE), an archive copy that was stored cut off (Umatilla), a
  source that names no document (Brewster), and archived copies only from another year (Tri-County, Portland
  General). For URDB records from 2007-2018 the cited source is usually gone.
- **Both records read against their own period are entry errors of the same kind**: one block or one factor is off
  by a factor of 10 or 100, while the rest of the record matches the utility's own page to the last decimal (CoServ's
  base prices to six decimals; Fort Collins' other five blocks). Two of two is not a hit rate, and the eight
  unread records are not counted as errors.
- The pre-registered reading of P3 stands. Nothing in either round shows that a flagged outlier is real.
- H1 is closed. A further round would need sources that are not in the archive (for example the utilities' own
  files, on request), which is outside this check.

### Second fetching round (hand_sources 0.1.1, job urdb-sources-v2): stated before it ran

Rules unchanged. The fetcher changes in three ways: it retries a URL up to three times with a pause when the
archive refuses the connection or returns 429 or 503; it re-fetches a PDF that arrives without an end-of-file
marker and records it as truncated if it still has none; and each record gets extra candidate URLs from its own
period (archived copies of the utility's rate page, tariff index or brochure, listed in the code). Clark, Brewster
and the SCE records may still come back empty. A record is scored by the same table above once a source from its
period is read; records that stay unread stay undecidable. H1's threshold is still 5 of 10.

(Ran 2026-10-18 in a sealed container; its 14 unit tests passed first. Clark, Brewster and both SCE records did
come back empty.)

## Other things seen in the flag list (not pre-registered, not checked)

- Two of the largest fixed-charge flags are non-residential schedules filed as residential: Baltimore Gas &
  Electric's Schedule T ($2,400/month) and Avista's Schedule 22 "Residential and Farm Large General Service"
  ($490-900/month, 21 records). The charges may be right; the sector may not. (The sector check,
  [sectors.md](sectors.md), now counts these.)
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
- Ten hand checks give a rough hit rate, not a measured one; two scored records give none.
- Nothing here has been corrected in URDB. Check the utility's tariff sheet before correcting anything.

## Files

`value_flags.py` (0.1.0), `test_value_flags.py`; outputs in `results/2026-10-16/value_flags.{md,json,csv}`
(one row per flag, with its URDB link). `hand_sources.py` (0.1.1; 0.1.0 produced the first round) fetches the
sampled records' sources for H1; the two rounds' output is in `results/2026-10-18/sources.{md,json}` and
`results/2026-10-18/sources-v2.{md,json}`.

    python value_flags.py --data-dir=DATA --out-dir=out
    pip install pypdf && python hand_sources.py --data-dir=sources --out-dir=sources-out

`DATA` holds `usurdb.json.gz`; `value_flags.py` imports `urdb_audit.py` from the same folder.
