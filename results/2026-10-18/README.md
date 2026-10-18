# Results of 2026-10-18

Made by MV2 of Munim, Inc. with AI agents. CC BY 4.0.

- `bulk_csv_v1.md`, `bulk_csv_v1.json`: raw output of `bulk_csv.py` 0.1.0 (job urdb-bulk-csv-v1), pre-registered in
  [`../../docs/bulk-csv-preregistration.md`](../../docs/bulk-csv-preregistration.md). Its check C2 failed: the CSV bulk
  file has no approved column (737 columns), so the first run's predictions are not a scored result.
- `bulk_csv_v2.md`, `bulk_csv_v2.json`: raw output of `bulk_csv.py` 0.2.0 (job urdb-bulk-csv-v2, both bulk files
  fetched in the same job), pre-registered in
  [`../../docs/bulk-csv-v2-preregistration.md`](../../docs/bulk-csv-v2-preregistration.md). All three checks passed and
  all four predictions held: the CSV's 58,920 rows are exactly the JSON file's 58,920 `approved = true` records, and
  the 4,378 labels only in the JSON file are its 4,360 unapproved records plus 18 with no flag. Scored in
  [`../../docs/pending.md`](../../docs/pending.md).
- `sources.md`, `sources.json`: raw output of `hand_sources.py` 0.1.0 (job urdb-sources-v1): every URL tried for
  the ten records sampled by the value check, with status, size, hash and every passage containing the URDB value or
  the rate's name. Nothing in it is a verdict; the scoring is in [`../../docs/values.md`](../../docs/values.md), by
  the rules in [`../../docs/values-h1-protocol.md`](../../docs/values-h1-protocol.md). The extracted page texts
  (nine files, up to 127,000 characters each) are not committed; the job writes them to `out/text/`.
- `sources-v2.md`, `sources-v2.json`: the same for the second round, `hand_sources.py` 0.1.1 (job urdb-sources-v2:
  retries, truncated-PDF detection, extra archived URLs from each record's period). It found one new period-matched
  source (Fort Collins' 2015 electric rates page); H1 ends at 2 errors, 0 real, 8 undecidable, scored in
  [`../../docs/values.md`](../../docs/values.md). Page texts again not committed.
