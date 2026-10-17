"""urdb-audit: an open structural audit of the U.S. Utility Rate Database.

MV2 of Munim, Inc. Made with AI agents. Apache-2.0.

The Utility Rate Database (URDB, apps.openei.org/USURDB, CC0) holds the
tariffs that REopt, SAM, dGen and many bill calculators price electricity
with. A tariff is billed by looking up, for every hour of every month, a
period index in a 12 x 24 weekday or weekend schedule, then the tiers of that
period in energyratestructure (and the same for demand charges). This module
reads the bulk download and checks every rate record in it (approved or not)
against the rules the URDB API documentation states:

  error   the rate cannot be billed as documented: a schedule that is not
          12 x 24 integers, a schedule that points at a period the structure
          does not have, a missing schedule for a structure that needs one, a
          period with no tiers, a tier that can never be reached (an earlier
          tier has no max, or a later max is not larger), flat-demand months
          that are not 12 period indices, an end date before the start date.
  review  legal but implausible: an energy price above $1/kWh or below zero,
          a demand price above $100/kW or below zero, a residential fixed
          charge above $500/month, a tier with no rate, a defined period no
          hour uses, flat-demand periods with no months, or no charge at all.

The bulk download names its fields differently from the API (energyRateStrux,
energyWeekdaySched, effectiveDate, utilityName, ...) and wraps each period's
tiers in an object ({"energyRateTiers": [...]}). normalize() maps a bulk record
to the API's names and shapes before any check runs; 0.1.0 did not, so it read
no charges at all from the bulk file.

A flag is a reason to look, not a verdict: utilities do publish odd tariffs,
and the review thresholds are judgement calls stated here so anyone can move
them. Standard library only (ijson is used for the bulk file when present).

    python urdb_audit.py --data-dir=/data --out-dir=/out
"""

__version__ = "0.1.2"

import argparse
import collections
import csv
import datetime
import gzip
import json
import math
import os
import sys
import tempfile
import urllib.request

SOURCE_URL = "https://apps.openei.org/USURDB/download/usurdb.json.gz"
RATE_URL = "https://apps.openei.org/USURDB/rate/view/"

ENERGY_PRICE_MAX = 1.0      # $/kWh
DEMAND_PRICE_MAX = 100.0    # $/kW
RES_FIXED_MONTHLY_MAX = 500.0
DAYS_PER_MONTH = 365.25 / 12
EPOCH = datetime.datetime(1970, 1, 1, tzinfo=datetime.timezone.utc)

ERRORS = {
    "DATES_END_BEFORE_START",
}
for _kind in ("ENERGY", "DEMAND", "FLATDEMAND"):
    ERRORS.update(_kind + s for s in (
        "_STRUCTURE_MALFORMED", "_EMPTY_PERIOD", "_TIER_UNREACHABLE",
        "_TIER_MAX_NOT_INCREASING", "_PERIOD_OUT_OF_RANGE"))
for _kind in ("ENERGY", "DEMAND"):
    ERRORS.update(_kind + s for s in ("_SCHEDULE_MISSING", "_SCHEDULE_SHAPE"))
ERRORS.add("FLATDEMAND_MONTHS_SHAPE")

PRICE_LIMITS = {
    "ENERGY": (ENERGY_PRICE_MAX, "ENERGY_PRICE_OVER_1"),
    "DEMAND": (DEMAND_PRICE_MAX, "DEMAND_PRICE_OVER_100"),
    "FLATDEMAND": (DEMAND_PRICE_MAX, "FLATDEMAND_PRICE_OVER_100"),
}

BILLED_SECTORS = ("Residential", "Commercial", "Industrial")

# Bulk-download field -> API field. Fields not listed keep their name.
BULK_FIELDS = {
    "_id": "label",
    "utilityName": "utility",
    "eiaId": "eiaid",
    "rateName": "name",
    "effectiveDate": "startdate",
    "endDate": "enddate",
    "energyRateStrux": "energyratestructure",
    "energyWeekdaySched": "energyweekdayschedule",
    "energyWeekendSched": "energyweekendschedule",
    "demandRateStrux": "demandratestructure",
    "demandWeekdaySched": "demandweekdayschedule",
    "demandWeekendSched": "demandweekendschedule",
    "flatDemandStrux": "flatdemandstructure",
    "flatDemandMonths": "flatdemandmonths",
    "fixedChargeFirstMeter": "fixedchargefirstmeter",
    "fixedChargeUnits": "fixedchargeunits",
    "minCharge": "mincharge",
}
STRUCTURE_FIELDS = ("energyratestructure", "demandratestructure", "flatdemandstructure")
BULK_STRUCTURES = ("energyRateStrux", "demandRateStrux", "flatDemandStrux", "coincidentRateStrux")


def severity(code):
    return "error" if code in ERRORS else "review"


# ---------------------------------------------------------------- values

def unwrap(v):
    """Plain Python values from JSON that may use MongoDB extended JSON."""
    if isinstance(v, dict):
        if len(v) == 1:
            (key, inner), = v.items()
            if key == "$oid":
                return str(inner)
            if key in ("$numberLong", "$numberInt"):
                return int(inner)
            if key in ("$numberDouble", "$numberDecimal"):
                return float(inner)
            if key == "$date":
                return unwrap(inner)
        return {k: unwrap(x) for k, x in v.items()}
    if isinstance(v, list):
        return [unwrap(x) for x in v]
    if v is None or isinstance(v, (str, bool, int, float)):
        return v
    try:
        return float(v)  # Decimal from ijson
    except (TypeError, ValueError):
        return v


def as_json(v):
    """Parse a JSON-in-a-string field; other values pass through."""
    if isinstance(v, str):
        s = v.strip()
        if s[:1] in ("[", "{"):
            try:
                return json.loads(s)
            except ValueError:
                return v
    return v


def bulk_periods(v):
    """API-shaped periods (lists of tiers) from bulk {"...Tiers": [...]} objects.

    A period object with no list under a key ending in "Tiers" becomes an empty
    period; anything that is not a list passes through for read_structure to judge.
    """
    v = as_json(v)
    if not isinstance(v, list):
        return v
    out = []
    for p in v:
        if isinstance(p, dict):
            tiers = [x for k, x in p.items() if k.lower().endswith("tiers") and isinstance(x, list)]
            p = tiers[0] if tiers else []
        out.append(p)
    return out


def normalize(rec):
    """A rate record with the API's field names and period shapes.

    Records already in API form pass through unchanged. When a record holds both
    names for one field, the first one met wins.
    """
    out = {}
    for k, v in rec.items():
        name = BULK_FIELDS.get(k, k)
        if name in out:
            continue
        if name in STRUCTURE_FIELDS and k != name:
            v = bulk_periods(v)
        out[name] = v
    return out


def number(v):
    """A finite float, or None."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        f = float(v)
    else:
        try:
            f = float(str(v).strip())
        except ValueError:
            return None
    return f if math.isfinite(f) else None


def to_epoch(v):
    """Seconds since 1970 from epoch seconds, epoch ms or an ISO string."""
    f = number(v)
    if f is not None:
        return f / 1000.0 if abs(f) > 1e11 else f
    if isinstance(v, str) and v.strip():
        s = v.strip().replace("Z", "+00:00")
        try:
            d = datetime.datetime.fromisoformat(s)
        except ValueError:
            return None
        if d.tzinfo is None:
            d = d.replace(tzinfo=datetime.timezone.utc)
        return d.timestamp()
    return None


def iso_date(epoch):
    if epoch is None:
        return ""
    try:
        return (EPOCH + datetime.timedelta(seconds=epoch)).date().isoformat()
    except OverflowError:
        return ""


def _index(x):
    f = number(x)
    if f is None or f != int(f):
        return None
    return int(f)


def read_schedule(value):
    """The 12 x 24 period indices of a schedule, or None if it isn't one."""
    rows = as_json(value)
    if not isinstance(rows, list) or len(rows) != 12:
        return None
    out = []
    for row in rows:
        row = as_json(row)
        if not isinstance(row, list) or len(row) != 24:
            return None
        idx = [_index(x) for x in row]
        if None in idx:
            return None
        out.append(idx)
    return out


def read_structure(value):
    """Periods, each a list of tiers (a dict, or None for a malformed tier).

    [] when the field is absent or empty; None when it isn't a list of lists.
    """
    s = as_json(value)
    if s is None or s == "" or s == []:
        return []
    if not isinstance(s, list):
        return None
    periods = []
    for p in s:
        p = as_json(p)
        if not isinstance(p, list):
            return None
        periods.append([t if isinstance(t, dict) else None for t in p])
    return periods


def tier_price(tier):
    """rate + adj of a tier, or None when it has neither."""
    rate, adj = number(tier.get("rate")), number(tier.get("adj"))
    if rate is None and adj is None:
        return None
    return (rate or 0.0) + (adj or 0.0)


# ---------------------------------------------------------------- checks

def period_problems(period, kind, p):
    """(code, detail) pairs for the tiers of one period."""
    if not period:
        return [(kind + "_EMPTY_PERIOD", "period %d has no tiers" % p)]
    out = []
    limit, over_code = PRICE_LIMITS[kind]
    prev_max = prev_unit = None
    for i, tier in enumerate(period):
        tier = tier or {}
        price = tier_price(tier)
        if price is None:
            out.append((kind + "_TIER_NO_PRICE", "period %d tier %d has no rate or adj" % (p, i)))
        elif price > limit:
            out.append((over_code, "period %d tier %d price %g" % (p, i, price)))
        elif price < 0:
            out.append((kind + "_PRICE_NEGATIVE", "period %d tier %d price %g" % (p, i, price)))
        mx = number(tier.get("max"))
        unit = tier.get("unit")
        if mx is None and i < len(period) - 1:
            out.append((kind + "_TIER_UNREACHABLE",
                        "period %d tier %d has no max but %d tier(s) follow"
                        % (p, i, len(period) - 1 - i)))
        if mx is not None and prev_max is not None and unit == prev_unit and mx <= prev_max:
            out.append((kind + "_TIER_MAX_NOT_INCREASING",
                        "period %d tier %d max %g <= tier %d max %g" % (p, i, mx, i - 1, prev_max)))
        prev_max, prev_unit = mx, unit
    return out


def scheduled_checks(rec, kind, struct_field, weekday_field, weekend_field):
    """Checks for a structure that 12 x 24 weekday/weekend schedules index."""
    periods = read_structure(rec.get(struct_field))
    if periods is None:
        return [(kind + "_STRUCTURE_MALFORMED", "%s is not a list of periods" % struct_field)]
    if not periods:
        return []
    out = []
    for p, period in enumerate(periods):
        out.extend(period_problems(period, kind, p))
    used, both_read = set(), True
    for field, day in ((weekday_field, "weekday"), (weekend_field, "weekend")):
        raw = rec.get(field)
        if raw is None or raw == "" or raw == []:
            out.append((kind + "_SCHEDULE_MISSING", "%s schedule missing" % day))
            both_read = False
            continue
        sched = read_schedule(raw)
        if sched is None:
            out.append((kind + "_SCHEDULE_SHAPE", "%s schedule is not 12 x 24 integers" % day))
            both_read = False
            continue
        bad = sorted({x for row in sched for x in row if x < 0 or x >= len(periods)})
        if bad:
            out.append((kind + "_PERIOD_OUT_OF_RANGE",
                        "%s schedule uses period(s) %s; %s has %d"
                        % (day, ",".join(map(str, bad)), struct_field, len(periods))))
        used.update(x for row in sched for x in row)
    if both_read:
        unused = [p for p in range(len(periods)) if p not in used]
        if unused:
            out.append((kind + "_PERIOD_UNUSED", "period(s) %s used by no hour"
                        % ",".join(map(str, unused))))
    return out


def flat_demand_checks(rec):
    periods = read_structure(rec.get("flatdemandstructure"))
    if periods is None:
        return [("FLATDEMAND_STRUCTURE_MALFORMED", "flatdemandstructure is not a list of periods")]
    if not periods:
        return []
    out = []
    for p, period in enumerate(periods):
        out.extend(period_problems(period, "FLATDEMAND", p))
    months = as_json(rec.get("flatdemandmonths"))
    if months is None or months == "" or months == []:
        out.append(("FLATDEMAND_MONTHS_MISSING", "flatdemandmonths missing"))
        return out
    idx = [_index(m) for m in months] if isinstance(months, list) else []
    if len(idx) != 12 or None in idx:
        out.append(("FLATDEMAND_MONTHS_SHAPE", "flatdemandmonths is not 12 integers"))
        return out
    bad = sorted({x for x in idx if x < 0 or x >= len(periods)})
    if bad:
        out.append(("FLATDEMAND_PERIOD_OUT_OF_RANGE",
                    "flatdemandmonths uses period(s) %s; flatdemandstructure has %d"
                    % (",".join(map(str, bad)), len(periods))))
    return out


def monthly_fixed_charge(rec):
    amount = number(rec.get("fixedchargefirstmeter"))
    if amount is None:
        return None
    units = str(rec.get("fixedchargeunits") or "$/month").strip().lower()
    if units == "$/day":
        return amount * DAYS_PER_MONTH
    if units == "$/year":
        return amount / 12.0
    return amount


def audit_rate(rec):
    """All (code, detail) flags for one URDB rate record (API field names)."""
    out = []
    out += scheduled_checks(rec, "ENERGY", "energyratestructure",
                            "energyweekdayschedule", "energyweekendschedule")
    out += scheduled_checks(rec, "DEMAND", "demandratestructure",
                            "demandweekdayschedule", "demandweekendschedule")
    out += flat_demand_checks(rec)
    start, end = to_epoch(rec.get("startdate")), to_epoch(rec.get("enddate"))
    if start is not None and end is not None and end < start:
        out.append(("DATES_END_BEFORE_START", "end %s before start %s" % (iso_date(end), iso_date(start))))
    fixed = monthly_fixed_charge(rec)
    sector = rec.get("sector")
    if fixed is not None and fixed < 0:
        out.append(("FIXED_CHARGE_NEGATIVE", "fixed charge %g $/month" % fixed))
    elif fixed is not None and sector == "Residential" and fixed > RES_FIXED_MONTHLY_MAX:
        out.append(("FIXED_CHARGE_HIGH_RESIDENTIAL", "fixed charge %.2f $/month" % fixed))
    if sector in BILLED_SECTORS:
        charged = any(read_structure(rec.get(f)) for f in STRUCTURE_FIELDS)
        if not charged and not fixed and not number(rec.get("mincharge")):
            out.append(("NO_CHARGES", "no energy, demand, fixed or minimum charge"))
    return out


# ---------------------------------------------------------------- loading

def _open(path):
    return gzip.open(path, "rb") if path.endswith(".gz") else open(path, "rb")


def _head(path, n=1 << 20):
    with _open(path) as fh:
        return fh.read(n)


def _is_rate_line(text):
    """True when one line holds a whole rate record (JSON lines), not a wrapper."""
    try:
        obj = json.loads(text)
    except ValueError:
        return False
    if not isinstance(obj, dict):
        return False
    return not any(isinstance(obj.get(k), list) for k in ("items", "data", "rates"))


def _records_in(doc):
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict):
        for key in ("items", "data", "rates"):
            if isinstance(doc.get(key), list):
                return doc[key]
    raise ValueError("no list of rate records found")


def iter_records(path):
    """Rate records from a JSON array, an {"items": [...]} object or JSON lines."""
    head = _head(path).lstrip()
    if head[:1] == b"{" and _is_rate_line(head.split(b"\n", 1)[0].strip().rstrip(b",")):
        with _open(path) as fh:
            for line in fh:
                line = line.strip().rstrip(b",")
                if line[:1] == b"{":
                    yield json.loads(line)
        return
    try:
        import ijson
    except ImportError:
        ijson = None
    if ijson is not None:
        n = 0
        with _open(path) as fh:
            for rec in ijson.items(fh, "item" if head[:1] == b"[" else "items.item"):
                n += 1
                yield rec
        if n:
            return
    with _open(path) as fh:
        doc = json.load(fh)
    for rec in _records_in(doc):
        yield rec


def find_input(data_dir):
    best = None
    for root, _, files in os.walk(data_dir or "."):
        for f in files:
            if f.endswith((".json.gz", ".json", ".jsonl", ".jsonl.gz")):
                path = os.path.join(root, f)
                if best is None or os.path.getsize(path) > os.path.getsize(best):
                    best = path
    return best


# ---------------------------------------------------------------- summary

def rate_row(rec, as_of):
    """The fields the summary keeps for one rate, plus its flags."""
    rec = normalize({k: unwrap(v) for k, v in rec.items()})
    try:
        flags = audit_rate(rec)
    except Exception as exc:  # one odd record must not stop the census
        flags = [("AUDIT_EXCEPTION", "%s: %s" % (type(exc).__name__, exc))]
    codes = collections.OrderedDict()
    for code, detail in flags:
        codes.setdefault(code, [detail, 0])[1] += 1
    end = to_epoch(rec.get("enddate"))
    label = rec.get("label") or ""
    eiaid = rec.get("eiaid")
    if isinstance(eiaid, float) and eiaid.is_integer():
        eiaid = int(eiaid)
    return {
        "label": str(label),
        "utility": str(rec.get("utility") or ""),
        "eiaid": "" if eiaid is None else str(eiaid),
        "name": str(rec.get("name") or ""),
        "sector": str(rec.get("sector") or "(none)"),
        "startdate": iso_date(to_epoch(rec.get("startdate"))),
        "enddate": iso_date(end),
        "current": end is None or end > as_of,
        "codes": codes,
    }


def summarize(rows, as_of, source="", examples=5):
    sectors = collections.defaultdict(lambda: {"all": 0, "current": 0})
    codes = {}
    any_err = {"all": 0, "current": 0}
    any_rev = {"all": 0, "current": 0}
    by_util = collections.defaultdict(lambda: {"current_records": 0, "current_with_error": 0})
    for r in rows:
        cur = r["current"]
        s = sectors[r["sector"]]
        s["all"] += 1
        s["current"] += cur
        sev = {severity(c) for c in r["codes"]}
        for name, bucket in (("error", any_err), ("review", any_rev)):
            if name in sev:
                bucket["all"] += 1
                bucket["current"] += cur
        if cur:
            u = by_util[(r["utility"], r["eiaid"])]
            u["current_records"] += 1
            u["current_with_error"] += "error" in sev
        for code, (detail, _) in r["codes"].items():
            c = codes.setdefault(code, {"severity": severity(code), "all": 0, "current": 0,
                                        "current_by_sector": collections.Counter(), "examples": []})
            c["all"] += 1
            if cur:
                c["current"] += 1
                c["current_by_sector"][r["sector"]] += 1
            c["examples"].append((not cur, r["label"], r, detail))
    for c in codes.values():
        c["examples"].sort(key=lambda e: (e[0], e[1]))
        c["examples"] = [{"label": r["label"], "utility": r["utility"], "name": r["name"],
                          "sector": r["sector"], "current": r["current"], "detail": d,
                          "url": RATE_URL + r["label"]} for _, _, r, d in c["examples"][:examples]]
        c["current_by_sector"] = dict(sorted(c["current_by_sector"].items()))
    top = sorted(((k, v) for k, v in by_util.items() if v["current_with_error"]),
                 key=lambda kv: (-kv[1]["current_with_error"], kv[0]))[:20]
    n = len(rows)
    return {
        "tool": "urdb-audit " + __version__,
        "source": source,
        "as_of": iso_date(as_of),
        "n_records": n,
        "n_current": sum(r["current"] for r in rows),
        "sectors": dict(sorted(sectors.items())),
        "records_with_error": any_err,
        "records_with_review": any_rev,
        "codes": dict(sorted(codes.items(), key=lambda kv: (kv[1]["severity"], -kv[1]["all"], kv[0]))),
        "top_utilities_current_errors": [dict(utility=k[0], eiaid=k[1], **v) for k, v in top],
    }


def pct(a, b):
    return "%.2f%%" % (100.0 * a / b) if b else "n/a"


def render_markdown(s):
    n, nc = s["n_records"], s["n_current"]
    lines = [
        "# URDB structural audit (%s)" % s["tool"],
        "",
        "Source: %s, read %s. Records: %d rate records (approved or not), %d current (no end date, or one after %s)."
        % (s["source"] or "URDB bulk download", s["as_of"], n, nc, s["as_of"]),
        "",
        "- Rates with at least one **error** (cannot be billed as documented): %d of %d (%s); current %d of %d (%s)."
        % (s["records_with_error"]["all"], n, pct(s["records_with_error"]["all"], n),
           s["records_with_error"]["current"], nc, pct(s["records_with_error"]["current"], nc)),
        "- Rates with at least one **review** flag: %d (%s); current %d (%s)."
        % (s["records_with_review"]["all"], pct(s["records_with_review"]["all"], n),
           s["records_with_review"]["current"], pct(s["records_with_review"]["current"], nc)),
        "",
        "| check | severity | rates | current | current by sector | example |",
        "|---|---|---:|---:|---|---|",
    ]
    for code, c in s["codes"].items():
        ex = c["examples"][0] if c["examples"] else None
        exs = "[%s](%s): %s" % (ex["label"], ex["url"], ex["detail"]) if ex else ""
        bys = ", ".join("%s %d" % kv for kv in c["current_by_sector"].items())
        lines.append("| %s | %s | %d | %d | %s | %s |" % (code, c["severity"], c["all"], c["current"], bys, exs))
    lines += ["", "## Sectors", "", "| sector | rates | current |", "|---|---:|---:|"]
    for k, v in s["sectors"].items():
        lines.append("| %s | %d | %d |" % (k, v["all"], v["current"]))
    lines += ["", "## Utilities with the most current rates that have an error", "",
              "| utility | EIA id | current rates | with an error |", "|---|---|---:|---:|"]
    for u in s["top_utilities_current_errors"]:
        lines.append("| %s | %s | %d | %d |" % (u["utility"], u["eiaid"], u["current_records"],
                                                u["current_with_error"]))
    lines += ["", "A flag is a reason to look, not a verdict. Thresholds: energy price > $%g/kWh, "
              "demand price > $%g/kW, residential fixed charge > $%g/month." %
              (ENERGY_PRICE_MAX, DEMAND_PRICE_MAX, RES_FIXED_MONTHLY_MAX), ""]
    return "\n".join(lines)


def write_flags_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["label", "utility", "eiaid", "name", "sector", "startdate", "enddate",
                    "current", "check", "severity", "count", "detail", "url"])
        for r in rows:
            for code, (detail, count) in r["codes"].items():
                w.writerow([r["label"], r["utility"], r["eiaid"], r["name"], r["sector"],
                            r["startdate"], r["enddate"], int(r["current"]), code,
                            severity(code), count, detail, RATE_URL + r["label"]])


def schema_profile(path, limit=5000):
    """Top-level keys and types, plus the keys inside bulk rate structures."""
    keys, types = collections.Counter(), collections.defaultdict(collections.Counter)
    nested = collections.defaultdict(collections.Counter)
    n = 0
    for rec in iter_records(path):
        n += 1
        for k, v in rec.items():
            keys[k] += 1
            types[k][type(v).__name__] += 1
        for k in BULK_STRUCTURES:
            periods = rec.get(k)
            for p in periods if isinstance(periods, list) else ():
                if not isinstance(p, dict):
                    nested[k + "[]"]["(%s)" % type(p).__name__] += 1
                    continue
                for pk, pv in p.items():
                    nested[k + "[]"][pk] += 1
                    for t in pv if isinstance(pv, list) else ():
                        for tk in (t if isinstance(t, dict) else ()):
                            nested["%s[].%s[]" % (k, pk)][tk] += 1
        if n >= limit:
            break
    return {"records_profiled": n, "keys": dict(keys.most_common()),
            "types": {k: dict(v) for k, v in sorted(types.items())},
            "nested_keys": {k: dict(sorted(v.items())) for k, v in sorted(nested.items())}}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data-dir", default="")
    ap.add_argument("--input", default="")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--url", default=SOURCE_URL, help="downloaded when no input is found")
    ap.add_argument("--as-of", default="", help="ISO date for 'current' (default: today, UTC)")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    as_of = to_epoch(a.as_of) if a.as_of else datetime.datetime.now(datetime.timezone.utc).timestamp()
    path = a.input or find_input(a.data_dir)
    source = a.url
    if not path:
        path = os.path.join(tempfile.gettempdir(), os.path.basename(a.url) or "usurdb.json.gz")
        print("no input under %r; downloading %s" % (a.data_dir, a.url), flush=True)
        urllib.request.urlretrieve(a.url, path)
    print("input %s (%d bytes)" % (path, os.path.getsize(path)), flush=True)
    with _open(path) as fh:
        head = fh.read(4000)
    with open(os.path.join(a.out_dir, "raw_head.txt"), "wb") as fh:
        fh.write(head)
    with open(os.path.join(a.out_dir, "schema_profile.json"), "w", encoding="utf-8") as fh:
        json.dump(schema_profile(path), fh, indent=1, sort_keys=True)
    rows = []
    for i, rec in enumerate(iter_records(path), 1):
        rows.append(rate_row(rec, as_of))
        if i % 10000 == 0:
            print("audited %d" % i, flush=True)
    s = summarize(rows, as_of, source)
    with open(os.path.join(a.out_dir, "audit.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, indent=1)
    with open(os.path.join(a.out_dir, "audit.md"), "w", encoding="utf-8") as fh:
        fh.write(render_markdown(s))
    write_flags_csv(rows, os.path.join(a.out_dir, "flags.csv"))
    print(render_markdown(s), flush=True)
    return 0 if rows else 1


if __name__ == "__main__":
    sys.exit(main())
