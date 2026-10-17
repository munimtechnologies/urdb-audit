"""Tests for urdb_price.py. MV2 of Munim, Inc. Made with AI agents. Apache-2.0."""

import unittest

import urdb_audit as ua
import urdb_price as up

FLAT = [[0] * 24 for _ in range(12)]
AS_OF = ua.to_epoch("2026-10-16")


def rate(name="Residential Service", start="2025-01-01", **kw):
    r = {"label": "lbl-" + name, "name": name, "startdate": start, "energyratestructure": [[{"rate": 0.1}]],
         "energyweekdayschedule": FLAT, "energyweekendschedule": FLAT, "fixedchargefirstmeter": 10.0,
         "fixedchargeunits": "$/month"}
    r.update(kw)
    return r


class MonthPeriods(unittest.TestCase):
    def test_flat(self):
        self.assertEqual(up.month_periods(rate()), ([0] * 12, ""))

    def test_seasonal(self):
        sched = [[1 if 5 <= m <= 8 else 0] * 24 for m in range(12)]
        months, why = up.month_periods(rate(energyweekdayschedule=sched, energyweekendschedule=sched))
        self.assertEqual(why, "")
        self.assertEqual(months, [0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0])

    def test_time_of_use(self):
        sched = [row[:] for row in FLAT]
        sched[0][17] = 1
        self.assertEqual(up.month_periods(rate(energyweekdayschedule=sched)), (None, "time-of-use"))

    def test_weekend_differs(self):
        we = [[1] * 24 for _ in range(12)]
        self.assertEqual(up.month_periods(rate(energyweekendschedule=we))[1], "time-of-use")

    def test_bad_shape(self):
        self.assertEqual(up.month_periods(rate(energyweekdayschedule=[[0] * 24]))[0], None)


class TierCharge(unittest.TestCase):
    def test_flat(self):
        self.assertAlmostEqual(up.tier_charge([{"rate": 0.1}], 500)[0], 50.0)

    def test_adj(self):
        self.assertAlmostEqual(up.tier_charge([{"rate": 0.1, "adj": 0.02}], 500)[0], 60.0)

    def test_monthly_tiers(self):
        tiers = [{"rate": 0.1, "max": 500, "unit": "kWh"}, {"rate": 0.2}]
        self.assertAlmostEqual(up.tier_charge(tiers, 800)[0], 110.0)
        self.assertAlmostEqual(up.tier_charge(tiers, 300)[0], 30.0)

    def test_daily_tiers(self):
        tiers = [{"rate": 0.1, "max": 10, "unit": "kWh daily"}, {"rate": 0.2, "unit": "kWh daily"}]
        self.assertAlmostEqual(up.tier_charge(tiers, 500, days=30)[0], 70.0)

    def test_past_last_max(self):
        tiers = [{"rate": 0.1, "max": 500}, {"rate": 0.2, "max": 1000}]
        self.assertAlmostEqual(up.tier_charge(tiers, 1200)[0], 190.0)

    def test_unbillable(self):
        self.assertEqual(up.tier_charge([{"rate": 0.1, "unit": "kWh/kW"}], 500), (None, "tier unit kwh/kw"))
        self.assertEqual(up.tier_charge([], 500), (None, "empty period"))
        self.assertEqual(up.tier_charge([{"max": 5}], 500), (None, "tier with no price"))


class RateCheck(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(up.rate_check(rate()), "")
        self.assertEqual(up.rate_check(rate("Rate RS-1 Single Phase")), "")
        self.assertEqual(up.rate_check(rate("Residential General Service")), "")

    def test_reasons(self):
        self.assertEqual(up.rate_check(rate("Residential Time of Use")), "optional or special rate (name)")
        self.assertEqual(up.rate_check(rate("Residential EV")), "optional or special rate (name)")
        self.assertEqual(up.rate_check(rate(phaseWiring="Three Phase")), "three-phase")
        self.assertEqual(up.rate_check(rate(flatdemandstructure=[[{"rate": 5.0}]])), "demand charge")
        self.assertEqual(up.rate_check(rate(energyratestructure=[])), "no energy charges")
        sched = [row[:] for row in FLAT]
        sched[3][12] = 1
        two = [[{"rate": 0.1}], [{"rate": 0.3}]]
        self.assertEqual(up.rate_check(rate(energyratestructure=two, energyweekdayschedule=sched)), "time-of-use")
        self.assertEqual(up.rate_check(rate(energyweekdayschedule=[[2] * 24] * 12, energyweekendschedule=[[2] * 24] * 12)),
                         "schedule points past the structure")


class Bill(unittest.TestCase):
    def test_monthly_fixed(self):
        bill, fixed = up.annual_bill(rate(), 500)
        self.assertAlmostEqual(bill, 720.0)
        self.assertAlmostEqual(fixed, 10.0)

    def test_daily_fixed(self):
        bill, fixed = up.annual_bill(rate(fixedchargefirstmeter=0.5, fixedchargeunits="$/day"), 500)
        self.assertAlmostEqual(fixed, 0.5 * ua.DAYS_PER_MONTH)
        self.assertAlmostEqual(bill, 12 * (fixed + 50.0))


class Select(unittest.TestCase):
    def test_newest(self):
        rec, why, _ = up.select([rate(start="2023-01-01"), rate("Residential", start="2025-06-01")])
        self.assertEqual((rec["startdate"], why), ("2025-06-01", ""))

    def test_default_first(self):
        rec, _, _ = up.select([rate(start="2025-06-01"), rate("Standard", start="2020-01-01", is_default=True)])
        self.assertEqual(rec["name"], "Standard")

    def test_skips_unbillable(self):
        rec, _, reasons = up.select([rate("Residential TOU", start="2026-01-01"), rate(start="2024-01-01")])
        self.assertEqual(rec["startdate"], "2024-01-01")
        self.assertEqual(reasons["optional or special rate (name)"], 1)

    def test_tie_prefers_residential(self):
        rec, _, _ = up.select([rate("General Service A"), rate("Domestic Service")])
        self.assertEqual(rec["name"], "Domestic Service")

    def test_none(self):
        self.assertEqual(up.select([])[:2], (None, "no residential rate in effect"))
        self.assertEqual(up.select([rate("Residential Solar")])[:2], (None, "optional or special rate (name)"))


class Candidates(unittest.TestCase):
    def bulk(self, **kw):
        r = {"_id": {"$oid": "abc"}, "eiaId": 5, "sector": "Residential", "approved": True,
             "effectiveDate": {"$date": 1735689600000}, "rateName": "Residential", "utilityName": "Five Electric",
             "energyRateStrux": [{"energyRateTiers": [{"rate": 0.1, "unit": "kWh"}]}],
             "energyWeekdaySched": FLAT, "energyWeekendSched": FLAT, "fixedChargeFirstMeter": 9.0,
             "fixedChargeUnits": "$/month"}
        r.update(kw)
        return r

    def test_filters(self):
        recs = [self.bulk(), self.bulk(approved=False), self.bulk(sector="Commercial"),
                self.bulk(endDate={"$date": 1735689600000 + 86400000}),
                self.bulk(effectiveDate={"$date": 1830297600000}), self.bulk(eiaId=None)]
        c = up.candidates(recs, AS_OF)
        self.assertEqual(list(c), [5])
        self.assertEqual(len(c[5]), 1)
        rec = c[5][0]
        self.assertEqual((rec["label"], rec["utility"]), ("abc", "Five Electric"))
        self.assertEqual(up.rate_check(rec), "")
        self.assertAlmostEqual(up.annual_bill(rec, 100)[0], 12 * 19.0)


class Reassign(unittest.TestCase):
    EIA = {10: {"customers": 100.0}, 20: {"customers": 50.0}, 30: {"customers": 0.0}, 40: {"customers": 5.0}}

    def test_refiled_by_name(self):
        cands = {10: [rate("A", utility="Big Carolinas LLC"), rate("B", utility="Progress Energy Carolinas Inc (SC)")]}
        out, listed, log = up.reassign(cands, self.EIA, {}, successors={},
                                       refiled={(10, "progress energy carolinas"): 20})
        self.assertEqual([r["name"] for r in out[10]], ["A"])
        self.assertEqual([(r["name"], r["from_id"]) for r in out[20]], [("B", 10)])
        self.assertEqual((log[0]["applied"], log[0]["rates_moved"], log[0]["kind"]),
                         (True, 1, "filed under another id"))
        self.assertEqual(len(cands[10]), 2)

    def test_merged(self):
        cands = {30: [rate("Old", utility="Old Edison Co")], 20: [rate("New", utility="New Co")]}
        eia = {20: {"customers": 50.0}}
        out, listed, log = up.reassign(cands, eia, {30: "Old Edison"}, successors={30: (20, "old edison")},
                                       refiled={})
        self.assertNotIn(30, out)
        self.assertEqual(sorted(r["name"] for r in out[20]), ["New", "Old"])
        self.assertEqual(listed[20], "Old Edison (via 30)")
        self.assertTrue(log[0]["applied"])

    def test_not_moved(self):
        cands = {40: [rate(utility="Other Name")], 10: [rate(utility="Old Edison")]}
        _, _, log = up.reassign(cands, self.EIA, {}, successors={40: (20, "old edison"), 10: (20, "old edison")},
                                refiled={(10, "old edison"): 30})
        why = {(m["old"], m["new"]): m["reason"] for m in log}
        self.assertTrue(why[(40, 20)].startswith("no rate in effect"))
        self.assertEqual(why[(10, 20)], "old id still has EIA-861 residential customers")
        self.assertEqual(why[(10, 30)], "new id has no EIA-861 residential customers")
        self.assertFalse(any(m["applied"] for m in log))

    def test_default_maps(self):
        self.assertEqual(up.REFILED[(5416, "progress energy carolinas")], 3046)
        self.assertEqual(up.fr.SUCCESSORS[12390][0], 66101)


class Eia(unittest.TestCase):
    def test_aggregate(self):
        def row(eid, service, cust, rev=0.0, mwh=0.0, state="XX"):
            return {"eiaid": eid, "name": "U%d" % eid, "state": state, "service": service, "year": "2025",
                    "ownership": "Investor Owned", "revenue_k": rev, "sales_mwh": mwh, "customers": cust}
        e = up.eia_utilities([row(1, "Bundled", 90, 60.0, 500.0), row(1, "Delivery", 10, 5.0, 50.0, "YY"),
                              row(1, "Energy", 7, 1.0, 9.0), row(99999, "Bundled", 5)])
        self.assertEqual(sorted(e), [1])
        u = e[1]
        self.assertEqual((u["customers"], u["bundled_customers"], u["revenue_k"], u["sales_mwh"]),
                         (100.0, 90.0, 60.0, 500.0))
        self.assertEqual(u["states"], {"XX", "YY"})


class JoinAndStats(unittest.TestCase):
    def setUp(self):
        eia = {1: {"name": "A", "ownership": "Cooperative", "states": {"XX"}, "customers": 100.0,
                   "bundled_customers": 100.0, "revenue_k": 60.0, "sales_mwh": 500.0},
               2: {"name": "B", "ownership": "Municipal", "states": {"XX"}, "customers": 50.0,
                   "bundled_customers": 50.0, "revenue_k": 30.0, "sales_mwh": 250.0},
               3: {"name": "C", "ownership": "Retail Power Marketer", "states": {"TX"}, "customers": 70.0,
                   "bundled_customers": 70.0, "revenue_k": 30.0, "sales_mwh": 250.0}}
        self.rows = up.join(eia, {1: [rate()]}, {1: "A"})

    def test_join(self):
        a, b, c = self.rows
        self.assertAlmostEqual(a["eia_price"], 0.12)
        self.assertAlmostEqual(a["kwh_month"], 1000.0 * 500 / 100 / 12)
        self.assertAlmostEqual(a["urdb_price"], 0.124)
        self.assertAlmostEqual(a["ratio"], 0.124 / 0.12)
        self.assertEqual((a["listed"], a["year_group"], a["start"], a["urdb_eiaid"]), (True, "2025+", "2025-01-01", 1))
        self.assertEqual((b["ratio"], b["reason"], b["urdb_eiaid"]), (None, "no residential rate in effect", ""))
        self.assertFalse(c["in_scope"])

    def test_join_moved(self):
        eia = {2: {"name": "B", "ownership": "Municipal", "states": {"XX"}, "customers": 50.0,
                   "bundled_customers": 50.0, "revenue_k": 30.0, "sales_mwh": 250.0}}
        row, = up.join(eia, {2: [dict(rate(), from_id=7)]}, {})
        self.assertEqual(row["urdb_eiaid"], 7)
        self.assertAlmostEqual(row["ratio"], (10.0 + 0.1 * 250000.0 / 50 / 12) / (250000.0 / 50 / 12) / 0.12)

    def test_stats(self):
        s = up.stats(self.rows[:2])
        self.assertEqual((s["priced_utilities"], s["priced_customers"]), (1, 100.0))
        self.assertAlmostEqual(s["priced_share"], 100.0 / 150.0)
        self.assertAlmostEqual(s["ratio_median"], 0.124 / 0.12)
        self.assertEqual(s["within_10pct"], 1.0)
        self.assertEqual(s["outside_half_double_utilities"], 0)

    def test_summarize_and_render(self):
        s = up.summarize(self.rows, AS_OF, "u.json.gz", "Sales_Ult_Cust_2025.xlsx")
        self.assertEqual((s["in_scope_utilities"], s["in_scope_customers"]), (2, 150.0))
        self.assertEqual(s["core"]["utilities"], 2)
        self.assertEqual(s["core_by_year"]["2025+"]["priced_utilities"], 1)
        self.assertEqual(s["core_unpriced_by_reason"], {"no residential rate in effect": 50.0})
        self.assertEqual([r["eiaid"] for r in s["lowest"]], [])
        md = up.render_markdown(s)
        self.assertIn("| core | 2 | 150 |", md)
        self.assertNotIn("Rates moved", md)

    def test_render_moves(self):
        moves = [{"old": 9, "new": 1, "match": "a co", "kind": "filed under another id", "rates_moved": 1,
                  "applied": True, "reason": ""}]
        s = up.summarize(self.rows, AS_OF, "u.json.gz", "Sales_Ult_Cust_2025.xlsx", moves)
        self.assertEqual([r["eiaid"] for r in s["moved_to"]], [1])
        md = up.render_markdown(s)
        self.assertIn("| 9 | 1 | a co | filed under another id | 1 | - |", md)
        self.assertIn("| 1 | A | XX | 100 |", md)

    def test_wquantile(self):
        self.assertEqual(up.wquantile([(1, 1), (2, 1), (3, 2)], 0.5), 2)
        self.assertEqual(up.wquantile([(1, 0)], 0.5), None)


if __name__ == "__main__":
    unittest.main()
