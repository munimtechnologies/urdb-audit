# Pre-registration: residential URDB records that disagree with the same utility's other rates

MV2 of Munim, Inc. Written 2026-10-17 ~23:55Z by AI agents working in his name, BEFORE the job urdb-values-v1
ran and before anyone looked at its output. Code: value_flags.py 0.1.0 (thresholds in its docstring), tests:
test_value_flags.py. Data: the same usurdb.json.gz (read 2026-10-16, volume urdb-eia861-2026-10-16) that
urdb-price-v2 used. Nothing in the code or thresholds may change after the run; a changed method is a new
version with a new pre-registration.

## Background

urdb-audit 0.4.0 (docs/price.md) billed each utility's standard residential rate and compared it with EIA-861
2025. Reading the three largest outliers by hand found three entry errors: Elmhurst Mutual Power & Light
(label 539f72d2ec4f024411ecf591, 0.503 $/kWh vs the utility's 0.069), Tri-County Electric Coop OK
(539f6a63ec4f024411ec8f0f, 0.728 vs 0.1095) and Mississippi Power R-60 (69939970bfc01d729f0a6948, fixed
8.34 $/day vs 1.23 on the utility's schedule). The structural audit (0.1.1) counted 14,707 residential records
and only 19 current residential records above 1 $/kWh, so a fixed threshold misses errors like these.

Prior art (searched 2026-10-17): an OpenEI forum user (openei.org/community/discussion/utility-rate-api-v2)
reports "plenty of data entry errors (e.g. cents/kWh instead of $/kWh)" and proposes comparing bills with EIA
averages; OpenEI says URDB has "automated error checking". No published count of within-utility value
outliers in URDB, and no test of whether outliers carry a decimal-shift signature, was found.

## Method (fixed before the run)

Every residential record (approved or not, any date) with an EIA id. Energy level = median over periods of the
first tier's rate + adj (kWh units). Fixed = monthly fixed charge. Peer median = median of the same EIA id's other
residential records with a positive value; a record is checked only with >= 3 peers. ENERGY_HIGH: ratio >= 4;
ENERGY_LOW: ratio <= 0.25; FIXED_HIGH: ratio >= 4 and >= $20/month above the peer median.

## Consistency checks (must pass or the result is not reported)

- C1: records read = 63,298.
- C2: the unit tests pass (run-01 stderr ends "OK").
- C3: in value_flags.csv every row has peers >= 3; every ENERGY_HIGH and FIXED_HIGH ratio >= 4; every
  ENERGY_LOW ratio <= 0.25; the sample lists at most 10 labels, all of kind ENERGY_HIGH in the CSV.
- C4: residential records read with an EIA id <= 14,707 (the 0.1.1 residential count) and >= 12,000.

## Predictions (scored true or false from value_flags.json / .csv only)

- P1 (known errors): at least 2 of the 3 known errors are flagged (Elmhurst and Tri-County as ENERGY_HIGH,
  Mississippi Power R-60 as FIXED_HIGH).
- P2 (size): ENERGY_HIGH records are between 0.2% and 5% of energy-checked records.
- P3 (decimal-shift signature; the main test): among ENERGY_HIGH records, more have a ratio in [7, 14) than in
  [4, 7). If high outliers were the tail of genuine price spread (old vs new, rate types), counts would fall as
  the ratio grows and [4, 7) would hold more. More in [7, 14) means a misplaced decimal is a common cause.
- P4 (cents typed as dollars): at least 3 ENERGY_HIGH records have a ratio in [70, 140).
- P5 (age): the ENERGY_HIGH rate among energy-checked records created before 2015 (from the ObjectId) is at least
  twice the rate among records created 2020 or later.
- P6 (units): the share of $/day among FIXED_HIGH flags is at least twice the share of $/day among checked fixed
  charges.

## Hand check (scored in a later run, from URDB rate pages and utility tariffs)

- H1: of the 10 sampled ENERGY_HIGH records (seed 20261017), at least 5 are entry errors (the URDB price
  disagrees with the record's own source or the utility's tariff for that rate and period by the flagged
  factor). Each sampled record is scored error / real / undecidable; undecidable ones are reported, not dropped.

## What a result means

P3 true and H1 true: a within-utility check finds URDB entry errors at a useful hit rate, mostly misplaced
decimals, and the flag list is worth sending to OpenEI (as part of the held note, after a human check). P3 false:
high outliers are mostly genuine spread, and the check is a review queue, not an error finder. Either way the
flag list is published with the counts.

## Amendment 2026-10-18 (~01:00Z, written before urdb-values-v1 ran; the job was still queued)

The test run before publishing (2026-10-17) found a bug in one test, not in value_flags.py: the helper that
builds a test record formatted the utility name with `"U%d" % eid`, which raises a TypeError when the test passes
no EIA id (`test_non_residential_and_missing_id_skipped`). The other 23 of 24 tests passed. The fixed test file
(`"U%s" % eid`) is committed with value_flags.py. value_flags.py, the thresholds, the data and the predictions are
unchanged.

The queued job urdb-values-v1 still runs the old test file, so its run-01 will show that one error. Re-queuing
the job would only move it to the back of a shared compute queue. C2 is therefore read as follows, decided now and
before any output exists: **C2 passes if run-01 shows 24 tests run with exactly one error, in
`test_non_residential_and_missing_id_skipped`, raised in the test helper `rate()`, and no other failure or error;
and the fixed test file passes in full before value_flags.py is published.** Any other failure fails C2.
