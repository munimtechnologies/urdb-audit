"""urdb-values: residential URDB prices that disagree with the same utility's other rates.

MV2 of Munim, Inc. Made with AI agents. Apache-2.0.

urdb-audit 0.4.0 billed each utility's standard residential rate and compared it
with EIA-861; reading the three largest outliers by hand found entry errors
(an energy price of 0.503 $/kWh where the utility charges 0.069, 0.728 where it
charges 0.1095, a fixed charge of 8.34 $/day where the schedule says 1.23).
This check looks for such entries in every residential record (approved or
not, any date) without EIA, by comparing each record with the other residential
records URDB holds for the same EIA utility id:

  energy level   the median over periods of each period's first-tier price
                 (rate + adj), tiers in kWh only
  fixed charge   fixedchargefirstmeter as $/month (urdb_audit.monthly_fixed_charge)

A record is compared with the median of its peers (the utility's other
residential records with a value; at least MIN_PEERS of them). It is flagged
ENERGY_HIGH when its level is at least FACTOR times the peer median, ENERGY_LOW
at most 1/FACTOR of it, and FIXED_HIGH when its fixed charge is at least FACTOR
times the peer median and at least FIXED_GAP $/month above it. Each flag also
gets a signature: "x10" or "x100" when the ratio is near a power of ten (a
misplaced decimal or cents typed as dollars), "per day" when a fixed charge in
$/day would sit near the peer median if it were $/month.

A flag is a reason to look, not a verdict. Prices rise over the years, so an
old record next to new ones can differ for real, and a utility whose records
are all wrong in the same way is not caught. Thresholds are stated here so
anyone can move them.

    python value_flags.py --data-dir=/data --out-dir=/out
"""

__version__ = "0.1.0"

import argparse
import collections
import csv
import json
import os
import random
import re
import statistics
import sys

import urdb_audit as ua

FACTOR = 4.0
MIN_PEERS = 3
FIXED_GAP = 20.0     # $/month
SAMPLE_SEED = 20261017
SAMPLE_SIZE = 10
OID = re.compile(r"^[0-9a-f]{24}$")
SIGNATURES = (("x10", 7.0, 14.0), ("x100", 70.0, 140.0))
CREATED_GROUPS = ("before 2015", "2015-2019", "2020+", "unknown")


# ---------------------------------------------------------------- values

def utility_id(v):
    """A positive integer EIA utility id, or None."""
    f = ua.number(v)
    if f is None or f != int(f) or f <= 0:
        return None
    return int(f)


def energy_level(rec):
    """Median over periods of the first tier's price, or None (no periods, a non-kWh tier, no price)."""
    periods = ua.read_structure(rec.get("energyratestructure"))
    if not periods:
        return None
    firsts = []
    for period in periods:
        if not period or not period[0]:
            continue
        tier = period[0]
        unit = " ".join(str(tier.get("unit") or "kWh").split()).lower()
        if unit not in ("kwh", "kwh daily"):
            return None
        price = ua.tier_price(tier)
        if price is not None:
            firsts.append(price)
    return statistics.median(firsts) if firsts else None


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


def signature(ratio, kind="", raw=None, units="", peer=None):
    """'per day', 'x10', 'x100' or '' for a flagged ratio.

    'per day': a FIXED_HIGH charge in $/day whose number, read as $/month, is within a factor 2 of the peer median.
    """
    if kind == "FIXED_HIGH" and units == "$/day" and raw is not None and peer and peer / 2.0 <= raw <= peer * 2.0:
        return "per day"
    r = ratio if ratio >= 1 else (1.0 / ratio if ratio > 0 else 0.0)
    for name, lo, hi in SIGNATURES:
        if lo <= r <= hi:
            return name
    return ""


def peer_median(values, i):
    """Median of values without the i-th, or None when fewer than MIN_PEERS remain."""
    rest = values[:i] + values[i + 1:]
    return statistics.median(rest) if len(rest) >= MIN_PEERS else None


# ---------------------------------------------------------------- reading

def residential(records):
    """Per EIA id, residential records trimmed to what the check needs."""
    out = collections.defaultdict(list)
    seen = 0
    for raw in records:
        seen += 1
        rec = ua.normalize({k: ua.unwrap(v) for k, v in raw.items()})
        if rec.get("sector") != "Residential":
            continue
        eid = utility_id(rec.get("eiaid"))
        if eid is None:
            continue
        units = str(rec.get("fixedchargeunits") or "$/month").strip().lower()
        out[eid].append({"label": str(rec.get("label") or ""), "utility": str(rec.get("utility") or ""),
                         "name": str(rec.get("name") or ""),
                         "start": ua.iso_date(ua.to_epoch(rec.get("startdate"))),
                         "approved": rec.get("approved") is not False,
                         "energy": energy_level(rec), "fixed": ua.monthly_fixed_charge(rec),
                         "fixed_raw": ua.number(rec.get("fixedchargefirstmeter")), "fixed_units": units})
    return out, seen


# ---------------------------------------------------------------- flags

def flag_utility(eid, recs):
    """Flags for one utility's residential records."""
    out = []
    for field in ("energy", "fixed"):
        idx = [i for i, r in enumerate(recs) if r[field] is not None and r[field] > 0]
        values = [recs[i][field] for i in idx]
        for j, i in enumerate(idx):
            peer = peer_median(values, j)
            if not peer:
                continue
            r = recs[i]
            ratio = r[field] / peer
            kind = ""
            if field == "energy" and ratio >= FACTOR:
                kind = "ENERGY_HIGH"
            elif field == "energy" and ratio <= 1.0 / FACTOR:
                kind = "ENERGY_LOW"
            elif field == "fixed" and ratio >= FACTOR and r[field] - peer >= FIXED_GAP:
                kind = "FIXED_HIGH"
            if not kind:
                continue
            out.append(dict(r, eiaid=eid, kind=kind, value=r[field], peer_median=peer, peers=len(values) - 1,
                            ratio=ratio, created=created_year(r["label"]),
                            signature=signature(ratio, kind, r["fixed_raw"], r["fixed_units"], peer)))
    return out


def checked(groups):
    """Per field, the records that had enough peers to be checked."""
    n = collections.Counter()
    by_created = collections.Counter()
    by_units = collections.Counter()
    for recs in groups.values():
        for field in ("energy", "fixed"):
            idx = [i for i, r in enumerate(recs) if r[field] is not None and r[field] > 0]
            if len(idx) - 1 >= MIN_PEERS:
                n[field] += len(idx)
                for i in idx:
                    by_created[(field, created_group(created_year(recs[i]["label"])))] += 1
                    if field == "fixed":
                        by_units[recs[i]["fixed_units"]] += 1
    return n, by_created, by_units


def summarize(groups, flags, seen, source=""):
    n, by_created, by_units = checked(groups)
    kinds = collections.Counter(f["kind"] for f in flags)
    s = {"tool": "urdb-values " + __version__, "source": source, "records": seen,
         "residential_records": sum(len(v) for v in groups.values()), "utilities": len(groups),
         "factor": FACTOR, "min_peers": MIN_PEERS, "fixed_gap": FIXED_GAP,
         "checked": dict(n), "flags": dict(kinds),
         "flagged_utilities": len({f["eiaid"] for f in flags}),
         "flagged_approved": sum(1 for f in flags if f["approved"])}
    high = [f for f in flags if f["kind"] == "ENERGY_HIGH"]
    s["energy_high_ratio_bins"] = collections.OrderedDict(
        (name, sum(1 for f in high if lo <= f["ratio"] < hi))
        for name, lo, hi in (("4-7", 4, 7), ("7-14", 7, 14), ("14-70", 14, 70), ("70-140", 70, 140),
                             ("140+", 140, float("inf"))))
    s["signatures"] = {k: dict(collections.Counter(f["signature"] or "none" for f in flags if f["kind"] == k))
                       for k in sorted(kinds)}
    rate = collections.OrderedDict()
    for g in CREATED_GROUPS:
        c = by_created[("energy", g)]
        k = sum(1 for f in high if created_group(f["created"]) == g)
        rate[g] = {"checked": c, "energy_high": k, "rate": k / c if c else None}
    s["energy_high_by_created"] = rate
    fixed_high = [f for f in flags if f["kind"] == "FIXED_HIGH"]
    total_fixed = sum(by_units.values())
    day_all = by_units.get("$/day", 0)
    day_flag = sum(1 for f in fixed_high if f["fixed_units"] == "$/day")
    s["fixed_units"] = {"checked": total_fixed, "checked_per_day": day_all,
                        "share_per_day_checked": day_all / total_fixed if total_fixed else None,
                        "flagged": len(fixed_high), "flagged_per_day": day_flag,
                        "share_per_day_flagged": day_flag / len(fixed_high) if fixed_high else None}
    return s


def sample(flags, kind="ENERGY_HIGH", k=SAMPLE_SIZE, seed=SAMPLE_SEED):
    """A reproducible random sample of flags of one kind, for reading by hand."""
    pool = sorted((f for f in flags if f["kind"] == kind), key=lambda f: f["label"])
    return random.Random(seed).sample(pool, min(k, len(pool)))


# ---------------------------------------------------------------- output

CSV_FIELDS = ("kind", "signature", "ratio", "value", "peer_median", "peers", "eiaid", "utility", "name", "start",
              "created", "approved", "fixed_raw", "fixed_units", "label")


def write_csv(flags, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(CSV_FIELDS + ("url",))
        for f in flags:
            w.writerow(["" if f[k] is None else (int(f[k]) if isinstance(f[k], bool) else f[k]) for k in CSV_FIELDS]
                       + [ua.RATE_URL + f["label"]])


def flag_line(f):
    return "| %s | %s | %.2f | %.4g | %.4g | %d | %d | %s | %s | %s | [%s](%s%s) |" % (
        f["kind"], f["signature"] or "-", f["ratio"], f["value"], f["peer_median"], f["peers"], f["eiaid"],
        f["utility"].replace("|", "/"), f["start"], "yes" if f["approved"] else "no", f["name"].replace("|", "/"),
        ua.RATE_URL, f["label"])


FLAG_HEAD = ["| kind | signature | ratio | value | peer median | peers | EIA id | utility | effective | approved | rate |",
             "|---|---|---:|---:|---:|---:|---:|---|---|---|---|"]


def render_markdown(s, flags, picked):
    lines = ["# URDB residential records that disagree with the same utility's other rates (%s)" % s["tool"], "",
             "%s: %d records, %d residential with an EIA id, %d utilities. A record is compared with the median of "
             "the utility's other residential records (at least %d). Energy level = median of each period's "
             "first-tier price; fixed charge in $/month. Flags: ENERGY_HIGH (>= %gx), ENERGY_LOW (<= 1/%g), "
             "FIXED_HIGH (>= %gx and >= $%g/month above)." % (
                 s["source"], s["records"], s["residential_records"], s["utilities"], s["min_peers"], s["factor"],
                 s["factor"], s["factor"], s["fixed_gap"]), "",
             "| | energy | fixed |", "|---|---:|---:|",
             "| records checked | %d | %d |" % (s["checked"].get("energy", 0), s["checked"].get("fixed", 0)),
             "", "| flag | records |", "|---|---:|"]
    for k, v in sorted(s["flags"].items()):
        lines.append("| %s | %d |" % (k, v))
    lines += ["", "Flagged utilities: %d. Flagged records that are approved: %d." % (
        s["flagged_utilities"], s["flagged_approved"]), "",
              "## ENERGY_HIGH by ratio", "", "| ratio | records |", "|---|---:|"]
    for k, v in s["energy_high_ratio_bins"].items():
        lines.append("| %s | %d |" % (k, v))
    lines += ["", "## ENERGY_HIGH by when the record was created (from its id)", "",
              "| created | checked | flagged | rate |", "|---|---:|---:|---:|"]
    for g, v in s["energy_high_by_created"].items():
        lines.append("| %s | %d | %d | %s |" % (g, v["checked"], v["energy_high"],
                                               "-" if v["rate"] is None else "%.2f%%" % (100 * v["rate"])))
    fu = s["fixed_units"]
    lines += ["", "## Fixed charges in $/day", "",
              "Checked: %d fixed charges, %d in $/day. FIXED_HIGH: %d, %d in $/day." % (
                  fu["checked"], fu["checked_per_day"], fu["flagged"], fu["flagged_per_day"]), "",
              "## Random sample of ENERGY_HIGH for reading by hand (seed %d)" % SAMPLE_SEED, ""] + FLAG_HEAD
    lines += [flag_line(f) for f in picked]
    lines += ["", "## Largest ratios", ""] + FLAG_HEAD
    lines += [flag_line(f) for f in sorted(flags, key=lambda f: -max(f["ratio"], 1 / f["ratio"]))[:30]]
    lines += ["", "A flag is a reason to look at the entry, not proof it is wrong.", ""]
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
    groups, seen = residential(ua.iter_records(upath))
    print("records %d; residential utilities %d" % (seen, len(groups)), flush=True)
    flags = []
    for eid in sorted(groups):
        flags.extend(flag_utility(eid, groups[eid]))
    flags.sort(key=lambda f: (f["kind"], -f["ratio"], f["label"]))
    s = summarize(groups, flags, seen, os.path.basename(upath))
    picked = sample(flags)
    s["sample"] = [f["label"] for f in picked]
    with open(os.path.join(a.out_dir, "value_flags.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=1)
    write_csv(flags, os.path.join(a.out_dir, "value_flags.csv"))
    md = render_markdown(s, flags, picked)
    with open(os.path.join(a.out_dir, "value_flags.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print(md, flush=True)
    return 0 if seen else 1


if __name__ == "__main__":
    sys.exit(main())
