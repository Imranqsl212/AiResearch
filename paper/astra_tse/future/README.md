# Caller pilot kit

**Unrun experiment.** No model has been evaluated with this instrument. The package prepares a paired experiment, verifies every target by a second implementation and scores externally collected responses. It cannot send a request, install software or launch a model. The calibration and evaluation observations come from the companion's completed deterministic caller study. They remain separate from any future model results.

## Three offline commands

From the directory containing `caller-pilot.zip`, run CPython 3.11 with no site packages. No unpacking, model, account or network is needed.

```sh
python3.11 -I -B -S caller-pilot.zip verify
python3.11 -I -B -S caller-pilot.zip example --arm code
python3.11 -I -B -S caller-pilot.zip design
```

The first command checks all 2,968 prompts for one profile and 5,796 candidate costs on different inputs. The remaining tests use artificial logs. The [design](PROTOCOL.md) specifies two model families, four control margins per family, the 64-block paired endpoint, threats, planning calculations and resource limits. No empirical model rates appear in these files.

## Exercise the bookkeeping

Use an empty working directory containing the kit. The following example creates a simulated plan and grades a run that stopped before the first response. A zero in that report is a penalty for missing assignments. No model has failed a test.

```sh
python3.11 -I -B -S caller-pilot.zip profiles > profiles.json
python3.11 -I -B -S caller-pilot.zip export profiles.json assignments.jsonl
python3.11 -I -c "from pathlib import Path; Path('unstarted.jsonl').touch(exist_ok=False)"
python3.11 -I -B -S caller-pilot.zip grade profiles.json unstarted.jsonl > report.json
```

The report should show `simulated`, zero terminal records, 5,936 planned attempts and an ineligible comparison. The exporter refuses to overwrite a plan. To score real observations, first prepare a separate plan with authenticated model settings, a budget and a preflight record. Use the [schema](SCHEMA.md). Send only the user text in each request with its prescribed constraint and settings. Keep the evaluation file, task ledger, repository, scores and conversation history out of the evaluated context. This kit supplies no automatic transport.

## Audit the construction in the full project

The complete source tree adds the preparation and packaging programs. From the checkout root run the following commands.

```sh
python3.11 -B -S -m paper.astra_tse.future.prepare
python3.11 -B -S -m paper.astra_tse.future.lab verify
python3.11 -B -S -m paper.astra_tse.future.package
```

The first check compares the two JSON panels to the original calibration tables and all 336 test calls. The last command compares a newly built ZIP to the saved bytes. The archive contains a member manifest. The prompt-only [reader](reader.py) enumerates worlds and recognizes just the visible deployment grammar. The [grader](grade.py) uses the symbolic assignments and closed-form posterior. A separate [comparison](inspect_design.py) checks them on every choice and verifies which redactions leave identical messages with opposing targets. A shallow grammar reader is enough to solve these tasks.
