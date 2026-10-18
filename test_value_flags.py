"""Tests for value_flags.py (urdb-values). MV2 of Munim, Inc. Made with AI agents. Apache-2.0."""

import json
import os
import tempfile
import unittest

import value_flags as vf


def rate(label, eid, price, fixed=10.0, units="$/month", sector="Residential", approved=True, unit="kWh"):
    return {"label": label, "eiaid": eid, "utility": "U%s" % eid, "name": "Residential", "sector": sector,
            "approved": approved, "startdate": 1400000000,
            "energyratestructure": [[{"rate": price, "unit": unit}]] if price is not None else [],
            "energyweekdayschedule": [[0] * 24] * 12, "energyweekendschedule": [[0] * 24] * 12,
            "fixedchargefirstmeter": fixed, "fixedchargeunits": units}


def oid(year_seconds, n):
    return "%08x%016x" % (year_seconds, n)


class EnergyLevel(unittest.TestCase):
    def test_median_of_first_tiers(self):
        rec = {"energyratestructure": [[{"rate": 0.10, "adj": 0.01}, {"rate": 0.5, "max": 1}],
                                       [{"rate": 0.20}], [{"rate": 0.30}]]}
        self.assertAlmostEqual(vf.energy_level(rec), 0.20)

    def test_non_kwh_first_tier_is_skipped(self):
        self.assertIsNone(vf.energy_level({"energyratestructure": [[{"rate": 1.0, "unit": "kWh/kW"}]]}))

    def test_kwh_daily_is_read(self):
        self.assertAlmostEqual(vf.energy_level({"energyratestructure": [[{"rate": 0.1, "unit": "kWh daily"}]]}), 0.1)

    def test_no_structure(self):
        self.assertIsNone(vf.energy_level({}))
        self.assertIsNone(vf.energy_level({"energyratestructure": [[{"max": 5}]]}))


class Created(unittest.TestCase):
    def test_objectid_year(self):
        self.assertEqual(vf.created_year("539f72d2ec4f024411ecf591"), 2014)
        self.assertEqual(vf.created_year("69939970bfc01d729f0a6948"), 2026)

    def test_not_an_objectid(self):
        self.assertIsNone(vf.created_year("abc"))
        self.assertIsNone(vf.created_year(None))

    def test_groups(self):
        self.assertEqual(vf.created_group(2014), "before 2015")
        self.assertEqual(vf.created_group(2015), "2015-2019")
        self.assertEqual(vf.created_group(2020), "2020+")
        self.assertEqual(vf.created_group(None), "unknown")


class Signature(unittest.TestCase):
    def test_powers_of_ten(self):
        self.assertEqual(vf.signature(10.0), "x10")
        self.assertEqual(vf.signature(0.1), "x10")
        self.assertEqual(vf.signature(100.0), "x100")
        self.assertEqual(vf.signature(5.0), "")
        self.assertEqual(vf.signature(30.0), "")

    def test_per_day(self):
        # $25 entered as $/day next to peers at $25/month: 30.4x
        self.assertEqual(vf.signature(30.4, "FIXED_HIGH", 25.0, "$/day", 25.0), "per day")
        # Mississippi Power-like: 8.34 $/day next to peers at ~$37/month is not the per-day signature
        self.assertEqual(vf.signature(6.8, "FIXED_HIGH", 8.34, "$/day", 37.4), "")
        self.assertEqual(vf.signature(30.4, "FIXED_HIGH", 25.0, "$/month", 25.0), "")


class PeerMedian(unittest.TestCase):
    def test_leave_one_out(self):
        self.assertEqual(vf.peer_median([1, 2, 3, 100], 3), 2)
        self.assertEqual(vf.peer_median([1, 2, 3, 100], 0), 3)

    def test_too_few_peers(self):
        self.assertIsNone(vf.peer_median([1, 2, 3], 0))


class Flags(unittest.TestCase):
    def groups(self, recs):
        g, seen = vf.residential(recs)
        return g, seen

    def test_decimal_shift_is_flagged(self):
        recs = [rate("a", 1, 0.07), rate("b", 1, 0.08), rate("c", 1, 0.075), rate("d", 1, 0.70)]
        g, _ = self.groups(recs)
        flags = vf.flag_utility(1, g[1])
        self.assertEqual([(f["label"], f["kind"], f["signature"]) for f in flags], [("d", "ENERGY_HIGH", "x10")])
        self.assertEqual(flags[0]["peers"], 3)
        self.assertAlmostEqual(flags[0]["peer_median"], 0.075)

    def test_cents_as_dollars(self):
        recs = [rate("a", 1, 0.07), rate("b", 1, 0.08), rate("c", 1, 0.075), rate("d", 1, 8.0)]
        g, _ = self.groups(recs)
        self.assertEqual(vf.flag_utility(1, g[1])[0]["signature"], "x100")

    def test_low_flag(self):
        recs = [rate("a", 1, 0.10), rate("b", 1, 0.11), rate("c", 1, 0.12), rate("d", 1, 0.01)]
        g, _ = self.groups(recs)
        self.assertEqual([f["kind"] for f in vf.flag_utility(1, g[1])], ["ENERGY_LOW"])

    def test_three_records_are_not_checked(self):
        recs = [rate("a", 1, 0.07), rate("b", 1, 0.08), rate("d", 1, 0.70)]
        g, _ = self.groups(recs)
        self.assertEqual(vf.flag_utility(1, g[1]), [])

    def test_ordinary_spread_is_not_flagged(self):
        recs = [rate(str(i), 1, p) for i, p in enumerate((0.05, 0.08, 0.11, 0.15, 0.19))]
        g, _ = self.groups(recs)
        self.assertEqual(vf.flag_utility(1, g[1]), [])

    def test_fixed_high_needs_gap(self):
        recs = [rate("a", 1, 0.1, 1.0), rate("b", 1, 0.1, 1.0), rate("c", 1, 0.1, 1.0), rate("d", 1, 0.1, 5.0)]
        g, _ = self.groups(recs)
        self.assertEqual(vf.flag_utility(1, g[1]), [])  # 5x but only $4 above
        recs[3] = rate("d", 1, 0.1, 1.23 * 30, units="$/day")
        g, _ = self.groups(recs)
        f = vf.flag_utility(1, g[1])
        self.assertEqual([x["kind"] for x in f], ["FIXED_HIGH"])

    def test_per_day_fixed(self):
        recs = [rate(str(i), 1, 0.1, 25.0) for i in range(4)] + [rate("x", 1, 0.1, 25.0, units="$/day")]
        g, _ = self.groups(recs)
        f = vf.flag_utility(1, g[1])
        self.assertEqual([(x["label"], x["signature"]) for x in f], [("x", "per day")])

    def test_utilities_are_separate(self):
        recs = [rate("a", 1, 0.07), rate("b", 1, 0.08), rate("c", 1, 0.075),
                rate("d", 2, 0.70), rate("e", 2, 0.71), rate("f", 2, 0.72), rate("g", 2, 0.69)]
        g, _ = self.groups(recs)
        self.assertEqual(vf.flag_utility(1, g[1]) + vf.flag_utility(2, g[2]), [])

    def test_non_residential_and_missing_id_skipped(self):
        recs = [rate("a", 1, 0.1, sector="Commercial"), rate("b", None, 0.1), rate("c", 1, 0.1)]
        g, seen = self.groups(recs)
        self.assertEqual(seen, 3)
        self.assertEqual([r["label"] for r in g[1]], ["c"])
        self.assertEqual(len(g), 1)

    def test_unapproved_records_are_checked(self):
        recs = [rate("a", 1, 0.07), rate("b", 1, 0.08), rate("c", 1, 0.075), rate("d", 1, 0.70, approved=False)]
        g, _ = self.groups(recs)
        f = vf.flag_utility(1, g[1])
        self.assertEqual(len(f), 1)
        self.assertFalse(f[0]["approved"])


class Summary(unittest.TestCase):
    def test_counts_bins_and_created(self):
        old, new = oid(1402958546, 1), oid(1700000000, 2)
        recs = [rate(oid(1402958546, i + 10), 1, 0.07 + 0.001 * i) for i in range(4)]
        recs += [rate(old, 1, 0.75), rate(new, 1, 0.30)]
        g, seen = vf.residential(recs)
        flags = vf.flag_utility(1, g[1])
        s = vf.summarize(g, flags, seen, "x.json")
        self.assertEqual(s["records"], 6)
        self.assertEqual(s["checked"]["energy"], 6)
        self.assertEqual(s["flags"], {"ENERGY_HIGH": 2})
        self.assertEqual(s["energy_high_ratio_bins"]["7-14"], 1)
        self.assertEqual(s["energy_high_ratio_bins"]["4-7"], 1)
        self.assertEqual(s["energy_high_by_created"]["before 2015"]["energy_high"], 1)
        self.assertEqual(s["energy_high_by_created"]["2020+"]["checked"], 1)
        self.assertEqual(s["fixed_units"]["checked"], 6)

    def test_sample_is_reproducible(self):
        flags = [{"kind": "ENERGY_HIGH", "label": "%02d" % i} for i in range(30)]
        a = [f["label"] for f in vf.sample(flags)]
        b = [f["label"] for f in vf.sample(list(reversed(flags)))]
        self.assertEqual(a, b)
        self.assertEqual(len(a), vf.SAMPLE_SIZE)


class EndToEnd(unittest.TestCase):
    def test_main_writes_outputs(self):
        recs = [rate(oid(1402958546, i), 7, 0.07 + 0.001 * i) for i in range(5)] + [rate(oid(1402958546, 99), 7, 0.7)]
        with tempfile.TemporaryDirectory() as d:
            data, out = os.path.join(d, "data"), os.path.join(d, "out")
            os.makedirs(data)
            with open(os.path.join(data, "usurdb.json"), "w") as fh:
                json.dump(recs, fh)
            self.assertEqual(vf.main(["--data-dir", data, "--out-dir", out]), 0)
            with open(os.path.join(out, "value_flags.json")) as fh:
                s = json.load(fh)
            self.assertEqual(s["flags"], {"ENERGY_HIGH": 1})
            self.assertEqual(len(s["sample"]), 1)
            with open(os.path.join(out, "value_flags.csv")) as fh:
                self.assertEqual(len(fh.read().strip().splitlines()), 2)
            with open(os.path.join(out, "value_flags.md")) as fh:
                self.assertIn("x10", fh.read())


if __name__ == "__main__":
    unittest.main()
