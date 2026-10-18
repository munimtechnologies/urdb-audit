"""Tests for hand_sources (standard library only; no network). MV2 of Munim, Inc. Apache-2.0."""

import json
import os
import tempfile
import unittest

import hand_sources as hs


class HtmlText(unittest.TestCase):
    def test_strips_tags_scripts_and_entities(self):
        t = hs.html_text("<html><script>var x=1;</script><p>Energy&nbsp;charge</p><td>$0.0830 per kWh</td></html>")
        self.assertIn("Energy\xa0charge", t)
        self.assertIn("$0.0830 per kWh", t)
        self.assertNotIn("var x", t)

    def test_block_tags_become_lines(self):
        self.assertEqual(hs.html_text("<p>a</p><p>b</p>").split("\n"), ["a", "b"])


class Passages(unittest.TestCase):
    def test_context_and_limit(self):
        text = "x" * 300 + "7.522 cents" + "y" * 300
        hits = hs.passages(text, ["7.522"], width=10)
        self.assertEqual(hits, [("7.522", "xxxxxxxxxx7.522 centsyyyy")])

    def test_per_needle_cap_and_missing(self):
        hits = hs.passages("a .925 b .925 c .925", [".925", "nothere"], width=1, per_needle=2)
        self.assertEqual(len(hits), 2)

    def test_whitespace_collapsed(self):
        self.assertEqual(hs.passages("PCRF\n\n 0.01", ["PCRF"], width=10), [("PCRF", "PCRF 0.01")])


class Wayback(unittest.TestCase):
    def test_raw_url(self):
        self.assertEqual(hs.wb("2014", "http://a/b.pdf"), "https://web.archive.org/web/2014id_/http://a/b.pdf")


class Sample(unittest.TestCase):
    def test_ten_sampled_labels_in_order(self):
        self.assertEqual([s["label"] for s in hs.SOURCES], [
            "539fb469ec4f024bc1dbe953", "539f6a63ec4f024411ec8f0f", "566885545457a3aa10b1cdd4",
            "539f71a3ec4f024411ece829", "66a4067df593cbf4c40cf3c2", "539f6dadec4f024411ecb935",
            "5b6cb5e35457a37143571c6d", "66d0b7349a60806216040740", "6619ad0f37e2699412070e91",
            "66d0b3138f7ae1a1ba001ff8"])


class Run(unittest.TestCase):
    def test_failures_are_recorded_and_html_is_searched(self):
        def fake(url):
            if "dead" in url:
                raise OSError("404")
            return 200, url, "text/html", b"<p>Residential: $0.0830 per kWh</p>"

        srcs = [{"label": "L1", "utility": "U", "rate": "R", "urls": ["http://dead/x", "http://ok/y"],
                 "needles": ["per kWh", ".083"]},
                {"label": "L2", "utility": "U2", "rate": "R2", "urls": [], "needles": []}]
        with tempfile.TemporaryDirectory() as d:
            rep = hs.run(srcs, os.path.join(d, "data"), os.path.join(d, "out"), fetcher=fake)
            att = rep["records"][0]["attempts"]
            self.assertIn("error", att[0])
            self.assertEqual(att[1]["status"], 200)
            self.assertEqual(att[1]["passages"], 2)
            self.assertEqual(rep["records"][1]["attempts"], [])
            with open(os.path.join(d, "out", "sources.md"), encoding="utf-8") as fh:
                md = fh.read()
            self.assertIn("ERROR", md)
            self.assertIn("No source URL in URDB", md)
            self.assertIn("[.083]", md)
            self.assertTrue(os.path.exists(os.path.join(d, "out", "text", "L1-2.txt")))
            self.assertTrue(os.path.exists(os.path.join(d, "data", "L1-2.html")))
            with open(os.path.join(d, "out", "sources.json"), encoding="utf-8") as fh:
                json.load(fh)


if __name__ == "__main__":
    unittest.main()
