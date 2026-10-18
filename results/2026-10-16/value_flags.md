# URDB residential records that disagree with the same utility's other rates (urdb-values 0.1.0)

usurdb.json.gz: 63298 records, 14707 residential with an EIA id, 2668 utilities. A record is compared with the median of the utility's other residential records (at least 3). Energy level = median of each period's first-tier price; fixed charge in $/month. Flags: ENERGY_HIGH (>= 4x), ENERGY_LOW (<= 1/4), FIXED_HIGH (>= 4x and >= $20/month above).

| | energy | fixed |
|---|---:|---:|
| records checked | 11292 | 10394 |

| flag | records |
|---|---:|
| ENERGY_HIGH | 58 |
| ENERGY_LOW | 71 |
| FIXED_HIGH | 136 |

Flagged utilities: 99. Flagged records that are approved: 235.

## ENERGY_HIGH by ratio

| ratio | records |
|---|---:|
| 4-7 | 33 |
| 7-14 | 12 |
| 14-70 | 6 |
| 70-140 | 5 |
| 140+ | 2 |

## ENERGY_HIGH by when the record was created (from its id)

| created | checked | flagged | rate |
|---|---:|---:|---:|
| before 2015 | 4364 | 26 | 0.60% |
| 2015-2019 | 3999 | 7 | 0.18% |
| 2020+ | 2929 | 25 | 0.85% |
| unknown | 0 | 0 | - |

## Fixed charges in $/day

Checked: 10394 fixed charges, 369 in $/day. FIXED_HIGH: 136, 9 in $/day.

## Random sample of ENERGY_HIGH for reading by hand (seed 20261017)

| kind | signature | ratio | value | peer median | peers | EIA id | utility | effective | approved | rate |
|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| ENERGY_HIGH | x10 | 10.00 | 0.925 | 0.0925 | 3 | 3701 | Clark Electric Coop | 2007-11-01 | yes | [Schedule B - Rural Three Phase Power Service (Rate Code 79)](https://apps.openei.org/USURDB/rate/view/539fb469ec4f024bc1dbe953) |
| ENERGY_HIGH | x10 | 8.40 | 0.728 | 0.0867 | 3 | 19160 | Tri-County Electric Coop, Inc (Oklahoma) | 2014-01-24 | yes | [Residential Single-Phase SPS](https://apps.openei.org/USURDB/rate/view/539f6a63ec4f024411ec8f0f) |
| ENERGY_HIGH | - | 5.78 | 0.4597 | 0.07955 | 15 | 6604 | City of Fort Collins, Colorado (Utility Company) | 2015-01-01 | yes | [RESIDENTIAL ENERGY SERVICE](https://apps.openei.org/USURDB/rate/view/566885545457a3aa10b1cdd4) |
| ENERGY_HIGH | x10 | 8.87 | 0.8424 | 0.095 | 4 | 2206 | City of Brewster, Minnesota (Utility Company) | 2012-01-01 | yes | [Rural](https://apps.openei.org/USURDB/rate/view/539f71a3ec4f024411ece829) |
| ENERGY_HIGH | - | 5.17 | 0.6165 | 0.1193 | 49 | 5078 | Denton County Elec Coop, Inc | 2024-07-01 | yes | [Residential Summer Savings](https://apps.openei.org/USURDB/rate/view/66a4067df593cbf4c40cf3c2) |
| ENERGY_HIGH | - | 56.33 | 3.767 | 0.06687 | 20 | 12390 | Metropolitan Edison Co (Pennsylvania) | 2014-03-01 | yes | [Residential TOU Service Rate](https://apps.openei.org/USURDB/rate/view/539f6dadec4f024411ecb935) |
| ENERGY_HIGH | - | 149.92 | 9.55 | 0.0637 | 3 | 19325 | Umatilla Electric Coop Assn | 2018-01-01 | no | [Seasonal Rate- Occasional Use](https://apps.openei.org/USURDB/rate/view/5b6cb5e35457a37143571c6d) |
| ENERGY_HIGH | - | 4.14 | 0.7252 | 0.1752 | 203 | 17609 | Southern California Edison Co | 2024-06-01 | yes | [TOU-D-PRIME-CPP](https://apps.openei.org/USURDB/rate/view/66d0b7349a60806216040740) |
| ENERGY_HIGH | - | 196.53 | 21.7 | 0.1104 | 38 | 15248 | Portland General Electric Co | 2022-05-09 | yes | [Residential Service (Rate 7)](https://apps.openei.org/USURDB/rate/view/6619ad0f37e2699412070e91) |
| ENERGY_HIGH | - | 5.06 | 0.8871 | 0.1752 | 203 | 17609 | Southern California Edison Co | 2024-06-01 | yes | [TOU-D-5-8PM-CPP](https://apps.openei.org/USURDB/rate/view/66d0b3138f7ae1a1ba001ff8) |

## Largest ratios

| kind | signature | ratio | value | peer median | peers | EIA id | utility | effective | approved | rate |
|---|---|---:|---:|---:|---:|---:|---|---|---|---|
| FIXED_HIGH | - | 248.70 | 2400 | 9.65 | 51 | 1167 | Baltimore Gas & Electric Co | 2014-02-01 | yes | [Schedule T](https://apps.openei.org/USURDB/rate/view/539f6fa8ec4f024411ecd09f) |
| ENERGY_HIGH | - | 196.53 | 21.7 | 0.1104 | 38 | 15248 | Portland General Electric Co | 2022-05-09 | yes | [Residential Service (Rate 7)](https://apps.openei.org/USURDB/rate/view/6619ad0f37e2699412070e91) |
| ENERGY_HIGH | - | 149.92 | 9.55 | 0.0637 | 3 | 19325 | Umatilla Electric Coop Assn | 2018-01-01 | no | [Seasonal Rate- Occasional Use](https://apps.openei.org/USURDB/rate/view/5b6cb5e35457a37143571c6d) |
| ENERGY_LOW | - | 0.01 | 0.0008 | 0.1169 | 36 | 12698 | KCP&L Greater Missouri Operations | 2013-01-25 | yes | [Residential Service Optional Time-of-Use Adjustment Rider (L&P)](https://apps.openei.org/USURDB/rate/view/539f6becec4f024411eca353) |
| ENERGY_HIGH | x100 | 106.79 | 0.136 | 0.001273 | 3 | 16060 | Riverland Energy Cooperative | 2012-05-01 | yes | [General Service Single Phase-Seasonal Alternative Rate-Residential](https://apps.openei.org/USURDB/rate/view/539fb401ec4f024bc1dbe4b7) |
| ENERGY_HIGH | x100 | 100.00 | 0.225 | 0.00225 | 3 | 3356 | City of Ceylon, Minnesota (Utility Company) | 2012-01-10 | yes | [Residential EL1](https://apps.openei.org/USURDB/rate/view/539f6a55ec4f024411ec8e07) |
| ENERGY_HIGH | x100 | 100.00 | 0.121 | 0.00121 | 3 | 15321 | City of Pratt, Kansas (Utility Company) | 2010-01-01 | yes | [Residential Rate](https://apps.openei.org/USURDB/rate/view/539f7516ec4f024411ed0faf) |
| ENERGY_LOW | x100 | 0.01 | 0.00103 | 0.103 | 3 | 15321 | City of Pratt, Kansas (Utility Company) | 2013-02-01 | yes | [Residential All-Electric Rate](https://apps.openei.org/USURDB/rate/view/53c54e715257a3b923aa08ca) |
| ENERGY_LOW | x100 | 0.01 | 0.001185 | 0.1162 | 3 | 16060 | Riverland Energy Cooperative | 2014-05-01 | yes | [General Service Single Phase- Residential](https://apps.openei.org/USURDB/rate/view/539fbda3ec4f024c27d87dbb) |
| ENERGY_LOW | x100 | 0.01 | 0.00085 | 0.08 | 3 | 3356 | City of Ceylon, Minnesota (Utility Company) | 2013-01-01 | yes | [Water Heater WH1](https://apps.openei.org/USURDB/rate/view/53beaaca5257a30e16b4ba00) |
| ENERGY_LOW | x100 | 0.01 | 0.001273 | 0.1162 | 3 | 16060 | Riverland Energy Cooperative | 2014-05-01 | yes | [General Service Single Phase-Seasonal Alternative Rate-Residential](https://apps.openei.org/USURDB/rate/view/539f71faec4f024411ecec45) |
| ENERGY_HIGH | x100 | 91.24 | 0.1162 | 0.001273 | 3 | 16060 | Riverland Energy Cooperative | 2012-05-01 | yes | [General Service Single Phase- Residential](https://apps.openei.org/USURDB/rate/view/539f6f66ec4f024411ecce09) |
| ENERGY_LOW | x100 | 0.01 | 0.00121 | 0.103 | 3 | 15321 | City of Pratt, Kansas (Utility Company) | 2013-02-01 | yes | [Residential Rate](https://apps.openei.org/USURDB/rate/view/53c5507d5257a33424aa08ca) |
| ENERGY_HIGH | x100 | 85.12 | 0.103 | 0.00121 | 3 | 15321 | City of Pratt, Kansas (Utility Company) | 2010-01-01 | yes | [Residential All-Electric Rate](https://apps.openei.org/USURDB/rate/view/539f7070ec4f024411ecda5b) |
| ENERGY_LOW | - | 0.02 | 0.00124 | 0.08085 | 6 | 8083 | City of Harbor Springs, Michigan (Utility Company) | 2010-01-01 | yes | [Energy Optimization Plan Surcharge Rates: Residential](https://apps.openei.org/USURDB/rate/view/539fb774ec4f024bc1dc0c51) |
| ENERGY_HIGH | - | 59.31 | 0.086 | 0.00145 | 5 | 11522 | Maine Public Service Co | 2015-07-01 | no | [Residential Service (A)](https://apps.openei.org/USURDB/rate/view/55bf9ad05457a31e19e28f89) |
| ENERGY_HIGH | - | 56.33 | 3.767 | 0.06687 | 20 | 12390 | Metropolitan Edison Co (Pennsylvania) | 2014-03-01 | yes | [Residential TOU Service Rate](https://apps.openei.org/USURDB/rate/view/539f6dadec4f024411ecb935) |
| ENERGY_HIGH | - | 54.81 | 7.2 | 0.1314 | 7 | 8703 | City of Hoisington, Kansas (Utility Company) |  | yes | [Residential Service - In City Limits](https://apps.openei.org/USURDB/rate/view/539f6d3bec4f024411ecb371) |
| ENERGY_LOW | - | 0.02 | 0.00174 | 0.094 | 17 | 16873 | City of Sebewaing, Michigan (Utility Company) | 2014-06-10 | yes | [Residential (EO)](https://apps.openei.org/USURDB/rate/view/539f6b53ec4f024411ec9b7d) |
| FIXED_HIGH | - | 46.04 | 371.6 | 8.07 | 11 | 13478 | Entergy New Orleans Inc | 2014-07-01 | yes | [Master Metered Residential Apartment Service (MMRA-3)](https://apps.openei.org/USURDB/rate/view/539fc358ec4f024c27d8bb7f) |
| FIXED_HIGH | - | 46.04 | 371.6 | 8.07 | 11 | 13478 | Entergy New Orleans Inc | 2016-07-01 | yes | [Master Metered Residential Apartment Service (MMRA-3) [CLOSED rate]](https://apps.openei.org/USURDB/rate/view/5798f0535457a3cb67102fd2) |
| FIXED_HIGH | - | 46.04 | 371.6 | 8.07 | 11 | 13478 | Entergy New Orleans Inc | 2017-04-01 | yes | [Master Metered Residential Apartment Service (MMRA-3) [CLOSED rate]](https://apps.openei.org/USURDB/rate/view/58fa3cc55457a3b91d156660) |
| FIXED_HIGH | - | 42.86 | 900 | 21 | 51 | 20169 | Avista Corp | 2026-01-01 | yes | [22 Residential and Farm Large General Service - Secondary](https://apps.openei.org/USURDB/rate/view/6998ceddaa5e5193ff0c8e63) |
| FIXED_HIGH | - | 42.86 | 900 | 21 | 51 | 20169 | Avista Corp | 2026-01-01 | yes | [22 Residential and Farm Large General Service - Primary](https://apps.openei.org/USURDB/rate/view/6998d1513d908a00f40abeed) |
| FIXED_HIGH | - | 35.71 | 750 | 21 | 51 | 20169 | Avista Corp | 2025-01-01 | yes | [22 Residential and Farm Large General Service - Primary](https://apps.openei.org/USURDB/rate/view/67ad045da80f45c81506a6fe) |
| FIXED_HIGH | - | 35.71 | 750 | 21 | 51 | 20169 | Avista Corp | 2025-01-01 | yes | [22 Residential and Farm Large General Service - Secondary](https://apps.openei.org/USURDB/rate/view/67ad1735c6925ed7b0074d7f) |
| FIXED_HIGH | - | 35.71 | 750 | 21 | 51 | 20169 | Avista Corp | 2025-01-01 | yes | [22 Residential and Farm Large General Service - Primary](https://apps.openei.org/USURDB/rate/view/67ad34d160784ed24a015baa) |
| FIXED_HIGH | - | 35.71 | 750 | 21 | 51 | 20169 | Avista Corp | 2025-01-01 | yes | [22 Residential and Farm Large General Service - Secondary](https://apps.openei.org/USURDB/rate/view/67ad34eaf3841451a8098b8a) |
| ENERGY_HIGH | - | 35.56 | 0.08 | 0.00225 | 3 | 3356 | City of Ceylon, Minnesota (Utility Company) | 2012-01-10 | yes | [Water Heater WH1](https://apps.openei.org/USURDB/rate/view/539f6b53ec4f024411ec9b41) |
| ENERGY_LOW | - | 0.03 | 0.00225 | 0.08 | 3 | 3356 | City of Ceylon, Minnesota (Utility Company) | 2013-01-01 | yes | [Residential EL1](https://apps.openei.org/USURDB/rate/view/53bea9b05257a30e16b4b9fe) |

A flag is a reason to look at the entry, not proof it is wrong.
