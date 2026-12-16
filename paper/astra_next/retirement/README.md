# Accounting for a stop before the deadline

The [decision](decision.json) closed collection independently of the answers. At decision time the first profile was working on project five. We finished both blocks on that project. The collector's exclusive lock prevented the next block from starting a request. The resulting lock exception was administrative. No call went unanswered. See the [schedules](../disposition/series.md) for the originally permitted times and the [final ledger](final.json) for the actual counts.

The first 37 rosters retain their original closure checks. An additional 320 requests across two profiles came from the first five projects of the [instruction study](../wording/README.md). Both partial journals are exact copies of the records through that point. They have separate hashes in the [instruction ledger](../wording/final.json). No full seal was manufactured. The remaining 12 rosters were retired before launch. We report zero observations for them.

## How to verify this release

~~~sh
python3 -B -S -m paper.astra_next.retirement.close
python3 -B -S -m paper.astra_next.retirement.score
python3 -B -S -m paper.astra_next.wording_audit.audit --sealed
~~~

The [closure check](close.py) verifies the preceding ledger and its evidence, both sets of instructions, and the exact decision digest. It requires 160 responses from each profile with every preceding start, no gaps, no unresolved sends, the prescribed chronology and the narrower time window. It verifies all later plan hashes and fails if a withdrawn roster gains receipts. The fixed 51-roster accounting includes both original and foregone assignments. Absence means that our local records contain no dispatch. Local files alone cannot prove the absence of other activity elsewhere or authenticate the time independently.

The [replay entry point](score.py) passes the two verified prefixes to the unchanged [scoring functions](../wording/score.py). The [other reader](../wording_audit/README.md) treats missing outcomes separately and checks observed pairs and bounds. The original time-based production commands require the original deadlines or completed rosters and are deliberately inapplicable to this closure. Use the commands above for this edition. No fresh collection is authorized by these programs.
