# Local checks on the two research archives

17 December 2026 · Article and data at revision `f35715e9575af67ecdb25b96f9f55d3f115eaadd`

## What ran on this edition

Each ZIP was extracted to a different empty directory outside the checkout. Each check started in a fresh CPython 3.11.18 process in that directory with no site packages, no Python path overrides and assertions enabled. The verifier reads records and blocks network operations. A local wrapper reduced the CPU duty cycle, checked memory and thermal conditions and appended the last line to each transcript. Durations include pauses. The same Mac was used for both archives. These are local verification records. There was no independent laboratory, new model inference or hosted CI run.

| Verification stage | [Named archive](../../output/study.zip) | [Review archive](../../output/study-review.zip) |
| --- | --- | --- |
| `records` | [Passed](study-2.txt) | [Passed](study-review-2.txt) |
| `tables` | [Passed](study-4.txt) | [Passed](study-review-4.txt) |
| `estimates` | [Passed](study-4.txt) | [Passed](study-review-4.txt) |
| `independent` | [Passed](study-4.txt) | [Passed](study-review-4.txt) |
| `article` | [Passed](study-1.txt) | [Passed](study-review-1.txt) |
| `tests` | [114 passed](study-3.txt) | [114 passed](study-review-3.txt) |

Each invocation rechecked the 405 files in its manifest. Both editions report 275 mapped facts, 48 references and 199 abstract words. The supplement contains 76 pages and 103 tables. The 114 tests are the same suite in each directory. Running it twice supplies no new observations.

**Scope.** All six stages passed in both directories. On a warm host with intermittent memory pressure, we initially ran only the records, article and test checks. Once temperature and memory indicators returned to normal, we ran the remaining work in a separate pass. A shared transcript link means that stages were checked together in one invocation. One attempt at the review record check stopped at a small per-process CPU allotment. The successful repetition ran from the beginning. The [index](runs.json) binds successful outputs to both ZIP digests and both manifest digests. It lists omissions explicitly. These records cannot authenticate the original execution or establish the validity of the experimental design.

### Cost of checking the extracted copies

Each line represents one process. Elapsed time includes deliberate pauses. Peak RSS is the maximum resident memory reported for that process. The stages on a shared line were timed together. Timings describe this execution and include no model or library experiments.

| Archive | Stages | Elapsed (s) | CPU (s) | Peak RSS (MiB) |
| --- | --- | ---: | ---: | ---: |
| study | [records](study-2.txt) | 42.07 | 1.443 | 48.9 |
| study | [article](study-1.txt) | 27.72 | 1.143 | 68.2 |
| study | [tests](study-3.txt) | 42.86 | 1.844 | 80.9 |
| study | [tables, estimates, independent](study-4.txt) | 227.76 | 33.658 | 108.3 |
| study-review | [records](study-review-2.txt) | 33.84 | 1.401 | 48.6 |
| study-review | [article](study-review-1.txt) | 25.79 | 0.816 | 71.4 |
| study-review | [tests](study-review-3.txt) | 55.82 | 1.866 | 76.2 |
| study-review | [tables, estimates, independent](study-review-4.txt) | 297.11 | 43.954 | 113.0 |

## What carried forward

The [earlier review transcript](history/9af4cb37-review.txt) covers all six stages and 107 tests at revision `9af4cb37f1da1590e681cb488533053b6effac30`. That review ZIP had SHA-256 `081bc57a7675391d753057178a2605e644b1c1d1ad0cf4a1fb0976d9d04e4b47`. The [earlier manifest](history/9af4cb37.SHA256SUMS) lets a reader compare the file sets directly.

Each current archive preserves 382 of the 398 earlier paths byte for byte. They include every existing file in the results and checks directories. The later revision adds the [targeted replacement analysis](../../analysis/replacements.md), its inputs to the paper, checks and supplement S76. The changed verifier calls the new calculations. A past result on unchanged files cannot show that a new invocation of the complete verifier would pass. Keep the earlier evidence separate.

## An additional check of exact percentile limits

The [short JavaScript program](quantiles.cjs) uses the exported [project scores](../../results/projects.csv) and [finite distributions](../../results/finite.json). It checks 22 contrasts under three grouping schemes. It verifies all 66 point estimates, both ends of all 66 intervals and the two integer counts at each of the 132 endpoints. The calculation ran in V8 using the contents of both files. The Node.js command below reads them from disk. The input scores and definition of each contrast are shared with the paper. This check cannot establish the correctness of the parser that produced the project scores or the adequacy of the sampling frame.

For a candidate fraction u/v, a resampled ratio of sums is below the candidate exactly when the sum of the projected scores v a − u b is negative. Each group contributes a numerator a and a positive denominator b. Shift the projected integers so that the smallest exponent is zero. The coefficient of each power of x in P counts groups with that shifted score. For n draws, the coefficients of Q = Pⁿ count ordered samples. The identity P Q′ = n P′ Q gives a recurrence through the exponent corresponding to an unshifted sum of zero.

For each printed limit the reader counts ordered samples strictly below the fraction and at or below it. For the lower endpoint the former count must be less than nⁿ/40 and the latter must reach it. For the upper endpoint use 39 nⁿ/40. The check uses exact integers and verifies a small three-group example by enumerating all 27 ordered samples. It does not reconstruct the support size or the separate simulation-based intervals.

## How to check the record

From the checkout root, the first command checks the saved transcripts and compares each file with the relevant manifest. The second tests the distinction between partial and complete runs, including changes to the recorded status, labels and digests. The last command recalculates the exact interval bounds with Node.js and no installed modules. For a complete new replay, follow the [extraction and verification procedure](../../README.md#verify-the-full-study) on each ZIP without a stage selector.

~~~sh
python3.11 -B -S -m paper.astra_tse.release.receipts
python3.11 -B -S -m unittest paper.astra_tse.release.test_receipts
node paper/astra_tse/review/verification/quantiles.cjs
~~~

The optional argument `--require-all` on the first command rejects a partial record. Both archived records meet that requirement. It does not launch the missing stages. The transcripts live outside both ZIPs so their digests refer to fixed files. These checks apply to the indicated revision. A later release needs new records and a reassessment of the recorded scope.
