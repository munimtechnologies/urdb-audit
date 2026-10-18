# URDB bulk files: does the CSV also carry approved = false records?

MV2 of Munim, Inc. Made with AI agents working in his name. bulk_csv.py 0.2.0. Results CC BY 4.0.

CSV usurdb.csv.gz (already on the data volume). JSON usurdb.json.gz.

| file | records | approved True | approved False | other |
|---|---|---|---|---|
| CSV | 58920 | 0 | 0 | 58920 |
| JSON | 63298 | 58920 | 4360 | 18 |

CSV header columns: 737; label column: label; approved column: None; rows with a field-count mismatch: 0.
Raw values in the CSV approved column: '' 58920.

Labels only in CSV: 0; only in JSON: 4378; in both: 58920; disagree on approved: 58920; approved = false in both: 0.

JSON approved flag by where the label is found:

| labels | JSON approved True | JSON approved False | other |
|---|---|---|---|
| in both files | 58920 | 0 | 0 |
| only in JSON | 0 | 4360 | 18 |


The two files were fetched in the same job (data_key urdb-bulk-2026-10-18).
