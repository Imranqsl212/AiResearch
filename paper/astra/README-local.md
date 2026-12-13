# Building the execution-history study

Run commands from the checkout root. The [reviewer instructions](REVIEW.md) describe the smaller offline ZIP. No default command sends a request. Python 3.12 and 3.14 were exercised. The replay stages input copies in a fresh temporary directory and compares regenerated records with the originals. No third-party package is needed to replay the paper's main numbers.

```sh
python3 -B -S -m paper.astra.replay
make -f paper/astra/Makefile quick
make -f paper/astra/Makefile full
make -f paper/astra/Makefile history
```

The full command also runs the prospective simulations, synthetic controls, test guards and factorial enumeration. For the full 84-test historical profile, prepare the verified inputs per [history](history/README.md), then run `make -f paper/astra/Makefile fixtures` and `python3 -B -S paper/astra/history/check_suite.py`. A clean checkout without those inputs has five documented skips and uses `--cold`. Historical checkout tests use only their own pinned inputs. See the history log for separate optional model-free statistical dependencies.

### Article source and build

Edit [manuscript.src](manuscript.src) and [supplement.src](supplement.src). A semantic key between double braces selects a table. Each page starts after a horizontal rule. The renderer carries forward the c5 invariant ReportLab build, author-free metadata check and pypdfium2 rendering workflow, using the portable Vera font. The historical c5 builder remains untouched. Keep the paper in this review layout until the authors verify the target journal template. It is not IEEE typeset.

Prepare a separate Python 3.12 environment from reviewed wheels. Only this installation step may need network access. The supplied pack builder includes the font notice and excludes internal reviews, author communications, talks, checkout history and local state.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r paper/astra/requirements.txt
make -f paper/astra/Makefile tables
make -f paper/astra/Makefile figures RENDER=.venv/bin/python
make -f paper/astra/Makefile pdf RENDER=.venv/bin/python
make -f paper/astra/Makefile packets RENDER=.venv/bin/python
make -f paper/astra/Makefile all RENDER=.venv/bin/python
```

The final command combines full replay, quick guards, historical offline checks and artifact builds. To reproduce the seven pandas cases separately, use Python 3.12.14 with pandas 2.2.3 and NumPy 2.3.5 and run `python3 -B -m experiments.runner_history_transfer --replay`. The same environment runs `python3 -B paper/astra/corpus/checks.py --check`.

### Scope and distribution

[claims.json](claims.json) maps claim IDs to samples, commands, output files and JSON keys. Run output-writing research commands only in a working copy. Keep original model ledgers immutable. The registration draft and scripts in [lab](lab/README.md) distinguish real requests from policy simulations. No live collection is part of the build.

These are local working copies. The manuscript and study fingerprints can identify a public project even in a byline-free packet. The blind ZIP omits direct author identifiers, local paths and Git metadata. Check [rights and terms](communication/dependencies.md), all declarations and venue-specific eligibility before any redistribution.
