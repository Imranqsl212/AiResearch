# Why the two parts of GitHub sample E are hard to compare

Exploratory audit on 26 December 2026 UTC. The [analysis plan](SELECTION_PLAN.md) records what was known before calculating overlap. This check concerns historical supplement S9 alone. The data describe literal expectations for JSON serialization in repositories. XQ6EU used a different panel, decision and endpoint.

## What can be reproduced

`python3.11 -ISB paper/xq6eu_tse/selection.py` opens the pinned S5 and S9 archives offline. It checks the screen program digests, derives the topics, phrases and page limits from the S9 protocol, reads the retained search projections and rebuilds the roster before joining outcomes. No original selector or scoring code is imported. The stored data include repository IDs, blob identifiers and screening flags. They cannot establish what was omitted from search, the original text of each excerpt, the validity of every prefilter or later search stability.

| Frame | Queries | Pages | Rows retained | Distinct IDs | Chosen | Scanned | Eligible for JSON comparison |
|---|---:|---:|---:|---:|---:|---:|---:|
| Topic R | 8 | 8 | 683 | 598 | 120 | 120 | 9 |
| Assertion E | 18 | 90 | 9,000 | 6,440 | 420 | 286 | 74 |
| Operation T | 10 | 30 | 3,000 | 2,590 | 160 | 117 | 2 |
| Union | 36 | 128 | 12,683 | 9,581 | 700 | 523 | 85 |

The 129 logged attempts include one retry after a timeout on the Flask topic. No saved page carries the partial flag. The same repository can appear in multiple frames before selection. Eligibility here requires at least two distinct normalized payload groups in a successful scan. The 85 total is an inventory count. Each frame retains its own target.

- All 700 ranks, identifiers, priorities and tiebreak hashes agree. The scan order contains 657 owner namespaces. Across 19 source lists, 275 selected positions belonged to priority ties spanning a selection cutoff (120 in R, 58 in E, 97 in T). In E the boundary was (0, 1, 2), with 58 of 112 selected by the hash tiebreak. Its relevance is limited to ranking within the captured search results.
- Seven rows for six repositories carried 64-character blob identifiers, six rows in E and one in T. None of these repositories was selected in any frame. This resolves their overlap with the observed roster. It cannot recover unobserved candidates. The identifiers are treated as opaque strings.
- A commit was recorded at 697 positions with 693 distinct values. Positions 576 and 580 in T returned the same 15,468,062 bytes by recorded length and digest. Only the first contributed a scan. Positions 385, 387, 391 and 404 in E share a second revision value but all ended at the compressed size limit of 33,554,432 bytes without an archive digest. They cannot support a claim of four identical complete downloads. All 523 successful scans have distinct recorded commits. Similar projects or shared tests can remain.
- All 523 stored fact digests agree under the historical ASCII-escaped JSON serialization. Applying the UTF-8 encoding used for a different archive would produce two apparent mismatches. The audit uses each archive's own encoding and leaves both sources unchanged.

## Common support at the public posting

The publication boundary falls after roster position 373. E occupies positions 121–540. The ranking favors a high number of distinct test blobs with strong, then weak excerpt signals, then distinct test blobs overall. Each count is capped at three. The same triple is used below, with no coarsening. For each stage we normalize counts separately within each segment and sum the smaller share at every triple.

| Stage in E | Earlier | Later | Earlier in shared strata | Later in shared strata | Overlap |
|---|---:|---:|---:|---:|---:|
| Selected | 253 | 167 | 21 | 93 | 21/253 = 8.30% |
| Scanned | 182 | 104 | 16 | 60 | 8/91 = 8.79% |
| Eligible | 61 | 13 | 2 | 7 | 2/61 = 3.28% |

Of eleven selected priority triples, **only (0, 2, 2) spans both segments**. The 253/167 split occurs inside that tie. The 3.28% figure measures the overlap of priority distributions. It is neither the share of projects in the common stratum nor a propensity to be observed.

For each held-out payload we subtract all its fixtures from both training error totals, use the legacy layout only on a strict training win and keep the compact layout on ties. Each distinct expected byte string gets one vote per project. Positive values below denote lower expected byte mismatch for this adaptive rule relative to compact. The original 61 projects (392 unique fixtures) give +26.59 percentage points and the later 13 (74 fixtures) give +14.71. Equal weighting across the 74 eligible projects gives +24.50. These are project averages.

The predeclared descriptive standardization in this audit gives all mass to the sole common stratum. Two earlier projects with 17 fixtures give +37.50 points. Seven later projects with 44 fixtures give −7.38. Their difference of +44.88 points has very little support and no causal interpretation. This cannot diagnose a time effect, quantify bias from the early collection, restore blinding or justify moving the split. Failed scans remain missing. The archive supplies no random sample of deployed repositories or evidence that the expectations describe HTTPX callers.

## Inspect the calculations

[Page ledger](results/selection_pages.csv) · [source cutoffs](results/selection_boundary.csv) · [ordered joins](results/selection_join.csv) · [repeated revisions](results/selection_revisions.csv) · [stratum counts and fractions](results/selection_strata.csv) · [overlap](results/selection_overlap.csv) · [summary and plan digest](results/selection.json) · [timeline](CHRONOLOGY.md)

Empty fields indicate an unavailable outcome or an undefined mean. Run `python3.11 -ISB paper/xq6eu_tse/test_selection.py` to check synthetic cases, including zero overlap, multiple common strata, unmatched duplicates, tied errors, casing and repeated blobs.
