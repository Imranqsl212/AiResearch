# Independent check of the compact editing study

This reader checks the [compact protocol](../compact/PROTOCOL.md) using Python 3.11 and the standard library. It imports only modules in this directory and the standard library. All commands are read-only. The reader has no facility to contact a service, dispatch work, run a proposed function or start a test process for a submitted file.

## Before outcomes

From the repository root, run the synthetic tests and the two plan checks.

~~~sh
python3.11 -B -S -m unittest discover -s paper/astra_next/compact_check -t . -q
python3.11 -B -S -m paper.astra_next.compact_check --preflight
python3.11 -B -S -m paper.astra_next.compact_check --plans
~~~

The [plan check](plans.py) starts from the two frozen transfer plans, installed excerpts and public cases. It matches each project prefix to both One and Edit, checks the visible producer output and history counts, and verifies that opposite confirmations differ only in their binding letter. It reconstructs the toy text, compact instructions, schema, request hashes, seeded project order, balanced order of profile blocks and within-context order. For each profile it counts the positions of the eight treatments and all directed within-context adjacencies. The preflight comparison covers 640 project and 16 toy requests.

The plans option also checks the four registered rosters byte for byte, their freeze headers, pins, local anchor and selected source bindings. Neither plan command opens event logs, model replies, execution receipts or results.

The synthetic tests cover overlapping occurrences, simultaneous byte edits, Unicode, the final newline, signature changes, lost text during insertion, duplicate choice keys, control reuse, missing and unused execution evidence, an ambiguous integration suite, and the different consequences of rejection and test failure. A fabricated 320-assignment profile exercises the tables against hand-specified totals and then perturbs one result to ensure disagreement is detected.

## After complete delivery and scoring

Run the following command only after all four compact archives are sealed, the final ledger records completion and the execution and results files exist.

~~~sh
python3.11 -B -S -m paper.astra_next.compact_check --sealed
~~~

The [archive reader](records.py) verifies seals, canonical records, request identity, receipt chains and chronology. The [audit](audit.py) checks the serial schedule across profiles, the predecessor date and unresolved count, launch and stop boundaries, and the new usage entries against the final ledger. Toy responses contribute to physical accounting only.

The [delivery reader](delivery.py) works with the original function's UTF-8 bytes. A search is unique if its first and last matching offsets coincide. It locates every span before replacing disjoint spans from right to left. It checks Python syntax trees, the parameter list, optionality, context, insertion equality and the size limit. It separately parses the original Edit fences and One menu replies.

The [execution reader](execution.py) rebuilds call descriptors and receipt keys. It compares recorded outputs to both requirements using typed JSON equality, including shown, hidden, explicit-option and independent calls. A source-suite result supports a mode if it covers the full test set and passes every test the corresponding reference passed. Joint credit requires that support and complete standalone agreement. All new execution keys must be used. An absent execution is an audit error.

The [comparison](estimates.py) enumerates ten possible requests per Raw or Masked assignment and one per Confirmed order. It derives matched gains and losses from sets of served assignments and computes collision losses from actual receipt text, finish reasons, inserted bytes and implemented modes. It compares each compact grade, both policies, the signed primary differences and rule, all nine methods, assignment-level delivery counts, project breakdowns, owner omissions and complete-schedule bounds with the saved report. The mechanical control uses the bound displayed probe records and candidate outcomes.

## Limits

The sealed command handles complete schedules only. It never reads an open journal or imputes an absent response. The receipt check verifies consistency of local evidence. It cannot independently establish collection time, service behavior, test execution or test adequacy. It shares the supplied cases, labeled checks, archived outputs and registered protocol with the main analysis. Syntax acceptance follows the local Python parser, so a version-specific syntax disagreement warrants checking the interpreter used for the original evaluation.
