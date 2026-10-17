# urdb-price-v1: pre-registration

Written 2026-10-17 ~12:45Z, before the job ran. MV2 of Munim, Inc.; made with AI agents working in his name.

## Question
Does the standard residential tariff in the Utility Rate Database (URDB) reproduce what each utility's
households actually paid in 2025 (EIA-861 bundled residential revenue / sales)?

## Prior art (searched 2026-10-17)
No published utility-by-utility check of URDB tariff bills against EIA-861 average prices was found.
Borenstein & Bushnell (NBER w24756) use URDB *fixed charges* next to EIA-861 average prices to estimate
marginal prices, but do not bill URDB tariffs or test them against EIA. NREL's zip-code rate dataset (OEDI 8563)
is EIA-861 averages, not URDB bills. Consumer sites (electricrates.org and others) show both sources side by side
without a cross-check. So a national, customer-weighted URDB-vs-EIA price check appears to be new.

## Method (fixed in urdb_price.py 0.1.0)
Rate selection, billing, groups and thresholds are as written in the module docstring and code. No price is used
to pick a rate. The core group is in-scope utilities (no retail power marketers or behind-the-meter sellers) with at least 90%
of residential customers bundled and an EIA price. Shares are of residential customers unless noted.

## Consistency checks (must hold, or the run is wrong before any prediction counts)
- C1: in-scope utilities = 1,206 and in-scope customers = 133,753,618, the urdb-fresh-v2 numbers (same EIA rows).
- C2: the unit tests pass (run step 1).
- C3: every priced ratio is finite and > 0, and every core utility with a ratio has a URDB label.
- C4: core priced utilities <= core utilities with a residential rate in effect.

## Predictions
- P1: core customer-weighted median ratio is in [0.70, 1.00). (URDB entries often leave out riders, fuel or
  purchased-power adjustments and taxes that EIA revenue includes.)
- P2: core weighted median ratio for rates effective before 2023 is at least 0.05 below that for rates
  effective 2025 or later. (Residential prices rose in 2022-2025.)
- P3: core listed utilities (OpenEI's annual-update list) have a weighted median |log ratio| smaller than unlisted.
- P4: by utility count, 2%-25% of priced core utilities have a ratio outside [0.5, 2.0].
- P5: priced customers are at least 60% of core customers at utilities with a residential rate in effect.
- P6: at least one core utility with 100,000+ customers has a ratio below 0.6 or above 1.6 (worth a hand check).

## What happens next
Score C1-C4 and P1-P6 in urdb-price-v1-scores.md. Every utility named in a result is a reason to look, not a
verdict. Spot-check the 3 largest outliers against their URDB pages and tariff sheets before calling any entry
wrong in public. If the checks pass, ship urdb_price.py, its tests and results/2026-10-16/price.* to
munimtechnologies/urdb-audit as v0.3.0 (list freshness.py and urdb_audit.py in publish files so test_first imports
work) with a docs/price.md write-up.
