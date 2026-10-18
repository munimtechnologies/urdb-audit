"""hand_sources: fetch the source documents behind sampled URDB records, for scoring a hand check.

MV2 of Munim, Inc. Made with AI agents. Apache-2.0.

For the value check's hand check (urdb-audit docs/values-preregistration.md, H1): each sampled record names a
source (a tariff PDF or rate page). Many have since moved, so each source is tried directly and as a Wayback
Machine copy from the record's period. Every document fetched is saved with its URL, HTTP status, size and
sha256; its text (pypdf for PDFs, tags stripped for HTML) is written out, together with every passage that
contains one of the record's search strings (the URDB value in its $ and cent forms, the rate's name). Nothing
is interpreted here; the passages are read and scored by hand.

    python hand_sources.py --data-dir=/data --out-dir=/out
"""

__version__ = "0.1.0"

import argparse
import hashlib
import html
import json
import os
import re
import sys
import urllib.request

UA = "MV2 of Munim, Inc. mv2@munimtech.com"
WAYBACK = "https://web.archive.org/web/%sid_/%s"


def wb(stamp, url):
    """Raw Wayback copy closest to `stamp` (YYYY or YYYYMMDD)."""
    return WAYBACK % (stamp, url)


CECOOP = "http://docs.cecoop.com/tariffis/Tariff%20Sheet%20-%20Rate%2079.pdf"
TCEC = "http://tcec.coopwebbuilder.com/sites/tri-countyelectric.coopwebbuilder.com/files/br_rules_regulations.pdf"
FCGOV = "http://www.fcgov.com/utilities/residential/rates"
COSERV = "https://www.coserv.com/service/residential/residential-rates/"
METED = ("https://www.firstenergycorp.com/content/dam/customer/Customer%20Choice/Files/PA/tariffs/"
         "Met-Ed-Complete-Tariff-51-with-Supp-54.pdf")
UEC_PDF = "https://www.umatillaelectric.com/wp-content/uploads/Complete-PDF-of-all-rate-schedules-2018.pdf"
UEC_PAGE = "https://www.umatillaelectric.com/my-account/rates/"
SCE_LIB = ("https://library.sce.com/content/dam/sce-doclib/public/regulatory/tariff/electric/schedules/"
           "residential-rates/ELECTRIC_SCHEDULES_TOU-D.pdf")
SCE_SP = ("https://edisonintl.sharepoint.com/teams/Public/TM2/Shared%20Documents/Public/Regulatory/"
          "Tariff-SCE%20Tariff%20Books/Electric/Schedules/Residential%20Rates/ELECTRIC_SCHEDULES_TOU-D.pdf")
PGE = ("https://assets.ctfassets.net/416ywc1laqmd/6RgTNk5RU1bldl0LdPpIY9/104467a5a5464eb2e13ce4b330066d4d/"
       "Sched_007.pdf")
SCE_NEEDLES = ["CPP", "Event Energy", "Critical Peak", "1.4115", "1.18637", "1.37764", "1.55403", "1.36376",
               "1.42427", "0.26018", "0.37522"]

# The ten records sampled by value_flags 0.1.0 (seed 20261017), in the order of its sample.
SOURCES = [
    {"label": "539fb469ec4f024bc1dbe953", "utility": "Clark Electric Coop", "rate": "Rate Code 79",
     "urls": [wb("2008", CECOOP), wb("2012", CECOOP), wb("2014", CECOOP)],
     "needles": [".925", "9.25", ".0925", "92.5", "Rate 79", "per kWh"]},
    {"label": "539f6a63ec4f024411ec8f0f", "utility": "Tri-County Electric Coop (OK)", "rate": "Residential SPS",
     "urls": [wb("2014", TCEC), wb("2015", TCEC), TCEC],
     "needles": [".728", "7.28", ".0728", "72.8", "Single-Phase", "Single Phase", "per kWh"]},
    {"label": "566885545457a3aa10b1cdd4", "utility": "City of Fort Collins", "rate": "Residential (Schedule R)",
     "urls": [wb("20150601", FCGOV), wb("20160101", FCGOV)],
     "needles": [".83", "8.3", ".083", "0.0872", "8.72", "kWh"]},
    {"label": "539f71a3ec4f024411ece829", "utility": "City of Brewster, MN", "rate": "Rural",
     "urls": [], "needles": []},  # URDB gives only "ISU Archives" as its source: nothing to fetch
    {"label": "66a4067df593cbf4c40cf3c2", "utility": "Denton County Elec Coop (CoServ)", "rate": "Summer Savings",
     "urls": [wb("20240815", COSERV), wb("20241101", COSERV), wb("20250115", COSERV)],
     "needles": ["PCRF", "SCRF", "Power Cost", "0.49", ".049", "Summer Savings"]},
    {"label": "539f6dadec4f024411ecb935", "utility": "Metropolitan Edison (PA)", "rate": "Residential TOU (RT)",
     "urls": [wb("2014", METED), METED],
     "needles": ["6.147", "1.387", "61.47", "Time-of-Day", "Time-of-Use", "Rate RT"]},
    {"label": "5b6cb5e35457a37143571c6d", "utility": "Umatilla Electric Coop", "rate": "Seasonal - Occasional Use",
     "urls": [wb("2018", UEC_PDF), wb("2019", UEC_PDF), wb("20180601", UEC_PAGE)],
     "needles": ["9.55", ".0955", "955", "Occasional", "Seasonal"]},
    {"label": "66d0b7349a60806216040740", "utility": "Southern California Edison", "rate": "TOU-D-PRIME-CPP",
     "urls": [wb("20240801", SCE_LIB), wb("20240801", SCE_SP), SCE_LIB],
     "needles": SCE_NEEDLES + ["PRIME"]},
    {"label": "6619ad0f37e2699412070e91", "utility": "Portland General Electric", "rate": "Schedule 7",
     "urls": [PGE, wb("20220601", PGE), wb("2023", PGE)],
     "needles": ["7.522", "14.173", "0.07522", "Distribution Charge", "per kWh"]},
    {"label": "66d0b3138f7ae1a1ba001ff8", "utility": "Southern California Edison", "rate": "TOU-D-5-8PM-CPP",
     "urls": [wb("20240801", SCE_LIB), wb("20240801", SCE_SP), SCE_LIB],
     "needles": SCE_NEEDLES + ["5-8"]},
]


def html_text(body):
    """Visible text of an HTML page, one block per line."""
    s = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", body)
    s = re.sub(r"(?i)<br\s*/?>|</(p|div|tr|li|h[1-6]|table)>", "\n", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = html.unescape(s)
    lines = (re.sub(r"[ \t\r\f\v]+", " ", ln).strip() for ln in s.split("\n"))
    return "\n".join(ln for ln in lines if ln)


def passages(text, needles, width=250, per_needle=6):
    """Up to `per_needle` passages around each needle, as (needle, passage) pairs."""
    out = []
    for n in needles:
        start = 0
        for _ in range(per_needle):
            i = text.find(n, start)
            if i < 0:
                break
            a, b = max(0, i - width), min(len(text), i + len(n) + width)
            out.append((n, re.sub(r"\s+", " ", text[a:b]).strip()))
            start = i + len(n)
    return out


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.geturl(), r.headers.get("Content-Type", ""), r.read()


def to_text(body, ctype):
    if body[:4] == b"%PDF":
        from io import BytesIO
        from pypdf import PdfReader  # imported here so the tests need only the standard library
        pages = PdfReader(BytesIO(body)).pages
        return "\n".join("\n===== page %d =====\n%s" % (i + 1, p.extract_text() or "") for i, p in enumerate(pages))
    return html_text(body.decode("utf-8", "replace"))


def run(sources, data_dir, out_dir, fetcher=fetch):
    os.makedirs(os.path.join(out_dir, "text"), exist_ok=True)
    os.makedirs(data_dir, exist_ok=True)
    report = {"tool": "hand_sources " + __version__, "records": []}
    md = ["# Sources behind the ten sampled URDB records (hand_sources %s)" % __version__, "",
          "Each URL was tried in order; every attempt is listed. Passages are copied from the document text as "
          "extracted, unedited. Nothing here is a verdict.", ""]
    for src in sources:
        rec = {"label": src["label"], "utility": src["utility"], "rate": src["rate"], "attempts": []}
        md += ["## %s: %s, %s" % (src["label"], src["utility"], src["rate"]), "",
               "URDB page: https://apps.openei.org/USURDB/rate/view/%s" % src["label"], ""]
        if not src["urls"]:
            md += ["No source URL in URDB: nothing fetched.", ""]
        for k, url in enumerate(src["urls"]):
            att = {"url": url}
            try:
                status, final, ctype, body = fetcher(url)
            except Exception as e:  # one dead link must not stop the rest
                att["error"] = repr(e)[:300]
                rec["attempts"].append(att)
                md.append("- %s: ERROR %s" % (url, att["error"]))
                continue
            att.update(status=status, final_url=final, content_type=ctype, bytes=len(body),
                       sha256=hashlib.sha256(body).hexdigest())
            name = "%s-%d" % (src["label"], k + 1)
            with open(os.path.join(data_dir, name + (".pdf" if body[:4] == b"%PDF" else ".html")), "wb") as fh:
                fh.write(body)
            try:
                text = to_text(body, ctype)
            except Exception as e:
                att["text_error"] = repr(e)[:300]
                text = ""
            with open(os.path.join(out_dir, "text", name + ".txt"), "w", encoding="utf-8") as fh:
                fh.write(text)
            hits = passages(text, src["needles"])
            att.update(text_chars=len(text), passages=len(hits))
            rec["attempts"].append(att)
            md.append("- %s: HTTP %s, %s, %d bytes, final %s, sha256 %s, %d text chars, %d passages"
                      % (url, status, ctype or "?", len(body), final, att["sha256"][:16], len(text), len(hits)))
            for n, p in hits:
                md.append("    - [%s] %s" % (n, p))
        md.append("")
        report["records"].append(rec)
    with open(os.path.join(out_dir, "sources.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md) + "\n")
    with open(os.path.join(out_dir, "sources.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=1)
    return report


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    a = ap.parse_args(argv)
    report = run(SOURCES, a.data_dir, a.out_dir)
    for rec in report["records"]:
        ok = [t for t in rec["attempts"] if "status" in t]
        print("%s %s: %d of %d fetched, %d passages" % (rec["label"], rec["utility"], len(ok), len(rec["attempts"]),
                                                     sum(t.get("passages", 0) for t in ok)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
