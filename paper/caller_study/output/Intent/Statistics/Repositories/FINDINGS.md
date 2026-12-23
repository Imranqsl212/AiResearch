# What other tests in the same project predict

The ledger contains 700 acquisition records for 700 fixed positions. The original computer handled 428 and a separate private CPU worker handled 272. The change in host preserved the order and the interpreter series. Each record documents an attempt or a reason for exclusion. A scan is a completed extraction. A project needs at least two different normalized expectations for the grouped holdout.

The first 373 records preceded the public timestamp of the second plan. Their results were known before continuation. Later E ranks are a lower-ranked subset of the same search. An extra sensitivity drops expectations whose normalized payload appeared in the 14-release sample or any earlier scan, drops owner names seen in ranks 1–373, or applies both restrictions. We recompute training sets and eligibility after filtering. None of these restrictions changes the E rule.

| Ranks | Filter | Scans | Eligible | Expectations | Compact % | Local % | Gain (pp) | 2.5% | 97.5% | Improved | Tied | Worse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 121–373 | original | 182 | 61 | 392 | 44.08 | 17.49 | 26.59 | 15.93 | 37.69 | 18 | 42 | 1 |
| 374–540 | original | 104 | 13 | 74 | 57.41 | 42.71 | 14.71 | −6.96 | 39.19 | 4 | 6 | 3 |
| 374–540 | novel payload | 104 | 6 | 21 | 65.28 | 56.25 | 9.03 | −27.78 | 50.69 | 2 | 2 | 2 |
| 374–540 | different owner | 104 | 11 | 59 | 61.21 | 43.83 | 17.38 | −7.73 | 45.87 | 4 | 4 | 3 |
| 374–540 | both filters | 104 | 6 | 21 | 65.28 | 56.25 | 9.03 | −27.78 | 50.69 | 2 | 2 | 2 |
| 121–540 | original | 286 | 74 | 466 | 46.42 | 21.92 | 24.50 | 14.77 | 34.58 | 22 | 48 | 4 |
| 1–120 | original | 120 | 9 | 30 | 36.11 | 19.44 | 16.67 | −11.11 | 50.00 | 2 | 6 | 1 |
| 541–700 | original | 117 | 2 | 8 | 50.00 | 10.00 | 40.00 | 0.00 | 80.00 | 1 | 1 | 0 |

A positive gain means fewer exact byte mismatches. Intervals resample complete projects within the specified set. Small groups with fewer than 20 projects or fewer than 10 changing projects are flagged in continuation.csv. An empty group has no estimate. The search was targeted and may include related projects.

## Matched file comparison

After learning the full results, we compared the two holdouts on identical scorable E path–fixture pairs. Both procedures remove the evaluated payload. The file procedure also removes other examples from the evaluation file. Each path–fixture pair counts once within project. Each contributing project has equal weight. Positive differences favor the second method.

| First | Second | Projects | Cases | First % | Second % | Gain (pp) | 2.5% | 97.5% |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| compact | payload | 56 | 477 | 44.27 | 19.78 | 24.49 | 13.69 | 35.82 |
| compact | file | 56 | 477 | 44.27 | 31.60 | 12.67 | −0.75 | 26.67 |
| payload | file | 56 | 477 | 19.78 | 31.60 | −11.81 | −18.00 | −6.19 |

## Dependence on shared tests

This additional analysis followed inspection of the full estimates. Projects are connected when an identical test file contributes an assertion to each. We draw entire connected groups with replacement, keeping projects equally weighted. A separate calculation drops shared test files and reconstructs both training sets. These checks leave the planned result unchanged.

| Input | Comparison | Projects | Groups | Largest | Gain (pp) | 2.5% | 97.5% | Equal groups (pp) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| full | all payload | 74 | 63 | 11 | 24.50 | 13.46 | 38.05 | 27.19 |
| full | compact vs payload | 56 | 45 | 11 | 24.49 | 11.90 | 40.97 | 28.25 |
| full | compact vs file | 56 | 45 | 11 | 12.67 | −8.95 | 37.89 | 23.79 |
| full | payload vs file | 56 | 45 | 11 | −11.81 | −23.54 | −0.35 | −4.46 |
| unshared | all payload | 65 | 65 | 1 | 27.12 | 15.89 | 39.08 | 27.12 |
| unshared | compact vs payload | 47 | 47 | 1 | 28.11 | 15.11 | 41.23 | 28.11 |
| unshared | compact vs file | 47 | 47 | 1 | 23.41 | 9.30 | 37.39 | 23.41 |
| unshared | payload vs file | 47 | 47 | 1 | −4.71 | −10.38 | 0.00 | −4.71 |

All payload uses each eligible project's distinct assertions once. The other three comparisons use the same path–fixture pairs for both procedures. Each contrast subtracts the error rate of the second method from the first. In the first row the reference is always compact.

## Other measurements

### Frame R

120/120 attempted. 120 scanned. ok 120.

For A the sensitivity estimates are 20.00 points under file holdout and 16.67 after deleting shared blobs.

For C, 211 distinct project–operation–input combinations came from 34 projects across 4 operations. The settings differed on 5 of them. Giving each operation and then each contributing project equal weight yields 25.09% distinguishable, versus 50.00% for the corresponding constructed inputs. This reweights recorded answers without querying a model on the repository.

### Frame E

420/420 attempted. 286 scanned. compressed_limit 131 · ok 286 · service_limit 1 · transient 2.

For A the sensitivity estimates are 12.67 points under file holdout and 27.12 after deleting shared blobs. If all 134 unscanned, nonduplicate projects were eligible and each could contribute any difference from −100 to 100 points, the mean could range from −55.71 to 73.14 points.

For C, 9335 distinct project–operation–input combinations came from 218 projects across 7 operations. The settings differed on 529 of them. Giving each operation and then each contributing project equal weight yields 36.94% distinguishable, versus 50.00% for the corresponding constructed inputs. This reweights recorded answers without querying a model on the repository.

### Frame T

160/160 attempted. 117 scanned. compressed_limit 42 · duplicate_commit 1 · ok 117.

For A the sensitivity estimates are 0.00 points under file holdout and 40.00 after deleting shared blobs. If all 42 unscanned, nonduplicate projects were eligible and each could contribute any difference from −100 to 100 points, the mean could range from −93.64 to 97.27 points.

For C, 1106 distinct project–operation–input combinations came from 46 projects across 7 operations. The settings differed on 51 of them. Giving each operation and then each contributing project equal weight yields 38.07% distinguishable, versus 57.14% for the corresponding constructed inputs. This reweights recorded answers without querying a model on the repository.

A concerns exact JSON assertions. B concerns request encodings. C reweights historical decisions. D predicts written settings across files. Refer to summary.json and the prefixed tables, including empty analyses. No installed repository, model-generated patch or test suite was run for this part of the study.
