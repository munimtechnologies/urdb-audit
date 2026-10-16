# Hand checks of urdb-audit flags

urdb-audit 0.1.1 ran on the URDB bulk download read 2026-10-15 (63,298 approved rates). Before
publishing the counts, flagged rates were opened on their URDB pages and compared with what
the flag says. The pages were read on 2026-10-16. "Period" and "tier" numbers below are the
ones the URDB page shows, which count from 1; the tool's `detail` text counts from 0.

| # | rate | check | result |
|---|---|---|---|
| 1 | Cleveland Electric Illum Co, Residential Service (RS), from 2025-07-01 | ENERGY_TIER_UNREACHABLE | confirmed |
| 2 | City of Bowling Green, Ohio, Large General Service (On Peak/Off Peak Demand Rate), from 2012-07-01 | DEMAND_PERIOD_OUT_OF_RANGE | confirmed |
| 3 | Avista Corp, 25 Extra Large General Service (Secondary) and (11kV Primary), from 2026-01-01 | ENERGY_TIER_MAX_NOT_INCREASING | confirmed, plus one likely error no check catches |
| 4 | Avista Corp, Company Owned Street Lighting - DHPS 400 W Pedestal Base, from 2014-01-01 | ENERGY_PRICE_OVER_1 (review) | not resolved |

All three error flags checked so far are real errors in the database, not artefacts of the tool.
That is three checks, so it says nothing precise about the error rate across all 1,726 flagged
rates.

## 1. Cleveland Electric RS: a tier after an open tier

[6875eaa3696ac9309e04aedc](https://apps.openei.org/USURDB/rate/view/6875eaa3696ac9309e04aedc)

- Energy tiers in both periods: tier 1 max 2,000 kWh, tier 2 max 15,000, **tier 3 max blank**,
  **tier 4 max 833,000**. Rate 0.02951 $/kWh in every tier; adjustments 0.03839, 0.03793,
  0.03737, 0.03581.
- A calculator that reads tiers in order treats tier 3 as unbounded and never reaches tier 4.
  The breaks match Ohio's kWh-tax brackets (2,000 and 15,000 kWh), so a fourth bracket appears
  to have been entered after an open one.
- For homes the effect is nil (the tiers only differ above 15,000 kWh a month). The same pattern
  is on all 18 current Cleveland Electric rates, including commercial and industrial ones, where
  large users do reach tiers 3-4. Their bill effect was not computed.
- Also seen: the page's month grid shows period 1 in every month while the stored schedule puts
  June-August in period 2. Harmless here because the two periods are identical.

## 2. Bowling Green, Ohio: on-peak hours point at a period with no price

[539f6abbec4f024411ec9367](https://apps.openei.org/USURDB/rate/view/539f6abbec4f024411ec9367)

- The time-of-use demand structure has one period: period 1, $8.90/kW.
- The stored weekday demand schedule puts hours 7:00-20:59 of every month in **period 2**
  (each month: seven 1s, fourteen 2s, three 1s). Period 2 does not exist. The weekend schedule
  is all period 1.
- The month grid drawn on the page shows period 1 everywhere, so the page itself disagrees
  with the data a calculator downloads. A calculator must either fail on these hours or skip
  their demand charge. The rate's name and its comment ("other options for on-peak/off-peak
  ... hours") suggest an on-peak demand price was meant to be period 2.
- Energy $0.05231/kWh flat, fixed $80/month. The rate has no end date but dates from 2012,
  so it may no longer be in force (see "current" below).

## 3. Avista Schedule 25: a price typed into a tier limit

[6998cafcaa5e5193ff0c8e62](https://apps.openei.org/USURDB/rate/view/6998cafcaa5e5193ff0c8e62) (Secondary),
[6998ca548f47e2933e0d6f51](https://apps.openei.org/USURDB/rate/view/6998ca548f47e2933e0d6f51) (11kV Primary)

| tier | Secondary max (kWh) | 11kV Primary max (kWh) | rate $/kWh | adjustment |
|---|---:|---:|---:|---:|
| 1 | 500,000 | 500,000 | 0.05745 | 0.0123 |
| 2 | **600,000** | 6,000,000 | 0.0516 | 0.0123 |
| 3 | **0.04211** | **0.04211** | 0.04211 | 0.0123 |

- **Confirmed:** in both entries the last tier's max is 0.04211 kWh, which is its own price.
  The last block should have no limit. Calculators that honour the max have nowhere to put
  energy above the second block.
- **Likely, not confirmed:** the Secondary entry's second block ends at 600,000 kWh, the
  Primary entry's at 6,000,000. Everything else in the two entries is the same (fixed charge
  $47,891/month, annual minimum $1,177,388, demand $12.98/kVA over 3,000 kVA), and Avista's
  Washington rate summary is indexed as listing Schedule 25 blocks at 500,000 and 6,000,000
  kWh. We could not read the tariff sheet itself: the source link in URDB (`wa_025.pdf`)
  now returns a PDF whose embedded title is "SCHEDULE 58", and its text was not readable to us. If 600,000 is a dropped zero, a Secondary customer
  using 2,000,000 kWh in a month is priced 1,400,000 kWh x (0.0516 - 0.04211) = **$13,286 too
  low** that month; at 6,000,000 kWh the gap is 5,400,000 x 0.00949 = $51,246.
- No check in 0.1.1 catches the 600,000 error, because 600,000 is still above 500,000. Comparing
  sibling rates (same utility, same schedule, same prices, different limits) would. That is a
  candidate check for a later version.

## 4. Avista street lighting: $3.51 per kWh (review flag, not resolved)

[539f6a0bec4f024411ec8b17](https://apps.openei.org/USURDB/rate/view/539f6a0bec4f024411ec8b17)

- Energy rate 3.505055 $/kWh, fixed charge $87.55/month, no comments. The page marks it
  "Expert Has Verified: Yes".
- A 400 W high-pressure sodium lamp on dusk-to-dawn uses roughly 150-170 kWh a month, which at
  $3.51/kWh would add over $500 a month to an $87.55 fixture charge. That is implausible, so
  the 3.505 is more likely a per-fixture or per-unit charge entered as $/kWh, but the 2014 tariff
  was not found, so this stays a review flag. 72 of the 128 current ENERGY_PRICE_OVER_1 flags are
  Lighting rates, where this kind of unit mix-up may be common; those flags should be read with
  that in mind.

## What "current" means

The tool counts a rate as current when it has no end date or one after the as-of date. Rates 2
and 4 above have no end date but were entered in 2012 and 2014, so "current" means "not marked
as ended in URDB", not "in force today". The 161 current rates with an error (0.50%) are rates a
calculator would pick up as current, which is why they matter, but some will be superseded
tariffs nobody closed.

## Not checked yet

ENERGY_TIER_MAX_NOT_INCREASING on small municipal rates (Holyoke, MA; Barnesville and
Thomaston, GA: "tier 3 max 200 after tier 2 max 100,000" looks like kWh-per-kW blocks mixed
with kWh blocks), DATES_END_BEFORE_START (1,197 rates, none current), and the NO_CHARGES review flag.

MV2 of Munim, Inc. The checks and this note were made with AI agents working in his name. Text CC BY 4.0.
