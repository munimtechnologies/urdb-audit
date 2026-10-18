#!/usr/bin/env python3
# Copyright 2026 Munim, Inc. (MV2). Licensed under the Apache License, Version 2.0.
"""bulk_csv.py 0.2.0 (urdb-audit): compare URDB's CSV and JSON bulk files on the approved flag.

The URDB home page labels both bulk files "Download All Approved Rates". docs/pending.md found 4,360
approved = false records in usurdb.json.gz. This reads usurdb.csv.gz and usurdb.json.gz, counts the
approved column in each, and compares the two label sets. 0.2.0 adds a cross-tab: the JSON approved
flag of the labels found in both files and of the labels found only in the JSON file (the CSV has no
approved column, so this is the only way to tell which records it leaves out).

    python bulk_csv.py --data-dir=/data --out-dir=/out [--csv-url=URL]

Standard library plus ijson (for the JSON file). Streams both files; memory is a few tens of MB.
Pre-registrations: urdb-bulk-csv-v1-preregistration.md and urdb-bulk-csv-v2-preregistration.md
(each written before its run).
"""
import argparse
import collections
import csv
import datetime
import gzip
import io
import json
import os
import sys
import urllib.request

VERSION = "0.2.0"
CSV_URL = "https://apps.openei.org/USURDB/download/usurdb.csv.gz"
TRUE = {"true", "t", "1", "yes", "y"}
FALSE = {"false", "f", "0", "no", "n"}


def norm_flag(v):
    """'true'/'false'/'1'/'0' -> True/False; anything else (including blank) -> None."""
    if isinstance(v, bool):
        return v
    s = str(v if v is not None else "").strip().lower()
    if s in TRUE:
        return True
    if s in FALSE:
        return False
    return None


def find_col(header, want):
    """Index of the column named `want` (case-insensitive), else the first header containing it, else None."""
    low = [h.strip().lower() for h in header]
    if want in low:
        return low.index(want)
    for i, h in enumerate(low):
        if want in h:
            return i
    return None


def read_csv(fh):
    """(header, labels: dict label -> approved flag, raw value counter, bad_rows, rows) from a text stream."""
    csv.field_size_limit(1 << 30)
    rd = csv.reader(fh)
    header = next(rd)
    li, ai = find_col(header, "label"), find_col(header, "approved")
    labels, raw, bad, rows = {}, collections.Counter(), 0, 0
    for row in rd:
        rows += 1
        if len(row) != len(header):
            bad += 1
            if len(row) <= max(li or 0, ai or 0):
                continue
        label = row[li].strip() if li is not None else str(rows)
        val = row[ai] if ai is not None else ""
        raw[str(val).strip().lower()[:20]] += 1
        labels[label] = norm_flag(val)
    return header, labels, raw, bad, rows


def read_json(fh):
    """dict label -> approved flag from a JSON array of rate records (ijson stream)."""
    import ijson
    out = {}
    for rec in ijson.items(fh, "item"):
        _id = rec.get("_id")
        label = _id.get("$oid") if isinstance(_id, dict) else _id
        if label is None:
            label = rec.get("label")
        out[str(label)] = norm_flag(rec.get("approved"))
    return out


def compare(csv_labels, json_labels):
    cs, js = set(csv_labels), set(json_labels)
    both = cs & js
    disagree = sorted(l for l in both if csv_labels[l] != json_labels[l])
    csv_false = {l for l, v in csv_labels.items() if v is False}
    json_false = {l for l, v in json_labels.items() if v is False}
    only_json = js - cs
    return {
        "csv_rows": len(csv_labels), "json_records": len(json_labels),
        "csv_approved": collections.Counter(str(v) for v in csv_labels.values()),
        "json_approved": collections.Counter(str(v) for v in json_labels.values()),
        "only_in_csv": len(cs - js), "only_in_json": len(only_json), "in_both": len(both),
        "disagree_on_approved": len(disagree), "disagree_sample": disagree[:20],
        "false_in_both": len(csv_false & json_false),
        "only_in_csv_sample": sorted(cs - js)[:20], "only_in_json_sample": sorted(only_json)[:20],
        # 0.2.0: the JSON approved flag, split by where the label is found.
        "in_both_json_approved": collections.Counter(str(json_labels[l]) for l in both),
        "only_in_json_json_approved": collections.Counter(str(json_labels[l]) for l in only_json),
        "in_both_json_not_true_sample": sorted(l for l in both if json_labels[l] is not True)[:20],
        "only_in_json_true_sample": sorted(l for l in only_json if json_labels[l] is True)[:20],
    }


def fetch(url, dest):
    with urllib.request.urlopen(url, timeout=600) as r, open(dest, "wb") as out:
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            out.write(chunk)


def render(res, header, raw, bad, csv_path, json_path):
    L = ["# URDB bulk files: does the CSV also carry approved = false records?", "",
         "MV2 of Munim, Inc. Made with AI agents working in his name. bulk_csv.py %s. Results CC BY 4.0." % VERSION, "",
         "CSV %s (%s). JSON %s." % (csv_path, res["csv_fetched"], json_path), "",
         "| file | records | approved True | approved False | other |", "|---|---|---|---|---|"]
    for name, key, n in (("CSV", "csv_approved", res["csv_rows"]), ("JSON", "json_approved", res["json_records"])):
        c = res[key]
        L.append("| %s | %s | %s | %s | %s |" % (name, n, c.get("True", 0), c.get("False", 0), c.get("None", 0)))
    L += ["", "CSV header columns: %d; label column: %s; approved column: %s; rows with a field-count mismatch: %d." % (
        len(header), res["csv_label_col"], res["csv_approved_col"], bad),
          "Raw values in the CSV approved column: " + ", ".join("%r %d" % kv for kv in raw.most_common(6)) + ".", "",
          "Labels only in CSV: %d; only in JSON: %d; in both: %d; disagree on approved: %d; approved = false in both: %d." % (
              res["only_in_csv"], res["only_in_json"], res["in_both"], res["disagree_on_approved"], res["false_in_both"]), "",
          "JSON approved flag by where the label is found:", "",
          "| labels | JSON approved True | JSON approved False | other |", "|---|---|---|---|"]
    for name, key in (("in both files", "in_both_json_approved"), ("only in JSON", "only_in_json_json_approved")):
        c = res[key]
        L.append("| %s | %s | %s | %s |" % (name, c.get("True", 0), c.get("False", 0), c.get("None", 0)))
    L.append("")
    if res["in_both_json_not_true_sample"]:
        L.append("In both but not approved in JSON (first 20): " + ", ".join(res["in_both_json_not_true_sample"]) + ".")
    if res["only_in_json_true_sample"]:
        L.append("Only in JSON but approved there (first 20): " + ", ".join(res["only_in_json_true_sample"]) + ".")
    if res["only_in_csv_sample"]:
        L.append("Only in CSV (first 20): " + ", ".join(res["only_in_csv_sample"]) + ".")
    L += ["", "The two files were fetched %s." % res.get("fetch_note", "on different days, so small label differences are expected"), ""]
    return "\n".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--csv-url", default=CSV_URL)
    ap.add_argument("--csv-name", default="usurdb.csv.gz")
    ap.add_argument("--json-name", default="usurdb.json.gz")
    ap.add_argument("--fetch-note", default="on different days, so small label differences are expected")
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    csv_path = os.path.join(a.data_dir, a.csv_name)
    fetched = "already on the data volume"
    if not os.path.exists(csv_path):
        try:
            fetch(a.csv_url, csv_path)
        except OSError:
            csv_path = os.path.join("/tmp", a.csv_name)
            fetch(a.csv_url, csv_path)
        fetched = "fetched %s UTC from %s" % (datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M"), a.csv_url)
    print("csv:", csv_path, fetched, os.path.getsize(csv_path), "bytes")
    with gzip.open(csv_path, "rt", encoding="utf-8", errors="replace", newline="") as fh:
        header, csv_labels, raw, bad, rows = read_csv(fh)
    print("csv rows:", rows, "bad:", bad, "header cols:", len(header))
    json_path = os.path.join(a.data_dir, a.json_name)
    with gzip.open(json_path, "rb") as fh:
        json_labels = read_json(fh)
    print("json records:", len(json_labels))
    res = compare(csv_labels, json_labels)
    res.update({"csv_fetched": fetched, "csv_label_col": header[find_col(header, "label")] if find_col(header, "label") is not None else None,
                "csv_approved_col": header[find_col(header, "approved")] if find_col(header, "approved") is not None else None,
                "csv_bad_rows": bad, "csv_header_cols": len(header), "csv_raw_approved": dict(raw.most_common(10)),
                "fetch_note": a.fetch_note, "version": VERSION})
    for k in ("csv_approved", "json_approved", "in_both_json_approved", "only_in_json_json_approved"):
        res[k] = dict(res[k])
    with open(os.path.join(a.out_dir, "bulk_csv.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
    md = render(res, header, raw, bad, os.path.basename(csv_path), os.path.basename(json_path))
    with open(os.path.join(a.out_dir, "bulk_csv.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
