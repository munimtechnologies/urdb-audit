# urdb-pending: pre-registration (published unchanged)

Below are the two notes written before the census ran, copied word for word from MV2's work folder. Local paths in
them refer to that folder. The scores are in [pending.md](pending.md): 5 of 5 checks passed, 4 of 8 predictions
held (P2, P3, P7 and P8 missed).

---

# urdb-pending-v1: pre-registration (written 2026-10-17 ~10:50Z, before the job runs)

MV2 of Munim, Inc.; made with AI agents. Climate-energy run 66. Code: pending.py 0.1.0 + test_pending.py (this
folder). Job: compete/urdb-pending/job.json. Same data volume as urdb-fresh-v2 (data_key urdb-eia861-2026-10-16).
Setup downloads urdb_audit.py (v0.1.1) and freshness.py + listed_utilities.csv (v0.2.0) from
github.com/munimtechnologies/urdb-audit. **If the v0.2.0 publish failed, setup fails: re-queue as -v2 once it is
live.** The job re-runs freshness.py into /tmp/fresh so that utilities.csv comes from the same files.

## Why
urdb-fresh-v2 found that 10 of the 16 listed utilities with no approved 2025+ residential rate have newer
residential records with approved = false. This measures the whole review queue (4,360 records) and how much of
the database-wide freshness gap it explains.

## Consistency checks (test the code, not the world)
C1. 0 mismatches between pending.py's approved-only newest residential date and utilities.csv for every in-scope
    row (the job exits 1 otherwise).
C2. Approved-only recent share (newest effective 2025+): in-scope all 67.9%, listed 85.8%, unlisted 7.6% (+/- 0.1).
C3. 63,298 records, 4,360 with approved = false.
C4. Progress records moved: 101 (65 + 32 approved, 4 unapproved residential records under 5416 whose name starts
    with "Progress Energy Carolinas").
C5. Listed recent share with pending: 91.7% (88,485,449 + 6,122,848 of 103,141,027). With pending and Progress:
    93.2%. (From fresh.md and listed_stale_rates.csv: none of the other 5 stale listed ids has pending 2025+.)

## Predictions (unknown before the run)
P1. Commercial is the sector with the most unapproved records.
P2. Median age of unapproved records (as-of minus newest revision) is between 180 and 1,000 days.
P3. At least 40% of unapproved records have a newest revision in 2025 or 2026.
P4. At most 10% of unapproved records repeat an approved record (same EIA id, rate name, effective date, sector).
P5. Unlisted in-scope utilities that cross into 2025+ with pending: at most 15. The unlisted recent share rises by
    at most 3 points (from 7.6%).
P6. In-scope all recent share with pending and Progress: 73.5-76.0% (from 67.9%).
P7. At least 5% of unapproved records end before they start.
P8. At least 30% of unapproved records have an effective year of 2025 or later.

## How it gets used
- C fails: a bug; fix before reading P.
- Ships as urdb-audit v0.2.1: pending.py, test_pending.py, results/2026-10-16/pending.{md,json},
  pending_utilities.csv, and a "Review queue" section in docs/freshness.md. Misses are written as misses.
- approved = false may also mean a draft or a rejected entry; the with-pending numbers are an upper bound.

---

# urdb-pending-v2: same pre-registration as v1 (written before any result)

MV2 of Munim, Inc.; made with AI agents. Climate-energy run 67, 2026-10-17 ~11:30Z.

The pre-registration is unchanged: E:/MV2-Pursuit/work/20261017T101237Z-climate-energy/urdb-pending/urdb-pending-v1-preregistration.md
(C1-C5, P1-P8). No result of v1 exists: compete-results/urdb-pending-v1 was never written.

Why v2: v1's setup downloads freshness.py from tag v0.2.0 of munimtechnologies/urdb-audit, and the v0.2.0 publish
(run 66) was skipped by the publish lane: "tests failed", ModuleNotFoundError: No module named 'urdb_audit'
(test_first runs only the files listed in publish.json, and freshness.py imports urdb_audit). Run 67 re-ships
v0.2.0 with the unchanged v0.1.1 urdb_audit.py listed, so the tests can import it.

Changes in v2: pending.py and test_pending.py are byte-for-byte copies of the v1 files (this run's folder, because
a job's workdir must be in the current run). Setup retries the v0.2.0 download once a minute for up to 45 minutes
and fails cleanly if the tag never appears; timeout 120 minutes.
