# Copyright 2026 Munim, Inc. (MV2). Licensed under the Apache License, Version 2.0.
"""Tests for bulk_csv.py (synthetic data only; no network)."""
import collections
import gzip
import io
import json
import os
import tempfile
import unittest

import bulk_csv as bc


class NormFlag(unittest.TestCase):
    def test_values(self):
        self.assertIs(bc.norm_flag("true"), True)
        self.assertIs(bc.norm_flag("FALSE"), False)
        self.assertIs(bc.norm_flag("1"), True)
        self.assertIs(bc.norm_flag("0"), False)
        self.assertIs(bc.norm_flag(True), True)
        self.assertIsNone(bc.norm_flag(""))
        self.assertIsNone(bc.norm_flag(None))
        self.assertIsNone(bc.norm_flag("maybe"))


class FindCol(unittest.TestCase):
    def test_exact_then_contains(self):
        self.assertEqual(bc.find_col(["Label", "name", "approved"], "label"), 0)
        self.assertEqual(bc.find_col(["ratelabel", "name", "is_approved"], "approved"), 2)
        self.assertIsNone(bc.find_col(["a", "b"], "approved"))


class ReadCsv(unittest.TestCase):
    def test_counts_and_bad_rows(self):
        text = 'label,name,approved,description\n' \
               'a1,"Rate, one",true,"multi\nline"\n' \
               'a2,Rate two,false,x\n' \
               'a3,Rate three,,x\n' \
               'a4,short\n'
        header, labels, raw, bad, rows = bc.read_csv(io.StringIO(text, newline=""))
        self.assertEqual(header, ["label", "name", "approved", "description"])
        self.assertEqual(rows, 4)
        self.assertEqual(bad, 1)
        self.assertEqual(labels["a1"], True)
        self.assertEqual(labels["a2"], False)
        self.assertIsNone(labels["a3"])
        self.assertNotIn("a4", labels)
        self.assertEqual(raw["true"], 1)
        self.assertEqual(raw["false"], 1)


class ReadJson(unittest.TestCase):
    def test_oid_and_flag(self):
        try:
            import ijson  # noqa: F401
        except ImportError:
            self.skipTest("ijson not installed")
        recs = [{"_id": {"$oid": "a1"}, "approved": True}, {"_id": {"$oid": "a2"}, "approved": False},
                {"label": "a3"}]
        out = bc.read_json(io.BytesIO(json.dumps(recs).encode()))
        self.assertEqual(out, {"a1": True, "a2": False, "a3": None})


class Compare(unittest.TestCase):
    def test_sets(self):
        c = {"a1": True, "a2": False, "a3": False, "c9": True}
        j = {"a1": True, "a2": False, "a3": True, "j9": False}
        r = bc.compare(c, j)
        self.assertEqual(r["csv_rows"], 4)
        self.assertEqual(r["json_records"], 4)
        self.assertEqual(r["only_in_csv"], 1)
        self.assertEqual(r["only_in_json"], 1)
        self.assertEqual(r["in_both"], 3)
        self.assertEqual(r["disagree_on_approved"], 1)
        self.assertEqual(r["disagree_sample"], ["a3"])
        self.assertEqual(r["false_in_both"], 1)
        self.assertEqual(r["csv_approved"]["False"], 2)

    def test_crosstab_without_csv_flag(self):
        # The real CSV has no approved column: every CSV flag is None.
        c = {"a1": None, "a2": None, "a3": None}
        j = {"a1": True, "a2": True, "a3": False, "j8": False, "j9": None, "j7": True}
        r = bc.compare(c, j)
        self.assertEqual(r["in_both_json_approved"], collections.Counter({"True": 2, "False": 1}))
        self.assertEqual(r["only_in_json_json_approved"], collections.Counter({"False": 1, "None": 1, "True": 1}))
        self.assertEqual(r["in_both_json_not_true_sample"], ["a3"])
        self.assertEqual(r["only_in_json_true_sample"], ["j7"])


class EndToEnd(unittest.TestCase):
    def test_main_on_gz_files(self):
        try:
            import ijson  # noqa: F401
        except ImportError:
            self.skipTest("ijson not installed")
        with tempfile.TemporaryDirectory() as d:
            data, out = os.path.join(d, "data"), os.path.join(d, "out")
            os.makedirs(data)
            with gzip.open(os.path.join(data, "usurdb.csv.gz"), "wt", encoding="utf-8", newline="") as fh:
                fh.write("label,utility,approved\nx1,U,true\nx2,U,false\n")
            with gzip.open(os.path.join(data, "usurdb.json.gz"), "wt", encoding="utf-8") as fh:
                json.dump([{"_id": {"$oid": "x1"}, "approved": True}, {"_id": {"$oid": "x2"}, "approved": False},
                           {"_id": {"$oid": "x3"}, "approved": False}], fh)
            self.assertEqual(bc.main(["--data-dir", data, "--out-dir", out, "--fetch-note", "in the same job"]), 0)
            with open(os.path.join(out, "bulk_csv.json")) as fh:
                r = json.load(fh)
            self.assertEqual(r["csv_rows"], 2)
            self.assertEqual(r["false_in_both"], 1)
            self.assertEqual(r["csv_fetched"], "already on the data volume")
            self.assertEqual(r["only_in_json_json_approved"], {"False": 1})
            md = open(os.path.join(out, "bulk_csv.md"), encoding="utf-8").read()
            self.assertIn("| CSV | 2 | 1 | 1 | 0 |", md)
            self.assertIn("| only in JSON | 0 | 1 | 0 |", md)
            self.assertIn("fetched in the same job.", md)


if __name__ == "__main__":
    unittest.main()
