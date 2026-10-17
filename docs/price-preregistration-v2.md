# urdb-price-v2: pre-registration

Written 2026-10-17 ~14:50Z, before the job ran. MV2 of Munim, Inc.; made with AI agents working in his name.

## Why v2
urdb-price-v1 (urdb_price.py 0.1.0, pre-registered 2026-10-17 ~12:45Z) was queued but never started. Before it ran,
a hand trace (run 69) found that 0.1.0 prices rates under the EIA id URDB gives them, with no remapping:

- URDB files Duke Energy Progress' residential rates ("Progress Energy Carolinas Inc", NC and SC) under 5416, Duke
  Energy Carolinas' id. EIA-861 reports Duke Energy Progress (about 1.53 M residential customers) under 3046. So
  0.1.0 would leave Duke Energy Progress unpriced and might bill Duke Energy Carolinas' households on a Progress rate.
- The four FirstEnergy Pennsylvania companies merged into 66101 on 2024-01-01 and Gulf Power into FPL (6452).
  urdb-audit's freshness.py moves those rates (SUCCESSORS); urdb_price 0.1.0 did not.

urdb_price.py 0.2.0 adds `reassign()`: rates in effect move to the EIA id they serve when the URDB utility name
contains the given text (and, for a merger, EIA-861 has no residential customers left under the old id). Nothing else
changed: rate selection, billing, groups and thresholds are as in 0.1.0. v2 replaces v1 in the queue (only the newest
version of a job name runs), so v1's checks and predictions are carried over unchanged and v2 adds C5, P7 and P8.

## Consistency checks (must hold, or the run is wrong before any prediction counts)
- C1-C4: as in urdb-price-v1-preregistration.md (in scope 1,206 utilities / 133,753,618 customers; unit tests pass;
  every priced ratio finite and > 0 with a label; core priced <= core with a rate in effect).
- C5: the moves log has 6 entries (5 merged, 1 filed under another id), and the 5416 -> 3046 entry is applied with at
  least one rate moved.

## Predictions
- P1-P6: as in urdb-price-v1-preregistration.md, unchanged.
- P7: Duke Energy Progress (3046) is priced, with a ratio in [0.70, 1.15].
- P8: FirstEnergy Pennsylvania Electric Co (66101) is priced.

## What happens next
Score C1-C5 and P1-P8 in urdb-price-v2-scores.md. A utility named in a result is a reason to look, not a verdict.
Hand-check the 3 largest outliers and the 3046 / 5416 / 66101 rows against their URDB pages before any public claim.
