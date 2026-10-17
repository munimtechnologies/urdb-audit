# URDB freshness, weighted by residential customers (urdb-fresh 0.2.0)

EIA-861 2025 (Sales_Ult_Cust_2025.xlsx, sheet States): 1276 utilities with residential customers, 142,143,165 customers (Bundled + Delivery). State adjustment rows hold 3,375,371 more and Energy-only rows 13,927,016; neither is matched.

URDB (usurdb.json.gz, read 2026-10-16): 63298 records, 13843 residential, 0 residential without an EIA id, 778 residential without an effective date, 2648 residential utilities.

| group | utilities | customers | share of customers | has a URDB residential rate | median newest effective year | newest effective 2025+ | newest effective before 2023 or none | median newest revision year | newest revision 2025+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 1276 | 142,143,165 | 100.0% | 91.5% | 2025 | 63.9% | 27.8% | 2025 | 66.6% |
| listed by OpenEI as updated annually | 111 | 103,141,027 | 72.6% | 98.5% | 2026 | 85.8% | 4.2% | 2026 | 87.8% |
| not listed | 1165 | 39,002,138 | 27.4% | 72.9% | 2015 | 5.9% | 90.2% | 2017 | 10.4% |

## Newest residential effective date, share of residential customers

| year | all | listed | not listed | utilities (all) |
|---|---:|---:|---:|---:|
| 2026+ | 36.4% | 50.0% | 0.5% | 50 |
| 2025 | 27.4% | 35.8% | 5.4% | 82 |
| 2024 | 5.4% | 6.5% | 2.8% | 15 |
| 2023 | 2.9% | 3.6% | 1.1% | 17 |
| 2021-2022 | 2.2% | 2.7% | 1.0% | 13 |
| 2016-2020 | 5.0% | 0.0% | 18.4% | 113 |
| before 2016 | 11.4% | 0.0% | 41.6% | 764 |
| no date | 0.6% | 0.0% | 2.2% | 53 |
| no residential rate | 8.5% | 1.5% | 27.1% | 169 |

## Newest revision date of any residential rate, share of residential customers

| year | all | listed | not listed | utilities (all) |
|---|---:|---:|---:|---:|
| 2026+ | 41.7% | 56.6% | 2.3% | 74 |
| 2025 | 24.9% | 31.2% | 8.1% | 88 |
| 2024 | 7.8% | 10.4% | 0.7% | 16 |
| 2023 | 0.6% | 0.3% | 1.4% | 14 |
| 2021-2022 | 0.5% | 0.0% | 2.0% | 11 |
| 2016-2020 | 7.2% | 0.0% | 26.1% | 183 |
| before 2016 | 8.8% | 0.0% | 32.2% | 721 |
| no date | 0.0% | 0.0% | 0.0% | 0 |
| no residential rate | 8.5% | 1.5% | 27.1% | 169 |

## Utilities OpenEI lists as updated annually

115 listed EIA ids; 111 have residential customers in EIA-861; of those, 95 have a residential rate effective 2025 or later and 98 a residential rate revised 2025 or later. Listed ids with no residential customers in EIA-861: 7801, 12390, 14711, 20387.

| EIA id | OpenEI name | EIA-861 name | customers | URDB residential rates | newest effective | newest revision |
|---|---|---|---:|---:|---|---|
| 6452 | Florida Power & Light Co | Florida Power & Light Co | 5,337,118 | 57 | 2026-01-01 | 2026-03-05 |
| 14328 | Pacific Gas & Electric Co | Pacific Gas & Electric Co. | 5,055,556 | 582 | 2026-03-27 | 2026-04-14 |
| 17609 | Southern California Edison Co | Southern California Edison Co | 4,627,247 | 135 | 2024-06-01 | 2024-08-29 |
| 4110 | Commonwealth Edison Co | Commonwealth Edison Co | 3,753,924 | 72 | 2025-01-01 | 2025-02-03 |
| 4226 | Consolidated Edison Co-NY Inc | Consolidated Edison Co-NY Inc | 3,088,999 | 114 | 2025-02-01 | 2025-02-18 |
| 5416 | Duke Energy Carolinas, LLC | Duke Energy Carolinas, LLC | 2,543,170 | 219 | 2026-02-01 | 2026-04-01 |
| 19876 | Virginia Electric & Power Co | Virginia Electric & Power Co | 2,517,958 | 94 | 2026-01-01 | 2026-02-19 |
| 7140 | Georgia Power Co | Georgia Power Co | 2,480,484 | 50 | 2025-01-01 | 2025-01-06 |
| 5109 | DTE Electric | DTE Electric Company | 2,078,328 | 82 | 2026-04-01 | 2026-04-21 |
| 15477 | Public Service Elec & Gas Co | Public Service Elec & Gas Co | 2,072,339 | 56 | 2026-04-01 | 2026-04-17 |
| 14354 | PacifiCorp | PacifiCorp | 1,867,246 | 140 | 2026-01-01 | 2026-03-24 |
| 6455 | Duke Energy Florida, LLC | Duke Energy Florida, LLC | 1,819,962 | 40 | 2026-02-01 | 2026-04-17 |
| 66101 | Metropolitan Edison Co (Pennsylvania) (via 12390) | FirstEnergy Pennsylvania Electric Co | 1,812,335 | 78 | 2025-08-01 | 2025-08-20 |
| 4254 | Consumers Energy Co | Consumers Energy Co - (MI) | 1,662,741 | 60 | 2025-01-01 | 2025-06-25 |
| 14940 | PECO Energy Co | PECO Energy Co | 1,538,993 | 29 | 2026-01-01 | 2026-04-20 |
| 13573 | Niagara Mohawk Power Corp. | Niagara Mohawk Power Corp. | 1,536,569 | 101 | 2025-01-30 | 2025-02-24 |
| 3046 | Duke Energy Progress - (NC) | Duke Energy Progress - (NC) | 1,527,825 | 0 | - | - |
| 13781 | Northern States Power Co - Minnesota | Northern States Power Co - Minnesota | 1,420,807 | 138 | 2025-01-01 | 2025-02-05 |
| 11208 | Los Angeles Department of Water & Power | Los Angeles Department of Water & Power | 1,415,602 | 73 | 2026-04-01 | 2026-04-27 |
| 15466 | Public Service Co of Colorado | Public Service Co of Colorado | 1,379,910 | 49 | 2026-01-01 | 2026-03-20 |
| 16609 | San Diego Gas & Electric Co | San Diego Gas & Electric Co | 1,378,465 | 214 | 2026-06-01 | 2026-07-01 |
| 14006 | Ohio Power Co | Ohio Power Co | 1,348,588 | 23 | 2026-04-10 | 2026-04-13 |
| 195 | Alabama Power Co | Alabama Power Co | 1,342,827 | 39 | 2026-01-01 | 2026-04-14 |
| 14715 | PPL Electric Utilities Corp | PPL Electric Utilities Corp | 1,311,251 | 19 | 2025-12-01 | 2026-03-09 |
| 803 | Arizona Public Service Co | Arizona Public Service Co | 1,287,097 | 61 | 2026-02-01 | 2026-03-03 |
| 54913 | NSTAR Electric Company | NSTAR Electric Company | 1,274,856 | 164 | 2026-02-01 | 2026-02-08 |
| 11804 | Massachusetts Electric Co | Massachusetts Electric Co | 1,231,865 | 68 | 2025-03-01 | 2025-03-11 |
| 1167 | Baltimore Gas & Electric Co | Baltimore Gas & Electric Co | 1,220,644 | 46 | 2026-03-01 | 2026-03-09 |
| 4176 | Connecticut Light & Power Co | Connecticut Light & Power Co | 1,193,581 | 53 | 2026-01-01 | 2026-01-16 |
| 15500 | Puget Sound Energy Inc | Puget Sound Energy Inc | 1,104,338 | 69 | 2026-03-21 | 2026-08-11 |
| 19436 | Union Electric Co | Union Electric Co - (MO) | 1,100,654 | 25 | 2024-10-01 | 2026-01-05 |
| 16572 | Salt River Project | Salt River Project | 1,074,095 | 122 | 2026-01-01 | 2026-02-27 |
| 56697 | Ameren Illinois Company | Ameren Illinois Company | 1,062,810 | 48 | 2026-03-01 | 2026-03-31 |
| 20847 | Wisconsin Electric Power Co | Wisconsin Electric Power Co | 1,056,086 | 137 | 2025-06-01 | 2026-01-08 |
| 9726 | Jersey Central Power & Lt Co (New Jersey) | Jersey Central Power & Lt Co | 1,047,687 | 65 | 2025-07-01 | 2025-08-12 |
| 11171 | Long Island Power Authority | Long Island Power Authority | 1,032,490 | 46 | 2026-01-01 | 2026-01-27 |
| 11241 | Entergy Louisiana | Entergy Louisiana LLC | 961,871 | 21 | 2026-03-02 | 2026-03-05 |
| 13998 | Ohio Edison Co | Ohio Edison Co | 961,084 | 17 | 2025-02-01 | 2025-03-21 |
| 13407 | Nevada Power Co | Nevada Power Co | 933,357 | 74 | 2026-04-01 | 2026-04-24 |
| 16604 | City of San Antonio, Texas (Utility Company) | City of San Antonio - (TX) | 888,946 | 22 | 2026-01-01 | 2026-04-23 |
| 15270 | Potomac Electric Power Co | Potomac Electric Power Co | 883,572 | 74 | 2025-08-01 | 2025-08-30 |
| 15248 | Portland General Electric Co | Portland General Electric Co | 840,457 | 39 | 2026-01-01 | 2026-01-27 |
| 733 | Appalachian Power Co | Appalachian Power Co | 815,235 | 37 | 2023-02-01 | 2024-06-26 |
| 15470 | Duke Energy Indiana Inc | Duke Energy Indiana, LLC | 808,572 | 10 | 2026-01-01 | 2026-03-23 |
| 13511 | New York State Elec & Gas Corp | New York State Elec & Gas Corp | 793,702 | 66 | 2025-02-26 | 2025-02-26 |
| 14063 | Oklahoma Gas & Electric Co | Oklahoma Gas & Electric Co | 774,864 | 34 | 2025-03-01 | 2026-06-30 |
| 18454 | Tampa Electric Co | Tampa Electric Co | 768,806 | 22 | 2023-01-01 | 2024-06-17 |
| 12341 | MidAmerican Energy Co | MidAmerican Energy Co | 717,275 | 82 | 2026-04-08 | 2026-04-23 |
| 17539 | South Carolina Electric&Gas Co | Dominion Energy South Carolina, Inc | 712,679 | 38 | 2024-09-01 | 2025-11-12 |
| 3542 | Duke Energy Ohio Inc | Duke Energy Ohio Inc | 700,265 | 54 | 2022-09-30 | 2024-06-10 |
| 3755 | Cleveland Electric Illum Co | Cleveland Electric Illum Co | 677,581 | 12 | 2023-01-01 | 2024-06-20 |
| 814 | Entergy Arkansas Inc | Entergy Arkansas LLC | 612,255 | 35 | 2022-11-03 | 2024-06-06 |
| 16534 | Sacramento Municipal Util Dist | Sacramento Municipal Util Dist | 601,275 | 66 | 2023-01-01 | 2024-06-07 |
| 3266 | Central Maine Power Co | Central Maine Power Co | 584,462 | 43 | 2026-01-01 | 2026-02-17 |
| 9191 | Idaho Power Co | Idaho Power Co | 554,211 | 41 | 2025-02-01 | 2025-06-16 |
| 5487 | Duquesne Light Co | Duquesne Light Co | 553,124 | 43 | 2025-08-31 | 2025-11-30 |
| 9324 | Indiana Michigan Power Co (Michigan) | Indiana Michigan Power Co | 537,980 | 34 | 2022-06-30 | 2024-06-24 |
| 10000 | Kansas City Power & Light Co | Evergy Metro | 523,588 | 64 | 2026-02-01 | 2026-02-18 |
| 1015 | Austin Energy | Austin Energy | 522,446 | 40 | 2025-05-01 | 2025-09-09 |
| 963 | Atlantic City Electric Co | Atlantic City Electric Co | 509,015 | 21 | 2025-07-01 | 2025-08-16 |
| 15474 | Public Service Co of Oklahoma | Public Service Co of Oklahoma | 506,245 | 27 | 2022-01-31 | 2024-06-20 |
| 15473 | Public Service Co of NM | Public Service Co of NM | 496,914 | 18 | 2025-11-15 | 2025-12-05 |
| 5027 | Delmarva Power | Delmarva Power | 493,163 | 62 | 2025-09-07 | 2025-11-27 |
| 9617 | JEA | JEA | 479,288 | 18 | 2025-09-30 | 2026-02-25 |
| 10171 | Kentucky Utilities Co | Kentucky Utilities Co | 476,780 | 24 | 2025-03-03 | 2025-03-13 |
| 17698 | Southwestern Electric Power Co | Southwestern Electric Power Co | 473,880 | 19 | 2025-10-30 | 2025-12-11 |
| 16868 | City of Seattle, Washington (Utility Company) | City of Seattle - (WA) | 472,309 | 115 | 2025-01-01 | 2026-02-23 |
| 9273 | Indianapolis Power & Light Co | AES Indiana | 469,634 | 24 | 2025-08-12 | 2025-08-20 |
| 4922 | Dayton Power & Light Co | Dayton Power & Light Co | 469,317 | 25 | 2023-01-01 | 2024-06-28 |
| 55937 | Entergy Texas Inc. | Entergy Texas Inc. | 469,094 | 18 | 2025-01-02 | 2025-03-13 |
| 15472 | Public Service Co of NH | Public Service Co of NH | 464,024 | 42 | 2026-02-01 | 2026-03-23 |
| 13214 | The Narragansett Electric Co | The Narragansett Electric Co | 458,174 | 29 | 2025-07-01 | 2025-08-18 |
| 20856 | Wisconsin Power & Light Co | Wisconsin Power & Light Co | 440,746 | 42 | 2025-01-01 | 2025-09-02 |
| 13756 | Northern Indiana Pub Serv Co | Northern Indiana Pub Serv Co | 433,889 | 13 | 2022-05-31 | 2024-06-21 |
| 13216 | Nashville Electric Service | Nashville Electric Service | 424,808 | 31 | 2026-03-01 | 2026-04-08 |
| 9417 | Interstate Power and Light Co | Interstate Power and Light Co | 419,451 | 28 | 2025-07-01 | 2025-07-23 |
| 5701 | El Paso Electric Co | El Paso Electric Co | 417,578 | 25 | 2025-01-01 | 2026-02-23 |
| 24211 | Tucson Electric Power Co | Tucson Electric Power Co | 416,268 | 69 | 2025-09-30 | 2025-12-10 |
| 20860 | Wisconsin Public Service Corp | Wisconsin Public Service Corp | 415,643 | 50 | 2025-01-01 | 2025-09-07 |
| 11249 | Louisville Gas & Electric Co | Louisville Gas & Electric Co | 388,146 | 18 | 2025-12-01 | 2025-12-10 |
| 12293 | City of Memphis, Tennessee (Utility Company) | City of Memphis - (TN) | 385,015 | 18 | 2026-03-04 | 2026-03-23 |
| 12685 | Entergy Mississippi Inc | Entergy Mississippi LLC | 384,493 | 24 | 2025-07-01 | 2025-08-05 |
| 20169 | Avista Corp | Avista Corp | 376,350 | 36 | 2026-01-01 | 2026-02-20 |
| 14127 | Omaha Public Power District | Omaha Public Power District | 368,728 | 25 | 2025-01-01 | 2025-08-20 |
| 16183 | Rochester Gas & Electric Corp | Rochester Gas & Electric Corp | 353,617 | 36 | 2025-05-01 | 2025-09-15 |
| 17470 | Snohomish County PUD No 1 | PUD No 1 of Snohomish County - (WA) | 349,905 | 15 | 2025-03-31 | 2026-02-20 |
| 22500 | Westar Energy Inc | Evergy Kansas Central, Inc | 343,712 | 36 | 2025-05-01 | 2025-06-18 |
| 17166 | Sierra Pacific Power Co | Sierra Pacific Power Co | 334,961 | 62 | 2025-09-30 | 2025-12-02 |
| 12796 | Monongahela Power Co (West Virginia) | Monongahela Power Co | 334,336 | 10 | 2025-07-15 | 2025-08-08 |
| 12825 | NorthWestern Corporation | NorthWestern Energy LLC - (MT) | 334,012 | 16 | 2023-04-01 | 2023-04-20 |
| 17718 | Southwestern Public Service Co | Southwestern Public Service Co | 324,888 | 38 | 2026-01-01 | 2026-03-12 |
| 19497 | United Illuminating Co | United Illuminating Co | 314,909 | 28 | 2026-01-01 | 2026-03-09 |
| 12470 | Middle Tennessee E M C | Middle Tennessee E M C | 311,520 | 14 | 2026-04-01 | 2026-04-27 |
| 5078 | Denton County Elec Coop, Inc | Denton County Elec Coop, Inc | 310,805 | 57 | 2025-10-31 | 2026-02-24 |
| 12698 | KCP&L Greater Missouri Operations | Evergy Missouri West | 308,573 | 37 | 2025-08-01 | 2025-09-19 |
| 18997 | The Toledo Edison Co | The Toledo Edison Co | 279,678 | 16 | 2026-02-01 | 2026-02-05 |
| 19547 | Hawaiian Electric Co Inc | Hawaiian Electric Co Inc | 276,853 | 45 | 2026-03-01 | 2026-03-13 |
| 3249 | Central Hudson Gas & Elec Corp | Central Hudson Gas & Elec Corp | 270,607 | 32 | 2026-03-12 | 2026-04-06 |
| 14610 | Orlando Utilities Comm | Orlando Utilities Comm | 254,552 | 11 | 2025-09-30 | 2026-02-20 |
| 3265 | Cleco Power LLC | Cleco Power LLC | 252,816 | 11 | 2025-07-01 | 2025-08-16 |
| 9601 | Jackson Electric Member Corp | Jackson Electric Member Corp - (GA) | 245,849 | 21 | 2026-01-01 | 2026-02-24 |
| 13780 | Northern States Power Co | Northern States Power Co | 230,313 | 42 | 2024-01-01 | 2025-04-02 |
| 9094 | City of Huntsville, Alabama (Utility Company) | City of Huntsville - (AL) | 201,803 | 8 | 2026-02-01 | 2026-02-24 |
| 17543 | South Carolina Pub Serv Auth | South Carolina Public Service Authority | 188,962 | 17 | 2025-04-01 | 2025-04-30 |
| 13478 | Entergy New Orleans Inc | Entergy New Orleans, LLC | 188,385 | 12 | 2026-04-01 | 2026-04-27 |
| 18429 | City of Tacoma, Washington (Utility Company) | City of Tacoma - (WA) | 177,554 | 122 | 2025-04-01 | 2026-03-09 |
| 12686 | Mississippi Power Co | Mississippi Power Co | 158,206 | 17 | 2026-01-13 | 2026-02-16 |
| 22053 | Kentucky Power Co | Kentucky Power Co | 130,322 | 35 | 2026-04-01 | 2026-04-27 |
| 12647 | ALLETE, Inc. | ALLETE, Inc. | 126,520 | 35 | 2025-03-01 | 2025-12-08 |
| 4442 | PUD No 1 of Cowlitz County | PUD No 1 of Cowlitz County | 48,849 | 48 | 2025-09-30 | 2026-02-20 |
| 9964 | Kenergy Corp | Kenergy Corp | 47,514 | 6 | 2026-03-01 | 2026-03-23 |
| 7801 | Gulf Power Co |  | 0 | 0 | - | - |
| 12390 | Metropolitan Edison Co (Pennsylvania) |  | 0 | 0 | - | - |
| 14711 | Pennsylvania Electric Co |  | 0 | 0 | - | - |
| 20387 | West Penn Power Co |  | 0 | 0 | - | - |

## Largest utilities not on OpenEI's list

| EIA id | EIA-861 name | states | customers | URDB residential rates | newest effective | newest revision |
|---|---|---|---:|---:|---|---|
| 15847 | Reliant Energy Retail Services | TX | 1,545,510 | 0 | - | - |
| 19327 | TXU Energy Retail Co, LLC | TX | 1,442,516 | 0 | - | - |
| 59647 | Sunrun Inc. | AZ CA CO CT DC DE FL HI IL MA MD ME NH NJ NM NV NY OR PA RI SC TX UT VT | 748,761 | 0 | - | - |
| 9949 | Just Energy | TX | 437,966 | 0 | - | - |
| 14626 | Pedernales Electric Coop, Inc | TX | 420,753 | 6 | 2019-01-18 | 2021-12-14 |
| 57132 | US Retailers, LLC | TX | 416,504 | 0 | - | - |
| 15263 | The Potomac Edison Company | MD WV | 396,593 | 9 | 2018-10-01 | 2018-10-03 |
| 56212 | Ambit Energy Holdings, LLC | TX | 364,649 | 0 | - | - |
| 57313 | Tesla Inc. | AZ CA CO CT DC DE FL HI IL MA MD NH NJ NM NV NY OR PA RI TX UT VA VT WA | 320,107 | 0 | - | - |
| 64682 | Gexa Energy, LP | TX | 310,726 | 0 | - | - |
| 10005 | Evergy Kansas South, Inc | KS | 305,665 | 0 | - | - |
| 7554 | Green Mountain Energy Company | TX | 273,660 | 0 | - | - |
| 54820 | Direct Energy Services | TX | 259,458 | 0 | - | - |
| 57394 | Value Based Brands LLC | TX | 245,378 | 0 | - | - |
| 18304 | Sumter Electric Coop, Inc | FL | 240,241 | 10 | 2014-11-01 | 2018-06-05 |
| 10857 | Lee County Electric Coop, Inc - (FL) | FL | 236,578 | 8 | 2019-04-01 | 2020-06-29 |
| 20885 | Withlacoochee River Elec Coop | FL | 231,677 | 1 | 2010-01-01 | 2015-03-26 |
| 7601 | Green Mountain Power Corp | VT | 227,727 | 25 | 2024-10-01 | 2025-12-19 |
| 3660 | PUD No 1 of Clark County - (WA) | WA | 223,119 | 1 | 2016-01-01 | 2017-09-15 |
| 3989 | City of Colorado Springs - (CO) | CO | 220,059 | 12 | 2025-10-01 | 2026-06-30 |
| 54862 | Champion Energy Services | TX | 218,102 | 0 | - | - |
| 14154 | Orange & Rockland Utils Inc | NY | 213,057 | 13 | 2015-07-01 | 2018-10-22 |
| 3916 | Cobb Electric Membership Corp | GA | 203,131 | 8 | 2018-01-01 | 2018-05-22 |
| 10421 | Knoxville Utilities Board | TN | 196,674 | 3 | 2019-06-01 | 2019-07-02 |
| 16865 | Sawnee Electric Membership Corporation | GA | 182,849 | 9 | 2025-01-02 | 2025-01-15 |

## URDB utilities with residential rates but no EIA-861 residential customers

1541 utilities, 3873 residential rates. Most rates first:

| EIA id | URDB name | residential rates | newest effective |
|---|---|---:|---|
| 4147 | Town of Concord, Massachusetts (Utility Company) | 41 | 2026-04-01 |
| 918 | City of Aspen, Colorado (Utility Company) | 31 | 2016-01-01 |
| 965 | Atlantic Municipal Utilities | 24 | 2014-02-01 |
| 14196 | City of Ortonville, Minnesota (Utility Company) | 18 | 2015-01-01 |
| 16873 | City of Sebewaing, Michigan (Utility Company) | 18 | 2014-06-10 |
| 15308 | Plumas-Sierra Rural Elec Coop | 15 | 2014-10-01 |
| 1675 | Big Horn Rural Electric Co | 12 | 2015-01-01 |
| 1698 | City of Big Stone City, South Dakota (Utility Company) | 12 | 2013-12-27 |
| 7715 | Town of Groton, Massachusetts (Utility Company) | 12 | 2022-11-01 |
| 13685 | Niobrara Electric Assn, Inc | 12 | 2015-01-01 |
| 15188 | Polk County Rural Pub Pwr Dist | 12 | 2012-01-01 |
| 17668 | City of Southport, North Carolina (Utility Company) | 12 | 2011-10-13 |
| 5997 | Town of Estes Park, Colorado (Utility Company) | 11 | 2017-01-01 |
| 10329 | Kingsbury Electric Coop, Inc | 11 | 2014-06-04 |
| 20824 | Village of Winnetka, Illinois (Utility Company) | 11 | 2013-11-19 |

An old effective date is a reason to look, not proof that a tariff changed. Customers are EIA-861 Bundled + Delivery residential customers of long-form respondents in Sales_Ult_Cust; utilities that only file the short form are not in that sheet.

## In scope: without retail power marketers and behind-the-meter sellers

EIA-861 reports these owners' customers as Bundled, but their prices are not utility tariffs and their customers are also counted by the wires utility. Left out: 70 utilities, 8,389,547 customers (Behind the Meter 8 / 1,335,050; Retail Power Marketer 62 / 7,054,497), 0 of them with a URDB residential rate.

| group | utilities | customers | share of customers | has a URDB residential rate | median newest effective year | newest effective 2025+ | newest effective before 2023 or none | median newest revision year | newest revision 2025+ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| all | 1206 | 133,753,618 | 100.0% | 97.2% | 2025 | 67.9% | 23.3% | 2025 | 70.7% |
| listed by OpenEI as updated annually | 111 | 103,141,027 | 77.1% | 98.5% | 2026 | 85.8% | 4.2% | 2026 | 87.8% |
| not listed | 1095 | 30,612,591 | 22.9% | 92.9% | 2015 | 7.6% | 87.5% | 2017 | 13.3% |

| year | in scope, all | listed | not listed |
|---|---:|---:|---:|
| 2026+ | 38.7% | 50.0% | 0.6% |
| 2025 | 29.2% | 35.8% | 6.9% |
| 2024 | 5.8% | 6.5% | 3.5% |
| 2023 | 3.1% | 3.6% | 1.4% |
| 2021-2022 | 2.4% | 2.7% | 1.2% |
| 2016-2020 | 5.4% | 0.0% | 23.4% |
| before 2016 | 12.1% | 0.0% | 53.0% |
| no date | 0.6% | 0.0% | 2.8% |
| no residential rate | 2.8% | 1.5% | 7.1% |

## Successor ids

| old id | URDB name | new id | EIA-861 name | rates moved | applied | reason |
|---:|---|---:|---|---:|---|---|
| 7801 | Gulf Power Co | 6452 | Florida Power & Light Co | 18 | yes | - |
| 12390 | Metropolitan Edison Co (Pennsylvania) | 66101 | FirstEnergy Pennsylvania Electric Co | 14 | yes | - |
| 14711 | Pennsylvania Electric Co (New York) | 66101 | FirstEnergy Pennsylvania Electric Co | 33 | yes | - |
| 14716 | Pennsylvania Power Co (Pennsylvania) | 66101 | FirstEnergy Pennsylvania Electric Co | 9 | yes | - |
| 20387 | West Penn Power Co | 66101 | FirstEnergy Pennsylvania Electric Co | 22 | yes | - |

## Utilities that file only the short form (EIA-861S)

1678 short-form utilities, 0 of them also in Sales_Ult_Cust. The other 1666 serve 4,541,351 customers (all classes). 1474 (88.5%) have a URDB residential rate, covering 91.3% of those customers. Median newest effective year: 2013 by utility, 2013 by customers. Newest effective before 2023 or none: 99.5% of utilities. Long form plus short form: 2942 utilities.

| year | utilities | customers |
|---|---:|---:|
| 2026+ | 2 | 15,260 |
| 2025 | 3 | 36,371 |
| 2024 | 0 | 0 |
| 2023 | 3 | 9,640 |
| 2021-2022 | 1 | 5,010 |
| 2016-2020 | 56 | 202,353 |
| before 2016 | 1198 | 3,424,922 |
| no date | 211 | 452,785 |
| no residential rate | 192 | 395,010 |

## Listed ids with no residential rate effective 2025 or later

Every residential rate under each id is in listed_stale_rates.csv (approved or not, with its URDB link) for checking by hand.

| EIA id | EIA-861 name | customers | approved residential rates | unapproved | newest effective | newest revision | other-sector rates effective 2025+ |
|---:|---|---:|---:|---:|---|---|---:|
| 17609 | Southern California Edison Co | 4,627,247 | 135 | 72 | 2024-06-01 | 2024-08-29 | 0 |
| 3046 | Duke Energy Progress - (NC) | 1,527,825 | 0 | 0 | - | - | 0 |
| 19436 | Union Electric Co - (MO) | 1,100,654 | 25 | 0 | 2024-10-01 | 2026-01-05 | 0 |
| 733 | Appalachian Power Co | 815,235 | 37 | 8 | 2023-02-01 | 2024-06-26 | 0 |
| 18454 | Tampa Electric Co | 768,806 | 22 | 9 | 2023-01-01 | 2024-06-17 | 0 |
| 17539 | Dominion Energy South Carolina, Inc | 712,679 | 38 | 0 | 2024-09-01 | 2025-11-12 | 0 |
| 3542 | Duke Energy Ohio Inc | 700,265 | 54 | 22 | 2022-09-30 | 2024-06-10 | 0 |
| 3755 | Cleveland Electric Illum Co | 677,581 | 12 | 5 | 2023-01-01 | 2024-06-20 | 0 |
| 814 | Entergy Arkansas LLC | 612,255 | 35 | 24 | 2022-11-03 | 2024-06-06 | 0 |
| 16534 | Sacramento Municipal Util Dist | 601,275 | 66 | 5 | 2023-01-01 | 2024-06-07 | 0 |
| 9324 | Indiana Michigan Power Co | 537,980 | 34 | 8 | 2022-06-30 | 2024-06-24 | 0 |
| 15474 | Public Service Co of Oklahoma | 506,245 | 27 | 7 | 2022-01-31 | 2024-06-20 | 0 |
| 4922 | Dayton Power & Light Co | 469,317 | 25 | 11 | 2023-01-01 | 2024-06-28 | 0 |
| 13756 | Northern Indiana Pub Serv Co | 433,889 | 13 | 7 | 2022-05-31 | 2024-06-21 | 0 |
| 12825 | NorthWestern Energy LLC - (MT) | 334,012 | 16 | 0 | 2023-04-01 | 2023-04-20 | 0 |
| 13780 | Northern States Power Co | 230,313 | 42 | 0 | 2024-01-01 | 2025-04-02 | 0 |

## URDB utility names containing a probe word

| probe | EIA id | URDB name | sector | approved | rates | newest effective |
|---|---:|---|---|---|---:|---|
| duke energy | 5416 | Duke Energy Carolinas, LLC | Commercial | no | 5 | 2022-07-01 |
| duke energy | 5416 | Duke Energy Carolinas, LLC | Commercial | yes | 40 | 2026-01-01 |
| duke energy | 5416 | Duke Energy Carolinas, LLC | Industrial | yes | 83 | 2026-01-01 |
| duke energy | 5416 | Duke Energy Carolinas, LLC | Residential | yes | 74 | 2026-01-01 |
| duke energy | 5416 | Duke Energy Carolinas, LLC (South Carolina) | Commercial | yes | 45 | 2025-10-31 |
| duke energy | 5416 | Duke Energy Carolinas, LLC (South Carolina) | Industrial | yes | 31 | 2025-10-31 |
| duke energy | 5416 | Duke Energy Carolinas, LLC (South Carolina) | Residential | yes | 48 | 2025-10-31 |
| duke energy | 15470 | Duke Energy Indiana Inc | Commercial | yes | 60 | 2026-01-01 |
| duke energy | 15470 | Duke Energy Indiana Inc | Industrial | yes | 104 | 2026-01-01 |
| duke energy | 15470 | Duke Energy Indiana Inc | Residential | yes | 10 | 2026-01-01 |
| duke energy | 19446 | Duke Energy Kentucky, Inc. | Commercial | no | 8 | 2018-05-01 |
| duke energy | 19446 | Duke Energy Kentucky, Inc. | Commercial | yes | 15 | 2017-03-01 |
| duke energy | 19446 | Duke Energy Kentucky, Inc. | Industrial | no | 4 | 2018-05-01 |
| duke energy | 19446 | Duke Energy Kentucky, Inc. | Industrial | yes | 8 | 2017-03-01 |
| duke energy | 19446 | Duke Energy Kentucky, Inc. | Residential | no | 1 | 2018-05-01 |
| duke energy | 19446 | Duke Energy Kentucky, Inc. | Residential | yes | 2 | 2017-03-01 |
| duke energy | 3542 | Duke Energy Ohio Inc | Commercial | no | 48 | 2026-01-02 |
| duke energy | 3542 | Duke Energy Ohio Inc | Commercial | yes | 102 | 2022-09-30 |
| duke energy | 3542 | Duke Energy Ohio Inc | Residential | no | 22 | 2026-01-02 |
| duke energy | 3542 | Duke Energy Ohio Inc | Residential | yes | 54 | 2022-09-30 |
| gulf power | 7801 | Gulf Power Co | Commercial | yes | 22 | 2019-07-11 |
| gulf power | 7801 | Gulf Power Co | Industrial | yes | 26 | 2019-07-11 |
| gulf power | 7801 | Gulf Power Co | Lighting | yes | 72 | 2014-01-01 |
| gulf power | 7801 | Gulf Power Co | Residential | yes | 18 | 2019-07-11 |
| penn power | 20387 | West Penn Power Co | Commercial | no | 10 | 2025-06-01 |
| penn power | 20387 | West Penn Power Co | Commercial | yes | 23 | 2021-06-01 |
| penn power | 20387 | West Penn Power Co | Industrial | no | 13 | 2025-06-01 |
| penn power | 20387 | West Penn Power Co | Industrial | yes | 32 | 2021-06-01 |
| penn power | 20387 | West Penn Power Co | Residential | no | 13 | 2025-06-01 |
| penn power | 20387 | West Penn Power Co | Residential | yes | 22 | 2023-07-01 |
| pennsylvania | 1618 | Borough of Berlin, Pennsylvania (Utility Company) | Commercial | yes | 7 | 2013-06-04 |
| pennsylvania | 1618 | Borough of Berlin, Pennsylvania (Utility Company) | Residential | yes | 1 | - |
| pennsylvania | 1823 | Borough of Blakely, Pennsylvania (Utility Company) | Commercial | yes | 2 | 2008-02-15 |
| pennsylvania | 1823 | Borough of Blakely, Pennsylvania (Utility Company) | Residential | yes | 1 | 2008-02-15 |
| pennsylvania | 3170 | Borough of Catawissa, Pennsylvania (Utility Company) | Commercial | yes | 3 | 2014-09-30 |
| pennsylvania | 3170 | Borough of Catawissa, Pennsylvania (Utility Company) | Industrial | yes | 1 | 2014-09-30 |
| pennsylvania | 3170 | Borough of Catawissa, Pennsylvania (Utility Company) | Residential | yes | 2 | 2014-09-30 |
| pennsylvania | 3329 | Borough of Chambersburg, Pennsylvania (Utility Company) | Commercial | yes | 5 | 2004-05-03 |
| pennsylvania | 3329 | Borough of Chambersburg, Pennsylvania (Utility Company) | Lighting | yes | 17 | 2004-05-03 |
| pennsylvania | 3329 | Borough of Chambersburg, Pennsylvania (Utility Company) | Residential | yes | 2 | 2004-04-26 |
| pennsylvania | 5442 | Borough of Duncannon, Pennsylvania (Utility Company) | Commercial | yes | 2 | - |
| pennsylvania | 5442 | Borough of Duncannon, Pennsylvania (Utility Company) | Residential | yes | 2 | - |
| pennsylvania | 5828 | Borough of Ellwood City, Pennsylvania (Utility Company) | Commercial | yes | 3 | 2011-01-01 |
| pennsylvania | 5828 | Borough of Ellwood City, Pennsylvania (Utility Company) | Industrial | yes | 2 | 2010-12-31 |
| pennsylvania | 5828 | Borough of Ellwood City, Pennsylvania (Utility Company) | Residential | yes | 2 | 2011-01-01 |
| pennsylvania | 5935 | Borough of Ephrata, Pennsylvania (Utility Company) | Commercial | yes | 8 | 2015-05-22 |
| pennsylvania | 5935 | Borough of Ephrata, Pennsylvania (Utility Company) | Industrial | yes | 7 | 2015-05-22 |
| pennsylvania | 5935 | Borough of Ephrata, Pennsylvania (Utility Company) | Residential | yes | 3 | 2015-05-22 |
| pennsylvania | 7256 | Borough of Girard, Pennsylvania (Utility Company) | Commercial | yes | 6 | 2013-02-12 |
| pennsylvania | 7256 | Borough of Girard, Pennsylvania (Utility Company) | Lighting | yes | 2 | 2009-01-11 |
| pennsylvania | 7256 | Borough of Girard, Pennsylvania (Utility Company) | Residential | yes | 2 | 2013-02-12 |
| pennsylvania | 7359 | Borough of Goldsboro, Pennsylvania (Utility Company) | Commercial | yes | 1 | - |
| pennsylvania | 7719 | Borough of Grove City, Pennsylvania (Utility Company) | Commercial | yes | 3 | 2011-12-19 |
| pennsylvania | 7719 | Borough of Grove City, Pennsylvania (Utility Company) | Industrial | yes | 1 | 2011-12-19 |
| pennsylvania | 7719 | Borough of Grove City, Pennsylvania (Utility Company) | Residential | yes | 2 | 2011-12-19 |
| pennsylvania | 8254 | Borough of Hatfield, Pennsylvania (Utility Company) | Commercial | yes | 3 | 2009-01-15 |
| pennsylvania | 8254 | Borough of Hatfield, Pennsylvania (Utility Company) | Residential | yes | 1 | 2009-01-15 |
| pennsylvania | 10494 | Borough of Kutztown, Pennsylvania (Utility Company) | Commercial | yes | 1 | 2012-01-01 |
| pennsylvania | 10494 | Borough of Kutztown, Pennsylvania (Utility Company) | Industrial | no | 1 | 2012-01-01 |
| pennsylvania | 10494 | Borough of Kutztown, Pennsylvania (Utility Company) | Industrial | yes | 2 | 2012-01-01 |
| pennsylvania | 10494 | Borough of Kutztown, Pennsylvania (Utility Company) | Lighting | yes | 3 | 2012-01-01 |
| pennsylvania | 10494 | Borough of Kutztown, Pennsylvania (Utility Company) | Residential | yes | 2 | 2012-01-01 |
| pennsylvania | 10702 | Borough of Lansdale, Pennsylvania (Utility Company) | Commercial | yes | 2 | 2013-01-31 |
| pennsylvania | 10702 | Borough of Lansdale, Pennsylvania (Utility Company) | Industrial | yes | 4 | 2013-01-31 |
| pennsylvania | 10702 | Borough of Lansdale, Pennsylvania (Utility Company) | Residential | yes | 1 | 2013-01-31 |
| pennsylvania | 10882 | Borough of Lehighton, Pennsylvania (Utility Company) | Commercial | yes | 3 | 2012-01-01 |
| pennsylvania | 10882 | Borough of Lehighton, Pennsylvania (Utility Company) | Lighting | yes | 1 | 2012-01-01 |
| pennsylvania | 10882 | Borough of Lehighton, Pennsylvania (Utility Company) | Residential | yes | 1 | 2012-01-01 |
| pennsylvania | 10959 | Borough of Lewisberry, Pennsylvania (Utility Company) | Residential | yes | 2 | 2014-06-17 |
| pennsylvania | 12474 | Borough of Middletown, Pennsylvania (Utility Company) | Commercial | yes | 1 | 2010-08-10 |
| pennsylvania | 12474 | Borough of Middletown, Pennsylvania (Utility Company) | Industrial | yes | 2 | 2010-08-10 |
| pennsylvania | 12474 | Borough of Middletown, Pennsylvania (Utility Company) | Residential | yes | 2 | 2010-08-10 |
| pennsylvania | 12523 | Borough of Mifflinburg, Pennsylvania (Utility Company) | Commercial | yes | 6 | 2013-12-17 |
| pennsylvania | 12523 | Borough of Mifflinburg, Pennsylvania (Utility Company) | Residential | yes | 2 | 2013-12-17 |
| pennsylvania | 13489 | Borough of New Wilmington, Pennsylvania (Utility Company) | Commercial | yes | 4 | 2006-01-01 |
| pennsylvania | 13489 | Borough of New Wilmington, Pennsylvania (Utility Company) | Residential | yes | 1 | 2006-01-01 |
| pennsylvania | 14124 | Borough of Olyphant, Pennsylvania (Utility Company) | Commercial | yes | 1 | 2011-02-01 |
| pennsylvania | 14124 | Borough of Olyphant, Pennsylvania (Utility Company) | Residential | yes | 1 | 2011-02-01 |
| pennsylvania | 14792 | Borough of Perkasie, Pennsylvania (Utility Company) | Commercial | yes | 4 | 2014-02-01 |
| pennsylvania | 14792 | Borough of Perkasie, Pennsylvania (Utility Company) | Lighting | yes | 1 | 2009-11-01 |
| pennsylvania | 14792 | Borough of Perkasie, Pennsylvania (Utility Company) | Residential | yes | 1 | 2009-11-01 |
| pennsylvania | 15104 | Borough of Pitcairn, Pennsylvania (Utility Company) | Commercial | yes | 4 | - |
| pennsylvania | 15104 | Borough of Pitcairn, Pennsylvania (Utility Company) | Lighting | yes | 2 | - |
| pennsylvania | 15104 | Borough of Pitcairn, Pennsylvania (Utility Company) | Residential | yes | 2 | - |
| pennsylvania | 15541 | Borough of Quakertown, Pennsylvania (Utility Company) | Commercial | yes | 2 | 2012-09-26 |
| pennsylvania | 15541 | Borough of Quakertown, Pennsylvania (Utility Company) | Industrial | yes | 2 | 2012-09-26 |
| pennsylvania | 15541 | Borough of Quakertown, Pennsylvania (Utility Company) | Residential | yes | 2 | 2012-09-26 |
| pennsylvania | 16375 | Borough of Royalton, Pennsylvania (Utility Company) | Residential | yes | 1 | 2011-01-01 |
| pennsylvania | 16780 | Borough of Schuylkill Haven, Pennsylvania (Utility Company) | Commercial | yes | 2 | 2010-12-15 |
| pennsylvania | 16780 | Borough of Schuylkill Haven, Pennsylvania (Utility Company) | Industrial | yes | 6 | 2010-12-15 |
| pennsylvania | 16780 | Borough of Schuylkill Haven, Pennsylvania (Utility Company) | Residential | yes | 2 | 2010-12-15 |
| pennsylvania | 17337 | Borough of Smethport, Pennsylvania (Utility Company) | Commercial | yes | 1 | - |
| pennsylvania | 17337 | Borough of Smethport, Pennsylvania (Utility Company) | Residential | yes | 1 | - |
| pennsylvania | 16853 | Borough of St Clair, Pennsylvania (Utility Company) | Commercial | yes | 4 | 2014-05-07 |
| pennsylvania | 16853 | Borough of St Clair, Pennsylvania (Utility Company) | Industrial | yes | 2 | 2014-05-07 |
| pennsylvania | 16853 | Borough of St Clair, Pennsylvania (Utility Company) | Residential | yes | 3 | 2014-05-07 |
| pennsylvania | 18456 | Borough of Tarentum, Pennsylvania (Utility Company) | Commercial | yes | 3 | 2008-04-01 |
| pennsylvania | 18456 | Borough of Tarentum, Pennsylvania (Utility Company) | Lighting | yes | 6 | 2008-04-01 |
| pennsylvania | 18456 | Borough of Tarentum, Pennsylvania (Utility Company) | Residential | yes | 1 | 2008-04-01 |
| pennsylvania | 20070 | Borough of Wampum, Pennsylvania (Utility Company) | Commercial | yes | 1 | 2012-01-01 |
| pennsylvania | 20070 | Borough of Wampum, Pennsylvania (Utility Company) | Residential | yes | 1 | 2012-01-01 |
| pennsylvania | 20206 | Borough of Watsontown, Pennsylvania (Utility Company) | Commercial | yes | 6 | 2014-10-14 |
| pennsylvania | 20206 | Borough of Watsontown, Pennsylvania (Utility Company) | Residential | yes | 2 | 2014-10-14 |
| pennsylvania | 20232 | Borough of Weatherly, Pennsylvania (Utility Company) | Commercial | yes | 3 | 2012-12-17 |
| pennsylvania | 20232 | Borough of Weatherly, Pennsylvania (Utility Company) | Lighting | yes | 1 | 2012-12-17 |
| pennsylvania | 20232 | Borough of Weatherly, Pennsylvania (Utility Company) | Residential | yes | 1 | 2012-12-17 |
| pennsylvania | 21160 | Borough of Zelienople, Pennsylvania (Utility Company) | Commercial | yes | 2 | 2012-05-01 |
| pennsylvania | 21160 | Borough of Zelienople, Pennsylvania (Utility Company) | Residential | yes | 4 | 2012-05-01 |
| pennsylvania | 40224 | Central Electric Coop, Inc (Pennsylvania) | Commercial | yes | 8 | 2014-02-01 |
| pennsylvania | 12390 | Metropolitan Edison Co (Pennsylvania) | Commercial | no | 19 | 2025-07-01 |
| pennsylvania | 12390 | Metropolitan Edison Co (Pennsylvania) | Commercial | yes | 32 | 2023-03-01 |
| pennsylvania | 12390 | Metropolitan Edison Co (Pennsylvania) | Industrial | no | 11 | 2025-07-01 |
| pennsylvania | 12390 | Metropolitan Edison Co (Pennsylvania) | Industrial | yes | 24 | 2023-03-01 |
| pennsylvania | 12390 | Metropolitan Edison Co (Pennsylvania) | Residential | no | 7 | 2025-07-01 |
| pennsylvania | 12390 | Metropolitan Edison Co (Pennsylvania) | Residential | yes | 14 | 2023-03-01 |
| pennsylvania | 14711 | Pennsylvania Electric Co (New York) | Commercial | yes | 17 | 2016-06-01 |
| pennsylvania | 14711 | Pennsylvania Electric Co (New York) | Industrial | yes | 3 | 2014-06-01 |
| pennsylvania | 14711 | Pennsylvania Electric Co (New York) | Residential | yes | 6 | 2016-06-01 |
| pennsylvania | 14711 | Pennsylvania Electric Co (Pennsylvania) | Commercial | yes | 86 | 2025-08-01 |
| pennsylvania | 14711 | Pennsylvania Electric Co (Pennsylvania) | Industrial | yes | 14 | 2021-06-01 |
| pennsylvania | 14711 | Pennsylvania Electric Co (Pennsylvania) | Residential | yes | 27 | 2025-08-01 |
| pennsylvania | 14716 | Pennsylvania Power Co (Pennsylvania) | Commercial | no | 12 | 2019-06-01 |
| pennsylvania | 14716 | Pennsylvania Power Co (Pennsylvania) | Commercial | yes | 14 | 2015-06-01 |
| pennsylvania | 14716 | Pennsylvania Power Co (Pennsylvania) | Industrial | no | 8 | 2019-06-01 |
| pennsylvania | 14716 | Pennsylvania Power Co (Pennsylvania) | Industrial | yes | 3 | 2015-06-01 |
| pennsylvania | 14716 | Pennsylvania Power Co (Pennsylvania) | Residential | no | 4 | 2019-06-01 |
| pennsylvania | 14716 | Pennsylvania Power Co (Pennsylvania) | Residential | yes | 9 | 2015-06-01 |
| pennsylvania | 15045 | Pike County Light & Power Co (Pennsylvania) | Commercial | yes | 3 | 2014-06-01 |
| pennsylvania | 15045 | Pike County Light & Power Co (Pennsylvania) | Industrial | yes | 1 | 1999-05-01 |
| pennsylvania | 15045 | Pike County Light & Power Co (Pennsylvania) | Residential | yes | 1 | 2014-06-01 |
| pennsylvania | 40219 | United Electric Coop, Inc (Pennsylvania) | Commercial | yes | 9 | 2014-06-27 |
| pennsylvania | 40219 | United Electric Coop, Inc (Pennsylvania) | Industrial | yes | 3 | 2014-06-27 |
| pennsylvania | 40219 | United Electric Coop, Inc (Pennsylvania) | Residential | yes | 3 | 2014-06-27 |
| progress | 5416 | Progress Energy Carolinas Inc | Commercial | yes | 89 | 2026-01-01 |
| progress | 5416 | Progress Energy Carolinas Inc | Residential | no | 4 | 2022-06-01 |
| progress | 5416 | Progress Energy Carolinas Inc | Residential | yes | 65 | 2026-01-01 |
| progress | 5416 | Progress Energy Carolinas Inc (South Carolina) | Commercial | yes | 57 | 2026-02-01 |
| progress | 5416 | Progress Energy Carolinas Inc (South Carolina) | Industrial | yes | 12 | 2026-02-01 |
| progress | 5416 | Progress Energy Carolinas Inc (South Carolina) | Residential | yes | 32 | 2026-02-01 |
| progress | 6455 | Progress Energy Florida Inc | Commercial | no | 19 | 2015-04-01 |
| progress | 6455 | Progress Energy Florida Inc | Commercial | yes | 199 | 2026-02-01 |
| progress | 6455 | Progress Energy Florida Inc | Residential | yes | 40 | 2026-02-01 |
| southern california edison | 17609 | Southern California Edison Co | - | no | 1 | - |
| southern california edison | 17609 | Southern California Edison Co | Commercial | no | 551 | 2024-09-30 |
| southern california edison | 17609 | Southern California Edison Co | Commercial | yes | 662 | 2024-09-30 |
| southern california edison | 17609 | Southern California Edison Co | Industrial | yes | 4 | 2014-01-01 |
| southern california edison | 17609 | Southern California Edison Co | Lighting | no | 1 | 2017-01-01 |
| southern california edison | 17609 | Southern California Edison Co | Residential | no | 72 | 2023-10-01 |
| southern california edison | 17609 | Southern California Edison Co | Residential | yes | 135 | 2024-06-01 |
