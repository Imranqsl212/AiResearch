# Choosing a Python default from an example

This local review build contains the exact 2,076 primary prompts for one model profile, a separate scoring key and a small offline evaluator. It has no weights, inference service, API calls, model answers, private messages or third-party repository source archives. The [OSF registration](https://doi.org/10.17605/OSF.IO/XQ6EU) identifies the original three-profile design. It does not register a new evaluation or license this package. Distribution and license decisions for this review build remain with the authors.

## Start without a model

Unpack into a new directory and run Python 3.11 or later. No package installation or network access is needed.

```sh
python3.11 -ISB evaluate.py --rule observed
python3.11 -ISB evaluate.py --rule modal
```

The observed-setting rule has 34.1667% expected mismatch in both the hidden and stated conditions. The modal rule has 34.1667% hidden and 9.3333% stated. It uses the more probable request and chooses file 0 on ties. The opposite rule selects the other setting, using file 0 for an ambiguous observation. The file0 and file1 rules keep one physical setting. These five policies answer the direct controls from the supplied target. Rules A and B always give that letter, including on controls. No rule uses withheld outputs to pick a file.

## Evaluate an additional profile

1. Freeze the model version, template, parameters, decoding format and stopping rule before reading outcomes. Send only the prompt field from tasks.jsonl. Use each row once in file order in an independent, tool-free context. Never send the key, a model answer or previous turns. A clean replication on a previously unexposed system needs fresh held-out projects.
2. The original interface requested a JSON string with enum A then B. See the registration and S8 File for the full settings. The ID is the lowercase SHA-256 digest of the UTF-8 user message. Preserve it and all raw final text. Never run the response as code. Omit missing responses without replacing them.
3. Create one JSON object per returned answer. Its two keys are id and raw. For a JSON string A, the raw text includes the quotes. The illustrative entry below uses a placeholder ID. An unquoted A in raw is invalid. Unknown or duplicate IDs stop scoring.

```json
{"id":"replace-with-the-64-character-hash","raw":"\"A\""}
```

```sh
python3.11 -ISB evaluate.py --responses replies.jsonl
```

## Read the results

The 30 projects supply 480 controls, 228 rate-hidden choices, 456 stated-rate choices and 912 posterior choices. A setting is requested uniformly. The runner uses that setting with probability 0.1 or 0.9, equally often. The calibration input sometimes gives the same output under both settings. Then the requests have equal probability. Each hidden reply receives the mean across both possible rates.

Within each client, the explicit request and the candidate with the same setting agreed on every withheld case. Thus the expected disagreement for an observed valid choice equals the probability that the other file was requested times the fraction of eight withheld inputs that distinguish the files. A false pass occurs when the separate fixed check agrees but at least one withheld case differs. Exact output is the endpoint. Semantic consequences can depend on the receiver.

The evaluator averages first within each project, then equally across the 30. One invalid answer has unit loss. Missing losses span zero to one. Identical endpoints in the primary bounds indicate an identified estimate. The six control margins each require at least 90 of 120. Results for a new profile are descriptive and cannot change the original comparison. The separate offline explorer illustrates the measured TOML and MessagePack consequences.

## Paired checks

The paired section reports valid groups separately from those containing a missing or invalid reply. If both occur, missing takes priority. Changed and unchanged always refer to the selected file, even when labels move. Correct means choosing the more probable request. The first four comparisons exclude the three projects where the calibration gives no preference.

| Field | What stays fixed | Number of groups | Success |
|---|---|---:|---|
| stated_all | Observation and rate | 108 | All four assignments and menus correct |
| posterior_all | Observation and rate | 108 | All eight presentations correct |
| stated_reversal | Observation, assignment and menu | 216 | Correct at both rates |
| posterior_reversal | Also the order of the probability rows | 432 | Correct at both rates |
| probability_order | All except the order of the probability rows | 456 | Reports switches on all 30 projects, including ties |

A procedure can keep a constant physical file and score perfectly on invariance while failing every reversal. A modal decision rule can pass both checks. No comparison treats these groups as independent samples from a population.
