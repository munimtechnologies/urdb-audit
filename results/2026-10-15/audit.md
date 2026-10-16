# URDB structural audit (urdb-audit 0.1.1)

Source: https://apps.openei.org/USURDB/download/usurdb.json.gz, read 2026-10-15. Records: 63298 approved rates, 32339 current (no end date, or one after 2026-10-15).

- Rates with at least one **error** (cannot be billed as documented): 1726 of 63298 (2.73%); current 161 of 32339 (0.50%).
- Rates with at least one **review** flag: 1367 (2.16%); current 560 (1.73%).

| check | severity | rates | current | current by sector | example |
|---|---|---:|---:|---|---|
| DATES_END_BEFORE_START | error | 1197 | 0 |  | [539f6a33ec4f024411ec8c4d](https://apps.openei.org/USURDB/rate/view/539f6a33ec4f024411ec8c4d): end 2013-03-25 before start 2013-03-26 |
| ENERGY_TIER_UNREACHABLE | error | 305 | 88 | Commercial 52, Industrial 24, Residential 12 | [539f6d4cec4f024411ecb403](https://apps.openei.org/USURDB/rate/view/539f6d4cec4f024411ecb403): period 0 tier 0 has no max but 4 tier(s) follow |
| DEMAND_PERIOD_OUT_OF_RANGE | error | 173 | 44 | Commercial 15, Industrial 24, Residential 5 | [539f6aadec4f024411ec930b](https://apps.openei.org/USURDB/rate/view/539f6aadec4f024411ec930b): weekday schedule uses period(s) 1; demandratestructure has 1 |
| ENERGY_TIER_MAX_NOT_INCREASING | error | 22 | 12 | Commercial 9, Industrial 1, Residential 2 | [539f6cd9ec4f024411ecaed7](https://apps.openei.org/USURDB/rate/view/539f6cd9ec4f024411ecaed7): period 0 tier 3 max 200 <= tier 2 max 100000 |
| ENERGY_PERIOD_OUT_OF_RANGE | error | 14 | 5 | Commercial 3, Industrial 2 | [539f73e5ec4f024411ed023b](https://apps.openei.org/USURDB/rate/view/539f73e5ec4f024411ed023b): weekday schedule uses period(s) 1; energyratestructure has 1 |
| FLATDEMAND_PERIOD_OUT_OF_RANGE | error | 14 | 8 | Commercial 5, Industrial 3 | [539f6fa8ec4f024411ecd09d](https://apps.openei.org/USURDB/rate/view/539f6fa8ec4f024411ecd09d): flatdemandmonths uses period(s) 1; flatdemandstructure has 1 |
| FLATDEMAND_TIER_UNREACHABLE | error | 6 | 2 | Industrial 1, Residential 1 | [539f747dec4f024411ed092d](https://apps.openei.org/USURDB/rate/view/539f747dec4f024411ed092d): period 0 tier 0 has no max but 1 tier(s) follow |
| FLATDEMAND_TIER_MAX_NOT_INCREASING | error | 4 | 2 | Commercial 1, Industrial 1 | [539f6d4cec4f024411ecb435](https://apps.openei.org/USURDB/rate/view/539f6d4cec4f024411ecb435): period 0 tier 1 max 200 <= tier 0 max 200 |
| DEMAND_TIER_UNREACHABLE | error | 3 | 0 |  | [5727d0455457a35c70ade1d3](https://apps.openei.org/USURDB/rate/view/5727d0455457a35c70ade1d3): period 0 tier 0 has no max but 1 tier(s) follow |
| DEMAND_TIER_MAX_NOT_INCREASING | error | 1 | 1 | Industrial 1 | [5b7471115457a3e632af0aea](https://apps.openei.org/USURDB/rate/view/5b7471115457a3e632af0aea): period 1 tier 1 max 200 <= tier 0 max 1000 |
| ENERGY_TIER_NO_PRICE | review | 377 | 178 | Commercial 99, Industrial 28, Lighting 36, Residential 15 | [539f6a34ec4f024411ec8ccd](https://apps.openei.org/USURDB/rate/view/539f6a34ec4f024411ec8ccd): period 0 tier 0 has no rate or adj |
| ENERGY_PRICE_NEGATIVE | review | 260 | 52 | Commercial 24, Industrial 18, Residential 10 | [539f6d6eec4f024411ecb61d](https://apps.openei.org/USURDB/rate/view/539f6d6eec4f024411ecb61d): period 0 tier 0 price -0.03 |
| FLATDEMAND_MONTHS_MISSING | review | 195 | 0 |  | [539f6a34ec4f024411ec8cb9](https://apps.openei.org/USURDB/rate/view/539f6a34ec4f024411ec8cb9): flatdemandmonths missing |
| ENERGY_PRICE_OVER_1 | review | 176 | 128 | (none) 1, Commercial 26, Industrial 10, Lighting 72, Residential 19 | [539f6a0bec4f024411ec8b17](https://apps.openei.org/USURDB/rate/view/539f6a0bec4f024411ec8b17): period 0 tier 0 price 3.50506 |
| NO_CHARGES | review | 151 | 113 | Commercial 78, Industrial 21, Residential 14 | [539f6a22ec4f024411ec8b75](https://apps.openei.org/USURDB/rate/view/539f6a22ec4f024411ec8b75): no energy, demand, fixed or minimum charge |
| FLATDEMAND_PRICE_NEGATIVE | review | 86 | 33 | Commercial 21, Industrial 10, Residential 2 | [539f6bcdec4f024411eca165](https://apps.openei.org/USURDB/rate/view/539f6bcdec4f024411eca165): period 0 tier 0 price -1.33 |
| FLATDEMAND_PRICE_OVER_100 | review | 44 | 19 | Industrial 17, Residential 2 | [539fc3c5ec4f024c27d8bfc3](https://apps.openei.org/USURDB/rate/view/539fc3c5ec4f024c27d8bfc3): period 0 tier 0 price 102.84 |
| FLATDEMAND_TIER_NO_PRICE | review | 24 | 12 | Commercial 7, Industrial 3, Residential 2 | [539f6f22ec4f024411eccaeb](https://apps.openei.org/USURDB/rate/view/539f6f22ec4f024411eccaeb): period 0 tier 0 has no rate or adj |
| DEMAND_PRICE_NEGATIVE | review | 22 | 9 | Commercial 5, Industrial 4 | [539f712bec4f024411ece339](https://apps.openei.org/USURDB/rate/view/539f712bec4f024411ece339): period 0 tier 0 price -3.31 |
| FIXED_CHARGE_HIGH_RESIDENTIAL | review | 17 | 5 | Residential 5 | [539f701dec4f024411ecd63b](https://apps.openei.org/USURDB/rate/view/539f701dec4f024411ecd63b): fixed charge 1500.00 $/month |
| FIXED_CHARGE_NEGATIVE | review | 15 | 13 | Commercial 8, Residential 5 | [539f6cf9ec4f024411ecb007](https://apps.openei.org/USURDB/rate/view/539f6cf9ec4f024411ecb007): fixed charge -2 $/month |
| DEMAND_TIER_NO_PRICE | review | 7 | 1 | Industrial 1 | [68b07b2364ab6d32de0b1f9c](https://apps.openei.org/USURDB/rate/view/68b07b2364ab6d32de0b1f9c): period 0 tier 0 has no rate or adj |
| DEMAND_PRICE_OVER_100 | review | 4 | 2 | Residential 2 | [53bb0833ec4f0222744ff5a0](https://apps.openei.org/USURDB/rate/view/53bb0833ec4f0222744ff5a0): period 0 tier 8 price 103.08 |

## Sectors

| sector | rates | current |
|---|---:|---:|
| (none) | 21 | 13 |
| Commercial | 30693 | 14227 |
| Industrial | 11497 | 5325 |
| Lighting | 6380 | 6107 |
| Residential | 14707 | 6667 |

## Utilities with the most current rates that have an error

| utility | EIA id | current rates | with an error |
|---|---|---:|---:|
| Cleveland Electric Illum Co | 3755 | 18 | 18 |
| City of Sturgeon Bay, Wisconsin (Utility Company) | 18249 | 30 | 13 |
| Mississippi Power Co | 12686 | 24 | 12 |
| Canadian Valley Elec Coop, Inc | 2911 | 11 | 5 |
| Consolidated Edison Co-NY Inc | 4226 | 128 | 5 |
| Southwest Rural Elec Assn Inc (Texas) | 17681 | 30 | 5 |
| Georgia Power Co | 7140 | 27 | 4 |
| Jackson Electric Member Corp | 9601 | 14 | 4 |
| Pennsylvania Electric Co (New York) | 14711 | 17 | 4 |
| City of Alliance, Nebraska (Utility Company) | 367 | 21 | 3 |
| City of Griffin, Georgia (Utility Company) | 7679 | 22 | 3 |
| Lockhart Power Co | 11118 | 5 | 3 |
| UNS Electric, Inc | 19728 | 34 | 3 |
| Umatilla Electric Coop Assn | 19325 | 36 | 3 |
| Alabama Power Co | 195 | 38 | 2 |
| Alpena Power Co | 392 | 24 | 2 |
| Avista Corp | 20169 | 146 | 2 |
| City of Traverse City, Michigan (Utility Company) | 19125 | 10 | 2 |
| Duke Energy Carolinas, LLC | 5416 | 19 | 2 |
| Duke Energy Carolinas, LLC (South Carolina) | 5416 | 16 | 2 |

A flag is a reason to look, not a verdict. Thresholds: energy price > $1/kWh, demand price > $100/kW, residential fixed charge > $500/month.
