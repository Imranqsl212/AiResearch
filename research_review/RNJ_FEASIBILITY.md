# What could a stopped loader comparison tell us?

**SYNTHETIC DATA · design arithmetic only · 27 December 2026.** The [separate proposal](../author_review/rnj/REGISTRATION.txt) remains **unfiled and blocked**. No host or operator has been verified. No probe, inference, application test or actual outcome enters this audit. The [script](rnj_feasibility.py) checks the exact local draft and uses only the old schedule's identifier layout. It contains no receiver for actual execution logs. Do not use this exercise to populate XQ6EU or change Rnj's one-third weight.

## The first comparisons arrive late

First apply the proposed feasibility gate. An unverified prerequisite at opening prevents the study. If either probe fails or is uncertain, the analysis stops at feasibility and disagreement is **unavailable**. The following arithmetic assumes two successful probes and a prefix of known, attributable terminals. A verified invalid answer is a known category. An uncertain attempt cannot extend that prefix. Quarantines or lost records can only reduce coverage.

The four proposed lanes are U1, A1, A2, U2. U denotes the original loader, A the adjusted one. Each has 2,076 positions including 480 controls and 1,596 inference decisions. For an arm with m inference positions in one project, each cross-configuration comparison has weight 1/(30 × 3 × m × 2). A matched answer pair completes when its later member arrives. If W is the sum of available weights and D is the weighted sum of observed disagreements, field 344-81 gives the primary range [D, D + 1 − W]. Do not renormalize D to observed cases. No observations are needed to find the **width**. Within-configuration coverage uses one comparison per position.

| Hypothetical known study terminals | Known cross pairs / 3,192 | Cross weight % | Range width (pp) | Within U % | Within A % |
|---:|---:|---:|---:|---:|---:|
| 2076 | 0 | 0.000 | 100.000 | 0.000 | 0.000 |
| 2077 | 1 | 0.035 | 99.965 | 0.000 | 0.000 |
| 4152 | 1596 | 50.000 | 50.000 | 0.000 | 0.000 |
| 6228 | 1596 | 50.000 | 50.000 | 0.000 | 100.000 |
| 7200 | 2353 | 72.483 | 27.517 | 44.965 | 100.000 |
| 7900 | 2884 | 90.000 | 10.000 | 80.000 | 100.000 |
| 8116 | 3052 | 95.000 | 5.000 | 90.000 | 100.000 |
| 8303 | 3191 | 99.983 | 0.017 | 99.965 | 100.000 |
| 8304 | 3192 | 100.000 | 0.000 | 100.000 | 100.000 |

Between 4,152 and 6,228 positions no new cross comparison resolves. This entire interval contributes only the within-A comparison and other secondary measurements. Under the proposed order the last study position matters to the primary endpoint. The first prefixes reaching 90% and 95% of cross weight are 7,900 and 8,116. These are consequences of the schedule, never stopping targets, power claims or reasons to skip controls.

A count of known pairs cannot replace their weights. For example, if disagreements occurred exactly on the hidden arm, the pooled rate would be 1/7 but the required weighted rate would be 1/3. If they occurred only on the three projects with ambiguous observations, those rates would be 1/19 and 1/10. The examples concern possible patterns, without measured frequencies.

## Resource implication

The proposed six-hour window contains 21,600 seconds. Even with zero overhead, completing all positions before the exclusive cutoff would require an average below 21,600 / 8,304 ≈ 2.6012 seconds per study position. Subtracting 15 or 30 minutes for startup, probes, all other overhead and shutdown reduces the corresponding ceilings to about 2.4928 or 2.3844 seconds. A separate one-hour free-quota reserve also applies. For example, with exactly six free accelerator hours at opening and continuous charging, at most five would be usable, or about 2.1676 seconds before allowing for overhead. These are arithmetic ceilings and give no evidence of attainable throughput or a safe timeout.

For an eventual host decision first resolve the documented prerequisites. The available study time cannot exceed either the wall window or the usable quota under the operator's charging model. Preserve the startup, monitoring, shutdown and per-attempt safety checks. No change in duration, sequence, quotas, one-attempt rule or authorization is proposed here. A future plan requiring different terms needs its own decision before filing. Neither the current article nor this calculation depends on obtaining that host.

## Why a perfect ABBA pattern is not proof of a loader effect

With complete categories, write X for the average of the two cross-configuration differences and U and A for the within-configuration differences on one UID. The number of chronological category changes is exactly 2X + A. Since endpoint disagreement U cannot exceed that count, 2X ≥ U − A. Taking the route A1 → U1 → U2 → A2 yields 2X ≥ A − U. If at most one change occurs, 2X = U − A. These are consistency identities for one history. Do not subtract any within result as a correction.

A synthetic series 0, 1, 1, 0 has X = 1 and both within differences zero. A rule keyed to the loader can cause it. So can a rule that chooses file 0 only in the outer periods, with no dependence on loader. For example, a score exceeding a threshold when (2j − 5)² > 1 for lane j does so. Even a single chronological switch, as in 0, 1, 1, 1, contributes X = 1/2. Equal mean lane index addresses an additive linear period term for a signed mean. It cannot remove all temporal effects on a categorical disagreement indicator. Two invalids agree in category without selecting any file. For the sequence 0, invalid, 1, unknown the two cross comparisons instead give X in [1/2, 1] with no valid file pair.

## Offline check

The [second enumeration](test_rnj_feasibility.py) checks the layout, all 8,305 possible prefix lengths including the empty one, every whole-percent coverage threshold, the 81 complete ternary histories and all 256 four-position histories allowing an unknown category. The cross and within ranges are marginal. Different endpoints need not be jointly attainable. The script does not certify a production collector, future scorer, filing or equivalence.

~~~sh
python3.11 -ISB author_review/rnj/verify.py
python3.11 -ISB research_review/rnj_feasibility.py
python3.11 -ISB research_review/test_rnj_feasibility.py -q
~~~
