"""urdb-sectors: URDB rate records whose own name disagrees with their sector.

MV2 of Munim, Inc. Made with AI agents. Apache-2.0.

Every URDB record carries a sector (Residential, Commercial, Industrial,
Lighting), and studies select tariffs by it: a residential bill model takes
the Residential records, a C&I study the Commercial and Industrial ones. The
value check (urdb-audit docs/values.md) found records filed as Residential
whose names say otherwise ("Industrial Time-of-Day Rate Schedule 9",
"General Service/Demand Interruptible > 1000"). This check counts such
records in the whole bulk file, both ways:

  RES_NAMED_NONRES   sector Residential; the name has a non-residential
                     word (non-residential, commercial, industrial, general service,
                     irrigation, lighting, school, ...) and no residential
                     word
  NONRES_NAMED_RES   sector Commercial or Industrial; the name has a
                     residential word (residential, domestic, home, ...)
                     and no non-residential word

Names with both kinds of word ("Residential and Farm Large General
Service") are counted but never flagged: many utilities offer one schedule
to both. A flag says the name and the sector disagree, not which is wrong;
the sample is read by hand against the record's own URDB page.

    python sector_names.py --data-dir=/data --out-dir=/out
"""

__version__ = "0.1.0"

import argparse
import collections
import csv
import json
import os
import random
import re
import sys

import urdb_audit as ua

RES = re.compile(r"(?<!non)(?<!non-)(?<!non )(?:resid|\bres\b)|domestic|dwelling|household|apartment|\bhomes?\b|"
                 r"\bhouse\b", re.I)
NONRES = re.compile(
    r"non[- ]?res|commercial|industrial|general\s+serv|\bgs\b|\bgs-?\d|large\s+power|small\s+power|power\s+service|"
    r"irrigat|pumping|street\s*light|lighting|security\s+light|area\s+light|outdoor\s+light|traffic|"
    r"school|church|government|public\s+authorit|business|oil\s*field|\bc\s*&\s*i\b", re.I)
NONRES_SECTORS = ("Commercial", "Industrial")
OID = re.compile(r"^[0-9a-f]{24}$")
SAMPLE_SEED = 20261018
SAMPLE_SIZE = 10
CREATED_GROUPS = ("before 2015", "2015-2019", "2020+", "unknown")
TOP_UTILITIES = 10


# ---------------------------------------------------------------- values

def words(name):
    """(has a residential word, has a non-residential word) for a rate name."""
    name = str(name or "")
    return bool(RES.search(name)), bool(NONRES.search(name))


def name_kind(sector, name):
    """'RES_NAMED_NONRES', 'NONRES_NAMED_RES' or '' for one record."""
    res, nonres = words(name)
    if sector == "Residential" and nonres and not res:
        return "RES_NAMED_NONRES"
    if sector in NONRES_SECTORS and res and not nonres:
        return "NONRES_NAMED_RES"
    return ""


def utility_id(v):
    """A positive integer EIA utility id, or None."""
    f = ua.number(v)
    if f is None or f != int(f) or f <= 0:
        return None
    return int(f)


def created_year(label):
    """The year a MongoDB ObjectId label was created (its first 4 bytes are epoch seconds), or None."""
    label = str(label or "").lower()
    if not OID.match(label):
        return None
    s = ua.iso_date(int(label[:8], 16))
    return int(s[:4]) if s else None


def created_group(year):
    if year is None:
        return "unknown"
    if year < 2015:
        return "before 2015"
    if year < 2020:
        return "2015-2019"
    return "2020+"


def has_demand(rec):
    """True when the record has a positive demand charge (time-of-use or flat)."""
    for field in ("demandratestructure", "flatdemandstructure"):
        periods = ua.read_structure(rec.get(field)) or []
        for period in periods:
            for tier in period or []:
                price = ua.tier_price(tier) if tier else None
                if price is not None and price > 0:
                    return True
    return False


# ---------------------------------------------------------------- reading

def rows(records):
    """One trimmed row per record, and the number of records read."""
    out, seen = [], 0
    for raw in records:
        seen += 1
        rec = ua.normalize({k: ua.unwrap(v) for k, v in raw.items()})
        sector = str(rec.get("sector") or "(none)")
        name = str(rec.get("name") or "")
        res, nonres = words(name)
        label = str(rec.get("label") or "")
        out.append({"label": label, "sector": sector, "name": name, "utility": str(rec.get("utility") or ""),
                    "eiaid": utility_id(rec.get("eiaid")), "approved": rec.get("approved") is not False,
                    "start": ua.iso_date(ua.to_epoch(rec.get("startdate"))), "created": created_year(label),
                    "res_word": res, "nonres_word": nonres, "kind": name_kind(sector, name),
                    "demand": has_demand(rec),
                    "demand_min": ua.number(rec.get("demandMin", rec.get("demandmin"))),
                    "description": " ".join(str(rec.get("description") or "").split())[:400]})
    return out, seen


# ---------------------------------------------------------------- summary

def rate(k, n):
    return k / n if n else None


def summarize(table, seen, source=""):
    s = {"tool": "urdb-sectors " + __version__, "source": source, "records": seen}
    sectors = collections.Counter(r["sector"] for r in table)
    s["sectors"] = dict(sectors.most_common())
    s["residential_with_eiaid"] = sum(1 for r in table if r["sector"] == "Residential" and r["eiaid"] is not None)
    words_by = collections.OrderedDict()
    for sec, _ in sectors.most_common():
        rs = [r for r in table if r["sector"] == sec]
        words_by[sec] = {"records": len(rs), "res_only": sum(1 for r in rs if r["res_word"] and not r["nonres_word"]),
                         "nonres_only": sum(1 for r in rs if r["nonres_word"] and not r["res_word"]),
                         "both": sum(1 for r in rs if r["res_word"] and r["nonres_word"]),
                         "neither": sum(1 for r in rs if not r["res_word"] and not r["nonres_word"])}
    s["name_words_by_sector"] = words_by
    flags = [r for r in table if r["kind"]]
    s["flags"] = dict(collections.Counter(r["kind"] for r in flags))
    res = [r for r in table if r["sector"] == "Residential"]
    rnn = [r for r in res if r["kind"] == "RES_NAMED_NONRES"]
    rest = [r for r in res if r["kind"] != "RES_NAMED_NONRES"]
    s["res_named_nonres"] = {
        "records": len(rnn), "share_of_residential": rate(len(rnn), len(res)),
        "approved": sum(1 for r in rnn if r["approved"]),
        "share_approved": rate(sum(1 for r in rnn if r["approved"]), len(rnn)),
        "utilities": len({(r["eiaid"], r["utility"]) for r in rnn}),
        "with_demand": sum(1 for r in rnn if r["demand"]),
        "share_with_demand": rate(sum(1 for r in rnn if r["demand"]), len(rnn)),
        "other_residential_share_with_demand": rate(sum(1 for r in rest if r["demand"]), len(rest)),
        "demand_min_50kw_or_more": sum(1 for r in rnn if (r["demand_min"] or 0) >= 50),
        "description_nonres_word": sum(1 for r in rnn if words(r["description"])[1]),
        "description_res_word": sum(1 for r in rnn if words(r["description"])[0]),
        "with_description": sum(1 for r in rnn if r["description"]),
    }
    by = collections.OrderedDict()
    for g in CREATED_GROUPS:
        n = sum(1 for r in res if created_group(r["created"]) == g)
        k = sum(1 for r in rnn if created_group(r["created"]) == g)
        by[g] = {"residential": n, "res_named_nonres": k, "rate": rate(k, n)}
    s["res_named_nonres_by_created"] = by
    top = collections.Counter((r["utility"], r["eiaid"]) for r in rnn).most_common(TOP_UTILITIES)
    s["top_utilities"] = [{"utility": u, "eiaid": e, "records": n} for (u, e), n in top]
    s["top_utilities_share"] = rate(sum(n for _, n in top), len(rnn))
    keyword = collections.Counter()
    for r in rnn:
        for m in NONRES.finditer(r["name"]):
            keyword[re.sub(r"\s+", " ", m.group(0).lower())] += 1
    s["res_named_nonres_keywords"] = dict(keyword.most_common(25))
    nnr = [r for r in table if r["kind"] == "NONRES_NAMED_RES"]
    s["nonres_named_res"] = {
        "records": len(nnr),
        "by_sector": dict(collections.Counter(r["sector"] for r in nnr)),
        "share_of_commercial_industrial": rate(len(nnr), sum(sectors[x] for x in NONRES_SECTORS)),
        "approved": sum(1 for r in nnr if r["approved"]),
        "utilities": len({(r["eiaid"], r["utility"]) for r in nnr}),
    }
    s["rule_violations"] = sum(1 for r in flags if name_kind(r["sector"], r["name"]) != r["kind"]
                               or (r["kind"] == "RES_NAMED_NONRES" and (r["res_word"] or not r["nonres_word"])))
    return s


def sample(table, kind="RES_NAMED_NONRES", k=SAMPLE_SIZE, seed=SAMPLE_SEED):
    """A reproducible random sample of one kind of flag, for reading by hand."""
    pool = sorted((r for r in table if r["kind"] == kind), key=lambda r: r["label"])
    return random.Random(seed).sample(pool, min(k, len(pool)))


# ---------------------------------------------------------------- output

CSV_FIELDS = ("kind", "sector", "name", "utility", "eiaid", "start", "created", "approved", "demand", "demand_min",
              "label", "description")


def write_csv(flags, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_FIELDS + ("url",))
        for r in flags:
            w.writerow(["" if r[k] is None else (int(r[k]) if isinstance(r[k], bool) else r[k]) for k in CSV_FIELDS]
                       + [ua.RATE_URL + r["label"]])


def cell(x):
    return str(x).replace("|", "/")


def flag_line(r):
    return "| %s | %s | %s | %s | %s | %s | [%s](%s%s) |" % (
        r["kind"], cell(r["utility"]), r["eiaid"] or "-", r["start"] or "-", "yes" if r["approved"] else "no",
        "yes" if r["demand"] else "no", cell(r["name"]), ua.RATE_URL, r["label"])


FLAG_HEAD = ["| kind | utility | EIA id | effective | approved | demand charge | rate |",
             "|---|---|---:|---|---|---|---|"]


def render_markdown(s, picked, nnr_picked):
    rnn = s["res_named_nonres"]
    lines = ["# URDB records whose name disagrees with their sector (%s)" % s["tool"], "",
             "%s: %d records. RES_NAMED_NONRES = sector Residential, name has a non-residential word and no "
             "residential word. NONRES_NAMED_RES = sector Commercial or Industrial, name has a residential word and "
             "no non-residential word. A flag says the name and the sector disagree, not which one is wrong." % (
                 s["source"], s["records"]), "",
             "## Name words by sector", "", "| sector | records | residential word only | non-residential only | "
             "both | neither |", "|---|---:|---:|---:|---:|---:|"]
    for sec, v in s["name_words_by_sector"].items():
        lines.append("| %s | %d | %d | %d | %d | %d |" % (sec, v["records"], v["res_only"], v["nonres_only"],
                                                         v["both"], v["neither"]))
    lines += ["", "| flag | records |", "|---|---:|"]
    for k, v in sorted(s["flags"].items()):
        lines.append("| %s | %d |" % (k, v))
    pct = lambda x: "-" if x is None else "%.2f%%" % (100 * x)
    lines += ["", "## Residential records named as non-residential", "",
              "%d records (%s of Residential) at %d utilities; %d approved (%s). With a demand charge: %s "
              "(other Residential records: %s). Minimum demand of 50 kW or more: %d. Description has a "
              "non-residential word: %d, a residential word: %d (of %d with a description)." % (
                  rnn["records"], pct(rnn["share_of_residential"]), rnn["utilities"], rnn["approved"],
                  pct(rnn["share_approved"]), pct(rnn["share_with_demand"]),
                  pct(rnn["other_residential_share_with_demand"]), rnn["demand_min_50kw_or_more"],
                  rnn["description_nonres_word"], rnn["description_res_word"], rnn["with_description"]), "",
              "| created (from id) | residential | flagged | rate |", "|---|---:|---:|---:|"]
    for g, v in s["res_named_nonres_by_created"].items():
        lines.append("| %s | %d | %d | %s |" % (g, v["residential"], v["res_named_nonres"], pct(v["rate"])))
    lines += ["", "Top %d utilities hold %s of these records:" % (TOP_UTILITIES, pct(s["top_utilities_share"])), "",
              "| utility | EIA id | records |", "|---|---:|---:|"]
    lines += ["| %s | %s | %d |" % (cell(u["utility"]), u["eiaid"] or "-", u["records"]) for u in s["top_utilities"]]
    lines += ["", "Words that matched: " + ", ".join("%s %d" % kv for kv in s["res_named_nonres_keywords"].items()),
              "", "## Random sample for reading by hand (seed %d)" % SAMPLE_SEED, ""] + FLAG_HEAD
    lines += [flag_line(r) for r in picked]
    nnr = s["nonres_named_res"]
    lines += ["", "## Commercial and Industrial records named as residential", "",
              "%d records (%s of Commercial + Industrial; %s) at %d utilities; %d approved." % (
                  nnr["records"], pct(nnr["share_of_commercial_industrial"]),
                  ", ".join("%s %d" % kv for kv in sorted(nnr["by_sector"].items())), nnr["utilities"],
                  nnr["approved"]), "", "Random sample (seed %d):" % SAMPLE_SEED, ""] + FLAG_HEAD
    lines += [flag_line(r) for r in nnr_picked]
    lines += ["", "Rule self-check violations: %d." % s["rule_violations"], "",
              "A flag is a reason to look at the record, not proof its sector is wrong.", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data-dir", default="")
    ap.add_argument("--out-dir", default="out")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    upath = ua.find_input(a.data_dir)
    if not upath:
        print("no URDB file under %r" % a.data_dir, file=sys.stderr)
        return 2
    table, seen = rows(ua.iter_records(upath))
    s = summarize(table, seen, os.path.basename(upath))
    picked = sample(table)
    nnr_picked = sample(table, "NONRES_NAMED_RES")
    s["sample"] = [r["label"] for r in picked]
    s["sample_nonres_named_res"] = [r["label"] for r in nnr_picked]
    flags = sorted((r for r in table if r["kind"]), key=lambda r: (r["kind"], r["utility"], r["name"], r["label"]))
    with open(os.path.join(a.out_dir, "sector_names.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=1)
    write_csv(flags, os.path.join(a.out_dir, "sector_names.csv"))
    md = render_markdown(s, picked, nnr_picked)
    with open(os.path.join(a.out_dir, "sector_names.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print(md, flush=True)
    return 0 if seen else 1


if __name__ == "__main__":
    sys.exit(main())
