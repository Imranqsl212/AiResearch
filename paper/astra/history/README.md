# Historical reproduction · 13 December 2026

Run these checks from the repository root. They never submit a prompt. The reference is revision `ca29be66cf3802ceb87cb189f480e16bf27c57e9`. The previous audit ZIP was unavailable. We reconstructed [25 module names](modules.txt) from the requested filename families. Counts match the earlier report, but equality of the module lists is unconfirmed.

## Two reviewer archives

```sh
python3 -B -S paper/astra/history/bindings.py
python3 -B -S paper/astra/history/packets.py
# Optional, in an interpreter with pandas and Pillow
python3 -B -S paper/astra/history/packets.py --extras
```

Both unchanged ZIP files passed all 19 standard-library commands on Python 3.12.2 and all 21 commands with extras on Python 3.12.14. [Full paired run](logs/packets.txt) includes both archive hashes, commands, stdout and exit codes. The script checks an independent outer digest, unique paths, all 248 manifest entries before and after each run, nine README links and 16 distinct advertised commands per ZIP. It adds four frozen-roster checks and the working-directory sensitivity check. Each extraction uses a fresh temporary directory. Each subprocess uses isolated mode, an explicit extracted root, a fresh environment and disabled site initialization for standard-library checks. The V2 rebuild writes outside the extracted tree. Both the Markdown and PNG matched byte for byte here. Fonts and rasterizers may change PNG bytes elsewhere.

The pandas replay executed both explicit modes and the installed default on seven inputs with pandas 2.2.3, NumPy 2.3.5 and Python 3.12.14. Pillow 13.0.0 rendered the graph. Matplotlib axis verification recounted saved observations. It did not run the historical Matplotlib checkout. QuixBugs checks replay the archived programs. The historical reviewer scripts do not verify provider identity or recover private sessions.

## Test fixtures

```sh
python3.12 -B -S -m unittest -v $(cat paper/astra/history/modules.txt)
python3.12 -B -S -m unittest -v tests.test_astra_history
```

| Test run | Passed | Errors | Skipped | Evidence |
| --- | ---: | ---: | ---: | --- |
| Untouched archive of ca29be66, Python 3.12.2 | 72 | 5 | 5 | [Initial failures](logs/baseline.txt) |
| Revised fixtures, no upstream cache | 77 | 0 | 5 | [Clean run](logs/fixed-clean.txt) |
| Revised fixtures, only the verified upstream inputs staged | 82 | 0 | 0 | [Staged run](logs/fixed-staged.txt) |
| Extra source-substitution tests, no upstream cache | 2 | 0 | 0 | [Guards](logs/guards.txt) |
| Local Python 3.14.7 with cache, including both guards | 84 | 0 | 0 | [Cross-version run](logs/default-python.txt) |

For the cold baseline we used `git archive ca29be66` extracted to an empty directory, then ran the first command there with the same module list supplied from the revised checkout. The earlier review used Python 3.12.16. We reproduced its failure counts on 3.12.2. Host paths were replaced in logs.

Four errors came from rebuilding two November QuixBugs rosters against newer checker bytes. Their collectors hash themselves. The revised test creates a temporary source tree with the archived November checker, checks every source digest against each roster and reruns the original generators. Both original plan comparisons remain in place. Thirteen November plans bind this snapshot. The two December panels bind the live checker and reject substitution. [Receipt check](logs/bindings.txt) also verifies the amended V2 source and reporting hashes. Three original source digests are recorded by the freeze and linked to the amendment, which does not establish when each version was executed. The fifth error was a missing optional quota field in a simulated retry. Only the mock argument namespace changed. No quota logic, frozen manifests, data, production sources or historical ZIPs changed.

## Optional upstream inputs

Install system timezone data including US/Eastern and America/New_York. In a dedicated environment, install six 1.17.0. The dateutil fixture invokes an isolated child process, so a user-site install alone is insufficient.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install six==1.17.0
# Choose exactly one acquisition route
.venv/bin/python -B -S paper/astra/history/fixtures.py --from-cache /path/to/c5_external_20261124
# Or explicitly opt into public downloads
.venv/bin/python -B -S paper/astra/history/fixtures.py --fetch
# Offline verification and tests
.venv/bin/python -B -S paper/astra/history/fixtures.py
.venv/bin/python -B -S -m unittest -v $(cat paper/astra/history/modules.txt)
```

The local run used `--from-cache` into a fresh extraction with six 1.17.0 already installed in the interpreter. [Fixture hashes](logs/fixtures.txt) cover twelve parent/fix files, the byte-pinned dateutil legacy archive and both system timezone files. Both zones agreed at both folds. No substitution was needed. The script checks the manifest and screening record before staging data and refuses altered or repacked archives. Network retrieval was tested with a simulated transport using the cached bytes. Live availability of these URLs was not verified. No third-party source archives are included here.

## Additional coverage

```sh
python3.12 -B -S -m unittest -v $(cat paper/astra/history/extended.txt)
# Optional isolated environment for the seven skipped synthetic checks
python3.11 -m venv .venv/glmm
.venv/glmm/bin/python -m pip install --only-binary=:all: -r analysis/c5_mixed_logistic_requirements_20261123.txt
.venv/glmm/bin/python -B -m unittest -v tests.test_c5_mixed_logistic_20261123.BackendTests
```

[31 additional modules](extended.txt) cover 14 checks for free edits, production patches and SWE-bench recounts plus 176 historical C5 tests. [183 of 190 passed](logs/extended.txt) with site initialization off, and [all seven optional checks passed](logs/backend.txt) separately with the pinned Python 3.11 backend. The backend emitted deprecation warnings. The quota and model events in the extended log are simulated. These runs cover selected groups only. The historical CI workflow already checks the two packet verifiers and week-two report. It also runs older agent-stopping and matched-pilot jobs outside this audit. No hosted workflow was dispatched.
