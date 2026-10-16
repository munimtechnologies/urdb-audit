"""Tests for urdb_audit (MV2 of Munim, Inc.; made with AI agents). Apache-2.0.

Every expected flag below was worked out by hand from the hand-built rates.
"""

import csv
import gzip
import json
import os
import shutil
import tempfile
import unittest

import urdb_audit as ua

JAN_2020 = 1577836800      # 2020-01-01T00:00:00Z
JAN_2021 = 1609459200      # 2021-01-01T00:00:00Z
OCT_2026 = 1791936000      # 2026-10-14T00:00:00Z


def sched(fill=0, overrides=None):
    rows = [[fill] * 24 for _ in range(12)]
    for (m, h), v in (overrides or {}).items():
        rows[m][h] = v
    return rows


def clean():
    """Two periods: an off-peak period with two tiers and a 5 pm weekday peak."""
    return {
        "label": "aaa111",
        "utility": "Test Power",
        "eiaid": 1,
        "name": "R-1",
        "sector": "Residential",
        "startdate": JAN_2020,
        "energyratestructure": [
            [{"max": 500, "unit": "kWh", "rate": 0.10}, {"rate": 0.15}],
            [{"rate": 0.30, "adj": 0.01}],
        ],
        "energyweekdayschedule": sched(0, {(m, 17): 1 for m in range(12)}),
        "energyweekendschedule": sched(0),
        "fixedchargefirstmeter": 10,
        "fixedchargeunits": "$/month",
    }


def bulk_clean():
    """clean() as the bulk download (usurdb.json.gz) writes it."""
    return {
        "_id": {"$oid": "bulk111"},
        "approved": True,
        "utilityName": "Test Power",
        "eiaId": 1,
        "rateName": "R-1",
        "sector": "Residential",
        "effectiveDate": {"$date": "2020-01-01T00:00:00Z"},
        "energyRateStrux": [
            {"energyRateTiers": [{"max": 500, "unit": "kWh", "rate": 0.10}, {"rate": 0.15}]},
            {"energyRateTiers": [{"rate": 0.30, "adj": 0.01}]},
        ],
        "energyWeekdaySched": sched(0, {(m, 17): 1 for m in range(12)}),
        "energyWeekendSched": sched(0),
        "fixedChargeFirstMeter": 10,
        "fixedChargeUnits": "$/month",
    }


def prairie_land():
    """The first record of the 2026-10-15 bulk file, which 0.1.0 flagged NO_CHARGES."""
    return {
        "_id": {"$oid": "539f6a0aec4f024411ec8aa3"},
        "approved": True,
        "demandKeyVals": [{"key": "Interruptible All kW of billing Demand/month", "val": "$7"}],
        "demandMax": 5000.0,
        "demandMin": 200.0,
        "demandRateUnits": "kW",
        "effectiveDate": {"$date": "2010-01-14T01:00:00Z"},
        "eiaId": 13799,
        "energyRateStrux": [{"energyRateTiers": [{"rate": 0.06159, "adj": 0.00144}]}],
        "energyWeekdaySched": sched(0),
        "energyWeekendSched": sched(0),
        "rateName": "MKEC - Interruptible Industrial Service",
        "sector": "Industrial",
        "utilityName": "Prairie Land Electric Coop Inc",
        "demandUnits": "kW",
        "dgRules": "Net Metering",
        "fixedChargeFirstMeter": 100.62,
        "fixedChargeUnits": "$/month",
    }


def codes(rec):
    return [c for c, _ in ua.audit_rate(rec)]


class ValueTests(unittest.TestCase):
    def test_unwrap_mongo_extended_json(self):
        rec = ua.unwrap({"_id": {"$oid": "abc"},
                         "startdate": {"$date": {"$numberLong": "1577836800000"}},
                         "x": {"$numberDouble": "0.5"}, "y": [{"$numberInt": "3"}]})
        self.assertEqual(rec, {"_id": "abc", "startdate": 1577836800000, "x": 0.5, "y": [3]})
        self.assertEqual(ua.to_epoch(rec["startdate"]), 1577836800.0)

    def test_to_epoch_forms(self):
        self.assertEqual(ua.to_epoch(JAN_2020), 1577836800.0)
        self.assertEqual(ua.to_epoch("2020-01-01T00:00:00Z"), 1577836800.0)
        self.assertEqual(ua.to_epoch("2020-01-01"), 1577836800.0)
        self.assertIsNone(ua.to_epoch(""))
        self.assertIsNone(ua.to_epoch(None))
        self.assertEqual(ua.iso_date(JAN_2020 - 86400), "2019-12-31")
        self.assertEqual(ua.iso_date(None), "")

    def test_number(self):
        self.assertEqual(ua.number("0.25"), 0.25)
        self.assertIsNone(ua.number(""))
        self.assertIsNone(ua.number(True))
        self.assertIsNone(ua.number(float("nan")))


class EnergyTests(unittest.TestCase):
    def test_clean_rate_has_no_flags(self):
        self.assertEqual(ua.audit_rate(clean()), [])

    def test_schedule_as_json_string_is_read(self):
        rec = clean()
        rec["energyweekdayschedule"] = json.dumps(rec["energyweekdayschedule"])
        self.assertEqual(ua.audit_rate(rec), [])

    def test_period_out_of_range(self):
        rec = clean()
        rec["energyweekdayschedule"] = sched(0, {(0, 0): 2, (3, 17): 1})
        self.assertEqual(ua.audit_rate(rec), [
            ("ENERGY_PERIOD_OUT_OF_RANGE",
             "weekday schedule uses period(s) 2; energyratestructure has 2")])
        self.assertEqual(ua.severity("ENERGY_PERIOD_OUT_OF_RANGE"), "error")

    def test_schedule_shape(self):
        rec = clean()
        rec["energyweekdayschedule"] = sched(0)[:11]
        self.assertEqual(codes(rec), ["ENERGY_SCHEDULE_SHAPE"])
        rec["energyweekdayschedule"] = sched(0, {(5, 5): 0.5})
        self.assertEqual(codes(rec), ["ENERGY_SCHEDULE_SHAPE"])

    def test_schedule_missing(self):
        rec = clean()
        del rec["energyweekendschedule"]
        self.assertEqual(ua.audit_rate(rec), [("ENERGY_SCHEDULE_MISSING", "weekend schedule missing")])

    def test_unreachable_tier(self):
        rec = clean()
        rec["energyratestructure"][0] = [{"rate": 0.10}, {"rate": 0.20}]
        self.assertEqual(ua.audit_rate(rec), [
            ("ENERGY_TIER_UNREACHABLE", "period 0 tier 0 has no max but 1 tier(s) follow")])

    def test_max_not_increasing(self):
        rec = clean()
        rec["energyratestructure"][0] = [{"max": 500, "unit": "kWh", "rate": 0.10},
                                         {"max": 400, "unit": "kWh", "rate": 0.12},
                                         {"rate": 0.15}]
        self.assertEqual(ua.audit_rate(rec), [
            ("ENERGY_TIER_MAX_NOT_INCREASING", "period 0 tier 1 max 400 <= tier 0 max 500")])
        rec["energyratestructure"][0][1]["max"] = 500
        self.assertEqual(codes(rec), ["ENERGY_TIER_MAX_NOT_INCREASING"])

    def test_max_in_different_units_not_compared(self):
        rec = clean()
        rec["energyratestructure"][0] = [{"max": 500, "unit": "kWh", "rate": 0.10},
                                         {"max": 20, "unit": "kWh daily", "rate": 0.12},
                                         {"rate": 0.15}]
        self.assertEqual(ua.audit_rate(rec), [])

    def test_prices(self):
        rec = clean()
        rec["energyratestructure"][1] = [{"rate": 12.5}]
        self.assertEqual(ua.audit_rate(rec), [("ENERGY_PRICE_OVER_1", "period 1 tier 0 price 12.5")])
        self.assertEqual(ua.severity("ENERGY_PRICE_OVER_1"), "review")
        rec["energyratestructure"][1] = [{"rate": 0.10, "adj": -0.20}]
        self.assertEqual(codes(rec), ["ENERGY_PRICE_NEGATIVE"])

    def test_tier_without_price(self):
        rec = clean()
        rec["energyratestructure"][0][0] = {"max": 500, "unit": "kWh"}
        self.assertEqual(ua.audit_rate(rec), [
            ("ENERGY_TIER_NO_PRICE", "period 0 tier 0 has no rate or adj")])

    def test_unused_period(self):
        rec = clean()
        rec["energyweekdayschedule"] = sched(0)
        self.assertEqual(ua.audit_rate(rec), [("ENERGY_PERIOD_UNUSED", "period(s) 1 used by no hour")])

    def test_empty_period_and_malformed_structure(self):
        rec = clean()
        rec["energyratestructure"][1] = []
        self.assertEqual(codes(rec), ["ENERGY_EMPTY_PERIOD"])
        rec["energyratestructure"] = {"rate": 0.1}
        self.assertEqual(codes(rec), ["ENERGY_STRUCTURE_MALFORMED"])


class DemandTests(unittest.TestCase):
    def test_demand_price_and_missing_schedules(self):
        rec = clean()
        rec["demandratestructure"] = [[{"rate": 150}]]
        self.assertEqual(codes(rec), ["DEMAND_PRICE_OVER_100", "DEMAND_SCHEDULE_MISSING",
                                      "DEMAND_SCHEDULE_MISSING"])
        rec["demandweekdayschedule"] = sched(0)
        rec["demandweekendschedule"] = sched(0)
        self.assertEqual(ua.audit_rate(rec), [("DEMAND_PRICE_OVER_100", "period 0 tier 0 price 150")])

    def test_flat_demand(self):
        rec = clean()
        rec["flatdemandstructure"] = [[{"rate": 5}], [{"rate": 8}]]
        rec["flatdemandmonths"] = [0] * 6 + [1] * 6
        self.assertEqual(ua.audit_rate(rec), [])
        rec["flatdemandmonths"] = [0] * 11 + [2]
        self.assertEqual(ua.audit_rate(rec), [
            ("FLATDEMAND_PERIOD_OUT_OF_RANGE",
             "flatdemandmonths uses period(s) 2; flatdemandstructure has 2")])
        rec["flatdemandmonths"] = [0] * 11
        self.assertEqual(codes(rec), ["FLATDEMAND_MONTHS_SHAPE"])
        del rec["flatdemandmonths"]
        self.assertEqual(codes(rec), ["FLATDEMAND_MONTHS_MISSING"])


class OtherTests(unittest.TestCase):
    def test_end_before_start(self):
        rec = clean()
        rec["enddate"] = JAN_2020 - 86400
        self.assertEqual(ua.audit_rate(rec), [
            ("DATES_END_BEFORE_START", "end 2019-12-31 before start 2020-01-01")])
        rec["startdate"] = JAN_2020 * 1000
        self.assertEqual(codes(rec), ["DATES_END_BEFORE_START"])

    def test_fixed_charges(self):
        rec = clean()
        rec["fixedchargefirstmeter"] = 20
        rec["fixedchargeunits"] = "$/day"
        self.assertEqual(ua.audit_rate(rec), [
            ("FIXED_CHARGE_HIGH_RESIDENTIAL", "fixed charge 608.75 $/month")])
        rec["sector"] = "Commercial"
        self.assertEqual(ua.audit_rate(rec), [])
        rec["sector"] = "Residential"
        rec["fixedchargefirstmeter"] = 1200
        rec["fixedchargeunits"] = "$/year"
        self.assertEqual(ua.audit_rate(rec), [])
        rec["fixedchargefirstmeter"] = -5
        self.assertEqual(codes(rec), ["FIXED_CHARGE_NEGATIVE"])

    def test_no_charges(self):
        rec = {"label": "b", "sector": "Commercial", "startdate": JAN_2020}
        self.assertEqual(codes(rec), ["NO_CHARGES"])
        rec["mincharge"] = 15
        self.assertEqual(codes(rec), [])
        self.assertEqual(codes({"label": "c", "sector": "Lighting"}), [])


class BulkFormatTests(unittest.TestCase):
    """The bulk download's camelCase names and {"...Tiers": [...]} periods."""

    def test_api_form_passes_through(self):
        self.assertEqual(ua.normalize(clean()), clean())

    def test_normalize_matches_api_form(self):
        rec = ua.normalize(ua.unwrap(bulk_clean()))
        api = clean()
        for field in ("energyratestructure", "energyweekdayschedule", "energyweekendschedule",
                      "fixedchargefirstmeter", "fixedchargeunits", "utility", "eiaid", "name"):
            self.assertEqual(rec[field], api[field], field)
        self.assertEqual(rec["label"], "bulk111")
        self.assertEqual(ua.to_epoch(rec["startdate"]), JAN_2020)
        self.assertEqual(ua.audit_rate(rec), [])

    def test_bulk_rate_row(self):
        r = ua.rate_row(bulk_clean(), OCT_2026)
        self.assertEqual((r["label"], r["utility"], r["eiaid"], r["name"], r["sector"],
                          r["startdate"], r["enddate"], r["current"]),
                         ("bulk111", "Test Power", "1", "R-1", "Residential", "2020-01-01", "", True))
        self.assertEqual(r["codes"], {})

    def test_bulk_end_date(self):
        rec = bulk_clean()
        rec["endDate"] = {"$date": "2021-01-01T00:00:00Z"}
        r = ua.rate_row(rec, OCT_2026)
        self.assertEqual((r["enddate"], r["current"]), ("2021-01-01", False))
        self.assertEqual(r["codes"], {})

    def test_bulk_checks_run(self):
        rec = bulk_clean()
        rec["energyWeekdaySched"] = sched(0, {(0, 0): 2, (3, 17): 1})
        self.assertEqual(dict(ua.rate_row(rec, OCT_2026)["codes"]), {
            "ENERGY_PERIOD_OUT_OF_RANGE":
                ["weekday schedule uses period(s) 2; energyratestructure has 2", 1]})

    def test_bulk_period_without_tiers(self):
        rec = bulk_clean()
        rec["energyRateStrux"][1] = {"note": "x"}
        self.assertEqual(list(ua.rate_row(rec, OCT_2026)["codes"]), ["ENERGY_EMPTY_PERIOD"])

    def test_bulk_flat_demand_and_min_charge(self):
        rec = {"_id": {"$oid": "c"}, "sector": "Commercial",
               "flatDemandStrux": [{"flatDemandTiers": [{"rate": 5}]},
                                   {"flatDemandTiers": [{"rate": 8}]}],
               "flatDemandMonths": [0] * 6 + [1] * 6}
        self.assertEqual(ua.rate_row(rec, OCT_2026)["codes"], {})
        rec = {"_id": {"$oid": "d"}, "sector": "Commercial"}
        self.assertEqual(list(ua.rate_row(rec, OCT_2026)["codes"]), ["NO_CHARGES"])
        rec["minCharge"] = 15
        self.assertEqual(ua.rate_row(rec, OCT_2026)["codes"], {})

    def test_prairie_land_has_charges(self):
        r = ua.rate_row(prairie_land(), OCT_2026)
        self.assertEqual((r["label"], r["eiaid"], r["startdate"], r["current"]),
                         ("539f6a0aec4f024411ec8aa3", "13799", "2010-01-14", True))
        self.assertEqual(r["codes"], {})


class LoadAndSummaryTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def _write(self, name, text):
        path = os.path.join(self.dir, name)
        with gzip.open(path, "wt", encoding="utf-8") as fh:
            fh.write(text)
        return path

    def test_loaders(self):
        a, b = clean(), dict(clean(), label="bbb222")
        lines = self._write("l.json.gz", json.dumps(a) + "\n" + json.dumps(b) + "\n")
        array = self._write("a.json.gz", json.dumps([a, b], indent=1))
        wrapped = self._write("w.json.gz", json.dumps({"items": [a, b]}))
        for path in (lines, array, wrapped):
            self.assertEqual([r["label"] for r in ua.iter_records(path)], ["aaa111", "bbb222"], path)

    def test_bulk_file_end_to_end(self):
        # Through the loader (ijson gives Decimals when installed) to the flags.
        path = self._write("usurdb.json.gz", json.dumps([prairie_land(), bulk_clean()]))
        rows = [ua.rate_row(r, OCT_2026) for r in ua.iter_records(path)]
        self.assertEqual([r["label"] for r in rows], ["539f6a0aec4f024411ec8aa3", "bulk111"])
        self.assertEqual([r["codes"] for r in rows], [{}, {}])

    def test_schema_profile_nested_keys(self):
        path = self._write("p.json.gz", json.dumps([bulk_clean()]))
        prof = ua.schema_profile(path)
        self.assertEqual(prof["nested_keys"], {
            "energyRateStrux[]": {"energyRateTiers": 2},
            "energyRateStrux[].energyRateTiers[]": {"adj": 1, "max": 1, "rate": 3, "unit": 1},
        })

    def test_find_input_takes_largest_json(self):
        self._write("small.json.gz", "[]")
        big = self._write("big.json.gz", json.dumps([dict(clean(), label=str(i)) for i in range(20)]))
        with open(os.path.join(self.dir, "notes.txt"), "w") as fh:
            fh.write("x" * 100000)
        self.assertEqual(ua.find_input(self.dir), big)

    def test_summary_markdown_and_csv(self):
        bad = clean()
        bad["energyweekdayschedule"] = sched(0, {(0, 0): 2, (3, 17): 1})
        old = clean()
        old["label"] = "old333"
        old["sector"] = "Commercial"
        old["enddate"] = JAN_2021
        old["energyweekdayschedule"] = sched(0)
        rows = [ua.rate_row(r, OCT_2026) for r in (bad, old)]
        self.assertEqual([r["current"] for r in rows], [True, False])
        s = ua.summarize(rows, OCT_2026, "test")
        self.assertEqual((s["n_records"], s["n_current"]), (2, 1))
        self.assertEqual(s["records_with_error"], {"all": 1, "current": 1})
        self.assertEqual(s["records_with_review"], {"all": 1, "current": 0})
        self.assertEqual(list(s["codes"]), ["ENERGY_PERIOD_OUT_OF_RANGE", "ENERGY_PERIOD_UNUSED"])
        c = s["codes"]["ENERGY_PERIOD_OUT_OF_RANGE"]
        self.assertEqual(c["current_by_sector"], {"Residential": 1})
        self.assertEqual(c["examples"][0]["url"], ua.RATE_URL + "aaa111")
        self.assertEqual(s["top_utilities_current_errors"],
                         [{"utility": "Test Power", "eiaid": "1", "current_records": 1,
                           "current_with_error": 1}])
        self.assertEqual(s["sectors"], {"Commercial": {"all": 1, "current": 0},
                                        "Residential": {"all": 1, "current": 1}})
        md = ua.render_markdown(s)
        self.assertIn("| ENERGY_PERIOD_OUT_OF_RANGE | error | 1 | 1 | Residential 1 |", md)
        self.assertIn("1 of 2 (50.00%); current 1 of 1 (100.00%)", md)
        path = os.path.join(self.dir, "flags.csv")
        ua.write_flags_csv(rows, path)
        with open(path, newline="", encoding="utf-8") as fh:
            got = list(csv.DictReader(fh))
        self.assertEqual([(g["label"], g["check"], g["current"]) for g in got],
                         [("aaa111", "ENERGY_PERIOD_OUT_OF_RANGE", "1"),
                          ("old333", "ENERGY_PERIOD_UNUSED", "0")])

    def test_main_end_to_end(self):
        bad = clean()
        bad["energyweekdayschedule"] = sched(0)[:11]
        path = self._write("usurdb.json.gz", "\n".join(json.dumps(r) for r in (clean(), bad)))
        out = os.path.join(self.dir, "out")
        self.assertEqual(ua.main(["--input", path, "--out-dir", out, "--as-of", "2026-10-14"]), 0)
        with open(os.path.join(out, "audit.json"), encoding="utf-8") as fh:
            s = json.load(fh)
        self.assertEqual(s["n_records"], 2)
        self.assertEqual(s["records_with_error"]["all"], 1)
        self.assertEqual(s["as_of"], "2026-10-14")
        for name in ("audit.md", "flags.csv", "raw_head.txt", "schema_profile.json"):
            self.assertTrue(os.path.exists(os.path.join(out, name)), name)


if __name__ == "__main__":
    unittest.main()
