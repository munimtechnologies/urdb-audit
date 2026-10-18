# URDB records whose name disagrees with their sector (urdb-sectors 0.1.0)

usurdb.json.gz: 63298 records. RES_NAMED_NONRES = sector Residential, name has a non-residential word and no residential word. NONRES_NAMED_RES = sector Commercial or Industrial, name has a residential word and no non-residential word. A flag says the name and the sector disagree, not which one is wrong.

## Name words by sector

| sector | records | residential word only | non-residential only | both | neither |
|---|---:|---:|---:|---:|---:|
| Commercial | 30693 | 391 | 21362 | 94 | 8846 |
| Residential | 14707 | 12485 | 250 | 307 | 1665 |
| Industrial | 11497 | 6 | 8193 | 1 | 3297 |
| Lighting | 6380 | 30 | 5347 | 83 | 920 |
| (none) | 21 | 0 | 4 | 0 | 17 |

| flag | records |
|---|---:|
| NONRES_NAMED_RES | 397 |
| RES_NAMED_NONRES | 250 |

## Residential records named as non-residential

250 records (1.70% of Residential) at 118 utilities; 243 approved (97.20%). With a demand charge: 22.80% (other Residential records: 4.59%). Minimum demand of 50 kW or more: 7. Description has a non-residential word: 93, a residential word: 43 (of 161 with a description).

| created (from id) | residential | flagged | rate |
|---|---:|---:|---:|
| before 2015 | 7475 | 201 | 2.69% |
| 2015-2019 | 4262 | 37 | 0.87% |
| 2020+ | 2970 | 12 | 0.40% |
| unknown | 0 | 0 | - |

Top 10 utilities hold 27.60% of these records:

| utility | EIA id | records |
|---|---:|---:|
| Sierra Pacific Power Co (Nevada) | 17166 | 13 |
| Cornhusker Public Power Dist | 4373 | 11 |
| Sumter Electric Coop, Inc | 18304 | 8 |
| PacifiCorp (Wyoming) | 14354 | 8 |
| Big Horn Rural Electric Co | 1675 | 6 |
| Orange & Rockland Utils Inc | 14154 | 6 |
| San Miguel Power Assn, Inc | 16622 | 5 |
| Harney Electric Coop, Inc (Nevada) | 11589 | 4 |
| Nodak Electric Coop Inc | 12301 | 4 |
| Cotton Electric Coop, Inc | 4401 | 4 |

Words that matched: general serv 152, irrigat 39, commercial 24, gs 17, power service 12, pumping 10, small power 5, government 4, industrial 3, gs2 3, non-res 3, street light 2, oil field 1, area light 1, gs1 1, gs3 1, nonres 1, business 1, public authorit 1

## Random sample for reading by hand (seed 20261018)

| kind | utility | EIA id | effective | approved | demand charge | rate |
|---|---|---:|---|---|---|---|
| RES_NAMED_NONRES | Sierra Pacific Power Co (Nevada) | 17166 | 2017-01-01 | yes | no | [OGS-1 TOU - Optional General Service Time of Use](https://apps.openei.org/USURDB/rate/view/58a393eb5457a3627071d20a) |
| RES_NAMED_NONRES | Parke County Rural E M C | 14471 | 2014-07-01 | yes | no | [Single Phase General Service Rate (Rate 1)](https://apps.openei.org/USURDB/rate/view/53cec3d25257a31c7c503cf8) |
| RES_NAMED_NONRES | City of Mount Hope, Kansas (Utility Company) | 13035 | - | yes | no | [Government facilities](https://apps.openei.org/USURDB/rate/view/539f71a3ec4f024411ece7ed) |
| RES_NAMED_NONRES | Cass County Electric Coop Inc | 24949 | 2011-07-01 | yes | no | [Rate 102 (Small single-phase commercial)](https://apps.openei.org/USURDB/rate/view/539fb422ec4f024bc1dbe5cf) |
| RES_NAMED_NONRES | Tipmont Rural Elec Member Corp | 18940 | 2014-07-01 | yes | no | [SCHEDULE 1:General Service (Under 50 KW)-Time of Use (Single Phase)](https://apps.openei.org/USURDB/rate/view/53c7f7d95257a3615c4c6fef) |
| RES_NAMED_NONRES | City of Mt Pleasant, Iowa (Utility Company) | 13038 | 2010-07-01 | yes | no | [Commercial Electric Heat - One Meter Service](https://apps.openei.org/USURDB/rate/view/539f6cfaec4f024411ecb091) |
| RES_NAMED_NONRES | KCP&L Greater Missouri Operations | 12698 | 2017-03-01 | yes | no | [General Service Time-of-Day-Frozen (GMO)](https://apps.openei.org/USURDB/rate/view/59023d315457a37968cd3b42) |
| RES_NAMED_NONRES | Sussex Rural Electric Coop Inc | 40299 | 2014-01-01 | yes | no | [General Service Schedule A](https://apps.openei.org/USURDB/rate/view/539fba7bec4f024bc1dc2e83) |
| RES_NAMED_NONRES | Atchison-Holt Electric Coop (Iowa) | 942 | 2012-04-01 | yes | no | [GS-Single Phase-Rate 01](https://apps.openei.org/USURDB/rate/view/539fbdb6ec4f024c27d87ebf) |
| RES_NAMED_NONRES | San Miguel Power Assn, Inc | 16622 | 2025-05-01 | yes | no | [General Service Non-Demand TOU](https://apps.openei.org/USURDB/rate/view/681a518c4fe44610ca022238) |

## Commercial and Industrial records named as residential

397 records (0.94% of Commercial + Industrial; Commercial 391, Industrial 6) at 91 utilities; 392 approved.

Random sample (seed 20261018):

| kind | utility | EIA id | effective | approved | demand charge | rate |
|---|---|---:|---|---|---|---|
| NONRES_NAMED_RES | Aiken Electric Coop Inc | 162 | 2013-01-01 | yes | no | [Good Cents - Improved Home Program](https://apps.openei.org/USURDB/rate/view/539fc204ec4f024c27d8ad21) |
| NONRES_NAMED_RES | Consolidated Edison Co-NY Inc | 4226 | 2017-09-01 | yes | yes | [SC 8 - Multiple Dwellings Redistribution TOD Service [Westchester]](https://apps.openei.org/USURDB/rate/view/59bc0e0f5457a3571242da68) |
| NONRES_NAMED_RES | Coles-Moultrie Electric Coop | 3931 | 2012-03-01 | yes | no | [SCHEDULE EHA All-Electric Controlled Residential Apartments](https://apps.openei.org/USURDB/rate/view/539f71e9ec4f024411eceb89) |
| NONRES_NAMED_RES | Central Hudson Gas & Elec Corp | 3249 | 2018-09-01 | yes | no | [S.C. No. 6 Residential Time-of-Use (initiated after 12/1/17)](https://apps.openei.org/USURDB/rate/view/5bb64a9d5457a37e1b68a12b) |
| NONRES_NAMED_RES | Consolidated Edison Co-NY Inc | 4226 | 2019-05-01 | yes | yes | [SC-12 - Multiple Dwellings Space Heating Low Tension Service [Westchester]](https://apps.openei.org/USURDB/rate/view/5cd2f0685457a3fe7154e9d1) |
| NONRES_NAMED_RES | Consolidated Edison Co-NY Inc | 4226 | 2022-08-31 | yes | yes | [SC-12 - Multiple Dwellings Space Heating TOD Service [Westchester]](https://apps.openei.org/USURDB/rate/view/63112cbb7ba4d524a82241da) |
| NONRES_NAMED_RES | Consolidated Edison Co-NY Inc | 4226 | 2014-04-14 | yes | yes | [SC 8 - Multiple Dwellings Low Tension Service Contract Demand Less Than 1500 kW](https://apps.openei.org/USURDB/rate/view/539fb834ec4f024bc1dc1447) |
| NONRES_NAMED_RES | Kankakee Valley Rural E M C | 9999 | 2012-05-01 | yes | no | [Rate Schedule R-NM: Residential Net Metering Service](https://apps.openei.org/USURDB/rate/view/539fc909ec4f024d2f53ed3c) |
| NONRES_NAMED_RES | Mecklenburg Electric Coop, Inc | 12260 | 2009-04-01 | yes | yes | [SCHEDULE R-U HOME AND FARM SERVICE Single Phase](https://apps.openei.org/USURDB/rate/view/539f7161ec4f024411ece517) |
| NONRES_NAMED_RES | Consolidated Edison Co-NY Inc | 4226 | 2023-10-01 | yes | yes | [SC-12 - Multiple Dwellings Space Heating High Tension Service [Westchester]](https://apps.openei.org/USURDB/rate/view/654543d2c23c3ff1e80338f4) |

Rule self-check violations: 0.

A flag is a reason to look at the record, not proof its sector is wrong.
