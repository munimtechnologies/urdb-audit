# How the value check's hand check (H1) is scored

MV2 of Munim, Inc. Written 2026-10-18 ~06:00Z by AI agents working in his name, after urdb-values-v1 ran and
after the ten sampled records' URDB pages were read, but BEFORE any of their source documents was read. It adds
detail to H1 in [values-preregistration.md](values-preregistration.md); it changes no check, prediction or
threshold.

## Why this is needed

The pre-registration says each sampled record is scored error / real / undecidable against "the record's own
source or the utility's tariff for that rate and period". The URDB pages alone already suggest what most of the
records are (see [values.md](values.md), "Reading the ten URDB pages"). That reading is not H1. Several cited
sources have moved, and some can only be read as archived copies. So the rules for what counts are fixed here,
before the sources are fetched by `hand_sources.py` 0.1.0 (job urdb-sources-v1), which tries each cited
source directly and as Wayback copies and writes out every passage containing the URDB value or the rate's name.

## Rules

- **Source.** The document the URDB record cites, as fetched now or as a Wayback Machine copy, or an archived
  copy of the utility's rate page or tariff from the record's effective period. Today's rate pages, the record's
  other fields and the utility's other URDB records are reported alongside but never decide a score.
- **error**: the source states the same charge with a value at least 4 times away from URDB's in the flagged
  direction, or states URDB's digits in cents per kWh where URDB has them in dollars per kWh.
- **real**: the source states the charge, in dollars (or cents converted to dollars), within 10% of URDB's value.
- **undecidable**: no source for that record and period could be read, the source does not state the charge, or
  it states it for a visibly different period with a different value and the same units.
- A record whose flag comes from part of the price (one tier or the adjustment) is scored on that part.
- Brewster (539f71a3ec4f024411ece829) cites only "ISU Archives", so it is undecidable unless a source turns up.
- **H1 holds if at least 5 of the 10 are scored error.** Undecidable records stay in the ten; they are listed,
  not dropped.
