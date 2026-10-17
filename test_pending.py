"""Tests for pending.py (standard library only). MV2 of Munim, Inc. Made with AI agents. Apache-2.0."""

import csv
import gzip
import json
import os
import tempfile
import unittest

import pending as pe
import urdb_audit as ua

AS_OF = ua.to_epoch("2026-10-16")


def bulk(eia, sector="Residential", start=None, end=None, revs=(), label="r1", approved=True, utility=None,
         name="Res"):
    rec = {"_id": {"$oid": label}, "approved": approved, "eiaId": eia, "sector": sector,
           "utilityName": utility or "U%s" % eia, "rateName": name,
           "revisions": [{"date": {"$date": d}, "userid": "3640"} for d in revs]}
    if start:
        rec["effectiveDate"] = {"$date": start}
    if end:
        rec["endDate"] = {"$date": end}
    return rec


RECORDS = [
    # 100: listed, approved 2022, pending 2025 -> crosses 2025
    bulk(100, start="2022-01-01T00:00:00Z", revs=["2022-02-01T00:00:00Z"], label="a"),
    bulk(100, start="2025-07-01T00:00:00Z", revs=["2026-01-20T00:00:00Z"], label="b", approved=False),
    # 200: unlisted, approved 2026, pending 2019 (older: no change)
    bulk(200, start="2026-01-01T00:00:00Z", label="c"),
    bulk(200, start="2019-01-01T00:00:00Z", end="2018-12-31T00:00:00Z", label="d", approved=False),
    # 300: pending only, no approved rate
    bulk(300, start="2024-03-01T00:00:00Z", revs=["2024-04-01T00:00:00Z"], label="e", approved=False),
    # Progress records under 5416 move to 3046 in the sensitivity
    bulk(5416, start="2026-01-01T00:00:00Z", label="f", utility="Progress Energy Carolinas Inc"),
    bulk(5416, start="2020-01-01T00:00:00Z", label="g", utility="Duke Energy Carolinas, LLC"),
    # successor: 12390 -> 66101 when the name matches
    bulk(12390, start="2025-08-01T00:00:00Z", label="h", utility="Metropolitan Edison Co (Pennsylvania)"),
    # a commercial unapproved record that repeats an approved one
    bulk(100, sector="Commercial", start="2025-01-01T00:00:00Z", label="i", name="GS"),
    bulk(100, sector="Commercial", start="2025-01-01T00:00:00Z", label="j", name=" gs ", approved=False),
]

UTILS = [
    {"eiaid": 100, "name": "Hundred", "in_scope": 1, "customers": 1000.0, "listed": 1, "urdb_rates": 1,
     "newest_start": "2022-01-01"},
    {"eiaid": 200, "name": "Two Hundred", "in_scope": 1, "customers": 500.0, "listed": 0, "urdb_rates": 1,
     "newest_start": "2026-01-01"},
    {"eiaid": 300, "name": "Three Hundred", "in_scope": 1, "customers": 250.0, "listed": 0, "urdb_rates": 0,
     "newest_start": ""},
    {"eiaid": 3046, "name": "Duke Energy Progress", "in_scope": 1, "customers": 2000.0, "listed": 1, "urdb_rates": 0,
     "newest_start": ""},
    {"eiaid": 5416, "name": "Duke Energy Carolinas", "in_scope": 1, "customers": 250.0, "listed": 1, "urdb_rates": 2,
     "newest_start": "2026-01-01"},
    {"eiaid": 66101, "name": "FirstEnergy PA", "in_scope": 1, "customers": 1000.0, "listed": 1, "urdb_rates": 1,
     "newest_start": "2025-08-01"},
    {"eiaid": 900, "name": "Marketer", "in_scope": 0, "customers": 9999.0, "listed": 0, "urdb_rates": 0,
     "newest_start": ""},
]


def write_utils(path, rows=UTILS):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


class ScanTests(unittest.TestCase):
    def setUp(self):
        self.t, self.util, self.alt, self.uk, self.ak = pe.scan(RECORDS, AS_OF)

    def test_totals(self):
        self.assertEqual(self.t["records"], 10)
        self.assertEqual(self.t["unapproved"], 4)
        self.assertEqual(self.t["unapproved_by_sector"], {"Residential": 3, "Commercial": 1})
        self.assertEqual(self.t["unapproved_end_before_start"], 1)
        self.assertEqual(self.t["unapproved_no_revision"], 2)
        self.assertEqual(dict(self.t["unapproved_revision_year"]), {"2026": 1, "2024": 1})
        self.assertEqual(self.t["progress_moved"], 1)

    def test_util(self):
        u = self.util[100]
        self.assertEqual((u["approved_n"], u["pending_n"]), (1, 1))
        self.assertEqual(ua.iso_date(u["approved_start"]), "2022-01-01")
        self.assertEqual(ua.iso_date(u["pending_start"]), "2025-07-01")
        self.assertEqual(ua.iso_date(u["pending_revision"]), "2026-01-20")
        self.assertNotIn(12390, self.util)
        self.assertEqual(ua.iso_date(self.util[66101]["approved_start"]), "2025-08-01")
        self.assertEqual(self.util[5416]["approved_n"], 2)
        self.assertNotIn(3046, self.util)
        self.assertEqual(self.alt[5416]["approved_n"], 1)
        self.assertEqual(ua.iso_date(self.alt[3046]["approved_start"]), "2026-01-01")

    def test_newest(self):
        self.assertEqual(pe.newest(None, "approved"), (False, None))
        has, start = pe.newest(self.util[300], "approved")
        self.assertFalse(has)
        has, start = pe.newest(self.util[300], "with_pending")
        self.assertTrue(has)
        self.assertEqual(ua.iso_date(start), "2024-03-01")

    def test_base_id(self):
        self.assertEqual(pe.base_id(12390, "Metropolitan Edison Co (Pennsylvania)"), 66101)
        self.assertEqual(pe.base_id(12390, "Somebody Else"), 12390)
        self.assertEqual(pe.base_id(7, "x"), 7)

    def test_backlog(self):
        b = pe.backlog(self.t, AS_OF, self.uk, self.ak)
        self.assertEqual(b["repeat_an_approved_record"], 1)
        self.assertEqual(b["revised_last_365_days"], 1)
        self.assertEqual(b["by_start_year"], {"2019": 1, "2024": 1, "2025": 2})


class SummaryTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.mkdtemp()
        self.path = os.path.join(d, "utilities.csv")
        write_utils(self.path)
        self.rows = pe.load_utilities(self.path)
        _, self.util, self.alt, _, _ = pe.scan(RECORDS, AS_OF)

    def test_load(self):
        self.assertEqual([r["eiaid"] for r in self.rows], [100, 200, 300, 3046, 5416, 66101])
        self.assertTrue(self.rows[0]["listed"])
        self.assertFalse(self.rows[1]["listed"])

    def test_csv_check(self):
        self.assertEqual(pe.check_against_csv(self.rows, self.util), [])
        bad = [dict(r, csv_newest_start="1999-01-01") if r["eiaid"] == 200 else r for r in self.rows]
        self.assertEqual(len(pe.check_against_csv(bad, self.util)), 1)

    def test_scenarios(self):
        f, changed = pe.summarize(self.rows, self.util, self.alt)
        total = 1000 + 500 + 250 + 2000 + 250 + 1000.0
        # approved: 200 (2026), 5416 (2026), 66101 (2025) are recent
        self.assertAlmostEqual(f["approved"]["all"]["recent_share"], 1750 / total)
        # with pending: 100 joins
        self.assertAlmostEqual(f["with_pending"]["all"]["recent_share"], 2750 / total)
        # with Progress moved: 3046 joins; 5416 keeps only its 2020 rate in this fixture
        self.assertAlmostEqual(f["with_pending_and_progress"]["all"]["recent_share"], 4500 / total)
        self.assertAlmostEqual(f["with_pending_and_progress"]["listed"]["recent_share"], 4000 / 4250.0)
        # old-or-none: 100 (2022), 300 (none), 3046 (none) under approved
        self.assertAlmostEqual(f["approved"]["all"]["old_share"], 3250 / total)
        self.assertEqual([c["eiaid"] for c in changed], [100, 300])
        self.assertEqual([c["crosses_2025"] for c in changed], [1, 0])

    def test_main(self):
        d = tempfile.mkdtemp()
        data = os.path.join(d, "data")
        os.makedirs(data)
        with gzip.open(os.path.join(data, "usurdb.json.gz"), "wt", encoding="utf-8") as fh:
            json.dump(RECORDS, fh)
        out = os.path.join(d, "out")
        rc = pe.main(["--data-dir", data, "--utilities", self.path, "--out-dir", out, "--as-of", "2026-10-16"])
        self.assertEqual(rc, 0)
        s = json.load(open(os.path.join(out, "pending.json"), encoding="utf-8"))
        self.assertEqual(s["backlog"]["unapproved"], 4)
        self.assertEqual(s["rows"], 6)
        md = open(os.path.join(out, "pending.md"), encoding="utf-8").read()
        self.assertIn("| with_pending |", md)
        self.assertIn("| 100 | Hundred |", md)


if __name__ == "__main__":
    unittest.main()
