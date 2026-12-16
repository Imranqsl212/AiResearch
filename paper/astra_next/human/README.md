# Two-reader review of the Python requirements

**Human review is pending.** These are blank materials for ten [upstream edits](../upstream/README.md) and their [additional checks](../independent/README.md). No one has been recruited or rated an item through this package. The exploratory pilot proceeds independently. A later review can assess the materials, but cannot establish that the pilot had prior human approval or turn it into a confirmatory study.

## Verify or rebuild offline

Run from this directory with Python 3.10 or later and the standard library.

```sh
python3 -I -B review.py --check
python3 -I -B test_review.py
work=$(mktemp -d)
python3 -I -B review.py --build "$work/packets"
diff -r packets "$work/packets"
```

The generator reads four pinned JSON files and two instruction templates. It never imports the reference programs or reads model sessions. The [manifest](packets/manifest.json) records input and packet digests and the public seed. SHA-256 ranks item IDs separately for each reader's order. A separate ranking balances the two sides five to five and reverses every pair between readers. Codes are reader-specific. The [key](packets/key.csv) maps X and Y to the source data's indices 0 and 1. It also identifies the appropriate release for each. Keep both files with the coordinator.

## Run the review privately

Use two independent Python practitioners who did not prepare the tasks or see the study materials, other judgments or model outcomes. Keep all outcomes and analyses hidden until adjudication is closed. Use an outcome-blind coordinator and adjudicator. The full archive contains both stages. The separation depends on distributing only the named subfolders. Public APIs may be recognizable and the key can be reconstructed from the released files.

1. Give each reader only their own first folder, [blind/r1](packets/blind/r1/README.md) or [blind/r2](packets/blind/r2/README.md). Each contains ten requirement pairs with neutral context, function names replaced by `f`, and a blank form. The readers independently rate each side and propose a distinguishing call before seeing sources or expected results.
2. Save both returns unchanged as `blind/r1.csv` and `blind/r2.csv` under a fresh private directory outside the repository. Seal this round before releasing any second folder. Keep receipts and original bytes independently archived.
3. Give the same people only their corresponding [audit/r1](packets/audit/r1/README.md) or [audit/r2](packets/audit/r2/README.md). They now see pinned release and evidence links, explicit option mappings and paired labels. Use cached source files when needed. Each checks 10 visible calls, 120 original hidden calls and 240 additional calls, yielding 740 expected values per reader. There are two release contrasts and eight changes to a documented option's default. Save the returns under `audit/` as `r1.csv`, `r1-calls.csv`, `r2.csv` and `r2-calls.csv`.
4. Seal round 2, then compare. Keep returns private and consult the original rationales, predictions and notes before adjudication. Record adjudication in the generated `decisions.csv`. Summarize only after all concerns have a disposition. Never distribute the full archive to readers or put it in a generation workspace.

Use each command at its respective step. Here `private` points to the private directory containing the returns.

```sh
python3 -I -B review.py --seal-blind "$private"
python3 -I -B review.py --seal-audit "$private"
python3 -I -B review.py --compare "$private"
python3 -I -B review.py --summarize "$private"
```

Missing rows, altered item codes, changed calls, incomplete judgments and unconfirmed exposure status stop the process. Each receipt binds the exact CSV bytes and the previous receipt or manifest. The tool refuses to replace existing receipts, decision forms or summaries. Local timestamps and hashes cannot prove identity, independence or review timing. Archive each receipt separately as it is created. Check citations, free text and actual workflow compliance manually. Do not collect personal identifiers in these files.

If a reader saw prohibited materials, stop, log the phase, packet code and reason privately using a copy of [incidents.csv](packets/incidents.csv), preserve the affected files and replace that reader for both rounds. Use a new private directory and fresh receipts. Retain the other reader's unchanged independent work only if unaffected. Recognition from ordinary API use is recorded separately. A missing return leaves the review pending. Never fill a blank on a reader's behalf.

## Inclusion and disagreement rules

The unit of inclusion is an entire task. Both readers must independently give **each** requirement at least 3 of 4 for plausibility, identify a distinguishing call, confirm both source mappings, accept the visible witness, scope and coverage, report no other material concern and verify both outputs of every call. Any `no` or `unsure` on these checks blocks inclusion. A missing or inadequate rationale requires clarification before sealing. If a material issue emerges later, withhold the item and initiate a new review.

The comparison restores canonical sides before pairing. Every difference in a graded or categorical inclusion judgment and every failed criterion, even a shared failure, creates one decision row. A suffix `.0` or `.1` identifies the original requirement. The unmodified forms retain both readers' explanations. Different proposed examples and ordinary recognition are descriptive.

- Document consensus or ask a third independent, unexposed practitioner to assess the disputed point before reading the other rationales. Record `consensus`, `third` or `unresolved` in `method`. Cite the specific evidence and reasoning in `rationale`.
- Use `retain`, `revise` or `exclude` in `decision`. Only a nonblocking difference, such as a 3 versus 4, can be retained. A blocking issue requires revision or exclusion. Unresolved issues require exclusion. Exclusion takes precedence over revision. Any changed item needs a new version, fresh packets and new blind review.

The private `summary.json` reports exact agreement and joint passes over the original reader pairs for 20 plausibility judgments, 20 source judgments, each task criterion and each group of output labels. It also counts paired calls separately by visibility, default agreement and named options. Call agreement requires identical judgments on both sides. A joint pass requires four affirmative judgments per call. Report counts with their denominators, recognition, dispute methods and final disposition across all ten tasks. Calls and repeated labels are nested checks within tasks. They supply no additional independent projects.
