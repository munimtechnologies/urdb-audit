"""Tests for sector_names.py (urdb-sectors). MV2 of Munim, Inc. Made with AI agents. Apache-2.0."""

import json
import os
import tempfile
import unittest

import sector_names as sn


def oid(epoch, n):
    return "%08x%016x" % (epoch, n)


OLD, NEW = 1402958546, 1700000000  # 2014, 2023


def rec(label, name, sector="Residential", eid=1, approved=True, demand=None, bulk=False, desc=None):
    r = {"label": label, "eiaid": eid, "utility": "U%d" % eid, "name": name, "sector": sector,
         "approved": approved, "startdate": 1400000000,
         "energyratestructure": [[{"rate": 0.1, "unit": "kWh"}]]}
    if demand is not None:
        r["flatdemandstructure"] = [[{"rate": demand}]]
        r["flatdemandmonths"] = [0] * 12
    if desc is not None:
        r["description"] = desc
    if bulk:
        r = {"_id": {"$oid": label}, "eiaId": eid, "utilityName": "U%d" % eid, "rateName": name, "sector": sector,
             "approved": approved, "energyRateStrux": [{"energyRateTiers": [{"rate": 0.1}]}]}
        if demand is not None:
            r["flatDemandStrux"] = [{"flatDemandTiers": [{"rate": demand}]}]
            r["flatDemandMonths"] = [0] * 12
    return r


class Words(unittest.TestCase):
    def test_non_residential_names_filed_residential(self):
        for name in ("Industrial Time-of-Day Rate Schedule 9", "General Service/Demand Interruptible > 1000",
                     "Small Commercial", "Irrigation Pumping", "Schedule GS-1", "TOU-GS", "Security Lighting",
                     "Street Lights", "School Service", "Large Power Service", "Small Business"):
            self.assertEqual(sn.name_kind("Residential", name), "RES_NAMED_NONRES", name)

    def test_names_with_both_words_are_not_flagged(self):
        for name in ("22 Residential and Farm Large General Service - Primary",
                     "Residential and Small Commercial", "Residential Security Light"):
            self.assertEqual(sn.name_kind("Residential", name), "", name)
            self.assertEqual(sn.words(name), (True, True), name)

    def test_residential_names(self):
        for name in ("Residential", "Domestic Service", "Res TOU", "Farm & Home", "Apartment Service",
                     "Residential Resort Outside City"):
            self.assertEqual(sn.name_kind("Commercial", name), "NONRES_NAMED_RES", name)
            self.assertEqual(sn.name_kind("Industrial", name), "NONRES_NAMED_RES", name)
            self.assertEqual(sn.name_kind("Residential", name), "", name)

    def test_lookalikes_are_not_words(self):
        for name in ("Greenhouse", "Heat Pump", "Resort", "Seasonal Cottage", "Schedule A", "Farm Service",
                     "Rate 79", "Warehouse"):
            self.assertEqual(sn.words(name), (False, False), name)
            self.assertEqual(sn.name_kind("Residential", name), "", name)
            self.assertEqual(sn.name_kind("Commercial", name), "", name)

    def test_non_residential_is_not_a_residential_word(self):
        for name in ("Non-Residential Service", "Nonresidential TOU", "Non Res Single Phase"):
            self.assertEqual(sn.words(name), (False, True), name)
            self.assertEqual(sn.name_kind("Residential", name), "RES_NAMED_NONRES", name)
            self.assertEqual(sn.name_kind("Commercial", name), "", name)

    def test_lighting_and_missing_sector_never_flagged(self):
        self.assertEqual(sn.name_kind("Lighting", "Residential Yard Light"), "")
        self.assertEqual(sn.name_kind("(none)", "Commercial"), "")


class Values(unittest.TestCase):
    def test_created_year(self):
        self.assertEqual(sn.created_year("539f72d2ec4f024411ecf591"), 2014)
        self.assertIsNone(sn.created_year("abc"))
        self.assertEqual(sn.created_group(2016), "2015-2019")

    def test_demand_api_and_bulk_shapes(self):
        table, seen = sn.rows([rec("a", "x", demand=5.0), rec(oid(OLD, 1), "y", demand=5.0, bulk=True),
                               rec("c", "z"), rec("d", "w", demand=0.0)])
        self.assertEqual(seen, 4)
        self.assertEqual([r["demand"] for r in table], [True, True, False, False])
        self.assertEqual(table[1]["label"], oid(OLD, 1))
        self.assertEqual(table[1]["name"], "y")
        self.assertEqual(table[1]["eiaid"], 1)

    def test_description_is_trimmed(self):
        table, _ = sn.rows([rec("a", "x", desc="  Available to\n commercial   customers. " + "z" * 900)])
        self.assertTrue(table[0]["description"].startswith("Available to commercial customers."))
        self.assertEqual(len(table[0]["description"]), 400)


class Summary(unittest.TestCase):
    def table(self):
        recs = [rec(oid(OLD, 1), "Residential"), rec(oid(OLD, 2), "Residential TOU"),
                rec(oid(OLD, 3), "General Service", demand=8.0, desc="Commercial customers"),
                rec(oid(NEW, 4), "Residential"), rec(oid(NEW, 5), "Industrial", approved=False),
                rec(oid(NEW, 6), "Residential and Farm General Service"),
                rec(oid(NEW, 7), "Residential", sector="Commercial", eid=2),
                rec(oid(NEW, 8), "General Service", sector="Commercial", eid=2),
                rec(oid(NEW, 9), "Street Light", sector="Lighting", eid=2)]
        return sn.rows(recs)

    def test_counts(self):
        table, seen = self.table()
        s = sn.summarize(table, seen, "x.json")
        self.assertEqual(s["records"], 9)
        self.assertEqual(s["sectors"], {"Residential": 6, "Commercial": 2, "Lighting": 1})
        self.assertEqual(s["flags"], {"RES_NAMED_NONRES": 2, "NONRES_NAMED_RES": 1})
        w = s["name_words_by_sector"]["Residential"]
        self.assertEqual((w["res_only"], w["nonres_only"], w["both"], w["neither"]), (3, 2, 1, 0))
        rnn = s["res_named_nonres"]
        self.assertEqual((rnn["records"], rnn["approved"], rnn["with_demand"]), (2, 1, 1))
        self.assertAlmostEqual(rnn["share_with_demand"], 0.5)
        self.assertAlmostEqual(rnn["other_residential_share_with_demand"], 0.0)
        self.assertEqual(rnn["description_nonres_word"], 1)
        self.assertEqual(s["res_named_nonres_by_created"]["before 2015"]["res_named_nonres"], 1)
        self.assertEqual(s["res_named_nonres_by_created"]["2020+"]["residential"], 3)
        self.assertEqual(s["top_utilities"][0]["records"], 2)
        self.assertAlmostEqual(s["top_utilities_share"], 1.0)
        self.assertEqual(s["res_named_nonres_keywords"], {"general serv": 1, "industrial": 1})
        self.assertEqual(s["nonres_named_res"]["records"], 1)
        self.assertAlmostEqual(s["nonres_named_res"]["share_of_commercial_industrial"], 0.5)
        self.assertEqual(s["residential_with_eiaid"], 6)
        self.assertEqual(s["rule_violations"], 0)

    def test_sample_is_reproducible(self):
        table = [{"kind": "RES_NAMED_NONRES", "label": "%02d" % i} for i in range(30)]
        a = [r["label"] for r in sn.sample(table)]
        b = [r["label"] for r in sn.sample(list(reversed(table)))]
        self.assertEqual(a, b)
        self.assertEqual(len(a), sn.SAMPLE_SIZE)


class EndToEnd(unittest.TestCase):
    def test_main_writes_outputs(self):
        recs = [rec(oid(OLD, i), "Residential") for i in range(3)]
        recs += [rec(oid(OLD, 9), "Industrial | Schedule 9"), rec(oid(NEW, 8), "Domestic", sector="Industrial")]
        with tempfile.TemporaryDirectory() as d:
            data, out = os.path.join(d, "data"), os.path.join(d, "out")
            os.makedirs(data)
            with open(os.path.join(data, "usurdb.json"), "w") as fh:
                json.dump(recs, fh)
            self.assertEqual(sn.main(["--data-dir", data, "--out-dir", out]), 0)
            with open(os.path.join(out, "sector_names.json")) as fh:
                s = json.load(fh)
            self.assertEqual(s["flags"], {"RES_NAMED_NONRES": 1, "NONRES_NAMED_RES": 1})
            self.assertEqual(s["sample"], [oid(OLD, 9)])
            with open(os.path.join(out, "sector_names.csv")) as fh:
                self.assertEqual(len(fh.read().strip().splitlines()), 3)
            with open(os.path.join(out, "sector_names.md")) as fh:
                md = fh.read()
            self.assertIn("Industrial / Schedule 9", md)
            self.assertIn("Rule self-check violations: 0.", md)


if __name__ == "__main__":
    unittest.main()
