"""urdb-price: do URDB residential tariffs reproduce what households paid?

MV2 of Munim, Inc. Made with AI agents. Apache-2.0.

For every utility with residential customers in EIA-861 2025, this picks the
standard residential rate URDB says is in effect, bills it for that utility's
average household (EIA-861 bundled residential sales / bundled customers,
the same kWh every month), and compares the bill per kWh with what EIA-861
says those households paid on average (bundled residential revenue / sales).

A ratio near 1 means the URDB tariff reproduces the utility's realised price.
A low ratio usually means riders, fuel or purchased-power adjustments or taxes
that the tariff entry leaves out, or an old tariff; a ratio far from 1 either
way is a reason to look at the entry, not proof it is wrong. EIA's average
mixes every residential rate a utility offers; a flat monthly load ignores
seasonal use, which matters for seasonal or tiered prices.

The standard rate is chosen without looking at the price: among approved
residential rates in effect on --as-of (effective on or before it, no end date
or one after it), drop those whose name marks an optional or special rate
(OPTIONAL), three-phase service, any demand charge, time-of-use (a month whose
weekday or weekend hours use more than one period) and tiers in units other
than kWh or kWh daily. Of the rest, prefer is_default, then the newest
effective date, then a name that says residential, then the label.
The minimum charge is ignored.

Before a rate is chosen, rates are moved to the EIA id whose households they
serve (0.2.0): rates of utilities merged into another id (freshness.SUCCESSORS)
and rates URDB files under another utility's id (REFILED). A rate moves only
if its URDB utility name contains the given text, and a merged id's rates
move only if EIA-861 has no residential customers under the old id.

Uses urdb_audit.py (urdb-audit v0.1.1) to read URDB records and freshness.py
(urdb-audit v0.2.0) to read the EIA-861 workbook.

    python urdb_price.py --data-dir=/data --out-dir=/out --as-of=2026-10-16
"""

__version__ = "0.2.0"

import argparse
import collections
import csv
import json
import math
import os
import re
import sys
import tempfile
import zipfile

import freshness as fr
import urdb_audit as ua

DAYS = ua.DAYS_PER_MONTH
MOSTLY_BUNDLED = 0.9   # bundled share of residential customers for the core group
BIG = 10000            # customers, for the named tables
KEEP = ("label", "utility", "name", "startdate", "enddate", "is_default", "phaseWiring", "energyratestructure",
        "energyweekdayschedule", "energyweekendschedule", "demandratestructure", "flatdemandstructure",
        "fixedchargefirstmeter", "fixedchargeunits")
ENERGY_UNITS = ("kwh", "kwh daily")
OPTIONAL = re.compile(
    r"\b(tou|tod|time[- ]of[- ](use|day)|ev|electric vehicles?|vehicles?|net[- ]?meter\w*|nem|net billing|"
    r"solar|distributed gen\w*|dg|qf|cogen\w*|small power|wind|buy ?back|heat pumps?|water heat\w*|heat(ing)?|"
    r"space|thermal|geothermal|dual[- ]fuel|controlled|interruptible|load control|off[- ]peak|on[- ]peak|peak\w*|"
    r"demand|three[- ]phase|3[- ]phase|farm\w*|grain|irrigat\w*|pump\w*|well|barns?|shops?|garages?|"
    r"seasonal|cottages?|camp\w*|light(ing)?|outdoor|security|unmetered|prepa\w*|pre[- ]pa\w*|green|"
    r"renewable|optional|pilot|experimental|critical|cpp|real[- ]time|rtp|hourly|dynamic|variable|lmp|"
    r"market|wholesale|flex\w*|smart\w*|storage|battery|standby|backup|low[- ]income|seniors?|medical|"
    r"discount\w*|care|life ?line|church\w*)\b", re.I)
PREFERRED = re.compile(r"\b(residential|residence|domestic|rs|r)\b", re.I)
YEAR_GROUPS = ("2025+", "2023-2024", "before 2023")

# (EIA id in URDB, text the URDB utility name must contain): EIA id EIA-861 uses.
# URDB files Duke Energy Progress' rates ("Progress Energy Carolinas Inc", NC and SC) under 5416,
# Duke Energy Carolinas' id; EIA-861 reports Duke Energy Progress under 3046 (urdb-audit docs/freshness.md).
REFILED = {(5416, "progress energy carolinas"): 3046}


# ---------------------------------------------------------------- billing

def month_periods(rec):
    """([period used in each month], '') or (None, why) for time-of-use or an unreadable schedule."""
    wd = ua.read_schedule(rec.get("energyweekdayschedule"))
    we = ua.read_schedule(rec.get("energyweekendschedule"))
    if wd is None or we is None:
        return None, "energy schedule missing or not 12 x 24"
    out = []
    for m in range(12):
        used = set(wd[m]) | set(we[m])
        if len(used) != 1:
            return None, "time-of-use"
        out.append(used.pop())
    return out, ""


def tier_charge(tiers, kwh, days=DAYS):
    """(energy charge for kwh in one month under one period's tiers, '') or (None, why).

    kWh past the last tier's max are billed at the last tier's price.
    """
    if not tiers:
        return None, "empty period"
    cost, done = 0.0, 0.0
    for i, t in enumerate(tiers):
        t = t or {}
        price = ua.tier_price(t)
        if price is None:
            return None, "tier with no price"
        unit = " ".join(str(t.get("unit") or "kWh").split()).lower()
        if unit not in ENERGY_UNITS:
            return None, "tier unit " + unit
        mx = ua.number(t.get("max"))
        last = i == len(tiers) - 1 or mx is None
        top = kwh if last else min(kwh, mx * (days if unit == "kwh daily" else 1.0))
        if top > done:
            cost += (top - done) * price
            done = top
        if last or done >= kwh:
            break
    return cost, ""


def rate_check(rec):
    """'' when a residential rate can be billed from monthly kWh alone, else why not."""
    if OPTIONAL.search(str(rec.get("name") or "")):
        return "optional or special rate (name)"
    if "three" in str(rec.get("phaseWiring") or "").lower():
        return "three-phase"
    for f in ("demandratestructure", "flatdemandstructure"):
        if ua.read_structure(rec.get(f)) != []:
            return "demand charge"
    periods = ua.read_structure(rec.get("energyratestructure"))
    if not periods:
        return "no energy charges"
    months, why = month_periods(rec)
    if why:
        return why
    if any(p < 0 or p >= len(periods) for p in months):
        return "schedule points past the structure"
    for p in sorted(set(months)):
        _, why = tier_charge(periods[p], 1e9)
        if why:
            return why
    return ""


def annual_bill(rec, kwh_month, days=DAYS):
    """(12 monthly bills at kwh_month each, fixed charge per month) for a rate that passed rate_check."""
    periods = ua.read_structure(rec.get("energyratestructure"))
    months, _ = month_periods(rec)
    fixed = ua.monthly_fixed_charge(rec) or 0.0
    total = 0.0
    for p in months:
        cost, _ = tier_charge(periods[p], kwh_month, days)
        total += fixed + cost
    return total, fixed


# ---------------------------------------------------------------- selection

def candidates(records, as_of):
    """Per EIA id, its approved residential rates in effect on as_of, trimmed to KEEP."""
    out = collections.defaultdict(list)
    for raw in records:
        rec = ua.normalize({k: ua.unwrap(v) for k, v in raw.items()})
        if rec.get("approved") is False or rec.get("sector") != "Residential":
            continue
        eid = fr.utility_number(rec.get("eiaid"))
        start = ua.to_epoch(rec.get("startdate"))
        end = ua.to_epoch(rec.get("enddate"))
        if eid is None or start is None or start > as_of or (end is not None and end <= as_of):
            continue
        out[eid].append({k: rec.get(k) for k in KEEP})
    return out


def reassign(cands, eia, listed, successors=fr.SUCCESSORS, refiled=REFILED):
    """Rates in effect moved to the EIA id whose households they serve, when the data agree.

    Returns (cands, listed, log). Each moved rate keeps its URDB id as from_id.
    A successor of a listed id is listed too, as in freshness.apply_successors.
    """
    out, listed, log = {eid: list(rates) for eid, rates in cands.items()}, dict(listed), []
    moves = [(old, new, needle, True) for old, (new, needle) in sorted(successors.items())]
    moves += [(old, new, needle, False) for (old, needle), new in sorted(refiled.items())]
    for old, new, needle, merged in moves:
        moving = [r for r in out.get(old, []) if needle in str(r.get("utility") or "").lower()]
        if not moving:
            reason = "no rate in effect under the old id whose name contains %r" % needle
        elif merged and eia.get(old, {}).get("customers", 0) > 0:
            reason = "old id still has EIA-861 residential customers"
        elif eia.get(new, {}).get("customers", 0) <= 0:
            reason = "new id has no EIA-861 residential customers"
        else:
            reason = ""
        log.append({"old": old, "new": new, "match": needle, "kind": "merged" if merged else "filed under another id",
                    "rates_moved": 0 if reason else len(moving), "applied": not reason, "reason": reason})
        if reason:
            continue
        gone = {id(r) for r in moving}
        out[old] = [r for r in out[old] if id(r) not in gone]
        if not out[old]:
            del out[old]
        out.setdefault(new, []).extend(dict(r, from_id=r.get("from_id", old)) for r in moving)
        if merged and old in listed and new not in listed:
            listed[new] = "%s (via %d)" % (listed[old], old)
    return out, listed, log


def select(cands):
    """(chosen rate or None, why none, Counter of reasons rates were passed over)."""
    order = sorted(cands, key=lambda r: (r.get("is_default") is not True, -ua.to_epoch(r.get("startdate")),
                                         not PREFERRED.search(str(r.get("name") or "")),
                                         str(r.get("label") or "")))
    reasons = collections.Counter()
    for rec in order:
        why = rate_check(rec)
        if not why:
            return rec, "", reasons
        reasons[why] += 1
    return None, (reasons.most_common(1)[0][0] if reasons else "no residential rate in effect"), reasons


# ---------------------------------------------------------------- EIA-861

def eia_utilities(sales):
    """Per EIA id: residential customers (all but Energy-only), bundled customers, revenue and sales."""
    out = {}
    for r in sales:
        service = r["service"].lower()
        if r["eiaid"] in fr.ADJUSTMENT_IDS or service.startswith("energy"):
            continue
        u = out.setdefault(r["eiaid"], {"name": r["name"], "ownership": r["ownership"], "states": set(),
                                        "customers": 0.0, "bundled_customers": 0.0, "revenue_k": 0.0,
                                        "sales_mwh": 0.0})
        u["customers"] += r["customers"]
        if r["customers"] > 0:
            u["states"].add(r["state"])
        if service.startswith("bundled") or not service:
            u["bundled_customers"] += r["customers"]
            u["revenue_k"] += r["revenue_k"]
            u["sales_mwh"] += r["sales_mwh"]
    return out


def year_group(year):
    if year is None:
        return ""
    if year >= 2025:
        return "2025+"
    if year >= 2023:
        return "2023-2024"
    return "before 2023"


def join(eia, cands, listed):
    """One row per EIA-861 utility with residential customers."""
    rows = []
    for eid in sorted(eia):
        e = eia[eid]
        if e["customers"] <= 0:
            continue
        price = e["revenue_k"] / e["sales_mwh"] if e["sales_mwh"] > 0 else None
        kwh = (1000.0 * e["sales_mwh"] / e["bundled_customers"] / 12.0
               if e["sales_mwh"] > 0 and e["bundled_customers"] > 0 else None)
        c = cands.get(eid, [])
        rec, why, _ = select(c)
        row = {"eiaid": eid, "name": e["name"], "states": " ".join(sorted(e["states"])),
               "ownership": e["ownership"], "in_scope": fr.in_scope(e["ownership"]), "customers": e["customers"],
               "bundled_share": e["bundled_customers"] / e["customers"], "listed": eid in listed,
               "eia_price": price, "kwh_month": kwh, "rates_in_effect": len(c), "label": "", "rate_name": "",
               "urdb_eiaid": "", "start": "", "year_group": "", "fixed_month": None, "urdb_price": None,
               "ratio": None, "reason": why}
        if rec is not None:
            start = ua.to_epoch(rec.get("startdate"))
            row.update(label=str(rec.get("label") or ""), rate_name=str(rec.get("name") or ""),
                       urdb_eiaid=rec.get("from_id", eid), start=ua.iso_date(start),
                       year_group=year_group(fr.year_of(start)))
            if kwh:
                bill, fixed = annual_bill(rec, kwh)
                row["fixed_month"] = fixed
                row["urdb_price"] = bill / (12.0 * kwh)
                if price:
                    row["ratio"] = row["urdb_price"] / price
            else:
                row["reason"] = "no bundled residential sales in EIA-861"
        rows.append(row)
    return rows


# ---------------------------------------------------------------- summary

def wquantile(pairs, q):
    """The q-quantile of the values in (value, weight) pairs; None when no weight is positive."""
    pairs = sorted((v, w) for v, w in pairs if w > 0)
    total = sum(w for _, w in pairs)
    if not total:
        return None
    run = 0.0
    for v, w in pairs:
        run += w
        if run >= q * total:
            return v
    return pairs[-1][0]


def stats(rows):
    """Coverage and the distribution of URDB price / EIA price, weighted by customers unless noted."""
    total = sum(r["customers"] for r in rows)
    priced = [r for r in rows if r["ratio"] is not None]
    pc = sum(r["customers"] for r in priced)
    pairs = [(r["ratio"], r["customers"]) for r in priced]

    def share(test):
        return sum(r["customers"] for r in priced if test(r["ratio"])) / pc if pc else 0.0

    far = [r for r in priced if r["ratio"] < 0.5 or r["ratio"] > 2.0]
    return {"utilities": len(rows), "customers": total,
            "with_rate_customers": sum(r["customers"] for r in rows if r["rates_in_effect"]),
            "priced_utilities": len(priced), "priced_customers": pc,
            "priced_share": pc / total if total else 0.0,
            "ratio_p25": wquantile(pairs, 0.25), "ratio_median": wquantile(pairs, 0.5),
            "ratio_p75": wquantile(pairs, 0.75),
            "ratio_median_by_utility": wquantile([(r["ratio"], 1) for r in priced], 0.5),
            "abs_log_median": wquantile([(abs(math.log(v)), w) for v, w in pairs if v > 0], 0.5),
            "within_10pct": share(lambda x: abs(x - 1.0) <= 0.10),
            "within_25pct": share(lambda x: abs(x - 1.0) <= 0.25),
            "below_075": share(lambda x: x < 0.75),
            "above_125": share(lambda x: x > 1.25),
            "outside_half_double_utilities": len(far), "outside_half_double_utility_share":
                len(far) / len(priced) if priced else 0.0,
            "outside_half_double_customers": sum(r["customers"] for r in far)}


def summarize(rows, as_of, urdb_file, eia_file, moves=()):
    scoped = [r for r in rows if r["in_scope"]]
    core = [r for r in scoped if r["bundled_share"] >= MOSTLY_BUNDLED and r["eia_price"]]
    choice = [r for r in scoped if r["bundled_share"] < MOSTLY_BUNDLED and r["eia_price"]]
    s = {"tool": "urdb-price " + __version__, "as_of": ua.iso_date(as_of), "urdb_file": urdb_file,
         "eia_file": eia_file, "utilities": len(rows), "customers": sum(r["customers"] for r in rows),
         "in_scope_utilities": len(scoped), "in_scope_customers": sum(r["customers"] for r in scoped),
         "core": stats(core), "retail_choice": stats(choice), "moves": list(moves)}
    s["core_by_year"] = collections.OrderedDict(
        (g, stats([r for r in core if r["year_group"] == g])) for g in YEAR_GROUPS)
    s["core_by_listed"] = collections.OrderedDict(
        (k, stats([r for r in core if r["listed"] == v])) for k, v in (("listed", True), ("not listed", False)))
    owners = collections.OrderedDict()
    for o in sorted({r["ownership"] for r in core}):
        owners[o] = stats([r for r in core if r["ownership"] == o])
    s["core_by_ownership"] = owners
    unpriced = collections.Counter()
    for r in core:
        if r["ratio"] is None:
            unpriced[r["reason"]] += r["customers"]
    s["core_unpriced_by_reason"] = collections.OrderedDict(unpriced.most_common())
    big = sorted((r for r in core if r["ratio"] is not None and r["customers"] >= BIG), key=lambda r: r["ratio"])
    keys = ("eiaid", "name", "states", "ownership", "customers", "listed", "eia_price", "urdb_price", "ratio",
            "fixed_month", "kwh_month", "start", "rate_name", "label", "urdb_eiaid")
    s["lowest"] = [{k: r[k] for k in keys} for r in big[:20]]
    s["highest"] = [{k: r[k] for k in keys} for r in big[::-1][:20]]
    moved = {m["new"] for m in moves if m["applied"]}
    s["moved_to"] = [{k: r[k] for k in keys} for r in rows if r["eiaid"] in moved]
    return s


# ---------------------------------------------------------------- output

def pct(x):
    return "%.1f%%" % (100.0 * x)


def num(x, fmt="%.2f"):
    return "-" if x is None else fmt % x


STATS_HEAD = ["| group | utilities | customers | priced customers | p25 | median | p75 | median by utility | "
              "within 10% | within 25% | below 0.75 | above 1.25 | outside 0.5-2 (utilities) |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]


def stats_line(name, g):
    return "| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %d |" % (
        name, g["utilities"], "{:,.0f}".format(g["customers"]), pct(g["priced_share"]), num(g["ratio_p25"]),
        num(g["ratio_median"]), num(g["ratio_p75"]), num(g["ratio_median_by_utility"]), pct(g["within_10pct"]),
        pct(g["within_25pct"]), pct(g["below_075"]), pct(g["above_125"]), g["outside_half_double_utilities"])


RATE_HEAD = ["| EIA id | utility | states | customers | EIA $/kWh | URDB $/kWh | ratio | fixed $/month | "
             "kWh/month | effective | rate |", "|---:|---|---|---:|---:|---:|---:|---:|---:|---|---|"]


def rate_line(r):
    return "| %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | [%s](%s%s) |" % (
        r["eiaid"], r["name"], r["states"], "{:,.0f}".format(r["customers"]), num(r["eia_price"], "%.3f"),
        num(r["urdb_price"], "%.3f"), num(r["ratio"]), num(r["fixed_month"]), num(r["kwh_month"], "%.0f"),
        r["start"], r["rate_name"].replace("|", "/"), ua.RATE_URL, r["label"])


def render_markdown(s):
    lines = ["# URDB residential tariffs vs EIA-861 average prices (%s)" % s["tool"], "",
             "URDB %s read %s; EIA-861 %s. Ratio = bill per kWh from the URDB standard residential rate at the "
             "utility's average household use / EIA-861 bundled residential revenue per kWh. Core group: in-scope "
             "utilities where at least %d%% of residential customers are bundled. Shares of customers unless "
             "noted." % (s["urdb_file"], s["as_of"], s["eia_file"], int(100 * MOSTLY_BUNDLED)), "",
             "In scope: %d utilities, %s residential customers (of %d and %s)." % (
                 s["in_scope_utilities"], "{:,.0f}".format(s["in_scope_customers"]), s["utilities"],
                 "{:,.0f}".format(s["customers"])), ""]
    lines += STATS_HEAD
    lines.append(stats_line("core", s["core"]))
    lines.append(stats_line("retail choice (bundled < %d%%)" % int(100 * MOSTLY_BUNDLED), s["retail_choice"]))
    for title, key in (("Core, by the chosen rate's effective year", "core_by_year"),
                       ("Core, by OpenEI's annual-update list", "core_by_listed"),
                       ("Core, by ownership", "core_by_ownership")):
        lines += ["", "## " + title, ""] + STATS_HEAD
        for name, g in s[key].items():
            lines.append(stats_line(name, g))
    lines += ["", "## Core customers with no priced rate, by reason", "", "| reason | customers |", "|---|---:|"]
    for why, c in s["core_unpriced_by_reason"].items():
        lines.append("| %s | %s |" % (why, "{:,.0f}".format(c)))
    for title, key in (("Lowest ratios (core, %s+ customers)" % "{:,}".format(BIG), "lowest"),
                       ("Highest ratios (core, %s+ customers)" % "{:,}".format(BIG), "highest")):
        lines += ["", "## " + title, ""] + RATE_HEAD
        lines += [rate_line(r) for r in s[key]]
    if s.get("moves"):
        lines += ["", "## Rates moved to the EIA id they serve", "",
                  "| URDB id | to EIA id | URDB utility name contains | kind | rates moved | not moved because |",
                  "|---:|---:|---|---|---:|---|"]
        for m in s["moves"]:
            lines.append("| %d | %d | %s | %s | %d | %s |" % (m["old"], m["new"], m["match"], m["kind"],
                                                           m["rates_moved"], m["reason"] or "-"))
        lines += ["", "Utilities that received moved rates:", ""] + RATE_HEAD
        lines += [rate_line(r) for r in s.get("moved_to", [])]
    lines += ["", "A ratio far from 1 is a reason to look at the URDB entry, not proof it is wrong: EIA's average "
              "covers every residential rate and the year 2025, and this bills one flat month of average use.", ""]
    return "\n".join(lines)


CSV_FIELDS = ("eiaid", "name", "states", "ownership", "in_scope", "customers", "bundled_share", "listed",
              "eia_price", "kwh_month", "rates_in_effect", "label", "rate_name", "urdb_eiaid", "start", "year_group",
              "fixed_month", "urdb_price", "ratio", "reason")


def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_FIELDS)
        for r in rows:
            w.writerow(["" if r[f] is None else (int(r[f]) if isinstance(r[f], bool) else r[f]) for f in CSV_FIELDS])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data-dir", default="")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--as-of", required=True, help="ISO date a rate must be in effect on")
    ap.add_argument("--listed", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "listed_utilities.csv"))
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    as_of = ua.to_epoch(a.as_of)
    listed = fr.load_listed(a.listed)

    zpath = fr.largest(a.data_dir, ".zip")
    if not zpath:
        print("no EIA-861 zip under %r" % a.data_dir, file=sys.stderr)
        return 2
    with zipfile.ZipFile(zpath) as z:
        hits = sorted(n for n in z.namelist() if fr.SALES_FILE.search(n))
        if not hits:
            print("no Sales_Ult_Cust_YYYY.xlsx in %s" % zpath, file=sys.stderr)
            return 2
        sales_path = z.extract(hits[-1], tempfile.mkdtemp())
    _, _, rows = fr.sheet_rows(sales_path)
    sales, _ = fr.parse_sales(rows)
    eia = eia_utilities(sales)
    print("EIA-861 utilities: %d" % len(eia), flush=True)

    upath = ua.find_input(a.data_dir)
    if not upath:
        print("no URDB file under %r" % a.data_dir, file=sys.stderr)
        return 2
    cands = candidates(ua.iter_records(upath), as_of)
    print("URDB utilities with a residential rate in effect: %d" % len(cands), flush=True)
    cands, listed, moves = reassign(cands, eia, listed)
    for m in moves:
        print("move %(old)d -> %(new)d (%(match)s): %(rates_moved)d rates %(reason)s" % m, flush=True)

    joined = join(eia, cands, listed)
    s = summarize(joined, as_of, os.path.basename(upath), os.path.basename(hits[-1]), moves)
    with open(os.path.join(a.out_dir, "price.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=1)
    write_csv(joined, os.path.join(a.out_dir, "price.csv"))
    md = render_markdown(s)
    with open(os.path.join(a.out_dir, "price.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print(md, flush=True)
    return 0 if joined else 1


if __name__ == "__main__":
    sys.exit(main())
