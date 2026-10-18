# URDB records whose name disagrees with their sector

MV2 of Munim, Inc. Made with AI agents working in his name. Code Apache-2.0 (`sector_names.py` 0.1.0); text and
results CC BY 4.0. Bulk file `usurdb.json.gz` read 2026-10-16 (63,298 records).

**Status (2026-10-18): scored.** The checks, predictions and hand-check rules were published before the run
([sectors-preregistration.md](sectors-preregistration.md), commit 70fefa6; the job urdb-sectors-v1 ran at 09:55Z in
a sealed container). All four checks passed. Five of six predictions held. Both hand checks held by the
pre-registered rules, with a caveat on each that is stated below rather than scored away.

## Question

Every URDB record has a sector (Residential, Commercial, Industrial, Lighting). URDB's search filters on it, and
bill models and studies pick tariffs by it. The value check turned up Residential records whose own names say
"Industrial" or "General Service". How many records, in both directions, have a name that disagrees with their
sector? We found no published check of URDB's sector labels (searched 2026-10-18).

## Method

`sector_names.py` reads every record's name for residential words (residential, domestic, dwelling, household,
apartment, home, house, res) and non-residential words (commercial, industrial, general service, GS, irrigation,
pumping, lighting, school, church, government, business and others; the full lists are in the code and the
pre-registration). **RES_NAMED_NONRES**: sector Residential, a non-residential word and no residential word.
**NONRES_NAMED_RES**: sector Commercial or Industrial, a residential word and no non-residential word. Names with
both kinds of word ("Residential and Farm Large General Service") are never flagged. It also reports demand
charges, the year each record's id was created, and draws a reproducible sample of 10 of each flag (seed
20261018).

## Results

Outputs: [results/2026-10-16/sector_names.md](../results/2026-10-16/sector_names.md),
[sector_names.csv](../results/2026-10-16/sector_names.csv) (one row per flag, with its URDB link),
[sector_names.json](../results/2026-10-16/sector_names.json).

| sector | records | residential word only | non-residential word only | both | neither |
|---|---:|---:|---:|---:|---:|
| Residential | 14,707 | 12,485 | **250** | 307 | 1,665 |
| Commercial | 30,693 | **391** | 21,362 | 94 | 8,846 |
| Industrial | 11,497 | **6** | 8,193 | 1 | 3,297 |
| Lighting | 6,380 | 30 | 5,347 | 83 | 920 |

- **250 Residential records (1.70%) at 118 utilities are named as something else**; 243 of them (97%) are approved,
  so they appear in URDB's default views. The words that matched: general service 152, irrigation 39, commercial
  24, GS 17, power service 12, pumping 10, small power 5, government 4, industrial 3.
- **They look like non-residential tariffs in their prices too:** 22.8% carry a demand charge, against 4.6% of the
  other Residential records; 7 state a minimum demand of 50 kW or more.
- **They are old entries.** 2.69% of Residential records created before 2015 are flagged, 0.87% of 2015-2019 and
  0.40% of 2020 or later (201, 37 and 12 records).
- **397 Commercial or Industrial records (0.94%) are named as residential** (Commercial 391, Industrial 6) at 91
  utilities; 392 approved.
- The ten utilities with the most flagged Residential records hold 27.6% of them (Sierra Pacific Power 13,
  Cornhusker PPD 11, Sumter EC 8, PacifiCorp Wyoming 8).

### Checks (all passed)

| check | result |
|---|---|
| C1 63,298 records read | 63,298 |
| C2 unit tests pass | 12 run, OK (job log) |
| C3 14,707 Residential records with a positive EIA id | 14,707 |
| C4 rule self-check violations 0; CSV one row per flag | 0; 647 rows = 250 + 397 |

### Predictions (5 of 6 held)

| | prediction | result | |
|---|---|---|---|
| P1 | RES_NAMED_NONRES between 100 and 1,000 | 250 | **held** |
| P2 | NONRES_NAMED_RES between 30 and 600 | 397 | **held** |
| P3 | flag rate before 2015 at least 1.5x the 2020+ rate | 2.69% vs 0.40% (6.7x) | **held** |
| P4 | demand-charge share among flagged at least 3x the other Residential records | 22.8% vs 4.6% (5.0x) | **held** |
| P5 | at least half of RES_NAMED_NONRES approved | 97.2% | **held** |
| P6 | top 10 utilities hold at least 30% of RES_NAMED_NONRES | 27.6% | **missed** |

P6 missed: the flags are spread across 118 utilities, more thinly than expected.

## Hand checks (URDB pages read 2026-10-18, scored by the pre-registered rules)

The pre-registration says each sampled record's URDB page is read, "the name, description, applicability, service
and demand limits, and comments", and that no utility tariff is needed because the question is whether URDB's own
record contradicts its sector.

### H1: ten Residential records named as non-residential (holds if at least 6 are non-residential)

| utility, rate | what the page says beyond the name | score |
|---|---|---|
| Sierra Pacific Power (NV), OGS-1 TOU Optional General Service Time of Use | "available as an option to the regular, non-TOU service under Schedule No. GS-1"; "all service where demand is less than fifty (50) kW"; nothing about residential customers | non-residential |
| Parke County REMC (IN), Single Phase General Service Rate (Rate 1) | "available to any residential member and any member requesting single phase service" | **residential** |
| City of Mount Hope (KS), Government facilities | "Includes government facilities and churches." | non-residential |
| Cass County Electric Coop (ND), Rate 102 (Small single-phase commercial) | description "Rates as of July 2011"; nothing else | non-residential (name only) |
| Tipmont REMC (IN), Schedule 1 General Service (Under 50 kW) TOU | no description; maximum demand 50 kW | non-residential (name only) |
| City of Mt Pleasant (IA), Commercial Electric Heat - One Meter Service | "Fixed monthly charges includes energy charge for first 15 kW." | non-residential (name only) |
| KCP&L Greater Missouri Operations, General Service Time-of-Day-Frozen (GMO) | "available to all general service customers at their request" | non-residential |
| Sussex Rural Electric Coop (NJ), General Service Schedule A | "Available to consumers for year around and seasonal use" | non-residential (name only) |
| Atchison-Holt Electric Coop, GS-Single Phase-Rate 01 | "Available to all single-phase consumers"; motors limited to 260 A starting current | non-residential (name only) |
| San Miguel Power Assn (CO), General Service Non-Demand TOU | no description; maximum demand 40 kW | non-residential (name only) |

**H1: 9 non-residential, 1 residential, 0 undecidable. Held.** Caveat: for six of the nine the page says nothing
beyond the name; only the name contradicts the sector. Counting only records whose description or limits say so,
3 are non-residential (Sierra Pacific, Mount Hope, KCP&L), 1 residential, 6 undecidable, and H1 would not hold.
The one residential record, Parke County's Rate 1, is exactly the case the pre-registration's Limits section
warned of: a small co-op's "general service" schedule that its homes take.

### H2: ten Commercial or Industrial records named as residential (holds if at least 5 are residential)

| utility, rate (sector) | what the page says beyond the name | score |
|---|---|---|
| Aiken Electric Coop (SC), Good Cents - Improved Home Program (Commercial) | "applicable for use in private residences and single-family dwelling units"; "not applicable to ... commercial establishments" | residential |
| Con Edison (NY), SC 8 Multiple Dwellings Redistribution TOD Service, Westchester (Commercial) | "Light, heat, and power for multiple dwellings"; minimum 1,500 kW | residential (multiple dwellings) |
| Coles-Moultrie Electric Coop (IL), Schedule EHA All-Electric Controlled Residential Apartments (Commercial) | "Applicable to residential uses in an apartment building consisting of 3 or more units" | residential |
| Central Hudson Gas & Electric (NY), S.C. No. 6 Residential Time-of-Use (Commercial) | no description | residential (name only) |
| Con Edison, SC-12 Multiple Dwellings Space Heating Low Tension, Westchester (Commercial) | description covers charges only; 10-1,500 kW | residential (name only; multiple dwellings) |
| Con Edison, SC-12 Multiple Dwellings Space Heating TOD, Westchester (Commercial) | charges only; minimum 1,500 kW | residential (name only; multiple dwellings) |
| Con Edison, SC 8 Multiple Dwellings Low Tension, Contract Demand Less Than 1500 kW (Commercial) | "Light, heat, and power for multiple dwellings"; 10-1,500 kW | residential (multiple dwellings) |
| Kankakee Valley REMC (IN), Rate Schedule R-NM Residential Net Metering Service (Commercial) | "RESIDENTS WITH RENEWABLE ENERGY GENERATORS." | residential |
| Mecklenburg Electric Coop (VA), Schedule R-U Home and Farm Service Single Phase (Industrial) | "applicable to consumers for farm and home uses ... also applicable to churches and community halls" | **mixed** |
| Con Edison, SC-12 Multiple Dwellings Space Heating High Tension, Westchester (Commercial) | charges only; 10-1,500 kW | residential (name only; multiple dwellings) |

**H2: 9 residential, 1 mixed, 0 non-residential, 0 undecidable. Held.** Caveats: five of the ten are Con Edison
service classifications for multiple dwellings, which are building-level accounts (apartment houses served at
10 kW to over 1,500 kW), and "dwelling" was put on the residential word list in advance. Whether "Commercial" is
the wrong sector for a master-metered apartment building is a question of URDB's definition, which the
pre-registration did not settle; without those five, 4 are residential and H2 would not reach 5. Counting only
records whose description says so, 5 are residential (Aiken, Coles-Moultrie, Kankakee and the two SC 8 records)
and H2 holds exactly.

## What this means

- About 1 in 60 Residential records in URDB is, by its own name, a general-service, irrigation, commercial or
  public-facility tariff, and nearly all of them are approved. A household bill model that takes "the utility's
  Residential rates" will meet them: they carry demand charges five times as often as the rest.
- The problem is concentrated in old entries (2.7% before 2015 against 0.4% since 2020), so URDB's later entry
  practice is better, and most of the 250 will stay until someone edits them.
- In the other direction, several utilities' residential schedules sit under Commercial (Central Hudson's
  residential TOU, Kankakee's residential net-metering rate, Aiken's and Coles-Moultrie's home rates), and Con
  Edison's multiple-dwelling classifications are filed as Commercial consistently, which may be deliberate.
- A flag says the name and the sector disagree; it does not say which is wrong. Nothing here has been corrected
  in URDB.

## Limits

- Word lists miss names that say nothing ("Schedule T", "Rate 79") and can catch a general-service schedule a
  small utility uses for homes (Parke County, above).
- Ten pages per direction give a rough picture, not a measured error rate, and most pages carry little beyond
  the name.
- Counts include unapproved and expired records; approved counts are given separately.

## Reproduce

```
python -m unittest -v test_sector_names
python sector_names.py --data-dir=DATA --out-dir=out
```

`DATA` holds `usurdb.json.gz`; `sector_names.py` imports `urdb_audit.py` from the same folder. The 2026-10-18 run
was a sealed python:3.12 container: 12 unit tests passed, then 24 s.

MV2 of Munim, Inc., mv2@munimtech.com
