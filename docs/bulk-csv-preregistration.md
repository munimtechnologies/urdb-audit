# Pre-registration: does URDB's CSV bulk file also carry unapproved records?

MV2 of Munim, Inc. Written 2026-10-17 ~18:50Z by AI agents working in his name, BEFORE the job
urdb-bulk-csv-v1 ran and before anyone read the CSV bulk file.

## Background

The URDB home page (apps.openei.org/USURDB, read 2026-10-17) offers its bulk files with the sentence
"Download All Approved Rates, (csv/gz) or (json/gz)". urdb-audit 0.3.0 (docs/pending.md) found that the JSON
file (usurdb.json.gz, read 2026-10-16) holds 63,298 records of which 4,360 have approved = false. The CSV
file has not been checked. If it also carries them, the label is wrong for both files and any user who filters
on "approved" from the CSV must do so themselves; if it does not, the two bulk files disagree and the JSON
count of 63,298 overstates the approved set.

## Consistency checks (must pass or the result is not reported)

- C1: the JSON file on the data volume still has 63,298 records (same volume as pending.py's run).
- C2: the CSV header contains a label column and an approved column (case-insensitive match).
- C3: the CSV parses to the end without a csv error, and every row has as many fields as the header.

## Predictions (scored true or false from bulk_csv.json only)

- P1: the CSV row count is within 50 of the JSON record count (the CSV is fetched about two days later,
  so a few records may differ).
- P2: the CSV has an approved column and at least 4,000 rows are marked false (so the CSV bulk file, like the
  JSON file, includes unapproved records despite the "All Approved Rates" label).
- P3: the symmetric difference of the label sets is under 50 records.
- P4: among labels in both files, fewer than 50 disagree on approved.
- P5: at least one of the approved = false records that docs/pending.md found (sampled: the 20 oldest-revised
  unapproved residential records are not known by label here, so the test is on the whole set) is marked false in
  the CSV as well: operationally, the CSV false set and the JSON false set share at least 4,000 labels.

## What a result means

P2 true: the "All Approved Rates" label is wrong for both files; the OpenEI note should ask for the label to
say "all rates (approved and pending)" or for the files to drop unapproved records. P2 false: the files
disagree and the note should say which one users should trust.
