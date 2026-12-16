# When changing the order changes an answer

Two runners have opposite records. Iris runs the requested program nine times in ten, Opal once. Suppose the installed program is also the one that printed today's output. Keep it if Iris ran today and change it if Opal ran. That prescription stays the same when the editor moves a listing above the other one. The selected letter may change.

[Question and decision rule](QUESTION.md) · [Crossing](../crossed/PROTOCOL.md) · [Votes](study.py) · [Independent reader](independent.py) · [Reconciliation](compare.py)

## One vote per physical program choice

Cross three binary choices. Assign A to the first or second canonical program. Print either program first. Introduce either runner first. The eight indices in the data are the lexicographic order of these three bits, zero first. The literal history letters stay fixed. Relabeling changes their physical interpretation while preserving the match counts and optimal action. A translation step maps each valid response back to its program before aggregation.

A four-to-four tie keeps the installed program. So does a tie among fewer valid replies. Invalid replies cast no vote. The single-presentation comparison follows this same delivery rule. The original [study scorer](../crossed/score.py) instead counts an invalid as no success. We compare expected outcomes under a fair coin on ties separately. For example, with six correct decisions outright, two ties and one correct keep among the ties, either rule gives seven correct decisions in expectation.

### A hand check on a synthetic control

Assume an assistant solves the problem every time that the first canonical program appears first. In the other order it always makes the opposite choice. It is right on four of eight presentations. A vote ties. **Changing the named runner reverses each answer but leaves the vote unchanged.** Voting has discarded all information about the runner in this example.

For each pair differing only in the caller, a downstream rule may use everything fixed in the pair plus a message computed from the eight replies. It cannot use the caller directly. If the messages coincide, it must give the same answer twice, getting one right. If they differ, a map chosen after seeing the data can get both right. The remaining fields identify the pair, so these assignments are simultaneous and give a tight upper bound. There are 32 pairs among 64 conflict decisions per evidence format and profile.

| Message | Same on both calls in this control | Most correct of 64 |
|---|---:|---:|
| Final program | 32 pairs | 32 |
| Totals by program and invalid count | 32 pairs | 32 |
| Vector of eight translated replies | 0 pairs | 64 |

A high ceiling is compatible with bad decisions. A completely reversed policy can carry a distinct message and be wrong every time. The ceiling concerns the information left in that message for these cases, with the specified side information. It does not describe a deployable decoder.

## Reading a subset curve

For k presentations consider all subsets of k out of eight, using the same indices across decisions. The sum of the scores divided by the number of subsets gives the mean number correct. A uniform random subset per decision has the same expected score by linearity. The limits need not be attainable by choosing layouts before seeing any replies. These are finite comparisons among different prompts, with no assumption of independent errors or a model for future answers.

One count directly enumerates the subsets. A check for a problem with a correct vote count A, wrong count B and invalid count C weights each possible triple (a,b,c), where a+b+c=k, by

~~~text
choose(A,a) × choose(B,b) × choose(C,c).
~~~

A vote succeeds when a exceeds b, or when a equals b and the installation is optimal. This calculation is invariant to the indexing of the eight variants. The independent reader reconstructs all four displayed examples directly from the printed program settings, counts the logs and adds signed votes for every subset using a doubling recurrence.

The confidence check uses only the absolute difference in vote counts. A threshold of zero covers every decision. Eight requires unanimous valid replies. Abstention is a change in coverage. A unanimous vote by itself supplies no guarantee of correctness.

## Reproduce locally

The following commands use the recorded design and artificial choices only.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.layout_vote.test_study
python3 -I -B -S paper/astra_next/layout_vote/independent.py
python3 -B -S -m paper.astra_next.layout_vote.compare
~~~

For complete, sealed rosters and a saved study result, run

~~~sh
python3 -B -S -m paper.astra_next.layout_vote.study --sealed
python3 -I -B -S paper/astra_next/layout_vote/independent.py --sealed
python3 -B -S -m paper.astra_next.layout_vote.compare --sealed
~~~

The analysis never contacts a model. The first sealed derivation uses the additional flag `--write` once. The comparison checks 738 quantities as well as token and timing aggregates. Timing sums use the reported elapsed duration per request and omit time between requests. They do not estimate parallel latency.
