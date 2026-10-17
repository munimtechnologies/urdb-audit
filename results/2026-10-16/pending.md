# URDB's review queue and residential freshness (urdb-pending 0.1.0)

Bulk file usurdb.json.gz, read 2026-10-16. 63298 records, 4360 with approved = false (6.9%).

Unapproved by sector: Commercial 2708, Residential 864, Industrial 742, Lighting 36, - 10.

Unapproved by year of newest revision: 2015 302, 2016 214, 2017 629, 2018 843, 2019 444, 2020 139, 2021 57, 2022 353, 2023 228, 2024 193, 2025 806, 2026 152 (no revision date: 0). Median age 2709 days; 176 revised in the last 365 days.

Unapproved by effective year: 1992 1, 1995 1, 1999 3, 2001 1, 2006 14, 2007 3, 2008 14, 2009 18, 2010 23, 2011 20, 2012 56, 2013 83, 2014 122, 2015 379, 2016 647, 2017 391, 2018 653, 2019 438, 2020 86, 2021 66, 2022 196, 2023 295, 2024 412, 2025 327, 2026 61, none 50.

End before start: 130. Same utility number, rate name, effective date and sector as an approved record: 103.

## Residential customers at a utility whose newest residential rate is effective 2025+

In-scope long-form utilities from utilities.csv (1206 rows; approved-only newest date mismatches: 0).

| scenario | all | listed | unlisted | old-or-none, all |
|---|---:|---:|---:|---:|
| approved | 67.9% | 85.8% | 7.6% | 23.3% |
| with_pending | 72.7% | 91.7% | 8.5% | 20.8% |
| with_pending_and_progress | 73.8% | 93.2% | 8.5% | 19.7% |

## Utilities whose newest residential date would move if pending records were approved

58 utilities, 9,980,637 customers; 13 of them (6,396,039 customers) would cross into 2025+ (listed 10, unlisted 3).

| EIA id | name | customers | listed | approved newest | pending newest | pending records | pending revised |
|---:|---|---:|---|---|---|---:|---|
| 15270 | Potomac Electric Power Co | 883,572 | yes | 2025-08-01 | 2026-02-01 | 25 | 2026-02-13 |
| 733 | Appalachian Power Co | 815,235 | yes | 2023-02-01 | 2025-10-31 | 8 | 2025-12-12 |
| 18454 | Tampa Electric Co | 768,806 | yes | 2023-01-01 | 2025-06-01 | 9 | 2025-07-14 |
| 3542 | Duke Energy Ohio Inc | 700,265 | yes | 2022-09-30 | 2026-01-02 | 22 | 2026-01-22 |
| 3755 | Cleveland Electric Illum Co | 677,581 | yes | 2023-01-01 | 2025-07-01 | 5 | 2025-07-15 |
| 814 | Entergy Arkansas LLC | 612,255 | yes | 2022-11-03 | 2025-04-01 | 24 | 2025-06-27 |
| 16534 | Sacramento Municipal Util Dist | 601,275 | yes | 2023-01-01 | 2025-05-01 | 5 | 2025-09-09 |
| 9324 | Indiana Michigan Power Co | 537,980 | yes | 2022-06-30 | 2025-05-01 | 8 | 2025-08-26 |
| 15474 | Public Service Co of Oklahoma | 506,245 | yes | 2022-01-31 | 2025-06-30 | 7 | 2025-11-17 |
| 4922 | Dayton Power & Light Co | 469,317 | yes | 2023-01-01 | 2025-07-01 | 11 | 2025-07-24 |
| 13756 | Northern Indiana Pub Serv Co | 433,889 | yes | 2022-05-31 | 2025-07-01 | 7 | 2025-07-22 |
| 14154 | Orange & Rockland Utils Inc | 213,057 | no | 2015-07-01 | 2018-06-01 | 8 | 2018-10-29 |
| 3757 | Clay Electric Cooperative, Inc - (FL) | 173,966 | no | 2013-10-01 | 2018-01-01 | 2 | 2025-09-23 |
| 11479 | Madison Gas & Electric Co | 148,482 | no | 2015-01-01 | 2022-01-01 | 6 | 2022-12-10 |
| 9216 | Imperial Irrigation District | 142,916 | no | 2015-01-01 | 2015-01-01 | 1 | 2018-05-31 |
| 19446 | Duke Energy Kentucky | 140,950 | no | 2017-03-01 | 2018-05-01 | 1 | 2018-05-25 |
| 10623 | City of Lakeland - (FL) | 122,506 | no | 2018-12-01 | 2025-01-01 | 2 | 2025-04-08 |
| 18085 | South Central Power Company | 118,458 | no | 2017-01-01 | 2017-09-01 | 1 | 2018-06-21 |
| 590 | City of Anaheim - (CA) | 107,148 | no | 2013-08-01 | 2018-05-01 | 7 | 2025-10-20 |
| 12745 | Modesto Irrigation District | 104,671 | no | 2013-04-01 | 2016-01-01 | 2 | 2018-06-21 |
| 6342 | First Electric Coop Corp | 96,685 | no | - | 2025-04-01 | 2 | 2025-08-20 |
| 19728 | UNS Electric, Inc | 95,288 | no | 2014-06-01 | 2023-01-01 | 5 | 2023-01-24 |
| 13716 | North Georgia Elec Member Corp | 90,932 | no | 2014-07-01 | 2018-06-01 | 1 | 2018-06-18 |
| 6411 | Flint Electric Membership Corp | 85,358 | no | 2014-04-01 | 2018-04-01 | 3 | 2018-07-25 |
| 3841 | Coast Electric Power Assn - (MS) | 84,194 | no | 2014-01-01 | 2017-01-01 | 2 | 2018-07-23 |
| 19281 | Turlock Irrigation District | 80,976 | no | 2009-01-01 | 2015-01-01 | 6 | 2018-07-24 |
| 8287 | Hawaii Electric Light Co Inc | 79,318 | no | 2015-06-01 | 2023-10-01 | 7 | 2023-10-25 |
| 13441 | New Hampshire Elec Coop Inc | 74,619 | no | 2013-05-01 | 2018-08-01 | 10 | 2018-10-10 |
| 9777 | Johnson City - (TN) | 72,729 | no | 2013-08-01 | 2018-08-01 | 1 | 2018-08-15 |
| 5399 | Duck River Elec Member Corp | 71,969 | no | 2014-05-01 | 2018-08-01 | 2 | 2018-08-09 |
| 7639 | Greenville Utilities Comm | 66,779 | no | 2013-04-01 | 2018-07-01 | 2 | 2025-02-24 |
| 16213 | Rockland Electric Co | 66,678 | no | 2015-02-01 | 2018-08-01 | 6 | 2018-10-17 |
| 6395 | Flathead Electric Coop Inc | 64,334 | no | 2015-05-31 | 2020-05-31 | 8 | 2021-01-04 |
| 10906 | City of Lenoir - (TN) | 63,379 | no | 2013-12-01 | 2017-08-01 | 1 | 2018-08-20 |
| 20130 | Warren Rural Elec Coop Corp | 61,500 | no | 2016-10-01 | 2017-10-01 | 1 | 2018-08-14 |
| 9096 | City of Lafayette - (LA) | 60,634 | no | 2014-05-23 | 2017-11-01 | 2 | 2018-08-09 |
| 17561 | South Plains Electric Coop Inc | 58,726 | no | 2010-06-01 | 2017-11-01 | 6 | 2018-10-15 |
| 16655 | City of Santa Clara - (CA) | 54,000 | no | 2017-01-01 | 2025-01-01 | 4 | 2025-11-04 |
| 12651 | Minnesota Valley Electric Coop | 43,682 | no | - | 2015-04-01 | 1 | 2015-04-01 |
| 4618 | Cullman Electric Coop, Inc | 40,027 | no | 2012-10-01 | 2015-08-01 | 1 | 2015-08-25 |

approved = false may also mean a draft or a rejected entry, so the with-pending rows are an upper bound. Nothing here was checked against tariff sheets.
