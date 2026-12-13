# Review copy • execution history and code selection

Start with paper/astra/manuscript.pdf and supplement.pdf. Extract this packet to an empty directory. From the directory containing SHA256SUMS, with Python 3.12 or 3.14 and no accounts, use

```sh
python3 -B -S -m paper.astra.replay
```

This checks the manifest, recomputes the data tables in a temporary directory and verifies the saved text, without running generated programs. For the simulation, controls and tests, append --full. The packaged copy contains only this study's inputs. The historical c5 project, its test suite, rendering dependencies and model weights are excluded. Public source overlap makes reidentification possible. No permission to redistribute third-party material is implied.

Read paper/astra/stat.json under producer_rematch.contrasts to locate Table 2. Each followed array is ordered C1, C9, O1, O9. For example, Sol low gives 100 times [(76 - 0) - (38 - 37)] / 76. The result is a change in following, not deployment accuracy. To print all source tables, run python3 -B -S -m paper.astra.tables in a working copy after verification. The pilot recount compares frozen responses and cached sandbox receipts. It sends no new requests. Do not put review packets in a model's context.

For the source-to-claim index see paper/astra/claims.json and discrepancies.md. The primary data are analysis/runner_history* and the earlier series listed in paper/astra/earlier.json. Four separate task cohorts should never be pooled. The related, design, corpus, demo and lab folders distinguish outside reports, planning simulations, source review, measured counts and local trials. Open paper/astra/demo/index.html directly for an offline example. Reviewers can inspect all inputs without running scripts.

The review command also executes the eight digest-bound reference wrappers on their six undisplayed cases. It rechecks every displayed V2 source and derives the same behavioral pass matrix used for deployment. The packet does not run code from hosted responses. The offline reanalysis of earlier expressions uses a restricted evaluator. Original generator, archive and collection commands quoted inside historical protocols require the full checkout. The supported packet commands appear here. The SHA-256 manifest protects consistency against accidental drift. It is unsigned.

The PDFs are hashed. The plain replay checks every Markdown table against its data, including leave-one-API-out and pilot outcomes. For a clean build of the paper and figures use the full checkout's rendering instructions. The original public repository, service status and author affiliations are outside the scope of this review copy.
