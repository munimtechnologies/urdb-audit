# Pre-registration: URDB records whose name disagrees with their sector (urdb-sectors 0.1.0)

MV2 of Munim, Inc. Written 2026-10-18 ~07:00Z by AI agents working in his name, BEFORE the check has been run on
any data. Code: [sector_names.py](../sector_names.py) 0.1.0 and its tests. Job: `urdb-sectors-v1` (the same bulk
file, `usurdb.json.gz` downloaded 2026-10-16, that the value check read). Apache-2.0; this text CC BY 4.0.

## Why

Every record in the U.S. Utility Rate Database (URDB) has a sector: Residential, Commercial, Industrial or
Lighting. URDB's own search filters on it, and tools and studies pick tariffs by it: a household bill model
takes the Residential records, and a commercial and industrial study takes the other two. The value check ([values.md](values.md))
turned up records filed as Residential whose own names say they are something else, for example "Industrial
Time-of-Day Rate Schedule 9" and "General Service/Demand Interruptible > 1000". Searches for published checks of
URDB's sector labels found none. This check counts such records across the whole file, in both directions.

## What the check does

- **RES_NAMED_NONRES:** sector Residential. The rate name has a non-residential word and no residential word.
  Non-residential words: non-residential (also "nonres", "non res"), commercial, industrial, general serv(ice), GS / GS-n, large power, small power, power
  service, irrigat(ion), pumping, street light, lighting, security / area / outdoor light, traffic, school,
  church, government, public authority, business, oil field, C&I. Residential words: resid(ential), domestic,
  dwelling, household, apartment, home(s), house, res (resid and res do not count right after "non").
- **NONRES_NAMED_RES:** sector Commercial or Industrial. The name has a residential word and no non-residential
  word.
- A name with both kinds of word, such as "Residential and Farm Large General Service", is counted but never
  flagged, because many utilities offer one schedule to both kinds of customer. Farm, seasonal and cabin are in
  neither list.
- The output also reports which records have any positive demand charge, the record's minimum demand and its
  description, and the year its id was created. It draws a reproducible sample of 10 of each kind of flag (seed
  20261018).

A flag says that the name and the sector disagree. It does not say which of the two is wrong.

## Checks on the run (if one fails, the run is not scored; an amendment and a -v2 follow)

- **C1:** 63,298 records read (the value check read 63,298 from this same file).
- **C2:** all unit tests pass (run step 1).
- **C3:** 14,707 Residential records with a positive EIA id (the value check found the same number using the same
  rule).
- **C4:** rule self-check violations = 0, and the CSV has one row per flag.

## Predictions (scored as written)

- **P1:** RES_NAMED_NONRES is between 100 and 1,000 records.
- **P2:** NONRES_NAMED_RES is between 30 and 600 records.
- **P3:** RES_NAMED_NONRES is at least 1.5 times as common among Residential records created before 2015 as among
  those created in 2020 or later.
- **P4:** the share of RES_NAMED_NONRES records with a positive demand charge is at least 3 times the share among
  the other Residential records.
- **P5:** at least half of the RES_NAMED_NONRES records are approved, which means they appear in URDB's default
  views.
- **P6:** the 10 utilities with the most RES_NAMED_NONRES records hold at least 30% of them.

## Hand check (scored by these rules, from URDB's own pages)

Each sampled record's URDB page (https://apps.openei.org/USURDB/rate/view/<label>) is read: the name,
description, applicability, service and demand limits, and comments. Utility tariffs are not needed, because the
question is whether URDB's own record contradicts its sector.

- **H1 (10 sampled RES_NAMED_NONRES):** each is scored **non-residential** if the page says the rate is for
  commercial, industrial, general (non-residential), business, irrigation or agricultural pumping, lighting, or
  public or institutional customers, or states a minimum demand or load of 50 kW or more, AND does not say that
  residential (dwelling, household) customers may take it. It is scored **residential** if the page says
  residential customers may take it, alone or with others. Otherwise it is **undecidable**. H1 holds if at least
  6 of the 10 are scored non-residential.
- **H2 (10 sampled NONRES_NAMED_RES):** each is scored **residential** if the page says the rate is for
  residential (dwelling, household) use only, **mixed** if it says residential customers and others, **non-
  residential** if it says commercial or industrial customers only, and otherwise **undecidable**. H2 holds if at
  least 5 of the 10 are scored residential.
- Undecidable records stay in the ten. They are listed, not dropped.

## Limits

- Word lists miss names that say nothing, such as "Schedule T" or "Rate 79". They can also catch a
  general-service schedule that a small utility uses for homes too; the hand check is there for that case.
- Counts come from the 2026-10-16 bulk file and include unapproved and expired records. Each is reported
  separately.
