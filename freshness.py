"""urdb-fresh: how current is the Utility Rate Database for the households it covers?

MV2 of Munim, Inc. Made with AI agents. Apache-2.0.

The Utility Rate Database (URDB, apps.openei.org/USURDB, CC0) is where REopt,
SAM and many solar and bill calculators get a utility's tariff. OpenEI says it
updates the rates of about 150 utilities, 70% of U.S. load, every year, and
that "rates for any utilities not listed below should not be assumed to
reflect current tariffs". This joins every residential URDB rate to EIA-861
final residential customer counts on the EIA utility number and reports,
weighted by residential customers:

  - whether the utility has any residential rate in URDB at all;
  - the newest effective date (effectiveDate) among its residential rates,
    and the newest revision date any of them carries;
  - both split by whether OpenEI lists the utility as updated annually
    (listed_utilities.csv, copied from openei.org/wiki/Utility_Rate_Database/Data
    on 2026-10-16).

An old effective date is a reason to look, not proof that a tariff changed:
some utilities keep one rate for years.

Customers are EIA-861 Sales_Ult_Cust Bundled plus Delivery rows (the wires
utility's customers, so a retail-choice customer counts once, with the wires
utility). Energy-only rows belong to retail suppliers and are reported apart.
State adjustment rows (utility numbers 88888 and 99999) are not matched.

0.2.0 adds:
  - an in-scope view without retail power marketers and behind-the-meter
    sellers. EIA-861 reports their customers as Bundled (Texas retail
    providers, third-party solar), so 0.1.0 counted them as utilities with no
    URDB rate, and counted those households a second time next to their wires
    utility. Their prices are not utility tariffs.
  - a successor map for utilities merged into another EIA id (SUCCESSORS).
    Each mapping is applied only if the old id has no EIA-861 customers, the
    new one has, and the old id's URDB name matches; every check is reported.
  - the utilities that file only the short form (Short_Form_2025, EIA-861S),
    which Sales_Ult_Cust leaves out. Their customers are all classes.
  - for listed ids with no residential rate effective 2025 or later, every
    residential rate under the id from the bulk file, approved or not, so they
    can be checked by hand; and a probe of URDB utility names (NEEDLES).

Uses urdb_audit.py (urdb-audit v0.1.1) to read URDB records and openpyxl for
the EIA workbooks.

    python freshness.py --data-dir=/data --out-dir=/out --as-of=2026-10-16
"""

__version__ = "0.2.0"

import argparse
import collections
import csv
import json
import os
import re
import sys
import tempfile
import zipfile

import urdb_audit as ua

ADJUSTMENT_IDS = {88888, 99999}
SALES_FILE = re.compile(r"(^|/)sales_ult_cust_(\d{4})\.xlsx$", re.I)
SHORT_FILE = re.compile(r"(^|/)short_form_(\d{4})\.xlsx$", re.I)
MERGERS_FILE = re.compile(r"(^|/)mergers_(\d{4})\.xlsx$", re.I)
EARLIEST = ua.to_epoch("1995-01-01T00:00:00Z")
BUCKETS = ("2026+", "2025", "2024", "2023", "2021-2022", "2016-2020", "before 2016",
           "no date", "no residential rate")
OLD = ("2021-2022", "2016-2020", "before 2016", "no date", "no residential rate")
RECENT = ("2026+", "2025")
OUT_OF_SCOPE = ("retail power marketer", "behind the meter")

# old EIA id: (new EIA id, text the old id's URDB utility name must contain).
# FirstEnergy merged Met-Ed, Penelec, Penn Power and West Penn Power into
# FirstEnergy Pennsylvania Electric Co on 2024-01-01; Gulf Power merged into
# Florida Power & Light on 2021-01-01. Written before the job ran (pre-registration).
SUCCESSORS = {
    12390: (66101, "metropolitan edison"),
    14711: (66101, "pennsylvania electric"),
    14716: (66101, "pennsylvania power"),
    20387: (66101, "west penn"),
    7801: (6452, "gulf power"),
}
NEEDLES = ("progress", "duke energy", "firstenergy", "pennsylvania", "penn power", "gulf power",
           "southern california edison")


# ---------------------------------------------------------------- values

def utility_number(v):
    """A positive integer EIA utility number, or None."""
    f = ua.number(v)
    if f is None or f != int(f) or f <= 0:
        return None
    return int(f)


def year_of(epoch):
    s = ua.iso_date(epoch)
    return int(s[:4]) if s else None


def bucket(year, has_rate=True):
    if not has_rate:
        return "no residential rate"
    if year is None:
        return "no date"
    if year >= 2026:
        return "2026+"
    if year >= 2023:
        return str(year)
    if year >= 2021:
        return "2021-2022"
    if year >= 2016:
        return "2016-2020"
    return "before 2016"


def in_scope(ownership):
    """False for owners whose prices are not utility tariffs (retail marketers, third-party solar)."""
    return " ".join(str(ownership or "").split()).lower() not in OUT_OF_SCOPE


def latest_time(v, lo, hi):
    """Newest plausible timestamp (epoch seconds) anywhere inside v, or None.

    URDB revisions are [{"date": {"$date": ...}, "userid": "..."}]; user ids are
    small integers, so the [lo, hi] window keeps them out.
    """
    best = None
    stack = [ua.unwrap(v)]
    while stack:
        x = stack.pop()
        if isinstance(x, dict):
            stack.extend(x.values())
        elif isinstance(x, list):
            stack.extend(x)
        else:
            t = ua.to_epoch(x)
            if t is not None and lo <= t <= hi and (best is None or t > best):
                best = t
    return best


def later(a, b):
    """The later of two epoch values, either of which may be None."""
    if a is None:
        return b
    if b is None:
        return a
    return max(a, b)


def weighted_median(pairs):
    """Median of the values in (value, weight) pairs; None when no weight is positive."""
    pairs = sorted((v, w) for v, w in pairs if w > 0)
    total = sum(w for _, w in pairs)
    if not total:
        return None
    run = 0.0
    for v, w in pairs:
        run += w
        if run >= total / 2.0:
            return v
    return pairs[-1][0]


def _text(c):
    return "" if c is None else " ".join(str(c).split())


def _num(c):
    f = ua.number(c)
    return 0.0 if f is None else f


# ---------------------------------------------------------------- URDB

def urdb_residential(records, as_of):
    """Per EIA utility number, its residential URDB rates; and record counts."""
    utils = {}
    totals = collections.Counter()
    for raw in records:
        totals["records"] += 1
        rec = ua.normalize({k: ua.unwrap(v) for k, v in raw.items()})
        if rec.get("approved") is False:
            totals["not_approved"] += 1
            continue
        if rec.get("sector") != "Residential":
            continue
        totals["residential"] += 1
        eid = utility_number(rec.get("eiaid"))
        if eid is None:
            totals["residential_no_eiaid"] += 1
            continue
        u = utils.setdefault(eid, {"utility": str(rec.get("utility") or ""), "rates": 0, "current": 0,
                                   "no_start": 0, "newest_start": None, "newest_start_current": None,
                                   "newest_revision": None, "newest_label": ""})
        start = ua.to_epoch(rec.get("startdate"))
        end = ua.to_epoch(rec.get("enddate"))
        current = end is None or end > as_of
        u["rates"] += 1
        u["current"] += current
        if start is None:
            u["no_start"] += 1
            totals["residential_no_start"] += 1
        else:
            if u["newest_start"] is None or start > u["newest_start"]:
                u["newest_start"] = start
                u["newest_label"] = str(rec.get("label") or "")
            if current and (u["newest_start_current"] is None or start > u["newest_start_current"]):
                u["newest_start_current"] = start
        rev = latest_time(rec.get("revisions"), EARLIEST, as_of + 86400)
        if rev is None:
            totals["residential_no_revision"] += 1
        elif u["newest_revision"] is None or rev > u["newest_revision"]:
            u["newest_revision"] = rev
    return utils, totals


def merge_util(a, b):
    """URDB residential summary for a successor id: a (may be None) plus a predecessor's b."""
    if a is None:
        return dict(b)
    c = dict(a)
    for k in ("rates", "current", "no_start"):
        c[k] = a[k] + b[k]
    if b["newest_start"] is not None and (a["newest_start"] is None or b["newest_start"] > a["newest_start"]):
        c["newest_start"], c["newest_label"] = b["newest_start"], b["newest_label"]
    c["newest_start_current"] = later(a["newest_start_current"], b["newest_start_current"])
    c["newest_revision"] = later(a["newest_revision"], b["newest_revision"])
    return c


def apply_successors(urdb, eia, listed, successors=SUCCESSORS):
    """URDB rates of merged ids moved to their successor, when the data agree.

    Returns (urdb, listed, log). A successor of a listed id is listed too.
    """
    urdb, listed, log = dict(urdb), dict(listed), []
    for old in sorted(successors):
        new, needle = successors[old]
        u_old = urdb.get(old)
        name = u_old["utility"] if u_old else ""
        if u_old is None:
            reason = "no URDB residential rates under the old id"
        elif needle not in name.lower():
            reason = "URDB name %r does not contain %r" % (name, needle)
        elif eia.get(old, {}).get("customers", 0) > 0:
            reason = "old id still has EIA-861 residential customers"
        elif eia.get(new, {}).get("customers", 0) <= 0:
            reason = "new id has no EIA-861 residential customers"
        else:
            reason = ""
        log.append({"old": old, "new": new, "urdb_name": name, "eia_name": eia[new]["name"] if new in eia else "",
                    "rates_moved": u_old["rates"] if u_old and not reason else 0, "applied": not reason,
                    "reason": reason})
        if reason:
            continue
        urdb[new] = merge_util(urdb.get(new), urdb.pop(old))
        if old in listed and new not in listed:
            listed[new] = "%s (via %d)" % (listed[old], old)
    return urdb, listed, log


def inspect(records, ids, needles, as_of):
    """One pass over every URDB record, approved or not.

    Returns (details, other_2025, probe): every residential rate under ids;
    per id, rates of other sectors effective 2025 or later; and per utility name
    containing a needle, counts by sector and approval with the newest effective date.
    """
    ids, cut = set(ids), ua.to_epoch("2025-01-01")
    details, other, probe = [], collections.Counter(), {}
    for raw in records:
        rec = ua.normalize({k: ua.unwrap(v) for k, v in raw.items()})
        eid = utility_number(rec.get("eiaid"))
        sector = str(rec.get("sector") or "")
        approved = rec.get("approved") is not False
        start = ua.to_epoch(rec.get("startdate"))
        name = str(rec.get("utility") or "")
        if eid in ids:
            if sector == "Residential":
                label = str(rec.get("label") or "")
                details.append({"eiaid": eid, "utility": name, "approved": approved, "label": label,
                                "name": str(rec.get("name") or ""), "startdate": ua.iso_date(start),
                                "enddate": ua.iso_date(ua.to_epoch(rec.get("enddate"))),
                                "newest_revision": ua.iso_date(latest_time(rec.get("revisions"), EARLIEST,
                                                                           as_of + 86400)),
                                "url": ua.RATE_URL + label if label else ""})
            elif approved and start is not None and start >= cut:
                other[eid] += 1
        low = name.lower()
        for needle in needles:
            if needle in low:
                p = probe.setdefault((needle, eid or 0, name, sector, approved),
                                     {"needle": needle, "eiaid": eid, "utility": name, "sector": sector,
                                      "approved": approved, "rates": 0, "newest_start": None})
                p["rates"] += 1
                p["newest_start"] = later(p["newest_start"], start)
    details.sort(key=lambda d: (d["eiaid"], d["startdate"] or ""), reverse=True)
    out = sorted(probe.values(), key=lambda p: (p["needle"], p["utility"], p["eiaid"] or 0, p["sector"], p["approved"]))
    for p in out:
        p["newest_start"] = ua.iso_date(p["newest_start"])
    return details, dict(other), out


# ---------------------------------------------------------------- EIA-861

def _header(rows, scan):
    head = [[_text(c) for c in r] for r in rows[:scan]]
    hdr = next((i for i, r in enumerate(head) if any(c.lower() == "utility number" for c in r)), None)
    if hdr is None:
        raise ValueError("no 'Utility Number' header in the first %d rows: %r" % (scan, head))
    col = {}
    for j, c in enumerate(head[hdr]):
        if c and c.lower() not in col:
            col[c.lower()] = j
    return head, hdr, col


def parse_sales(rows, scan=8):
    """Residential columns of an EIA-861 Sales_Ult_Cust sheet, given its rows of cell values.

    Returns (records, info): one dict per utility, state and service-type row,
    and how the columns were found. Raises ValueError, with the header text,
    when the layout is not the one expected.
    """
    head, hdr, col = _header(rows, scan)
    c_num = col["utility number"]
    res = next((j for r in head[:hdr + 1] for j, c in enumerate(r) if c.upper() == "RESIDENTIAL"), None)
    if res is None:
        raise ValueError("no RESIDENTIAL column group at or above the header: %r" % head[:hdr + 1])

    def is_data(r):
        return c_num < len(r) and utility_number(r[c_num]) is not None

    labels = [" ".join(r[j] for r in head if j < len(r) and not is_data(r)).lower()
              for j in (res, res + 1, res + 2)]
    if not (("thousand" in labels[0] or "revenue" in labels[0])
            and ("megawatt" in labels[1] or "sales" in labels[1])
            and ("count" in labels[2] or "customer" in labels[2])):
        raise ValueError("residential columns not recognised: %r" % labels)

    def cell(r, name):
        j = col.get(name)
        return _text(r[j]) if j is not None and j < len(r) else ""

    out = []
    for r in rows[hdr + 1:]:
        if c_num >= len(r):
            continue
        num = utility_number(r[c_num])
        if num is None:
            continue
        out.append({"eiaid": num, "name": cell(r, "utility name"), "state": cell(r, "state"),
                    "service": cell(r, "service type"), "year": cell(r, "data year"),
                    "ownership": cell(r, "ownership"),
                    "revenue_k": _num(r[res]) if res < len(r) else 0.0,
                    "sales_mwh": _num(r[res + 1]) if res + 1 < len(r) else 0.0,
                    "customers": _num(r[res + 2]) if res + 2 < len(r) else 0.0})
    info = {"header_row": hdr, "residential_column": res, "labels": labels,
            "columns": sorted(col, key=col.get)}
    return out, info


def parse_short(rows, scan=8):
    """One dict per row of an EIA-861S short-form sheet; customers are all classes."""
    _, hdr, col = _header(rows, scan)
    c_num = col["utility number"]
    c_cust = next((j for c, j in col.items() if c.startswith("total customers")), None)
    if c_cust is None:
        raise ValueError("no 'Total Customers' column: %r" % sorted(col, key=col.get))

    def cell(r, name):
        j = col.get(name)
        return _text(r[j]) if j is not None and j < len(r) else ""

    out = []
    for r in rows[hdr + 1:]:
        num = utility_number(r[c_num]) if c_num < len(r) else None
        if num is None or num in ADJUSTMENT_IDS:
            continue
        out.append({"eiaid": num, "name": cell(r, "utility name"), "state": cell(r, "state"),
                    "ownership": cell(r, "ownership"), "customers": _num(r[c_cust]) if c_cust < len(r) else 0.0})
    return out


def by_utility(sales):
    """Per utility number: residential customers (Bundled + Delivery), Energy-only customers and bundled revenue and sales."""
    utils, other = {}, collections.Counter()
    for r in sales:
        if r["eiaid"] in ADJUSTMENT_IDS:
            other["adjustment_customers"] += r["customers"]
            continue
        u = utils.setdefault(r["eiaid"], {"name": r["name"], "ownership": r["ownership"], "customers": 0.0,
                                          "energy_only_customers": 0.0, "bundled_revenue_k": 0.0,
                                          "bundled_sales_mwh": 0.0, "states": set()})
        service = r["service"].lower()
        if service.startswith("energy"):
            u["energy_only_customers"] += r["customers"]
            other["energy_only_customers"] += r["customers"]
            continue
        u["customers"] += r["customers"]
        if r["customers"] > 0:
            u["states"].add(r["state"])
        if service.startswith("bundled") or not service:
            u["bundled_revenue_k"] += r["revenue_k"]
            u["bundled_sales_mwh"] += r["sales_mwh"]
    return utils, other


def short_census(short, urdb, long_ids, listed):
    """URDB coverage of utilities that file only the short form, by utility and by all-class customers."""
    per = {}
    for r in short:
        u = per.setdefault(r["eiaid"], {"name": r["name"], "ownership": r["ownership"], "customers": 0.0,
                                        "states": set()})
        u["customers"] += r["customers"]
        u["states"].add(r["state"])
    rows = []
    for eid in sorted(per):
        p = per[eid]
        if eid in long_ids or p["customers"] <= 0:
            continue
        u = urdb.get(eid)
        rows.append({"eiaid": eid, "name": p["name"], "states": " ".join(sorted(p["states"])),
                     "ownership": p["ownership"], "customers": p["customers"], "listed": eid in listed,
                     "urdb_rates": u["rates"] if u else 0,
                     "newest_start": ua.iso_date(u["newest_start"]) if u else "",
                     "start_bucket": bucket(year_of(u["newest_start"]) if u else None, u is not None)})
    n, total = len(rows), sum(r["customers"] for r in rows)
    with_rate = [r for r in rows if r["urdb_rates"]]
    years = [(int(r["newest_start"][:4]), r["customers"]) for r in with_rate if r["newest_start"]]
    buckets = collections.OrderedDict((b, {"utilities": 0, "customers": 0.0}) for b in BUCKETS)
    for r in rows:
        buckets[r["start_bucket"]]["utilities"] += 1
        buckets[r["start_bucket"]]["customers"] += r["customers"]
    s = {"short_form_utilities": len(per), "also_long_form": sum(1 for e in per if e in long_ids),
         "utilities": n, "customers": total, "listed": sum(r["listed"] for r in rows),
         "with_rate_utilities": len(with_rate),
         "with_rate_utility_share": len(with_rate) / n if n else 0.0,
         "with_rate_customer_share": sum(r["customers"] for r in with_rate) / total if total else 0.0,
         "median_newest_start_year_by_utility": weighted_median([(y, 1) for y, _ in years]),
         "median_newest_start_year_by_customers": weighted_median(years),
         "old_utility_share": sum(1 for r in rows if r["start_bucket"] in OLD) / n if n else 0.0,
         "buckets": buckets}
    return s, rows


# ---------------------------------------------------------------- join

def join(eia, urdb, listed):
    """One row per EIA-861 utility with residential customers."""
    rows = []
    for eid in sorted(eia):
        e = eia[eid]
        if e["customers"] <= 0:
            continue
        u = urdb.get(eid)
        start = u["newest_start"] if u else None
        rev = u["newest_revision"] if u else None
        rows.append({
            "eiaid": eid, "name": e["name"], "states": " ".join(sorted(e["states"])),
            "ownership": e["ownership"], "in_scope": in_scope(e["ownership"]),
            "customers": e["customers"], "listed": eid in listed,
            "urdb_rates": u["rates"] if u else 0, "urdb_current": u["current"] if u else 0,
            "newest_start": ua.iso_date(start), "newest_start_current": ua.iso_date(u["newest_start_current"]) if u else "",
            "newest_revision": ua.iso_date(rev),
            "start_bucket": bucket(year_of(start), u is not None),
            "revision_bucket": bucket(year_of(rev), u is not None),
            "bundled_price": (e["bundled_revenue_k"] / e["bundled_sales_mwh"]) if e["bundled_sales_mwh"] > 0 else None,
            "newest_label": u["newest_label"] if u else "",
        })
    return rows


def shares(rows, key):
    """{bucket: {"utilities", "customers", "share"}} in BUCKETS order."""
    total = sum(r["customers"] for r in rows)
    out = collections.OrderedDict((b, {"utilities": 0, "customers": 0.0}) for b in BUCKETS)
    for r in rows:
        out[r[key]]["utilities"] += 1
        out[r[key]]["customers"] += r["customers"]
    for v in out.values():
        v["share"] = v["customers"] / total if total else 0.0
    return out


def group_summary(rows):
    total = sum(r["customers"] for r in rows)
    with_rate = [r for r in rows if r["urdb_rates"]]

    def median_year(field):
        return weighted_median([(int(r[field][:4]), r["customers"]) for r in with_rate if r[field]])

    def share(test):
        return sum(r["customers"] for r in rows if test(r)) / total if total else 0.0

    return {"utilities": len(rows), "customers": total,
            "with_rate_share": share(lambda r: r["urdb_rates"] > 0),
            "median_newest_start_year": median_year("newest_start"),
            "median_newest_revision_year": median_year("newest_revision"),
            "start_recent_share": share(lambda r: r["start_bucket"] in RECENT),
            "start_old_share": share(lambda r: r["start_bucket"] in OLD),
            "revision_recent_share": share(lambda r: r["revision_bucket"] in RECENT),
            "start_buckets": shares(rows, "start_bucket"),
            "revision_buckets": shares(rows, "revision_bucket")}


def groups(rows):
    """all / listed / unlisted summaries, each with its share of the rows' customers."""
    total = sum(r["customers"] for r in rows)
    out = {}
    for name, test in (("all", lambda r: True), ("listed", lambda r: r["listed"]),
                       ("unlisted", lambda r: not r["listed"])):
        g = group_summary([r for r in rows if test(r)])
        g["customer_share"] = g["customers"] / total if total else 0.0
        out[name] = g
    return out


def summarize(rows, listed, urdb, eia, urdb_totals, eia_other, as_of):
    total = sum(r["customers"] for r in rows)
    s = {"tool": "urdb-fresh " + __version__, "as_of": ua.iso_date(as_of),
         "urdb": dict(urdb_totals), "urdb_residential_utilities": len(urdb),
         "eia_utilities_with_residential": len(rows), "eia_residential_customers": total,
         "eia_adjustment_customers": eia_other.get("adjustment_customers", 0.0),
         "eia_energy_only_customers": eia_other.get("energy_only_customers", 0.0)}
    s.update(groups(rows))
    found = {r["eiaid"]: r for r in rows if r["listed"]}
    s["listed_ids"] = len(listed)
    s["listed_ids_with_customers"] = len(found)
    s["listed_ids_without_customers"] = sorted(set(listed) - set(found))
    s["listed_start_2025_or_later"] = sum(r["start_bucket"] in RECENT for r in found.values())
    s["listed_revision_2025_or_later"] = sum(r["revision_bucket"] in RECENT for r in found.values())
    s["listed_stale_ids"] = [e for e in sorted(found, key=lambda e: (-found[e]["customers"], e))
                             if found[e]["start_bucket"] not in RECENT]
    orphans = [(eid, u) for eid, u in urdb.items() if eid not in eia or eia[eid]["customers"] <= 0]
    s["urdb_utilities_not_in_eia"] = len(orphans)
    s["urdb_rates_not_in_eia"] = sum(u["rates"] for _, u in orphans)
    s["urdb_not_in_eia_top"] = [
        {"eiaid": eid, "utility": u["utility"], "rates": u["rates"], "newest_start": ua.iso_date(u["newest_start"])}
        for eid, u in sorted(orphans, key=lambda kv: (-kv[1]["rates"], kv[0]))[:15]]
    s["unlisted_top"] = [
        {k: r[k] for k in ("eiaid", "name", "states", "customers", "urdb_rates", "newest_start", "newest_revision")}
        for r in sorted((r for r in rows if not r["listed"]), key=lambda r: (-r["customers"], r["eiaid"]))[:25]]
    s["listed_table"] = [
        {"eiaid": eid, "openei_name": listed[eid], "customers": found[eid]["customers"] if eid in found else 0.0,
         "eia_name": found[eid]["name"] if eid in found else "",
         "urdb_rates": found[eid]["urdb_rates"] if eid in found else (urdb[eid]["rates"] if eid in urdb else 0),
         "newest_start": found[eid]["newest_start"] if eid in found else (ua.iso_date(urdb[eid]["newest_start"]) if eid in urdb else ""),
         "newest_revision": found[eid]["newest_revision"] if eid in found else (ua.iso_date(urdb[eid]["newest_revision"]) if eid in urdb else "")}
        for eid in sorted(listed, key=lambda e: (-(found[e]["customers"] if e in found else 0.0), e))]
    scoped = [r for r in rows if r["in_scope"]]
    out = [r for r in rows if not r["in_scope"]]
    s["in_scope"] = groups(scoped)
    by_owner = collections.OrderedDict()
    for r in sorted(out, key=lambda r: r["ownership"]):
        o = by_owner.setdefault(r["ownership"], {"utilities": 0, "customers": 0.0})
        o["utilities"] += 1
        o["customers"] += r["customers"]
    s["out_of_scope"] = {
        "utilities": len(out), "customers": sum(r["customers"] for r in out),
        "with_rate": sum(1 for r in out if r["urdb_rates"]), "by_ownership": by_owner,
        "top": [{k: r[k] for k in ("eiaid", "name", "ownership", "customers")}
                for r in sorted(out, key=lambda r: (-r["customers"], r["eiaid"]))[:12]]}
    return s


# ---------------------------------------------------------------- output

def pct(x):
    return "%.1f%%" % (100.0 * x)


def group_table(gs, labels):
    lines = ["| group | utilities | customers | share of customers | has a URDB residential rate | "
             "median newest effective year | newest effective 2025+ | newest effective before 2023 or none | "
             "median newest revision year | newest revision 2025+ |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for key, name in labels:
        g = gs[key]
        lines.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            name, g["utilities"], "{:,.0f}".format(g["customers"]), pct(g["customer_share"]),
            pct(g["with_rate_share"]), g["median_newest_start_year"], pct(g["start_recent_share"]),
            pct(g["start_old_share"]), g["median_newest_revision_year"], pct(g["revision_recent_share"])))
    return lines


GROUP_LABELS = (("all", "all"), ("listed", "listed by OpenEI as updated annually"), ("unlisted", "not listed"))


def render_markdown(s, meta):
    a, l, u = s["all"], s["listed"], s["unlisted"]
    lines = [
        "# URDB freshness, weighted by residential customers (%s)" % s["tool"],
        "",
        "EIA-861 %s (%s, sheet %s): %d utilities with residential customers, %s customers "
        "(Bundled + Delivery). State adjustment rows hold %s more and Energy-only rows %s; neither is matched."
        % (meta["eia_year"], meta["eia_file"], meta["eia_sheet"], s["eia_utilities_with_residential"],
           "{:,.0f}".format(s["eia_residential_customers"]), "{:,.0f}".format(s["eia_adjustment_customers"]),
           "{:,.0f}".format(s["eia_energy_only_customers"])),
        "",
        "URDB (%s, read %s): %d records, %d residential, %d residential without an EIA id, "
        "%d residential without an effective date, %d residential utilities."
        % (meta["urdb_file"], s["as_of"], s["urdb"].get("records", 0), s["urdb"].get("residential", 0),
           s["urdb"].get("residential_no_eiaid", 0), s["urdb"].get("residential_no_start", 0),
           s["urdb_residential_utilities"]),
        "",
    ]
    lines += group_table(s, GROUP_LABELS)
    for key, title in (("start_buckets", "Newest residential effective date"),
                       ("revision_buckets", "Newest revision date of any residential rate")):
        lines += ["", "## %s, share of residential customers" % title, "",
                  "| year | all | listed | not listed | utilities (all) |", "|---|---:|---:|---:|---:|"]
        for b in BUCKETS:
            lines.append("| %s | %s | %s | %s | %d |" % (b, pct(a[key][b]["share"]), pct(l[key][b]["share"]),
                                                        pct(u[key][b]["share"]), a[key][b]["utilities"]))
    lines += ["", "## Utilities OpenEI lists as updated annually", "",
              "%d listed EIA ids; %d have residential customers in EIA-861; of those, %d have a residential "
              "rate effective 2025 or later and %d a residential rate revised 2025 or later. Listed ids with "
              "no residential customers in EIA-861: %s."
              % (s["listed_ids"], s["listed_ids_with_customers"], s["listed_start_2025_or_later"],
                 s["listed_revision_2025_or_later"], ", ".join(map(str, s["listed_ids_without_customers"])) or "none"),
              "", "| EIA id | OpenEI name | EIA-861 name | customers | URDB residential rates | newest effective | newest revision |",
              "|---|---|---|---:|---:|---|---|"]
    for r in s["listed_table"]:
        lines.append("| %d | %s | %s | %s | %d | %s | %s |" % (
            r["eiaid"], r["openei_name"], r["eia_name"], "{:,.0f}".format(r["customers"]), r["urdb_rates"],
            r["newest_start"] or "-", r["newest_revision"] or "-"))
    lines += ["", "## Largest utilities not on OpenEI's list", "",
              "| EIA id | EIA-861 name | states | customers | URDB residential rates | newest effective | newest revision |",
              "|---|---|---|---:|---:|---|---|"]
    for r in s["unlisted_top"]:
        lines.append("| %d | %s | %s | %s | %d | %s | %s |" % (
            r["eiaid"], r["name"], r["states"], "{:,.0f}".format(r["customers"]), r["urdb_rates"],
            r["newest_start"] or "-", r["newest_revision"] or "-"))
    lines += ["", "## URDB utilities with residential rates but no EIA-861 residential customers", "",
              "%d utilities, %d residential rates. Most rates first:" % (s["urdb_utilities_not_in_eia"], s["urdb_rates_not_in_eia"]),
              "", "| EIA id | URDB name | residential rates | newest effective |", "|---|---|---:|---|"]
    for r in s["urdb_not_in_eia_top"]:
        lines.append("| %d | %s | %d | %s |" % (r["eiaid"], r["utility"], r["rates"], r["newest_start"] or "-"))
    lines += ["", "An old effective date is a reason to look, not proof that a tariff changed. Customers are "
              "EIA-861 Bundled + Delivery residential customers of long-form respondents in Sales_Ult_Cust; "
              "utilities that only file the short form are not in that sheet.", ""]
    return "\n".join(lines)


def render_v2(s):
    """The 0.2.0 sections: in-scope view, successor ids, short form, stale listed ids, name probe."""
    o = s["out_of_scope"]
    lines = ["", "## In scope: without retail power marketers and behind-the-meter sellers", "",
             "EIA-861 reports these owners' customers as Bundled, but their prices are not utility tariffs and "
             "their customers are also counted by the wires utility. Left out: %d utilities, %s customers "
             "(%s), %d of them with a URDB residential rate."
             % (o["utilities"], "{:,.0f}".format(o["customers"]),
                "; ".join("%s %d / %s" % (k, v["utilities"], "{:,.0f}".format(v["customers"]))
                          for k, v in o["by_ownership"].items()) or "none", o["with_rate"]), ""]
    lines += group_table(s["in_scope"], GROUP_LABELS)
    lines += ["", "| year | in scope, all | listed | not listed |", "|---|---:|---:|---:|"]
    for b in BUCKETS:
        lines.append("| %s | %s | %s | %s |" % (b, pct(s["in_scope"]["all"]["start_buckets"][b]["share"]),
                                                pct(s["in_scope"]["listed"]["start_buckets"][b]["share"]),
                                                pct(s["in_scope"]["unlisted"]["start_buckets"][b]["share"])))
    lines += ["", "## Successor ids", "", "| old id | URDB name | new id | EIA-861 name | rates moved | applied | reason |",
              "|---:|---|---:|---|---:|---|---|"]
    for e in s.get("successors", []):
        lines.append("| %d | %s | %d | %s | %d | %s | %s |" % (e["old"], e["urdb_name"] or "-", e["new"],
                                                            e["eia_name"] or "-", e["rates_moved"],
                                                            "yes" if e["applied"] else "no", e["reason"] or "-"))
    sf = s.get("short_form")
    if sf:
        lines += ["", "## Utilities that file only the short form (EIA-861S)", "",
                  "%d short-form utilities, %d of them also in Sales_Ult_Cust. The other %d serve %s customers "
                  "(all classes). %d (%s) have a URDB residential rate, covering %s of those customers. Median newest "
                  "effective year: %s by utility, %s by customers. Newest effective before 2023 or none: %s of "
                  "utilities. Long form plus short form: %d utilities."
                  % (sf["short_form_utilities"], sf["also_long_form"], sf["utilities"], "{:,.0f}".format(sf["customers"]),
                     sf["with_rate_utilities"], pct(sf["with_rate_utility_share"]), pct(sf["with_rate_customer_share"]),
                     sf["median_newest_start_year_by_utility"], sf["median_newest_start_year_by_customers"],
                     pct(sf["old_utility_share"]), s["utilities_long_plus_short"]),
                  "", "| year | utilities | customers |", "|---|---:|---:|"]
        for b in BUCKETS:
            lines.append("| %s | %d | %s |" % (b, sf["buckets"][b]["utilities"],
                                               "{:,.0f}".format(sf["buckets"][b]["customers"])))
    lines += ["", "## Listed ids with no residential rate effective 2025 or later", "",
              "Every residential rate under each id is in listed_stale_rates.csv (approved or not, with its "
              "URDB link) for checking by hand.", "",
              "| EIA id | EIA-861 name | customers | approved residential rates | unapproved | newest effective | "
              "newest revision | other-sector rates effective 2025+ |", "|---:|---|---:|---:|---:|---|---|---:|"]
    for r in s.get("listed_stale", []):
        lines.append("| %d | %s | %s | %d | %d | %s | %s | %d |" % (
            r["eiaid"], r["name"], "{:,.0f}".format(r["customers"]), r["approved"], r["unapproved"],
            r["newest_start"] or "-", r["newest_revision"] or "-", r["other_2025"]))
    lines += ["", "## URDB utility names containing a probe word", "",
              "| probe | EIA id | URDB name | sector | approved | rates | newest effective |", "|---|---:|---|---|---|---:|---|"]
    for p in s.get("probe", []):
        lines.append("| %s | %s | %s | %s | %s | %d | %s |" % (p["needle"], p["eiaid"] or "-", p["utility"],
                                                              p["sector"] or "-", "yes" if p["approved"] else "no",
                                                              p["rates"], p["newest_start"] or "-"))
    return "\n".join(lines) + "\n"


def listed_stale(s, rows, details, other):
    """One row per listed id with no 2025+ residential effective date."""
    by_id = {r["eiaid"]: r for r in rows}
    out = []
    for eid in s["listed_stale_ids"]:
        d = [x for x in details if x["eiaid"] == eid]
        r = by_id[eid]
        out.append({"eiaid": eid, "name": r["name"], "customers": r["customers"],
                    "approved": sum(1 for x in d if x["approved"]), "unapproved": sum(1 for x in d if not x["approved"]),
                    "newest_start": r["newest_start"], "newest_revision": r["newest_revision"],
                    "other_2025": other.get(eid, 0)})
    return out


def write_csv(rows, fields, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(fields)
        for r in rows:
            w.writerow(["" if r[f] is None else (int(r[f]) if isinstance(r[f], bool) else r[f]) for f in fields])


def write_rows_csv(rows, path):
    write_csv(rows, ["eiaid", "name", "states", "ownership", "in_scope", "customers", "listed", "urdb_rates",
                     "urdb_current", "newest_start", "newest_start_current", "newest_revision", "start_bucket",
                     "revision_bucket", "bundled_price", "newest_label"], path)


def head_dump(rows, n=5):
    return [[_text(c) for c in r] for r in rows[:n]]


# ---------------------------------------------------------------- loading

def load_listed(path):
    """{EIA id: OpenEI name} from listed_utilities.csv; repeated ids kept once."""
    out = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            eid = utility_number(row["eiaid"])
            if eid is not None:
                out.setdefault(eid, row["name"])
    return out


def largest(data_dir, suffix):
    best = None
    for root, _, files in os.walk(data_dir or "."):
        for f in files:
            if f.lower().endswith(suffix):
                p = os.path.join(root, f)
                if best is None or os.path.getsize(p) > os.path.getsize(best):
                    best = p
    return best


def sheet_rows(path, prefer="States"):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)
    name = prefer if prefer in wb.sheetnames else wb.sheetnames[0]
    rows = [list(r) for r in wb[name].iter_rows(values_only=True)]
    return name, list(wb.sheetnames), rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data-dir", default="")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--as-of", required=True, help="ISO date for 'current' and the revision window")
    ap.add_argument("--listed", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "listed_utilities.csv"))
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    as_of = ua.to_epoch(a.as_of)
    listed = load_listed(a.listed)
    print("listed ids: %d" % len(listed), flush=True)

    zpath = largest(a.data_dir, ".zip")
    if not zpath:
        print("no EIA-861 zip under %r" % a.data_dir, file=sys.stderr)
        return 2
    tmp = tempfile.mkdtemp()
    with zipfile.ZipFile(zpath) as z:
        names = z.namelist()
        hits = sorted(n for n in names if SALES_FILE.search(n))
        if not hits:
            print("no Sales_Ult_Cust_YYYY.xlsx in %s: %s" % (zpath, names), file=sys.stderr)
            return 2
        sales_name = hits[-1]
        sales_path = z.extract(sales_name, tmp)
        shorts = sorted(n for n in names if SHORT_FILE.search(n))
        short_path = z.extract(shorts[-1], tmp) if shorts else None
        mergers = sorted(n for n in names if MERGERS_FILE.search(n))
        mergers_path = z.extract(mergers[-1], tmp) if mergers else None
    sheet, sheets, rows = sheet_rows(sales_path)
    meta = {"eia_zip": os.path.basename(zpath), "eia_members": names, "eia_file": os.path.basename(sales_name),
            "eia_sheet": sheet, "eia_sheets": sheets, "eia_head": head_dump(rows, 4)}
    with open(os.path.join(a.out_dir, "eia_head.json"), "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)
    sales, info = parse_sales(rows)
    meta["eia_parse"] = info
    years = sorted({r["year"] for r in sales if r["year"]})
    meta["eia_year"] = "/".join(years) or SALES_FILE.search(sales_name).group(2)
    print("EIA rows: %d (%s); columns %s" % (len(sales), meta["eia_year"], info["labels"]), flush=True)
    short = []
    if short_path:
        s_sheet, s_sheets, s_rows = sheet_rows(short_path)
        meta["short_form"] = {"file": os.path.basename(short_path), "sheet": s_sheet, "sheets": s_sheets,
                              "rows": len(s_rows), "head": head_dump(s_rows, 4)}
        short = parse_short(s_rows)
        print("short-form rows: %d" % len(short), flush=True)
    if mergers_path:
        # Read for the record only: SUCCESSORS was written before the job ran.
        m_sheet, _, m_rows = sheet_rows(mergers_path)
        with open(os.path.join(a.out_dir, "mergers.json"), "w", encoding="utf-8") as fh:
            json.dump({"file": os.path.basename(mergers_path), "sheet": m_sheet, "rows": head_dump(m_rows, 200)},
                      fh, indent=1)
    eia, eia_other = by_utility(sales)

    upath = ua.find_input(a.data_dir)
    if not upath:
        print("no URDB file under %r" % a.data_dir, file=sys.stderr)
        return 2
    meta["urdb_file"] = os.path.basename(upath)
    print("URDB input %s (%d bytes)" % (upath, os.path.getsize(upath)), flush=True)
    urdb, totals = urdb_residential(ua.iter_records(upath), as_of)
    urdb, listed, succ_log = apply_successors(urdb, eia, listed)

    joined = join(eia, urdb, listed)
    s = summarize(joined, listed, urdb, eia, totals, eia_other, as_of)
    s["meta"] = meta
    s["successors"] = succ_log
    long_ids = {r["eiaid"] for r in joined}
    if short:
        s["short_form"], short_rows = short_census(short, urdb, long_ids, listed)
        s["utilities_long_plus_short"] = len(long_ids | {r["eiaid"] for r in short_rows})
        write_csv(short_rows, ["eiaid", "name", "states", "ownership", "customers", "listed", "urdb_rates",
                               "newest_start", "start_bucket"], os.path.join(a.out_dir, "short_form.csv"))
    print("second pass over URDB for %d listed ids" % len(s["listed_stale_ids"]), flush=True)
    details, other, probe = inspect(ua.iter_records(upath), s["listed_stale_ids"], NEEDLES, as_of)
    s["listed_stale"] = listed_stale(s, joined, details, other)
    s["probe"] = probe
    write_csv(details, ["eiaid", "utility", "approved", "label", "name", "startdate", "enddate", "newest_revision",
                        "url"], os.path.join(a.out_dir, "listed_stale_rates.csv"))
    with open(os.path.join(a.out_dir, "fresh.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=1)
    md = render_markdown(s, meta) + render_v2(s)
    with open(os.path.join(a.out_dir, "fresh.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    write_rows_csv(joined, os.path.join(a.out_dir, "utilities.csv"))
    print(md, flush=True)
    return 0 if joined else 1


if __name__ == "__main__":
    sys.exit(main())
