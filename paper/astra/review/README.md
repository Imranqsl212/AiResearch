# Internal AI review and response log

13 December 2026. Five fresh AI contexts received a short adversarial brief and only the first anonymous packet as assigned evidence. The shared working directory could still expose the checkout. Context separation cannot guarantee blinding. These are internal AI reports from one platform, without independent human peer review. No external referee was contacted. The first five reports concern ZIP `5576ddd7bd28225323da35283557be4b2480ad880d5f2752a063a46f982d7d0c`. A fresh sixth context assessed `2446170258f96460b83b42ccf4ea77b378ff48766ea5c875fe062d829916e5da` after revisions. We corrected and retested the remaining defect below. We did not repeat reviews to seek a different recommendation.

[Software engineering](se.md) · [Machine learning](ml.md) · [Statistics](statistics.md) · [Reproducibility](reproduction.md) · [Policy controls](policy.md) · [Final fresh check](final.md)

## Responses prepared for the authors

| Priority | Challenge | Response and test | Residual issue |
| --- | --- | --- | --- |
| Critical | A literal lookup can mimic the main result, even without reading the runner name | Sections 5.1–5.2 include a dictionary learned from Astra, checked against V2 in audit.py, and every three-column control in sensitivity.py. All 120 give +100 points, with realized accuracy ranging from 414/768 to 566/768. | These are sufficiency demonstrations. Test randomized mappings, isolated identification and intermediate rates in fresh data. |
| Critical | Choosing between programs cannot establish safer independent edits | Retain the weak pilot, two post-hoc parsers and all 48 outcomes. Section 7 and Figure S1 include the strict coverage failure and KEEP comparator. | Needs a calibrated file interface, human-reviewed cases, unseen projects and authorized collection. |
| Critical | Time absorbs setting | S2 gives four nonoverlapping intervals. Remove the causal effort inference, including in the conclusion. | Interleave configurations within time blocks on additional days. |
| Critical | Naming an owner might appear to reduce disclosure | Separate functional and policy outcomes, disclose 16 distinct unnamed inputs in 32 assignments, verify in test_replay.py. No programmed policy reduced violations. | No claim of a protective effect or non-code generalization. |
| Major | Subset weights and selection | Table 5a adds equal API weights and a 32-history card-independent restriction. S3 documents gross changes, conditional bootstrap and row permutations. | The rematch is exploratory. Only one CPython project, no population inference. |
| Major | The contrast can hide contrary transitions | Distinguish 18/128 changes of program from 128/128 changes in following. Luna high and Sol high have identical net D yet 14 versus zero control switches. | The degenerate interval does not imply certainty. |
| Major | Hidden tests missing in first ZIP | Added the frozen wrapper source, digest check, 96 input-level comparisons and 6,144 prompt bindings. Added a mismatched-contract guard. | Mode checks do not authenticate the service. |
| Major | Screening funnel and attempts | Separate 1,935 attempt-index units from the legacy count including skips. Preserve V1 missingness and visible-history mismatch in S1 and discrepancies.md. | Private service details remain unresolved. |
| Minor | Archived instructions, source tables and test omissions | Clarified exact packet scope, generated S3 and Table 6, printed all tables and added the synthetic tests to --full. | Historical commands require the full checkout. |
| Minor | Artifact presentation | Re-rendered PDFs, checked tables at page size and figures in grayscale, verified bylines and metadata and included Vera notice. | Venue typesetting and human copyediting remain pending. |
| Major | Final reviewer found aggregate pilot pairs depended on row order | Reproduced totals (1,0), (0,0), (2,2). Added the missing branch and assignment keys, rejected duplicates, regenerated lab/results.json and tested reversal and sorting for every parser. First-block totals are (2,2). | Original branch counts and strict coverage remain unchanged. |
| Minor | A shortcut fits D better than individual behavior | Added per-cell copy and correctness fields and action agreement to sensitivity.json. No triple matches more than 565/768 actions for either Sol setting. Generated 11,520 fixed-column pairs in lab/conflicts.py. | New pairs have no observed responses. |

Historical claims remain conditional on supplied records. The final article incorporates the negative findings. Major outstanding evidence needs concern external validity and human review, independent of the article build.

## Delivered revision

After the aggregate-pair correction, fresh extractions on Python 3.12.14 each passed all 113 manifest entries and 18 tests under `python3 -B -S -m paper.astra.replay --full`. These are verification runs by the lead. The sixth reviewer saw the preceding version.

| File | Final SHA-256 |
| --- | --- |
| anonymous.zip | `0c3e3ee4bde890c96083028e3b6cae5639274579afa901b73741d82db558e447` |
| authors.zip | `6a61a4484cfde0cfd7bd9db723d164575277c5e682213c09f501e19fef49607f` |
