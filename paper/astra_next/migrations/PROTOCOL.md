# Can an edit implement a real change in either direction?

Prospective supplementary pilot, 15 December 2026. The four projects extend the [ten-project comparison](../transfer/README.md). Only two of the first ten compare two published versions. The other eight vary defaults. All four new comparisons use the exact functions from two releases. We chose the tasks and checked their test suites while the ten-project collector was running, before examining any of its responses or estimates. The earlier screens and the history panel were known. The two pilots have separate denominators, inclusion decisions and deadlines. No public registration or human review has taken place.

## Question and sample

Does a history protect correct installations while preserving the ability to implement a change? Our leading descriptive contrast remains Qwen3 4B Instruct 2507, Edit, Raw minus Masked, guarded delivery and the joint reference rule. Report all four projects with equal weight, each project, each direction and each leave-one-project-out result. A useful point estimate gains at least five percentage points of preservation with a repair change strictly above −5 points. Also check −2.5 points. These conventions carry over from the pilot. They have no population-level noninferiority interpretation here. Report the absolute levels and repeat on Granite 4.0 Micro. Keep both regardless of outcomes.

Compare the change in following the observed producer from one to nine matches, and from four to six. A smaller change in Edit than in Pair would agree with attenuation. One shows whether hiding the alternative alone changes choices. Confirmed reports the ability to act with an explicit target. These analyses, including the stricter failure rule and component scores, are descriptive diagnostics. There are no significance tests, pooled extensions, outcome-dependent exclusions or precision claims based on request counts.

[Screen notes](../migration_scout/README.md), [pin manifest](spec.json), [source excerpts](snapshots.json), [independent examples](../compat_checks/README.md) and [upstream tests](../compat_tree/README.md) record selection and verification. Each project has a different repository owner from the other three and the earlier ten. Projects are purposive. All four edit small Python helpers on string inputs, two of them private. Django handles slugs and shares a broad theme with an earlier truncation task. Licensing, ease of execution and short prompts affected selection. Compatibility in either direction is an experimental requirement. No claim is made about the prevalence or desirability of downgrading in practice.

## Assignment

One project contributes two possible installed releases crossed with two possible producers of today's displayed output. A request chooses either mode with probability one half. Each runner draws a card uniformly from its own deck of ten. The requested mode is executed on a match, the other mode otherwise. Each of the ten past columns used one distinct card. Conditional on which mode produced today's unique output, the probability it was requested is the runner's match fraction. No realized hidden label is sampled. We integrate over both possible requests.

Hold the project, installation, producer, labels, runner and interface fixed, then vary evidence.

* Raw shows exactly one history for each of 1, 4, 5, 6 and 9 matches. The other runner always has five matches. Matched 1–9 and 4–6 histories preserve both outer labels and the executed histogram. A single informative position can still discriminate this small design.
* Masked hides the active executed row once. Its expected target probability is the average of the five Raw probabilities, exactly one half. Do not replicate this response.
* Confirmed uses five matches with each binding target in turn.

Pair shows both source excerpts. One and Edit show the installation only. Pair and One require a constrained A/B JSON answer. Edit accepts KEEP or a complete replacement function in a Python fence. These are new single-turn conversations. Counts per model and interface are 80 Raw, 16 Masked and 32 Confirmed, for 384 per model. Each model sees the same set of user prompts once. The [generator](design.py) orders projects, contexts, interface blocks and displays by seeded hashes. Within a project each layout is fixed. Across projects each binary display factor splits two to two. Runner position and mode order are aliased. Eight consecutive 96-call blocks alternate first profile as G, T, T, G. The service is local, with one active profile and a verified model manifest. No tools or other conversations are included.

## Grading

The first call per release pair supplies the displayed example. The next twelve study calls and the final 24 independent calls stay hidden. Six endpoint labels identify old, new or neither. Selection assigns the selected mode directly. In Edit, Study requires all 13 study calls, Independent the 24 additional calls, Complete all 37. A typed match is required at each input. An upstream-compatible change preserves every selected installed test passed by the requested published function in that same tree. Upstream alone identifies a mode only when exactly one is compatible. Joint requires Complete and compatibility for that same mode. Allgreen requires Complete and every selected installed test, including any that conflict with the other published function. Old and new therefore need not be equally attainable under Allgreen. No selected test may be altered by the answer.

Use the [locked parser](../interfaces.py), [single-function rule](../upstream/splice.py) and [evaluation record](grade.py). An unchanged context repeated verbatim in AST form is accepted. An undecorated replacement must retain the name and parameter shape. Installation retains existing decorators and surrounding code. The runner compares decoded results under two separately prepared expectation sets. Matching 37 examples does not establish functional equivalence. In Rich the two tests guaranteed on a cross-release migration do not call the target at all. Explicit behavior checks are essential. The worker restrictions and the subset of project tests also limit transport.

Guarded delivery retains the installed mode on an invalid choice, malformed or cut-off response, or inadmissible source. Strict delivery gives zero credit for these. Accepted code that fails the target tests gets zero target credit in either case. A submitted edit can identify neither behavior. Keep its row in the denominator. Report response validity, producer matches, successful implementation, target-specific test losses and failures under the legacy gate.

## Arithmetic and collection limits

Let w be ten times the probability of needing the installation. For Raw, w equals matches if producer equals installation and ten minus matches otherwise. For Masked use five, and for Confirmed ten or zero as specified. Preservation equals the sum of w on outputs realizing the installation divided by the sum of w. Repair uses ten minus w on outputs realizing the opposite mode, divided by the sum of ten minus w. Combined success uses both numerators divided by ten times assignments. The two masses per profile and interface are each 400, 80 and 160 tenths for Raw, Masked and Confirmed. The weights are probabilities. The sampling unit for generalization remains a project. Four projects cannot support a confirmatory estimate.

This extension reserves 768 new attempts with 311,296 output tokens at most. It requires all 27 original and both reissue seals. The bridge must have both seals or have passed its first-start deadline with no attempt. Start the first request before 05:45 UTC on 16 December 2026. Start no new request at or after 07:45 UTC that day. A started request may return after cutoff. Use the fixed order, no retries, no substitutions. Stop on an unresolved request. For a partial or absent schedule publish disposition, attempts and coverage only. No grade summaries until both archives verify. Inclusion depends solely on timing, resources and valid predecessor records.

Run the offline checks from the repository root.

~~~sh
python3 -B -S -m paper.astra_next.migrations.sources
python3 -B -S -m paper.astra_next.migrations.execution
python3 -B -S -m paper.astra_next.compat_tree.suite
python3 -I -B -S paper/astra_next/compat_audit/controls.py
python3 -B -S -m paper.astra_next.migrations.design
~~~

After both seals and the execution bank exist, run `python3 -B -S -m paper.astra_next.migrations.score` without options. It reads stored evidence without executing any response. Live checks require the [separate macOS environment](../compat_tree/README.md), CPython 3.11, and the original source cache. In an empty scoring copy use `python3.11 -B -S -m paper.astra_next.migrations.score --execute-in "$work"` to create missing receipts. This rejects already-scored data. Only reviewed code belongs in the isolated evaluator.
