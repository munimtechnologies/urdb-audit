"""urdb-pending: how much of URDB's freshness gap is waiting in its review queue?

MV2 of Munim, Inc. Made with AI agents. Apache-2.0.

freshness.py (urdb-audit 0.2.0) counts approved URDB rates only. Its run on the
2026-10-16 bulk file found that 10 of the 16 utilities on OpenEI's annual list
with no approved residential rate effective 2025 or later had newer residential
records with approved = false. This reads every record, approved or not, and
reports for the whole database:

  - the unapproved records by sector, by year of their newest revision (when
    they were entered or last edited) and by effective year, how many end
    before they start, and how many repeat an approved record (same utility
    number, rate name and effective date);
  - per utility with residential customers (freshness.py's utilities.csv), the
    newest residential effective date among unapproved records, and the
    customer-weighted freshness if those records were approved;
  - a sensitivity in which residential rates whose utility name starts with
    "Progress Energy Carolinas" and that carry EIA id 5416 (Duke Energy
    Carolinas) are counted under 3046 (Duke Energy Progress).

approved = false may also mean a draft or a rejected entry, so "if approved"
is an upper bound, not a forecast.

    python pending.py --data-dir=/data --utilities=utilities.csv --out-dir=/out --as-of=2026-10-16
"""

__version__ = "0.1.0"

import argparse
import collections
import csv
import json
import os
import sys

import freshness as fr
import urdb_audit as ua

# (utility-name prefix, EIA id the records carry, EIA id they are counted under in the sensitivity)
PROGRESS = ("progress energy carolinas", 5416, 3046)
CUT_YEAR = 2025
SCENARIOS = ("approved", "with_pending", "with_pending_and_progress")


def base_id(eid, name, successors=fr.SUCCESSORS):
    """The EIA id a record counts under: its successor's, when the URDB name matches."""
    if eid in successors and successors[eid][1] in name.lower():
        return successors[eid][0]
    return eid


def _newer(slot, key, t):
    if t is not None and (slot[key] is None or t > slot[key]):
        slot[key] = t


def scan(records, as_of, successors=fr.SUCCESSORS, progress=PROGRESS):
    """One pass over every URDB record.

    Returns (totals, util, alt, unapproved_keys, approved_keys). util and alt map an
    EIA id to its residential summary {"approved_n", "approved_start", "pending_n",
    "pending_start", "pending_revision"}; alt applies the Progress sensitivity.
    """
    hi = as_of + 86400
    t = {"records": 0, "unapproved": 0, "by_sector": collections.Counter(),
         "unapproved_by_sector": collections.Counter(), "unapproved_revision_year": collections.Counter(),
         "unapproved_start_year": collections.Counter(), "unapproved_end_before_start": 0,
         "unapproved_no_revision": 0, "unapproved_age_days": [], "progress_moved": 0}
    util, alt = {}, {}
    unapproved_keys, approved_keys = [], set()
    prefix, from_id, to_id = progress
    for raw in records:
        t["records"] += 1
        rec = ua.normalize({k: ua.unwrap(v) for k, v in raw.items()})
        approved = rec.get("approved") is not False
        sector = str(rec.get("sector") or "")
        name = str(rec.get("utility") or "")
        eid = fr.utility_number(rec.get("eiaid"))
        start = ua.to_epoch(rec.get("startdate"))
        end = ua.to_epoch(rec.get("enddate"))
        t["by_sector"][sector or "-"] += 1
        key = (eid, " ".join(str(rec.get("name") or "").lower().split()), ua.iso_date(start), sector)
        if approved:
            approved_keys.add(key)
        else:
            t["unapproved"] += 1
            t["unapproved_by_sector"][sector or "-"] += 1
            sy = fr.year_of(start)
            t["unapproved_start_year"][str(sy) if sy else "none"] += 1
            if start is not None and end is not None and end < start:
                t["unapproved_end_before_start"] += 1
            rev = fr.latest_time(rec.get("revisions"), fr.EARLIEST, hi)
            if rev is None:
                t["unapproved_no_revision"] += 1
            else:
                t["unapproved_revision_year"][str(fr.year_of(rev))] += 1
                t["unapproved_age_days"].append(int((as_of - rev) // 86400))
            unapproved_keys.append(key)
        if sector != "Residential" or eid is None:
            continue
        b = base_id(eid, name, successors)
        a = to_id if (eid == from_id and name.lower().startswith(prefix)) else b
        if a != b:
            t["progress_moved"] += 1
        for table, i in ((util, b), (alt, a)):
            u = table.setdefault(i, {"approved_n": 0, "approved_start": None, "pending_n": 0,
                                     "pending_start": None, "pending_revision": None})
            if approved:
                u["approved_n"] += 1
                _newer(u, "approved_start", start)
            else:
                u["pending_n"] += 1
                _newer(u, "pending_start", start)
                _newer(u, "pending_revision", fr.latest_time(rec.get("revisions"), fr.EARLIEST, hi))
    return t, util, alt, unapproved_keys, approved_keys


def newest(u, scenario):
    """(has a residential rate, newest effective epoch) for one utility under a scenario."""
    if u is None:
        return False, None
    if scenario == "approved":
        return u["approved_n"] > 0, u["approved_start"]
    return u["approved_n"] + u["pending_n"] > 0, fr.later(u["approved_start"], u["pending_start"])


def load_utilities(path):
    """In-scope rows of freshness.py's utilities.csv with residential customers."""
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            customers = float(r["customers"] or 0)
            if customers <= 0 or str(r.get("in_scope", "1")) in ("0", "False", "false"):
                continue
            rows.append({"eiaid": int(r["eiaid"]), "name": r["name"], "customers": customers,
                         "listed": str(r["listed"]) in ("1", "True", "true"),
                         "csv_newest_start": r["newest_start"], "csv_rates": int(r["urdb_rates"] or 0)})
    return rows


def summarize(rows, util, alt):
    """Customer-weighted freshness per scenario and group, and the utilities pending would change."""
    groups = {"all": rows, "listed": [r for r in rows if r["listed"]],
              "unlisted": [r for r in rows if not r["listed"]]}
    out = {}
    for sc in SCENARIOS:
        table = alt if sc == "with_pending_and_progress" else util
        out[sc] = {}
        for g, members in groups.items():
            total = sum(r["customers"] for r in members)
            recent = old = 0.0
            n_recent = 0
            for r in members:
                has, start = newest(table.get(r["eiaid"]), sc)
                b = fr.bucket(fr.year_of(start), has)
                if b in fr.RECENT:
                    recent += r["customers"]
                    n_recent += 1
                if b in fr.OLD:
                    old += r["customers"]
            out[sc][g] = {"utilities": len(members), "customers": total, "recent_utilities": n_recent,
                          "recent_customers": recent, "recent_share": recent / total if total else 0.0,
                          "old_share": old / total if total else 0.0}
    changed = []
    for r in rows:
        u = util.get(r["eiaid"])
        if not u or u["pending_start"] is None:
            continue
        if u["approved_start"] is None or u["pending_start"] > u["approved_start"]:
            changed.append({"eiaid": r["eiaid"], "name": r["name"], "customers": r["customers"],
                            "listed": int(r["listed"]), "approved_newest": ua.iso_date(u["approved_start"]),
                            "pending_newest": ua.iso_date(u["pending_start"]), "pending_records": u["pending_n"],
                            "pending_newest_revision": ua.iso_date(u["pending_revision"]),
                            "crosses_2025": int(fr.year_of(u["pending_start"]) >= CUT_YEAR and
                                                (u["approved_start"] is None or
                                                 fr.year_of(u["approved_start"]) < CUT_YEAR))})
    changed.sort(key=lambda c: -c["customers"])
    return out, changed


def check_against_csv(rows, util):
    """Approved-only newest effective date must match utilities.csv for every row (tests this code)."""
    bad = []
    for r in rows:
        has, start = newest(util.get(r["eiaid"]), "approved")
        got = ua.iso_date(start) if has else ""
        if got != r["csv_newest_start"]:
            bad.append({"eiaid": r["eiaid"], "csv": r["csv_newest_start"], "pending.py": got})
    return bad


def backlog(t, as_of, unapproved_keys, approved_keys):
    ages = sorted(t["unapproved_age_days"])
    dup = sum(1 for k in unapproved_keys if k in approved_keys)
    return {"unapproved": t["unapproved"], "records": t["records"],
            "by_sector": dict(t["unapproved_by_sector"]), "by_revision_year": dict(sorted(t["unapproved_revision_year"].items())),
            "by_start_year": dict(sorted(t["unapproved_start_year"].items())),
            "end_before_start": t["unapproved_end_before_start"], "no_revision": t["unapproved_no_revision"],
            "median_age_days": fr.weighted_median([(a, 1) for a in ages]),
            "revised_last_365_days": sum(1 for a in ages if a <= 365),
            "repeat_an_approved_record": dup, "progress_records_moved": t["progress_moved"]}


def pct(x):
    return "%.1f%%" % (100.0 * x)


def render(s):
    b = s["backlog"]
    L = ["# URDB's review queue and residential freshness (urdb-pending %s)" % __version__, "",
         "Bulk file %s, read %s. %d records, %d with approved = false (%s)." % (
             s["urdb_file"], s["as_of"], b["records"], b["unapproved"], pct(b["unapproved"] / b["records"]) if b["records"] else "-"),
         "", "Unapproved by sector: " + ", ".join("%s %d" % kv for kv in sorted(b["by_sector"].items(), key=lambda kv: -kv[1])) + ".",
         "", "Unapproved by year of newest revision: " + ", ".join("%s %d" % kv for kv in b["by_revision_year"].items()) +
         " (no revision date: %d). Median age %s days; %d revised in the last 365 days." % (
             b["no_revision"], b["median_age_days"], b["revised_last_365_days"]),
         "", "Unapproved by effective year: " + ", ".join("%s %d" % kv for kv in b["by_start_year"].items()) + ".",
         "", "End before start: %d. Same utility number, rate name, effective date and sector as an approved record: %d." % (
             b["end_before_start"], b["repeat_an_approved_record"]),
         "", "## Residential customers at a utility whose newest residential rate is effective 2025+", "",
         "In-scope long-form utilities from utilities.csv (%d rows; approved-only newest date mismatches: %d)." % (
             s["rows"], len(s["csv_mismatches"])), "",
         "| scenario | all | listed | unlisted | old-or-none, all |", "|---|---:|---:|---:|---:|"]
    for sc in SCENARIOS:
        f = s["freshness"][sc]
        L.append("| %s | %s | %s | %s | %s |" % (sc, pct(f["all"]["recent_share"]), pct(f["listed"]["recent_share"]),
                                                 pct(f["unlisted"]["recent_share"]), pct(f["all"]["old_share"])))
    ch = s["changed"]
    cross = [c for c in ch if c["crosses_2025"]]
    L += ["", "## Utilities whose newest residential date would move if pending records were approved", "",
          "%d utilities, %s customers; %d of them (%s customers) would cross into 2025+ (listed %d, unlisted %d)." % (
              len(ch), "{:,.0f}".format(sum(c["customers"] for c in ch)), len(cross),
              "{:,.0f}".format(sum(c["customers"] for c in cross)), sum(c["listed"] for c in cross),
              sum(1 for c in cross if not c["listed"])), "",
          "| EIA id | name | customers | listed | approved newest | pending newest | pending records | pending revised |",
          "|---:|---|---:|---|---|---|---:|---|"]
    for c in ch[:40]:
        L.append("| %d | %s | %s | %s | %s | %s | %d | %s |" % (
            c["eiaid"], c["name"], "{:,.0f}".format(c["customers"]), "yes" if c["listed"] else "no",
            c["approved_newest"] or "-", c["pending_newest"], c["pending_records"], c["pending_newest_revision"] or "-"))
    L += ["", "approved = false may also mean a draft or a rejected entry, so the with-pending rows are an upper bound. "
          "Nothing here was checked against tariff sheets.", ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data-dir", default="")
    ap.add_argument("--utilities", required=True, help="utilities.csv written by freshness.py on the same files")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--as-of", required=True)
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    as_of = ua.to_epoch(a.as_of)
    upath = ua.find_input(a.data_dir)
    if not upath:
        print("no URDB file under %r" % a.data_dir, file=sys.stderr)
        return 2
    rows = load_utilities(a.utilities)
    t, util, alt, ukeys, akeys = scan(ua.iter_records(upath), as_of)
    fresh, changed = summarize(rows, util, alt)
    s = {"tool": "urdb-pending " + __version__, "as_of": ua.iso_date(as_of), "urdb_file": os.path.basename(upath),
         "rows": len(rows), "csv_mismatches": check_against_csv(rows, util), "backlog": backlog(t, as_of, ukeys, akeys),
         "freshness": fresh, "changed": changed}
    with open(os.path.join(a.out_dir, "pending.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=1)
    with open(os.path.join(a.out_dir, "pending_utilities.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["eiaid", "name", "customers", "listed", "approved_newest", "pending_newest",
                                           "pending_records", "pending_newest_revision", "crosses_2025"])
        w.writeheader()
        w.writerows(changed)
    md = render(s)
    with open(os.path.join(a.out_dir, "pending.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print(md, flush=True)
    return 0 if rows and not s["csv_mismatches"] else 1


if __name__ == "__main__":
    sys.exit(main())
