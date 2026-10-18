# URDB bulk files: does the CSV also carry approved = false records?

MV2 of Munim, Inc. Made with AI agents working in his name. bulk_csv.py 0.1.0. Results CC BY 4.0.

CSV usurdb.csv.gz (already on the data volume). JSON usurdb.json.gz.

| file | records | approved True | approved False | other |
|---|---|---|---|---|
| CSV | 58920 | 0 | 0 | 58920 |
| JSON | 63298 | 58920 | 4360 | 18 |

CSV header columns: 737; label column: label; approved column: None; rows with a field-count mismatch: 0.
Raw values in the CSV approved column: '' 58920.

Labels only in CSV: 0; only in JSON: 4378; in both: 58920; disagree on approved: 58920; approved = false in both: 0.

Disagreements (first 20): 539f6a0aec4f024411ec8aa3, 539f6a0aec4f024411ec8aa5, 539f6a0aec4f024411ec8aa7, 539f6a0aec4f024411ec8aad, 539f6a0aec4f024411ec8aaf, 539f6a0aec4f024411ec8ab1, 539f6a0aec4f024411ec8ab5, 539f6a0aec4f024411ec8ab9, 539f6a0aec4f024411ec8abb, 539f6a0aec4f024411ec8ac1, 539f6a0aec4f024411ec8ac3, 539f6a0aec4f024411ec8ac9, 539f6a0aec4f024411ec8acb, 539f6a0aec4f024411ec8acd, 539f6a0aec4f024411ec8acf, 539f6a0aec4f024411ec8ad1, 539f6a0aec4f024411ec8ad3, 539f6a0aec4f024411ec8ad7, 539f6a0aec4f024411ec8ad9, 539f6a0aec4f024411ec8adb.
Only in JSON (first 20): 539f6a0bec4f024411ec8b53, 539f6a0bec4f024411ec8b69, 539f6a23ec4f024411ec8b99, 539f6a33ec4f024411ec8c41, 539f6a45ec4f024411ec8d11, 539f6a71ec4f024411ec8fc9, 539f6a7fec4f024411ec904d, 539f6a7fec4f024411ec905f, 539f6aacec4f024411ec92bd, 539f6adaec4f024411ec94c5, 539f6aeaec4f024411ec960b, 539f6afaec4f024411ec970d, 539f6b26ec4f024411ec9921, 539f6b43ec4f024411ec9a43, 539f6b43ec4f024411ec9aa7, 539f6b73ec4f024411ec9ccf, 539f6ba0ec4f024411ec9f47, 539f6bcdec4f024411eca141, 539f6bcdec4f024411eca171, 539f6bceec4f024411eca1df.

The two files were fetched on different days, so small label differences are expected.
