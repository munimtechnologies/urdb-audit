# URDB residential tariffs vs EIA-861 average prices (urdb-price 0.2.0)

URDB usurdb.json.gz read 2026-10-16; EIA-861 Sales_Ult_Cust_2025.xlsx. Ratio = bill per kWh from the URDB standard residential rate at the utility's average household use / EIA-861 bundled residential revenue per kWh. Core group: in-scope utilities where at least 90% of residential customers are bundled. Shares of customers unless noted.

In scope: 1206 utilities, 133,753,618 residential customers (of 1276 and 142,143,165).

| group | utilities | customers | priced customers | p25 | median | p75 | median by utility | within 10% | within 25% | below 0.75 | above 1.25 | outside 0.5-2 (utilities) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| core | 1178 | 99,690,739 | 87.4% | 0.86 | 0.98 | 1.10 | 0.83 | 42.7% | 88.1% | 8.5% | 3.4% | 43 |
| retail choice (bundled < 90%) | 28 | 34,062,879 | 83.5% | 1.06 | 1.06 | 1.09 | 1.06 | 64.4% | 70.5% | 12.7% | 16.9% | 0 |

## Core, by the chosen rate's effective year

| group | utilities | customers | priced customers | p25 | median | p75 | median by utility | within 10% | within 25% | below 0.75 | above 1.25 | outside 0.5-2 (utilities) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2025+ | 100 | 61,471,880 | 100.0% | 0.92 | 1.04 | 1.11 | 1.01 | 53.0% | 95.1% | 0.3% | 4.6% | 2 |
| 2023-2024 | 16 | 3,272,180 | 100.0% | 0.90 | 0.90 | 1.11 | 0.97 | 14.1% | 100.0% | 0.0% | 0.0% | 0 |
| before 2023 | 767 | 22,427,024 | 100.0% | 0.71 | 0.81 | 0.88 | 0.81 | 18.7% | 67.3% | 32.0% | 0.7% | 41 |

## Core, by OpenEI's annual-update list

| group | utilities | customers | priced customers | p25 | median | p75 | median by utility | within 10% | within 25% | below 0.75 | above 1.25 | outside 0.5-2 (utilities) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| listed | 88 | 69,230,784 | 94.0% | 0.92 | 1.03 | 1.11 | 1.01 | 49.9% | 93.9% | 1.9% | 4.2% | 2 |
| not listed | 1090 | 30,459,955 | 72.4% | 0.74 | 0.82 | 0.91 | 0.82 | 21.5% | 71.1% | 27.9% | 1.0% | 41 |

## Core, by ownership

| group | utilities | customers | priced customers | p25 | median | p75 | median by utility | within 10% | within 25% | below 0.75 | above 1.25 | outside 0.5-2 (utilities) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cooperative | 550 | 18,679,407 | 67.7% | 0.75 | 0.83 | 0.94 | 0.81 | 26.1% | 72.8% | 26.4% | 0.8% | 14 |
| Federal | 2 | 28,371 | 100.0% | 0.31 | 0.75 | 0.75 | 0.31 | 0.0% | 57.6% | 42.4% | 0.0% | 1 |
| Investor Owned | 113 | 62,503,155 | 93.6% | 0.92 | 1.04 | 1.11 | 0.95 | 44.7% | 92.1% | 3.1% | 4.8% | 8 |
| Municipal | 455 | 13,430,565 | 89.2% | 0.76 | 0.89 | 0.98 | 0.83 | 46.1% | 83.4% | 16.1% | 0.6% | 18 |
| Political Subdivision | 52 | 3,775,849 | 72.0% | 0.95 | 0.97 | 0.98 | 0.88 | 76.1% | 91.7% | 8.3% | 0.0% | 2 |
| State | 6 | 1,273,392 | 100.0% | 1.14 | 1.14 | 1.14 | 0.82 | 14.8% | 96.5% | 3.5% | 0.0% | 0 |

## Core customers with no priced rate, by reason

| reason | customers |
|---|---:|
| no residential rate in effect | 7,834,881 |
| optional or special rate (name) | 4,023,369 |
| time-of-use | 527,829 |
| demand charge | 133,576 |

## Lowest ratios (core, 10,000+ customers)

| EIA id | utility | states | customers | EIA $/kWh | URDB $/kWh | ratio | fixed $/month | kWh/month | effective | rate |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 28978 | City of San Marcos - (TX) | TX | 22,362 | 0.127 | 0.021 | 0.16 | 0.00 | 915 | 2014-03-01 | [Residential Services](https://apps.openei.org/USURDB/rate/view/539f73d4ec4f024411ed0179) |
| 16060 | Riverland Energy Cooperative | WI | 19,120 | 0.162 | 0.033 | 0.20 | 33.60 | 1061 | 2014-05-01 | [General Service Single Phase- Residential](https://apps.openei.org/USURDB/rate/view/539fbda3ec4f024c27d87dbb) |
| 12351 | City of Mesa - (AZ) | AZ | 15,507 | 0.206 | 0.052 | 0.25 | 6.50 | 822 | 2014-08-01 | [Residential Service - Standard Offer](https://apps.openei.org/USURDB/rate/view/5405d1ed5257a3d222af34b1) |
| 7785 | Gulf Coast Electric Coop, Inc | FL | 21,703 | 0.149 | 0.042 | 0.28 | 30.00 | 1195 | 2012-06-30 | [Schedule A Residential Service](https://apps.openei.org/USURDB/rate/view/539f7171ec4f024411ece5c5) |
| 2502 | Buckeye Rural Elec Coop, Inc | OH | 16,056 | 0.205 | 0.062 | 0.30 | 22.00 | 1092 | 2015-04-01 | [Residential rate schedule](https://apps.openei.org/USURDB/rate/view/55c4e9435457a37b7de28f88) |
| 19604 | USBIA-San Carlos Project | AZ | 12,018 | 0.164 | 0.051 | 0.31 | 10.00 | 865 | 2006-03-06 | [Residential Service](https://apps.openei.org/USURDB/rate/view/539f746aec4f024411ed07bd) |
| 392 | Alpena Power Co | MI | 13,754 | 0.187 | 0.065 | 0.35 | 5.00 | 533 | 2012-01-01 | [Residential Service (Distribution Only)](https://apps.openei.org/USURDB/rate/view/539f7338ec4f024411ecfa09) |
| 13830 | Nueces Electric Cooperative | TX | 49,903 | 0.114 | 0.040 | 0.35 | 17.50 | 1309 | 2009-11-20 | [Single Phase General Service-Residential](https://apps.openei.org/USURDB/rate/view/539fc8e4ec4f024d2f53eba6) |
| 19578 | Upper Peninsula Power Company | MI | 47,805 | 0.280 | 0.103 | 0.37 | 12.00 | 447 | 2015-07-01 | [Residential Service A-1](https://apps.openei.org/USURDB/rate/view/559a9e785457a35027271883) |
| 3282 | Central Texas Elec Coop, Inc | TX | 40,305 | 0.122 | 0.046 | 0.38 | 22.50 | 1074 | 2013-03-31 | [General Service](https://apps.openei.org/USURDB/rate/view/539f6a64ec4f024411ec8f35) |
| 14154 | Orange & Rockland Utils Inc | NY | 213,057 | 0.262 | 0.105 | 0.40 | 20.00 | 694 | 2015-07-01 | [SC1 Residential - Unbundled Service](https://apps.openei.org/USURDB/rate/view/5592d1285457a3b525ce826d) |
| 20481 | City of Westfield - (MA) | MA | 16,386 | 0.185 | 0.075 | 0.41 | 4.25 | 678 | 2015-08-01 | [Residential Rate #E11/12](https://apps.openei.org/USURDB/rate/view/55e0a92f5457a3b16b687724) |
| 20230 | Weatherford Mun Utility System | TX | 14,661 | 0.128 | 0.053 | 0.42 | 11.75 | 1153 | 2014-09-30 | [Residential service](https://apps.openei.org/USURDB/rate/view/5453cf495257a3b73d0b7177) |
| 3762 | City of Cleveland - (OH) | OH | 64,905 | 0.164 | 0.070 | 0.43 | 0.00 | 511 | 2006-06-30 | [Residential](https://apps.openei.org/USURDB/rate/view/5b7c49465457a3ef050a2ad1) |
| 3641 | Claiborne Electric Coop, Inc | LA | 21,354 | 0.133 | 0.060 | 0.45 | 12.00 | 1150 | 2012-12-01 | [Residential](https://apps.openei.org/USURDB/rate/view/539fcac1ec4f024d2f53fef6) |
| 14775 | People's Electric Cooperative | OK | 14,774 | 0.156 | 0.071 | 0.45 | 8.00 | 1388 | 2010-01-01 | [Residential Single-Phase](https://apps.openei.org/USURDB/rate/view/539f6ef0ec4f024411ecc891) |
| 1300 | City of Bartow - (FL) | FL | 11,763 | 0.117 | 0.054 | 0.46 | 8.00 | 1163 | 2011-12-01 | [Residential](https://apps.openei.org/USURDB/rate/view/539f6e6cec4f024411ecc1df) |
| 20885 | Withlacoochee River Elec Coop | FL | 231,677 | 0.137 | 0.064 | 0.46 | 18.00 | 1248 | 2010-01-01 | [Residential Service](https://apps.openei.org/USURDB/rate/view/539fc15dec4f024c27d8a615) |
| 17612 | Bear Valley Electric Service | CA | 23,395 | 0.411 | 0.192 | 0.47 | 6.30 | 298 | 2013-05-01 | [D Domestic Service Single Family Accomodation](https://apps.openei.org/USURDB/rate/view/539f6a46ec4f024411ec8db1) |
| 5063 | City of Denton - (TX) | TX | 63,757 | 0.136 | 0.064 | 0.47 | 8.25 | 940 | 2013-10-01 | [Residential- Single Phase](https://apps.openei.org/USURDB/rate/view/539fca61ec4f024d2f53fb54) |

## Highest ratios (core, 10,000+ customers)

| EIA id | utility | states | customers | EIA $/kWh | URDB $/kWh | ratio | fixed $/month | kWh/month | effective | rate |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 5832 | Elmhurst Mutual Power & Light Co | WA | 15,538 | 0.087 | 0.514 | 5.92 | 14.00 | 1256 | 2014-06-09 | [Class 1 -Residential Service Single Phase](https://apps.openei.org/USURDB/rate/view/539f72d2ec4f024411ecf591) |
| 19160 | Tri-County Electric Coop, Inc (OK) | CO KS NM OK TX | 16,423 | 0.159 | 0.757 | 4.74 | 20.00 | 699 | 2014-01-24 | [Residential Single-Phase SPS](https://apps.openei.org/USURDB/rate/view/539f6a63ec4f024411ec8f0f) |
| 803 | Arizona Public Service Co | AZ | 1,287,097 | 0.170 | 0.439 | 2.58 | 11.02 | 966 | 2026-02-01 | [Fixed Energy Charge Plan (R-1) Small Tier 1](https://apps.openei.org/USURDB/rate/view/69a7070968741bcb070c9ce9) |
| 12686 | Mississippi Power Co | MS | 158,206 | 0.157 | 0.337 | 2.15 | 253.85 | 1139 | 2026-01-13 | [Residential Electric Service (R-60) Single-Phase](https://apps.openei.org/USURDB/rate/view/69939970bfc01d729f0a6948) |
| 18488 | City of Taunton - (MA) | MA | 34,952 | 0.188 | 0.372 | 1.98 | 14.88 | 693 | 2016-02-01 | [Residential Service- Additional](https://apps.openei.org/USURDB/rate/view/65496a217a0780a3360a28ee) |
| 10171 | Kentucky Utilities Co | KY VA | 476,780 | 0.121 | 0.229 | 1.90 | 13.70 | 1168 | 2025-03-03 | [Residential Service](https://apps.openei.org/USURDB/rate/view/67d3314ca79c57135b0f1edf) |
| 3249 | Central Hudson Gas & Elec Corp | NY | 270,607 | 0.277 | 0.463 | 1.67 | 22.50 | 696 | 2026-03-12 | [S.C. No. 1 Residential](https://apps.openei.org/USURDB/rate/view/69d3d525c9ba50cb2d0b2f7a) |
| 18312 | Sun Prairie Utilities | WI | 17,082 | 0.121 | 0.201 | 1.66 | 7.00 | 611 | 2014-01-06 | [Residential Single Phase](https://apps.openei.org/USURDB/rate/view/539f6f33ec4f024411eccbad) |
| 9191 | Idaho Power Co | ID OR | 554,211 | 0.118 | 0.178 | 1.51 | 15.00 | 904 | 2025-02-01 | [Schedule 1 - Residential Service](https://apps.openei.org/USURDB/rate/view/6850a2359670d5240a0049af) |
| 6395 | Flathead Electric Coop Inc | MT | 64,334 | 0.100 | 0.140 | 1.40 | 22.71 | 1184 | 2015-05-31 | [Residential Service Single Phase RES51](https://apps.openei.org/USURDB/rate/view/5629660f5457a31354418740) |
| 8973 | Town of Hudson - (MA) | MA | 11,582 | 0.131 | 0.177 | 1.34 | 8.57 | 779 | 2014-05-21 | [Residential Rates - Three Residential Units - One Meter](https://apps.openei.org/USURDB/rate/view/539fb9b6ec4f024bc1dc259b) |
| 13809 | NorthWestern Energy - (SD) | SD | 51,787 | 0.134 | 0.179 | 1.34 | 7.00 | 939 | 2025-05-01 | [Rate 10: Residential Electric](https://apps.openei.org/USURDB/rate/view/68a2da0765a327e30509d9cc) |
| 15500 | Puget Sound Energy Inc | WA | 1,104,338 | 0.170 | 0.207 | 1.22 | 7.49 | 863 | 2026-03-21 | [7 (Residential Service - Single Phase)](https://apps.openei.org/USURDB/rate/view/69ef9ad6ca9e815b0e0a185a) |
| 5109 | DTE Electric Company | MI | 2,078,328 | 0.202 | 0.244 | 1.20 | 9.75 | 623 | 2026-04-01 | [Residential Service Rate - (Full Service) - D1](https://apps.openei.org/USURDB/rate/view/69e681d00b9e1bb34f0912d9) |
| 4254 | Consumers Energy Co - (MI) | MI | 1,662,741 | 0.207 | 0.243 | 1.18 | 8.73 | 649 | 2025-01-01 | [Residential Service Secondary Non-Transmitting Meter Rate (RSM)](https://apps.openei.org/USURDB/rate/view/6793f1d7055fb118920d2308) |
| 5760 | City of Elizabeth City - (NC) | NC | 11,554 | 0.120 | 0.141 | 1.17 | 10.00 | 1144 | 2012-05-01 | [RESIDENTIAL SERVICE - RS1](https://apps.openei.org/USURDB/rate/view/539f71faec4f024411ecec25) |
| 13337 | Nebraska Public Power District | NE SD | 75,267 | 0.109 | 0.128 | 1.17 | 20.75 | 958 | 2017-01-01 | [Residential Service](https://apps.openei.org/USURDB/rate/view/58d29f125457a38e36d557ef) |
| 10966 | City of Lexington - (NC) | NC | 18,282 | 0.116 | 0.135 | 1.16 | 19.00 | 1125 | 2014-07-01 | [Residential- All Electric](https://apps.openei.org/USURDB/rate/view/539f6becec4f024411eca33f) |
| 232 | City of Albemarle - (NC) | NC | 11,302 | 0.113 | 0.130 | 1.15 | 12.37 | 1100 | 2014-06-30 | [RESIDENTIAL SERVICE - SCHEDULE RS](https://apps.openei.org/USURDB/rate/view/548a0ac05357a30238f0c30c) |
| 19840 | Valley Electric Assn, Inc | CA NV | 22,740 | 0.153 | 0.176 | 1.15 | 35.00 | 1129 | 2024-01-01 | [Residential Service](https://apps.openei.org/USURDB/rate/view/66a13c7501e0b9f62c0545fc) |

## Rates moved to the EIA id they serve

| URDB id | to EIA id | URDB utility name contains | kind | rates moved | not moved because |
|---:|---:|---|---|---:|---|
| 7801 | 6452 | gulf power | merged | 0 | no rate in effect under the old id whose name contains 'gulf power' |
| 12390 | 66101 | metropolitan edison | merged | 2 | - |
| 14711 | 66101 | pennsylvania electric | merged | 8 | - |
| 14716 | 66101 | pennsylvania power | merged | 4 | - |
| 20387 | 66101 | west penn | merged | 0 | no rate in effect under the old id whose name contains 'west penn' |
| 5416 | 3046 | progress energy carolinas | filed under another id | 20 | - |

Utilities that received moved rates:

| EIA id | utility | states | customers | EIA $/kWh | URDB $/kWh | ratio | fixed $/month | kWh/month | effective | rate |
|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|
| 3046 | Duke Energy Progress - (NC) | NC SC | 1,527,825 | 0.151 | 0.161 | 1.07 | 11.78 | 1061 | 2026-02-01 | [Residential Service (RES-55) Single Phase](https://apps.openei.org/USURDB/rate/view/69bd6fcabeca13d34008ca0a) |
| 66101 | FirstEnergy Pennsylvania Electric Co | NY PA | 1,812,335 | 0.188 | 0.110 | 0.59 | 6.36 | 884 | 2016-06-01 | [Residential Service](https://apps.openei.org/USURDB/rate/view/59775e815457a3dd4123732c) |

A ratio far from 1 is a reason to look at the URDB entry, not proof it is wrong: EIA's average covers every residential rate and the year 2025, and this bills one flat month of average use.
