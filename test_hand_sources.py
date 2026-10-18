"""Tests for hand_sources (standard library only; no network). MV2 of Munim, Inc. Apache-2.0."""

import json
import os
import tempfile
import unittest
import urllib.error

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

    def test_round_two_keeps_every_round_one_url(self):
        # The second round only adds candidate URLs; the first round's are still tried.
        first = {
            "539fb469ec4f024bc1dbe953": [hs.wb("2008", hs.CECOOP), hs.wb("2012", hs.CECOOP), hs.wb("2014", hs.CECOOP)],
            "66a4067df593cbf4c40cf3c2": [hs.wb("20240815", hs.COSERV), hs.wb("20241101", hs.COSERV),
                                         hs.wb("20250115", hs.COSERV)],
            "6619ad0f37e2699412070e91": [hs.PGE, hs.wb("20220601", hs.PGE), hs.wb("2023", hs.PGE)],
        }
        by_label = {s["label"]: s["urls"] for s in hs.SOURCES}
        for label, urls in first.items():
            for u in urls:
                self.assertIn(u, by_label[label])


class PdfTruncated(unittest.TestCase):
    def test_marker_and_non_pdf(self):
        self.assertTrue(hs.pdf_truncated(b"%PDF-1.4 cut off here"))
        self.assertFalse(hs.pdf_truncated(b"%PDF-1.4 ... %%EOF\n"))
        self.assertFalse(hs.pdf_truncated(b"<html>no marker</html>"))


class Fetch(unittest.TestCase):
    def test_refused_then_ok_with_pauses(self):
        calls, slept = [], []

        def opener(url):
            calls.append(url)
            if len(calls) < 3:
                raise ConnectionRefusedError(111, "Connection refused")
            return 200, url, "text/html", b"<p>ok</p>"

        r = hs.fetch("http://x", opener=opener, sleep=slept.append, pauses=(1, 2))
        self.assertEqual(r[0], 200)
        self.assertEqual(len(calls), 3)
        self.assertEqual(slept, [1, 2])

    def test_503_retried_404_not(self):
        n = [0]

        def busy(url):
            n[0] += 1
            raise urllib.error.HTTPError(url, 503, "busy", {}, None)

        with self.assertRaises(urllib.error.HTTPError):
            hs.fetch("http://x", opener=busy, sleep=lambda s: None, pauses=(1,))
        self.assertEqual(n[0], 2)

        n[0] = 0

        def missing(url):
            n[0] += 1
            raise urllib.error.HTTPError(url, 404, "nf", {}, None)

        with self.assertRaises(urllib.error.HTTPError):
            hs.fetch("http://x", opener=missing, sleep=lambda s: None, pauses=(1,))
        self.assertEqual(n[0], 1)

    def test_truncated_pdf_refetched_then_returned(self):
        n = [0]

        def opener(url):
            n[0] += 1
            return 200, url, "application/pdf", b"%PDF-1.4 no end marker"

        r = hs.fetch("http://x", opener=opener, sleep=lambda s: None, pauses=(1,))
        self.assertEqual(n[0], 2)
        self.assertEqual(r[0], 200)
        self.assertTrue(hs.pdf_truncated(r[3]))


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
            self.assertFalse(att[1]["truncated"])
            self.assertEqual(rep["records"][1]["attempts"], [])
            with open(os.path.join(d, "out", "sources.md"), encoding="utf-8") as fh:
                md = fh.read()
            self.assertIn("ERROR", md)
            self.assertIn("No source URL in URDB", md)
            self.assertIn("[.083]", md)
            self.assertNotIn("TRUNCATED", md)
            self.assertTrue(os.path.exists(os.path.join(d, "out", "text", "L1-2.txt")))
            self.assertTrue(os.path.exists(os.path.join(d, "data", "L1-2.html")))
            with open(os.path.join(d, "out", "sources.json"), encoding="utf-8") as fh:
                json.load(fh)

    def test_truncated_pdf_is_marked_and_pause_is_used(self):
        slept = []

        def fake(url):
            return 200, url, "application/pdf", b"%PDF-1.4 cut"

        srcs = [{"label": "L3", "utility": "U", "rate": "R", "urls": ["http://a/1.pdf", "http://a/2.pdf"],
                 "needles": ["x"]}]
        with tempfile.TemporaryDirectory() as d:
            rep = hs.run(srcs, os.path.join(d, "data"), os.path.join(d, "out"), fetcher=fake, pause=5,
                         sleep=slept.append)
            att = rep["records"][0]["attempts"]
            self.assertTrue(att[0]["truncated"])
            self.assertIn("text_error", att[0])  # pypdf is absent or cannot read it; either way it is recorded
            self.assertEqual(slept, [5])
            with open(os.path.join(d, "out", "sources.md"), encoding="utf-8") as fh:
                self.assertIn("TRUNCATED PDF", fh.read())


if __name__ == "__main__":
    unittest.main()
