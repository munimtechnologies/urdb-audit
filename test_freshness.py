"""Tests for freshness.py (standard library only). MV2 of Munim, Inc. Made with AI agents. Apache-2.0."""

import csv
import gzip
import json
import os
import tempfile
import unittest

import freshness as fr
import urdb_audit as ua

AS_OF = ua.to_epoch("2026-10-16")


def bulk(eia, sector="Residential", start=None, end=None, revs=(), label="r1", approved=True, utility=None):
    rec = {"_id": {"$oid": label}, "approved": approved, "eiaId": eia, "sector": sector,
           "utilityName": utility or "U%s" % eia, "rateName": "Res",
           "revisions": [{"date": {"$date": d}, "userid": "3640"} for d in revs]}
    if start:
        rec["effectiveDate"] = {"$date": start}
    if end:
        rec["endDate"] = {"$date": end}
    return rec


# Layout A: group row, then header, then units. Layout B: groups and header in one row.
LAYOUT_A = [
    ["Utility Characteristics", None, None, None, None, None, None, None, None, "RESIDENTIAL", None, None, "COMMERCIAL"],
    ["Data Year", "Utility Number", "Utility Name", "Part", "Service Type", "Data Type\nO = Observed", "State",
     "Ownership", "BA Code", "Revenues", "Sales", "Customers", "Revenues"],
    [None, None, None, None, None, None, None, None, None, "Thousand Dollars", "Megawatthours", "Count", "Thousand Dollars"],
    [2025, 100, "Big Wires Co", "A", "Bundled", "O", "NY", "Investor Owned", "NYIS", 1000.0, 5000.0, 600, 9],
    [2025, 100, "Big Wires Co", "A", "Delivery", "O", "NY", "Investor Owned", "NYIS", 300.0, 4000.0, 400, 9],
    [2025, 500, "Retail Supplier", "A", "Energy", "O", "NY", "Retail Power Marketer", "NYIS", 50.0, 400.0, 70, 0],
    [2025, 99999, "Adjustment 2025", "A", "Bundled", "I", "NY", "State", "", 10.0, 50.0, 25, 0],
    [2025, 200, "Small Muni", "A", "Bundled", "O", "VT", "Municipal", "ISNE", 20.0, 100.0, "5", 0],
    [2025, 300, "Industrial Only", "A", "Bundled", "O", "TX", "Cooperative", "ERCO", 0.0, 0.0, 0, 7],
    ["Note: footnote text", None, None],
]
LAYOUT_B = [
    ["Data Year", "Utility Number", "Utility Name", "Service Type", "State", "Ownership", "RESIDENTIAL", None, None],
    [None, None, None, None, None, None, "Thousand Dollars", "Megawatthours", "Count"],
    [2025, 7, "Seven", "Bundled", "OH", "Cooperative", 10.0, 80.0, 12],
]
# The EIA-861S layout seen in Short_Form_2025.xlsx (sheet 861S): header on the first row.
SHORT = [
    ["Data Year", "Utility Number", "Utility Name", "Ownership", "State", "BA Code",
     "Total Revenue (Thousand Dollars)", "Total Sales (MWh)", "Total Customers", "Water Heater"],
    [2025, 192, "Akiachak Native Community Electric", "Cooperative", "AK", "NA", 1307.4, 1873, 274, "."],
    [2025, 878, "Atmautluak Tribal Utilities", "Municipal", "AK", "NA", 699.8, 1042, 104, "."],
    [2025, 878, "Atmautluak Tribal Utilities", "Municipal", "WA", "NA", 1.0, 1, 6, "."],
    [2025, 100, "Big Wires Co", "Investor Owned", "PA", "NA", 1.0, 1, 50, "."],
    [2025, 99999, "Adjustment", "State", "AK", "NA", 1.0, 1, 9, "."],
    [2025, 950, "Empty", "Municipal", "AK", "NA", 0, 0, 0, "."],
]


def sales_rows(extra):
    """LAYOUT_A plus more data rows."""
    return LAYOUT_A[:-1] + extra


class ValueTests(unittest.TestCase):
    def test_utility_number(self):
        self.assertEqual(fr.utility_number(13799), 13799)
        self.assertEqual(fr.utility_number("13799"), 13799)
        self.assertEqual(fr.utility_number(14354.0), 14354)
        for bad in (None, "", "x", 0, -3, 1.5, True):
            self.assertIsNone(fr.utility_number(bad), bad)

    def test_bucket(self):
        self.assertEqual(fr.bucket(2027), "2026+")
        self.assertEqual(fr.bucket(2026), "2026+")
        self.assertEqual(fr.bucket(2025), "2025")
        self.assertEqual(fr.bucket(2023), "2023")
        self.assertEqual(fr.bucket(2022), "2021-2022")
        self.assertEqual(fr.bucket(2016), "2016-2020")
        self.assertEqual(fr.bucket(2015), "before 2016")
        self.assertEqual(fr.bucket(None), "no date")
        self.assertEqual(fr.bucket(2025, has_rate=False), "no residential rate")
        self.assertEqual(set(fr.OLD) | set(fr.RECENT) | {"2024", "2023"}, set(fr.BUCKETS))

    def test_latest_time_ignores_user_ids(self):
        revs = bulk(1, revs=["2012-06-01T14:30:26Z", "2015-03-26T21:26:29.816Z"])["revisions"]
        t = fr.latest_time(revs, fr.EARLIEST, AS_OF)
        self.assertEqual(ua.iso_date(t), "2015-03-26")
        self.assertIsNone(fr.latest_time([{"userid": "3640"}], fr.EARLIEST, AS_OF))
        self.assertIsNone(fr.latest_time([{"date": {"$date": "2031-01-01T00:00:00Z"}}], fr.EARLIEST, AS_OF))

    def test_weighted_median(self):
        self.assertEqual(fr.weighted_median([(2019, 1), (2025, 10), (2010, 2)]), 2025)
        self.assertEqual(fr.weighted_median([(2019, 5), (2025, 5)]), 2019)
        self.assertIsNone(fr.weighted_median([(2019, 0)]))
        self.assertIsNone(fr.weighted_median([]))

    def test_in_scope(self):
        self.assertTrue(fr.in_scope("Investor Owned"))
        self.assertTrue(fr.in_scope(""))
        self.assertFalse(fr.in_scope("Retail Power Marketer"))
        self.assertFalse(fr.in_scope(" Behind  the Meter "))

    def test_later(self):
        self.assertEqual(fr.later(None, 3), 3)
        self.assertEqual(fr.later(5, None), 5)
        self.assertEqual(fr.later(5, 7), 7)
        self.assertIsNone(fr.later(None, None))


class EiaTests(unittest.TestCase):
    def test_layout_a(self):
        recs, info = fr.parse_sales(LAYOUT_A)
        self.assertEqual(info["header_row"], 1)
        self.assertEqual(info["residential_column"], 9)
        self.assertEqual([r["eiaid"] for r in recs], [100, 100, 500, 99999, 200, 300])
        self.assertEqual(recs[0]["service"], "Bundled")
        self.assertEqual(recs[0]["customers"], 600.0)
        self.assertEqual(recs[4]["customers"], 5.0)
        self.assertEqual(recs[0]["year"], "2025")

    def test_layout_b(self):
        recs, info = fr.parse_sales(LAYOUT_B)
        self.assertEqual(info["residential_column"], 6)
        self.assertEqual(recs, [{"eiaid": 7, "name": "Seven", "state": "OH", "service": "Bundled", "year": "2025",
                                 "ownership": "Cooperative", "revenue_k": 10.0, "sales_mwh": 80.0, "customers": 12.0}])

    def test_layout_errors(self):
        with self.assertRaises(ValueError):
            fr.parse_sales([["a", "b"], [1, 2]])
        no_group = [r[:] for r in LAYOUT_A]
        no_group[0][9] = None
        with self.assertRaises(ValueError):
            fr.parse_sales(no_group)
        shifted = [r[:] for r in LAYOUT_A]
        shifted[0][9], shifted[0][10] = None, "RESIDENTIAL"
        with self.assertRaises(ValueError):
            fr.parse_sales(shifted)

    def test_by_utility(self):
        recs, _ = fr.parse_sales(LAYOUT_A)
        utils, other = fr.by_utility(recs)
        self.assertNotIn(99999, utils)
        self.assertEqual(other["adjustment_customers"], 25.0)
        self.assertEqual(other["energy_only_customers"], 70.0)
        self.assertEqual(utils[100]["customers"], 1000.0)  # Bundled + Delivery
        self.assertEqual(utils[100]["bundled_revenue_k"], 1000.0)
        self.assertEqual(utils[100]["bundled_sales_mwh"], 5000.0)
        self.assertEqual(utils[500]["customers"], 0.0)
        self.assertEqual(utils[500]["energy_only_customers"], 70.0)
        self.assertEqual(utils[100]["states"], {"NY"})

    def test_parse_short(self):
        recs = fr.parse_short(SHORT)
        self.assertEqual([r["eiaid"] for r in recs], [192, 878, 878, 100, 950])  # no adjustment row
        self.assertEqual(recs[0], {"eiaid": 192, "name": "Akiachak Native Community Electric", "state": "AK",
                                   "ownership": "Cooperative", "customers": 274.0})
        with self.assertRaises(ValueError):
            fr.parse_short([["Utility Number", "Utility Name"], [1, "x"]])


class UrdbTests(unittest.TestCase):
    def records(self):
        return [
            bulk(100, start="2019-01-01T00:00:00Z", revs=["2019-02-01T00:00:00Z"], label="a"),
            bulk(100, start="2025-06-01T00:00:00Z", end="2026-01-01T00:00:00Z",
                 revs=["2025-07-01T00:00:00Z"], label="b"),
            bulk(100, sector="Commercial", start="2026-03-01T00:00:00Z", label="c"),
            bulk(200, label="d"),
            bulk(None, start="2024-01-01T00:00:00Z", label="e"),
            bulk(300, start="2024-01-01T00:00:00Z", approved=False, label="f"),
            bulk(777, start="2012-01-01T00:00:00Z", label="g"),
        ]

    def test_urdb_residential(self):
        utils, totals = fr.urdb_residential(self.records(), AS_OF)
        self.assertEqual(totals["records"], 7)
        self.assertEqual(totals["not_approved"], 1)
        self.assertEqual(totals["residential"], 5)
        self.assertEqual(totals["residential_no_eiaid"], 1)
        self.assertEqual(totals["residential_no_start"], 1)
        u = utils[100]
        self.assertEqual((u["rates"], u["current"]), (2, 1))
        self.assertEqual(ua.iso_date(u["newest_start"]), "2025-06-01")  # ended rates still count
        self.assertEqual(ua.iso_date(u["newest_start_current"]), "2019-01-01")
        self.assertEqual(ua.iso_date(u["newest_revision"]), "2025-07-01")
        self.assertEqual(u["newest_label"], "b")
        self.assertIsNone(utils[200]["newest_start"])
        self.assertNotIn(300, utils)

    def test_join_and_summary(self):
        utils, totals = fr.urdb_residential(self.records(), AS_OF)
        recs, _ = fr.parse_sales(LAYOUT_A)
        eia, other = fr.by_utility(recs)
        listed = {100: "Big Wires", 4242: "Gone Co"}
        rows = fr.join(eia, utils, listed)
        self.assertEqual([r["eiaid"] for r in rows], [100, 200])  # 300 and 500 have no residential customers
        r100, r200 = rows
        self.assertEqual(r100["start_bucket"], "2025")
        self.assertEqual(r100["revision_bucket"], "2025")
        self.assertAlmostEqual(r100["bundled_price"], 0.2)
        self.assertEqual(r200["start_bucket"], "no date")
        s = fr.summarize(rows, listed, utils, eia, totals, other, AS_OF)
        self.assertEqual(s["eia_residential_customers"], 1005.0)
        self.assertAlmostEqual(s["listed"]["customer_share"], 1000.0 / 1005.0)
        self.assertEqual(s["all"]["with_rate_share"], 1.0)
        self.assertEqual(s["all"]["median_newest_start_year"], 2025)
        self.assertAlmostEqual(s["unlisted"]["start_old_share"], 1.0)
        self.assertEqual(s["listed_ids_with_customers"], 1)
        self.assertEqual(s["listed_ids_without_customers"], [4242])
        self.assertEqual(s["listed_start_2025_or_later"], 1)
        self.assertEqual(s["listed_stale_ids"], [])
        self.assertEqual(s["urdb_utilities_not_in_eia"], 1)  # 777
        self.assertEqual(s["urdb_not_in_eia_top"][0]["newest_start"], "2012-01-01")
        self.assertEqual([r["eiaid"] for r in s["listed_table"]], [100, 4242])
        md = fr.render_markdown(s, {"eia_year": "2025", "eia_file": "x.xlsx", "eia_sheet": "States", "urdb_file": "u.json.gz"})
        self.assertIn("| all | 2 | 1,005 |", md)
        with tempfile.TemporaryDirectory() as d:
            fr.write_rows_csv(rows, os.path.join(d, "u.csv"))
            with open(os.path.join(d, "u.csv"), newline="", encoding="utf-8") as fh:
                got = list(csv.DictReader(fh))
            self.assertEqual(got[0]["listed"], "1")
            self.assertEqual(got[0]["in_scope"], "1")
            self.assertEqual(got[1]["bundled_price"], "0.2")

    def test_bulk_file_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "usurdb.json.gz")
            with gzip.open(path, "wt", encoding="utf-8") as fh:
                json.dump(self.records(), fh)
            utils, totals = fr.urdb_residential(ua.iter_records(path), AS_OF)
            self.assertEqual(totals["records"], 7)
            self.assertEqual(utils[100]["rates"], 2)


class ScopeTests(unittest.TestCase):
    """Retail marketers and behind-the-meter sellers report Bundled customers; 0.2.0 sets them apart."""

    def setUp(self):
        recs, _ = fr.parse_sales(sales_rows([
            [2025, 600, "Texas Retailer", "A", "Bundled", "O", "TX", "Retail Power Marketer", "ERCO", 9.0, 50.0, 300, 0],
            [2025, 700, "Solar Seller", "A", "Bundled", "O", "CA", "Behind the Meter", "CISO", 1.0, 5.0, 95, 0],
        ]))
        self.eia, self.other = fr.by_utility(recs)
        self.utils, self.totals = fr.urdb_residential(UrdbTests().records(), AS_OF)
        self.listed = {100: "Big Wires", 200: "Small Muni"}
        self.rows = fr.join(self.eia, self.utils, self.listed)
        self.s = fr.summarize(self.rows, self.listed, self.utils, self.eia, self.totals, self.other, AS_OF)

    def test_summary(self):
        s = self.s
        self.assertEqual(s["all"]["utilities"], 4)
        self.assertEqual(s["eia_residential_customers"], 1400.0)
        self.assertAlmostEqual(s["all"]["with_rate_share"], 1005.0 / 1400.0)
        self.assertEqual(s["in_scope"]["all"]["utilities"], 2)
        self.assertEqual(s["in_scope"]["all"]["customers"], 1005.0)
        self.assertEqual(s["in_scope"]["all"]["with_rate_share"], 1.0)
        self.assertAlmostEqual(s["in_scope"]["listed"]["customer_share"], 1.0)
        o = s["out_of_scope"]
        self.assertEqual((o["utilities"], o["customers"], o["with_rate"]), (2, 395.0, 0))
        self.assertEqual(list(o["by_ownership"]), ["Behind the Meter", "Retail Power Marketer"])
        self.assertEqual(o["by_ownership"]["Retail Power Marketer"], {"utilities": 1, "customers": 300.0})
        self.assertEqual([t["eiaid"] for t in o["top"]], [600, 700])
        self.assertEqual(s["listed_stale_ids"], [200])  # listed, no dated residential rate

    def test_render_v2(self):
        s = dict(self.s)
        s["successors"] = [{"old": 7801, "new": 6452, "urdb_name": "Gulf Power Co", "eia_name": "FPL",
                            "rates_moved": 18, "applied": True, "reason": ""}]
        s["short_form"], _ = fr.short_census(fr.parse_short(SHORT), self.utils, {100}, self.listed)
        s["utilities_long_plus_short"] = 4
        s["listed_stale"] = fr.listed_stale(s, self.rows, [], {200: 2})
        s["probe"] = [{"needle": "gulf power", "eiaid": 7801, "utility": "Gulf Power Co", "sector": "Residential",
                       "approved": True, "rates": 18, "newest_start": "2019-07-11"}]
        md = fr.render_v2(s)
        self.assertIn("Left out: 2 utilities, 395 customers (Behind the Meter 1 / 95; Retail Power Marketer 1 / 300)", md)
        self.assertIn("| all | 2 | 1,005 | 100.0% | 100.0% |", md)
        self.assertIn("| 7801 | Gulf Power Co | 6452 | FPL | 18 | yes | - |", md)
        self.assertIn("| 200 | Small Muni | 5 | 0 | 0 | - | - | 2 |", md)
        self.assertIn("Long form plus short form: 4 utilities.", md)
        self.assertIn("| gulf power | 7801 | Gulf Power Co | Residential | yes | 18 | 2019-07-11 |", md)


class SuccessorTests(unittest.TestCase):
    def setUp(self):
        recs, _ = fr.parse_sales(sales_rows([
            [2025, 66101, "FirstEnergy Pennsylvania Electric Co", "A", "Bundled", "O", "PA", "Investor Owned", "PJM",
             9.0, 50.0, 1800, 0],
        ]))
        self.eia, _ = fr.by_utility(recs)
        self.urdb, _ = fr.urdb_residential([
            bulk(14711, start="2025-08-01T00:00:00Z", revs=["2025-08-02T00:00:00Z"], label="pn",
                 utility="Pennsylvania Electric Co (New York)"),
            bulk(12390, start="2023-03-01T00:00:00Z", label="me", utility="Metropolitan Edison Co (Pennsylvania)"),
            bulk(20387, start="2023-07-01T00:00:00Z", label="wp", utility="Some Other Name"),
            bulk(100, start="2024-01-01T00:00:00Z", label="bw", utility="Big Wires Co"),
        ], AS_OF)

    def test_apply(self):
        succ = {14711: (66101, "pennsylvania electric"), 12390: (66101, "metropolitan edison"),
                20387: (66101, "west penn"), 14716: (66101, "pennsylvania power"), 100: (200, "big wires"),
                7801: (6452, "gulf power")}
        urdb, listed, log = fr.apply_successors(self.urdb, self.eia, {14711: "Penelec", 100: "Big Wires"}, succ)
        by_old = {e["old"]: e for e in log}
        self.assertEqual([e["old"] for e in log], sorted(succ))
        self.assertTrue(by_old[14711]["applied"])
        self.assertTrue(by_old[12390]["applied"])
        self.assertEqual(by_old[14711]["eia_name"], "FirstEnergy Pennsylvania Electric Co")
        self.assertEqual(by_old[14711]["rates_moved"], 1)
        self.assertIn("does not contain", by_old[20387]["reason"])
        self.assertEqual(by_old[14716]["reason"], "no URDB residential rates under the old id")
        self.assertEqual(by_old[100]["reason"], "old id still has EIA-861 residential customers")
        self.assertEqual(by_old[7801]["reason"], "no URDB residential rates under the old id")
        u = urdb[66101]
        self.assertEqual(u["rates"], 2)
        self.assertEqual(ua.iso_date(u["newest_start"]), "2025-08-01")
        self.assertEqual(u["newest_label"], "pn")
        self.assertEqual(ua.iso_date(u["newest_revision"]), "2025-08-02")
        self.assertNotIn(14711, urdb)
        self.assertIn(20387, urdb)
        self.assertIn(100, urdb)
        self.assertEqual(listed[66101], "Penelec (via 14711)")
        self.assertIn(14711, listed)
        self.assertNotIn(66101, self.urdb)  # the input is not changed

    def test_new_id_without_customers(self):
        _, _, log = fr.apply_successors(self.urdb, self.eia, {}, {12390: (424242, "metropolitan edison")})
        self.assertEqual(log[0]["reason"], "new id has no EIA-861 residential customers")

    def test_merge_util(self):
        a = self.urdb[100]
        self.assertEqual(fr.merge_util(None, a), a)
        c = fr.merge_util(self.urdb[12390], a)
        self.assertEqual(c["rates"], 2)
        self.assertEqual(ua.iso_date(c["newest_start"]), "2024-01-01")
        self.assertEqual(c["newest_label"], "bw")
        self.assertEqual(c["utility"], "Metropolitan Edison Co (Pennsylvania)")

    def test_shipped_map(self):
        for old, (new, needle) in fr.SUCCESSORS.items():
            self.assertNotEqual(old, new)
            self.assertEqual(needle, needle.lower())
        self.assertEqual(fr.SUCCESSORS[7801][0], 6452)


class ShortFormTests(unittest.TestCase):
    def test_short_census(self):
        urdb, _ = fr.urdb_residential([
            bulk(192, start="2014-02-01T00:00:00Z", label="ak"),
            bulk(100, start="2025-01-01T00:00:00Z", label="bw"),
        ], AS_OF)
        s, rows = fr.short_census(fr.parse_short(SHORT), urdb, {100}, {878: "Listed Muni"})
        self.assertEqual(s["short_form_utilities"], 4)  # 192, 878, 100, 950
        self.assertEqual(s["also_long_form"], 1)
        self.assertEqual([r["eiaid"] for r in rows], [192, 878])  # 100 is long form, 950 has no customers
        self.assertEqual(rows[1]["customers"], 110.0)
        self.assertEqual(rows[1]["states"], "AK WA")
        self.assertEqual(s["customers"], 384.0)
        self.assertEqual(s["listed"], 1)
        self.assertEqual(s["with_rate_utilities"], 1)
        self.assertAlmostEqual(s["with_rate_utility_share"], 0.5)
        self.assertAlmostEqual(s["with_rate_customer_share"], 274.0 / 384.0)
        self.assertEqual(s["median_newest_start_year_by_utility"], 2014)
        self.assertEqual(s["median_newest_start_year_by_customers"], 2014)
        self.assertEqual(s["old_utility_share"], 1.0)
        self.assertEqual(s["buckets"]["before 2016"], {"utilities": 1, "customers": 274.0})
        self.assertEqual(s["buckets"]["no residential rate"], {"utilities": 1, "customers": 110.0})


class InspectTests(unittest.TestCase):
    def test_inspect(self):
        recs = [
            bulk(3046, start="2023-01-01T00:00:00Z", end="2024-01-01T00:00:00Z", revs=["2024-06-10T00:00:00Z"],
                 label="x1", utility="Duke Energy Progress"),
            bulk(3046, start="2025-03-01T00:00:00Z", approved=False, label="x2", utility="Duke Energy Progress"),
            bulk(3046, sector="Commercial", start="2025-02-01T00:00:00Z", label="x3", utility="Duke Energy Progress"),
            bulk(3046, sector="Commercial", start="2024-02-01T00:00:00Z", label="x4", utility="Duke Energy Progress"),
            bulk(None, start="2026-01-01T00:00:00Z", label="x5", utility="Progress Energy Carolinas"),
            bulk(5416, start="2026-02-01T00:00:00Z", label="x6", utility="Duke Energy Carolinas, LLC"),
        ]
        details, other, probe = fr.inspect(recs, [3046], ("progress", "gulf power"), AS_OF)
        self.assertEqual([d["label"] for d in details], ["x2", "x1"])  # newest first
        self.assertEqual(details[1]["enddate"], "2024-01-01")
        self.assertEqual(details[1]["newest_revision"], "2024-06-10")
        self.assertFalse(details[0]["approved"])
        self.assertEqual(details[0]["url"], ua.RATE_URL + "x2")
        self.assertEqual(other, {3046: 1})
        keys = [(p["eiaid"], p["utility"], p["sector"], p["approved"], p["rates"]) for p in probe]
        self.assertEqual(keys, [(3046, "Duke Energy Progress", "Commercial", True, 2),
                                (3046, "Duke Energy Progress", "Residential", False, 1),
                                (3046, "Duke Energy Progress", "Residential", True, 1),
                                (None, "Progress Energy Carolinas", "Residential", True, 1)])
        self.assertEqual(probe[0]["newest_start"], "2025-02-01")


class ListedTests(unittest.TestCase):
    def test_shipped_list(self):
        here = os.path.dirname(os.path.abspath(__file__))
        listed = fr.load_listed(os.path.join(here, "listed_utilities.csv"))
        self.assertEqual(len(listed), 114)  # 122 rows, 8 repeats
        self.assertEqual(listed[14354], "PacifiCorp")
        self.assertEqual(listed[5416], "Duke Energy Carolinas, LLC")


if __name__ == "__main__":
    unittest.main()
