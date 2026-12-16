# How much do two release suites determine?

Exploratory analysis of Pydantic and Click, designed on 15 December 2026 after inspecting the published sources and existing fixtures, before looking at transfer or clarification responses. A version space is the set of rules consistent with observed labels. Counts below are **conditional on an explicit family**. They do not describe the fraction of Python programs, developers or model answers that would pass. The new inputs are diagnostic. They leave the original joint score and the earlier 68 probes untouched.

## Boundary rules for Pydantic

Restrict U01 to ASCII letters, digits and underscores. Preserve each character in order, lowercasing letters. Permit an extra underscore only between adjacent alphanumeric characters. One decision bit uses the classes of the preceding character, the current character and the next character. Let L, U and D denote lower case, upper case and digit. The third class can also be underscore or end ($). This gives 3 × 3 × 5 = 45 bits.

A labeled example fixes exactly the distinct bits that it visits. The sequence of alphanumeric characters and the existing separators are known, so the presence of each additional separator is observable. Each unobserved bit can be toggled independently, and every bit can be visited on a legal input. In the older release insert before an uppercase after a lower case or digit, and before a digit after any letter. In the newer, keep the uppercase rule, limit the digit rule to lower case predecessors and add UUL for the last uppercase in a run followed by a lower case letter.

| Inputs | Bits determined | Tables per target |
|---|---:|---:|
| Displayed call | 5 | 1,099,511,627,776 |
| First 13 | 19 | 67,108,864 |
| First 37 | 31 | 16,384 |
| Also required direct source tests | 33 | 4,096 |
| Also the five earlier U01 witnesses | 36 | 512 |
| Instead add the pair below to the required suite | 45 | 1 |

The 17 + 17 or 17 + 18 required source calls across checkouts cover the same two additional cells (ULU and LD_). Each checkout alone adds both. The checker binds the decoded parameters and expected outputs to the static call audit, retaining only the calls that the target passed.

The inputs **Aa_A7aA_7A_7B** and **8bc9i4n_53g** cover the remaining 12 contexts. Either alone leaves six bits free. At least two inputs are needed for DL$ and DU$. The breadth-first search records the last two classes and a mask of covered missing bits. Finish each input only on a new required terminal. Among shortest lists this loses no solution, and the number of terminals is fixed. The first solution uses 24 characters, excluding the two end markers. A [separate counting proof](../release_check/README.md) bounds total characters even with more calls. After the five earlier witnesses a different single 19-character input would suffice.

## Sentence rules for Click

Restrict U02 to string inputs and the default length 45. Keep either all text or the first paragraph before a double line feed. Split on whitespace, optionally discard an initial backspace word, then stop at the end or after the first matching word. The four policies are never stop early, end in a period, end in a single period excluding repeated periods, and contain any period. Join words with single spaces.

Two integer parameters govern truncation. If the normalized sentence fits width W, return it. Otherwise keep the longest whole-word prefix of length at most R and append three dots, with 0 ≤ R ≤ W. No upper bound is imposed. For each combination of flags a disagreement between an untruncated sentence and its label forces W below that sentence’s length. This makes exhaustive search finite on the first 13 calls. Both releases stop at words ending in a period. The older uses all text, retains the marker and has R = 45. The newer uses the first paragraph, removes the initial marker and has R = 42.

| Direct checks | Older | Newer |
|---|---:|---:|
| First 13 | 22 | 48 |
| First 37 | 6 | 6 |
| Add the six earlier U02 witnesses | 3 | 3 |
| Also add the new 46-character input | 1 | 1 |

The six survivors pair W in {45, 46, 47} with either of the two word-ending rules. Each passed the target-required source tests in both checkouts. “Loading... Please wait.” already distinguishes these stop rules. “Show an overview of the selected data sources.” excludes W = 46 and 47 for both published targets. A single call from 37 cannot do both jobs. Distinguishing 45 from 46 under the published stop rule requires a length of exactly 46. Ignoring the final period group can only extend that sentence, leaving the same retained prefix at W = 45. A 46-character call and “.. x” attain the 50-character lower bound for identifying each published target. To separate all six settings with a fixed list, add a 47-character word to those two calls. The [bound of three calls and 97 characters](../test_sources/README.md) is sharp.

The [adaptive query analysis](queries.md) gives exact tradeoffs if a reader can see a returned string before selecting the next input.

## Executed checks and secondary analyses

We wrote 18 alternative implementations. Per U01 target we used the intended table and two variants toggling the 12 or nine cells missing after the required checks or after the five witnesses. Per U02 target we used all six surviving settings. This deliberately selects difficult alternatives. A fresh insertion was evaluated on both releases for each file, for 36 project runs and 798 additional distinct file and input pairs, including reference checks.

| Authored files | Original joint | Also earlier probes | Also new probes only | All combined |
|---|---:|---:|---:|---:|
| U01 | 6 | 4 | 2 | 2 |
| U02 | 12 | 6 | 4 | 2 |
| Total | 18 | 10 | 6 | 4 |

Only 11 of the 68 earlier additional probes concern these releases. The remaining six faulty files after those probes fail at least one of the three new inputs. All four intended alternatives survive. Even a perfect score on this extension leaves unconstrained algorithms outside the families.

Run offline from the repository root.

~~~sh
python3 -B -S -m paper.astra_next.version_space.controls
python3 -I -B -S paper/astra_next/release_check/verify.py
python3 -B -S -m unittest paper.astra_next.version_space.test_space
~~~

The first command derives the tables and checks the saved receipts. The second recomputes the bounds and calls only the four source snippets with a fixed digest. The third exercises the implementation and score transitions. The normal replay never executes generated files.

Once each pair of waves closes, reproduce the corresponding secondary analysis after the joint and 68-probe receipts have been verified.

~~~sh
python3 -B -S -m paper.astra_next.version_space.replay transfer
python3 -B -S -m paper.astra_next.version_space.replay clarify
~~~

Only the original isolated evaluator creates new receipts with the additional flag --execute-isolated. Reassess joint passes for the two release tasks. Keep failures on the full assignment denominator. Report the joint score alone, with the three new inputs, with the previous 68, and with all 71. Count affected assignments and distinct files separately. A test failure can change a behavioral classification. No test identifies the hidden client request.
