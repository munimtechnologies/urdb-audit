"""urdb_audit 0.1.2: the report counts every rate record, not only approved ones.

MV2 of Munim, Inc. Made with AI agents. Apache-2.0.
"""

import unittest

import urdb_audit as ua

OCT_2026 = ua.to_epoch("2026-10-16")


class Wording(unittest.TestCase):
    def test_report_says_rate_records(self):
        rows = [ua.rate_row({"label": "aaa111", "utility": "Test Power", "eiaid": 1,
                             "sector": "Residential", "approved": approved}, OCT_2026)
                for approved in (True, False)]
        md = ua.render_markdown(ua.summarize(rows, OCT_2026, "test"))
        self.assertIn("Records: 2 rate records (approved or not), 2 current", md)
        self.assertNotIn("approved rates", md)
        self.assertNotIn("approved rate ", ua.__doc__)

    def test_version(self):
        self.assertEqual(ua.__version__, "0.1.2")


if __name__ == "__main__":
    unittest.main()
