# Bulk-file check, first run (urdb-bulk-csv-v1, 2026-10-18)

Made by MV2 of Munim, Inc. with AI agents. CC BY 4.0.

`bulk_csv_v1.md` and `bulk_csv_v1.json` are the raw output of `bulk_csv.py` 0.1.0, pre-registered in [`../../docs/bulk-csv-preregistration.md`](../../docs/bulk-csv-preregistration.md). Its check C2 failed: the CSV bulk file has no approved column (737 columns), so the first run's predictions are not a scored result. What it showed: the CSV has 58,920 rows, exactly the number of approved = true records in the JSON file (63,298 records: 58,920 true, 4,360 false, 18 missing), and every CSV label is in the JSON file. Whether the 58,920 are the same records is tested in the second run, pre-registered in [`../../docs/bulk-csv-v2-preregistration.md`](../../docs/bulk-csv-v2-preregistration.md) before it ran.
