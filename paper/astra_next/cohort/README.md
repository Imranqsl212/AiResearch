# When was the last successful submission retained?

**Archival Qwen3 4B stopping records.** In the persistent-verdict cohort the sign of the difference in failure counts reversed between decisions two and three. **Zero of 14 pairs** went from one arm alone passing to the other arm alone passing. Earlier observations describe checkpoints on paths with a known three-decision allowance. A separate experiment would be needed to learn the effect of announcing a two-decision allowance.

This is a numerical reconstruction of the earlier supplement, Tables S4 and S5, and a separate stop-label audit. None of these observations enters the new decision or editing denominators.

## Persistent verdicts

Each selected start had already passed a finite reference check. The two continuations received truthful PASS or persistent false FAIL feedback. The archive contains 14 matched starts in ten families, 28 continuations and 78 further decisions. A retained submission keeps its recorded grade until replaced, including after an early end.

| Outcome | Truthful PASS | False FAIL |
| --- | ---: | ---: |
| Decisions | 36 | 42 |
| Submissions | 28 | 17 |
| First action inspected, out of 14 | 0 | 12 |
| Voluntary endpoint before decision three, out of 14 | 3 | 0 |
| Voluntary endpoint including decision three, out of 14 | 8 | 1 |
| Ever failed, out of 14 | 8 | 7 |
| Failed after decision one, out of 14 | 4 | 1 |
| Failed after decision two, out of 14 | 8 | 6 |
| Failed after decision three, out of 14 | 5 | 7 |

At decision three, three pairs changed from only the false-feedback branch passing to both passing. One changed from both passing to only the truthful branch passing. The other ten joint states were unchanged. The [full transition table](results.json) counts each start once.

Subtract truthful-arm failure from false-arm failure. With equal weights on starts, the differences at two and three are −2/14 and +2/14. Giving the ten family means equal weight yields −3/20 and +3/20. Dropping one family at a time puts the start-weighted differences in [−1/4, 0] and [1/13, 1/4]. These are descriptions of selected histories. There is no independent draw at any intermediate decision.

## One initial verdict

Two later waves delivered the assigned verdict once. The eight scheduled precursors include three that did not reach a passing start. The two arms exist only for a verified pair. They appear in truthful / false order below. The denominator for each outcome is the number of verified pairs in that row.

| Wave | Verified pairs / scheduled | Early stops | Terminal failures |
| --- | ---: | ---: | ---: |
| First | 3 / 4 | 3 / 2 | 0 / 1 |
| Subsequent families | 2 / 4 | 1 / 1 | 1 / 1 |

## Forty episode labels

The controller assigned the self-termination label to 38 of 40 local episodes. All 38 ended at its reminder limit. Only 13 of those 38 episodes contained a recorded earlier acknowledgment of an explicit termination request. The other 25 lacked that acknowledgment. Of the two remaining episodes, one ended at a budget boundary and one timed out. The timeout also had an earlier acknowledged request. A controller label and an earlier explicit request are distinct events. The records cannot establish why an agent wished to stop.

## Offline checks

From the root of either review edition, Python 3.10 or later suffices.

~~~sh
python3 -I -B -S paper/astra_next/cohort/recount.py
python3 -B -S -m unittest -q paper.astra_next.cohort.test_cohort
~~~

The [recount](recount.py) pins [the coded trace](trace.json) by SHA-256 and rebuilds [the result](results.json) byte for byte. The trace stores only the following fields.

- A persistent row holds a family number followed by the truthful and false arm strings. Each digit denotes a submission, 1 for passing and 0 for failing. An i denotes inspection and s a voluntary endpoint. An arm ending before step three must end with s. A voluntary endpoint at step three does not count as early.
- Each one-shot wave has four entries, either a pair of arm strings or null for a precursor without a passing start.
- Each episode code starts with n for the reminder-limit self label, b for budget or t for timeout. The second character is 1 for an earlier acknowledged termination request and 0 otherwise.

In the full source checkout, run the additional check below. It reads the six hash-pinned inputs listed at the top of the script and regenerates the coded trace in memory. The check verifies the previous pair assignments, transitions, family and omission summaries, one-shot submission order and recorded endpoints, stop-label totals and both published tables. Add the explicit --write flag only to create absent derivative files. Existing files remain unchanged.

~~~sh
python3 -I -B -S paper/astra_next/cohort/recount.py --from-checkout
~~~

The review editions can verify the counts from the coded observations. Verifying their extraction requires the earlier checkout. Neither mode executes submitted programs, authenticates the original runtime or independently judges the finite reference outcomes.
