# Offline recount of the screens and module study

Run from the repository root with Python 3.11 or later. Preflight reads the seven
freeze headers and plans, the module source fixture and the upstream case and
provenance inputs. The tests use fabricated responses, seals and executions.

~~~sh
python3.11 -B -S -m paper.astra_next.recount_edges --preflight
python3.11 -B -S -m unittest -q paper.astra_next.recount_edges.test_recount
python3.11 -B -S -m paper.astra_next.recount_edges --screens
python3.11 -B -S -m paper.astra_next.recount_edges --modules
~~~

JSON goes to stdout. Use `--output report.json` to write a new report and
`--ledger rows.jsonl.gz` for a new compressed trial ledger in either replay mode.
The ledger omits prompts and submitted text. Each replay requires all of its
waves to be sealed. Missing seals withhold the whole summary. No live logs,
published grades or score tables are inputs.

* **Screens** checks 96 calibration and 240 follow-up assignments. The comparison
  tables are under `calibration` and `screen`. Each study shares 72 reference
  checks across profiles, reported once under `controls`. Reference files come
  from the choice prompts. Each delivered file, including the installed file
  for KEEP, joins to nine typed outputs by exact source and input. Invalid
  responses stay in the denominators. The historical field `shown` means test
  zero. Neither set of frozen prompts displays an example input and output.
  The remaining eight tests determine `hidden`. Paired cells use success in
  the left condition followed by success in the right condition.
* **Modules** checks 22 location and 84 editing trials per profile, including
  path reversals, the assigned rotation and the time window. A targeted name
  can still fail the splice rules. Without a module execution archive the
  report stops at delivery and targeting. With the archive it adds open-file
  and routed joint grades, and checks reconstructed module digests. A missing
  excerpt archive omits only the comparison to earlier deliveries. With both
  archives the comparison uses the 84 matched earlier edits per profile.
  `working_mass`, `faulty_mass`, `kept_mass` and `repaired_mass` are in tenths
  of a trial. The guarded rule retains the start on invalid delivery or a path
  miss. A valid edit implementing neither behavior still receives zero.

This implementation used the protocols, frozen inputs and source definitions
of the recording, parsing and scoring formats. The follow-up protocol itself
mentions earlier aggregate results. It imports only standard Python and
the separate [transfer recount](../recount_transfer/recount.py) for JSON and hash
helpers, card weights, transfer plan and seal verification, and execution joins.
It parses Python syntax without running submissions. The calibration freeze
omits the runner, so both screen banks use the second freeze's runner digest.
All screen and module execution keys must be used. The earlier transfer archive
is checked only for the matched subset here. Local hashes establish consistency
with the pinned headers and archived observations. They cannot authenticate the
service, prove independent collection or reproduce test execution.
