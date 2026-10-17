# Do URDB residential tariffs reproduce what households pay?

MV2 of Munim, Inc. Made with AI agents working in his name. Code Apache-2.0; results CC BY 4.0.
Part of urdb-audit 0.4.0 (`urdb_price.py` 0.2.0). Written 2026-10-17 after the run.

**Question.** For each U.S. utility, does the standard residential tariff in the Utility Rate Database (URDB)
give the price its households actually paid? The yardstick is EIA-861 2025: bundled residential revenue divided
by bundled residential sales.

**Why it matters.** REopt, SAM, dGen and many bill calculators and studies take their prices from URDB. If a
tariff leaves out fuel or purchased-power riders, or is several years old, every savings estimate built on it
is off by the same factor.

**Prior art (searched 2026-10-17).** We found no published utility-by-utility check of URDB bills against
EIA-861 average prices. Borenstein & Bushnell (NBER w24756) use URDB fixed charges next to EIA-861 averages but
do not bill URDB tariffs. NREL's zip-code rate dataset (OEDI 8563) is EIA-861 averages, not URDB bills.

## Short answer

- **Where URDB is current, it reproduces the realised price.** For the 100 core utilities whose chosen rate took
  effect in 2025 or later (61.5 M households, 62% of priced core households), the customer-weighted median
  ratio of URDB bill to EIA-861 average is 1.04, and 95% of those households are within 25%.
- **Where URDB is old, it is low, not random.** For the 767 core utilities priced on a rate from before 2023
  (22.4 M households) the median ratio is 0.81, and 32% of those households are at a utility whose tariff bills
  under three quarters of what they paid. The entries are stale, and old tariffs undershoot 2025 prices.
- **The biggest outliers are entry errors.** The three largest ratios (Elmhurst Mutual 5.9, Tri-County OK 4.7,
  Arizona Public Service 2.6) and Mississippi Power's 2.1 were checked by hand. Two are energy prices about ten
  times any price the co-op has charged, one is a fixed charge entered at 6.8 times the figure on the utility's own
  schedule, and one is a tariff for small users billed at average use (a limit of this method). Details below.

## Method (urdb_price.py 0.2.0)

- **Rate choice, made without looking at any price.** Start from the approved residential URDB rates in effect on
  2026-10-16. Drop rates whose name marks them as optional or special (time-of-use, EV, solar or net metering,
  heating, seasonal, low-income and similar), three-phase rates, rates with a demand charge, time-of-use
  schedules, and tiers in units other than kWh or kWh per day. From what is left, take the default rate if
  URDB marks one, then the newest effective date, then a name that says residential.
- **Rates moved to the utility they serve.** Before choosing, rates in effect move to the EIA id they serve in
  two cases. Mergers: the four FirstEnergy Pennsylvania companies (12390, 14711, 14716, 20387) became FirstEnergy
  Pennsylvania Electric Co (66101) on 2024-01-01, and Gulf Power (7801) became part of Florida Power & Light
  (6452); a rate moves only when EIA-861 2025 has no residential customers left under the old id. Filed under
  another id: URDB files Duke Energy Progress's rates ("Progress Energy Carolinas") under Duke Energy Carolinas'
  id 5416, while EIA-861 reports Duke Energy Progress under 3046; those rates move to 3046. Each moved rate keeps
  its URDB id in the `urdb_eiaid` column of price.csv.
- **Bill.** The utility's average household use (EIA-861 bundled sales / bundled customers / 12), the same in
  every month, plus the monthly fixed charge. The minimum charge is ignored.
- **Ratio.** URDB bill per kWh / EIA-861 bundled revenue per kWh. A ratio of 1 means the tariff reproduces the
  realised average price.
- **Core group.** In-scope utilities (no retail power marketers or behind-the-meter sellers) where at least 90%
  of residential customers buy bundled service. Shares are of residential customers unless noted.
- The checks and predictions were written down before the run:
  [docs/price-preregistration.md](price-preregistration.md) (4 consistency checks, 6 predictions, written for
  0.1.0, which never ran) and [docs/price-preregistration-v2.md](price-preregistration-v2.md) (adds 1 check and 2
  predictions for the moves). **Scores: 5 of 5 checks and 8 of 8 predictions held.** The v1 pre-registration named
  the release 0.3.0; that number went to the review-queue census, so this is 0.4.0.

## Rates moved

| URDB id | to EIA id | URDB utility name contains | kind | rates moved | not moved because |
|---:|---:|---|---|---:|---|
| 7801 | 6452 | gulf power | merged | 0 | no rate in effect under the old id whose name contains 'gulf power' |
| 12390 | 66101 | metropolitan edison | merged | 2 | - |
| 14711 | 66101 | pennsylvania electric | merged | 8 | - |
| 14716 | 66101 | pennsylvania power | merged | 4 | - |
| 20387 | 66101 | west penn | merged | 0 | no rate in effect under the old id whose name contains 'west penn' |
| 5416 | 3046 | progress energy carolinas | filed under another id | 20 | - |

## Results (URDB bulk file read 2026-10-16; EIA-861 2025)

- In scope: 1,206 utilities, 133.8 M residential customers. Core: 1,178 utilities, 99.7 M customers; 87.4% of them
  at a utility priced by this method (883 utilities). The 28 retail-choice utilities (34.1 M customers) are shown
  separately: median 1.06, 70% within 25%.
- Core customer-weighted median ratio **0.98** (p25 0.86, p75 1.10). Within 10% of EIA: 42.7% of priced
  customers; within 25%: 88.1%. Below 0.75: 8.5%; above 1.25: 3.4%.
- By the chosen rate's effective year (core): 2025+ median **1.04** (100 utilities, 61.5 M); 2023-2024 0.90
  (16 utilities, 3.3 M); before 2023 **0.81** (767 utilities, 22.4 M, 32% of them below 0.75).
- OpenEI's annual-update list (core): median |log ratio| 0.098 listed (88 utilities) vs 0.201 not listed (1,090).
  Listed: median 1.03, 94% within 25%. Not listed: median 0.82, 71% within 25%.
- By ownership (core medians): investor-owned 1.04, political subdivision 0.97, municipal 0.89, cooperative 0.83
  (26% of co-op households below 0.75).
- Outside 0.5-2.0: 43 utilities (4.9% of priced core utilities; 2.6 M customers), 41 of them priced on a pre-2023
  rate.
- Core customers not priced, by reason: no residential rate in effect 7.8 M; the only candidates are optional or
  special rates by name 4.0 M; time-of-use 0.5 M; demand charge 0.1 M.
- Duke Energy Progress (3046): priced on RES-55 (effective 2026-02-01, moved from 5416), ratio 1.07. Duke Energy
  Carolinas (5416): RS (2026-01-01), ratio 1.05. FirstEnergy Pennsylvania Electric Co (66101): priced on Penelec's
  New York "Residential Service" from 2016 (moved from 14711), ratio 0.59; 66101 is retail choice (81% bundled),
  so it is outside the core figures.

Full tables: [results/2026-10-16/price.md](../results/2026-10-16/price.md); one row per utility in
[price.csv](../results/2026-10-16/price.csv); machine-readable summary in price.json.

## Hand checks

URDB pages read 2026-10-17; the utilities' own figures come from their public rate pages the same day. A ratio far
from 1 is a reason to look; these are what the look found.

- **Elmhurst Mutual Power & Light (WA), ratio 5.92.** URDB rate 539f72d2ec4f024411ecf591 ("Class 1 -Residential
  Service Single Phase", effective 2014-06-09, Expert Has Verified = Yes): $14/month and one tier at **0.503 $/kWh**.
  The co-op's own rate page (revised 2025-04-01) gives $5 + $25 per month and **0.069 $/kWh**, and says the rate was
  about 6.6 cents before the 2025 increase. The URDB price is about seven times the current one and far above any
  price the co-op has charged: almost certainly a misplaced decimal (0.0503).
- **Tri-County Electric Coop (OK), ratio 4.74.** URDB rate 539f6a63ec4f024411ec8f0f ("Residential Single-Phase
  SPS", effective 2014-01-24, verified): $20/month and one tier at **0.728 $/kWh**, adjustments blank. The co-op's
  tariffs approved 2025-12-19 give $30.50/month and **0.1095 $/kWh** plus a power cost adjustment. Again about
  seven times the current tariff: almost certainly a misplaced decimal (0.0728).
- **Arizona Public Service, ratio 2.58.** URDB rate 69a7070968741bcb070c9ce9 ("Fixed Energy Charge Plan (R-1) Small
  Tier 1", effective 2026-02-01, verified 2026-03-03): $0.362/day, 0.12925 $/kWh plus **0.29831 $/kWh** of
  adjustments, and a description limiting it to households averaging 600 kWh/month or less. Two things. The name
  filter does not catch "Small", so a tariff for small users was billed at APS's 966 kWh average: a limit of this
  method. And the 0.298 $/kWh adjustment is implausible next to APS's realised 0.17 $/kWh; we did not read the APS
  schedule, so this stays a reason to look.
- **Mississippi Power, ratio 2.15.** URDB rate 69939970bfc01d729f0a6948 ("Residential Electric Service (R-60)
  Single-Phase", effective 2026-01-13, verified 2026-02-16): fixed charge **8.34 $/day**, which is $253.85 a month.
  Mississippi Power's own R-60 schedule says "Base charge per day for single phase service $1.23". At $1.23/day the
  ratio would be about 1.1. The company's pricing page now links a 2026 "R-62" schedule, which we did not read
  (PDF), so the current base charge is unconfirmed; the URDB figure is 6.8 times the R-60 one either way.
- **Duke Energy Progress (3046), ratio 1.07.** URDB rate 69bd6fcabeca13d34008ca0a is shown under "Progress Energy
  Carolinas Inc (South Carolina)", EIA id 5416, Is Default = Yes, $11.78/month, 0.1432 + 0.00833 $/kWh. The move did
  what it was meant to. Duke Energy Carolinas (5416) is still priced on its own RS rate, ratio 1.05.
- **FirstEnergy Pennsylvania Electric Co (66101), ratio 0.59.** URDB rate 59775e815457a3dd4123732c is "Pennsylvania
  Electric Co (New York)", Is Default = Yes, effective 2016-06-01, $6.36/month, 0.09021 + 0.01272 $/kWh, "Delivery
  with Standard Offer". The default flag and date made Penelec's New York (Waverly) rate win over any Pennsylvania
  one, which is not what households in Pennsylvania pay. 66101 is outside the core group, so this changes no core
  figure, but a reader of price.csv should know it.

Nothing in the code or data was changed after the run. None of these entries has been reported to OpenEI yet.

## Limits

- EIA's average covers every residential rate a utility offers (including time-of-use and low-income rates) and
  all of 2025; the chosen rate is one standard rate in effect in October 2026. Prices rose over that time, which
  pushes ratios up for current rates and explains part of the 1.04 median for 2025+ rates.
- A flat month of average use ignores seasonal and tiered effects.
- The optional-rate filter works on names. It misses size-limited tariffs such as APS's "Small", and it drops any
  standard rate whose name happens to contain a listed word (4.0 M core customers are unpriced for this reason).
- Moves match on the URDB utility name. Penelec's New York rates carry Penelec's name, so they moved to 66101 with
  its Pennsylvania rates, and one of them was chosen. Other utilities filed under the wrong id are not moved unless
  listed above.
- Taxes and local franchise fees sit in EIA revenue but rarely in URDB.
- A ratio far from 1 is a reason to look at the entry, not proof that it is wrong. Four entries were looked at
  against their utilities' own pages; 879 others were not.
