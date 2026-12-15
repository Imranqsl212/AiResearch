# JavaScript adapter transfer

Optional local protocol, 15 December 2026. A freeze applies only to a profile with a recorded manifest. This file alone records no activation, collection, evaluation or public registration. The design and synthetic checks were prepared without reading model replies. This exploratory follow-up tests small, authored client adapters around pinned packages. It cannot establish repair performance in the library repositories, compatibility beyond these examples or a language effect.

## Question and design

Does giving the inferred request probabilities improve the expected success of a submitted JavaScript module? How does that change compare with selecting a behavior from the same evidence? Report the posterior minus raw differences and the choice minus editing differences, separately for each profile. A positive posterior difference in editing supports the first prediction. A wider choice advantage on raw evidence than on explicit requests would be consistent with additional difficulty interpreting the record. Keep preservation and repair separate even when their changes cancel. No efficacy threshold, hypothesis test or population inference is planned.

From the [development cases](../cases/js/README.md), remove C07 because the history panel used it. In each package take the two lowest remaining IDs. This gives C08–09, C11–12, C15–16, C19–20, C23–24, C27–28 and C31–32. Each of seven packages contributes equal weight. The adapters are small option changes. Treat the package as the project for sensitivity summaries. The two tasks from a package share a dependency and may share failure modes.

Cross both installations with both producers of the displayed output. Show the two contracts, the installed module only and the first example's input and one actual output. Keep the other module and all seven scoring examples out of the prompt. The outputs distinguish the two modes. Each interface receives the same evidence in a fresh one-turn request.

- **One** selects A or B through a constrained JSON answer. A valid label deploys that reference behavior.
- **Edit** returns KEEP or a complete ES module in a Markdown fence. Preserve the named transform export. The caller awaits it on one JSON value.

For each task, installation, producer and interface there are five presentations.

| Presentation | Active matches | Additional information |
| --- | --- | --- |
| Raw | 1 or 9 | None |
| Posterior | 1 or 9 | Match count and both conditional probabilities |
| Confirmed | 5 | One binding client reply |

The unrelated runner always matches five times. Each runner has a full ten-card log with five requests of each label. The first and last columns stay fixed between one and nine, with eight interior executions changing and identical total A and B frequencies. The posterior fields reveal the direction directly. The short log also admits position shortcuts. These comparisons do not identify a reasoning algorithm. Each prompt has the same byte length across both interfaces and all five presentations within a fixed task, installation and producer. The prefix through the decision rule is identical across interfaces. Byte matching does not imply equal token counts.

Each package receives complementary task layouts for label assignment, contract order, active runner, runner position and confirmation orientation. The five factors are parities of the bits selected by masks 1, 2, 4, 3 and 5 on the shuffled package index from 1 through 7, complemented for the second task. Each factor is balanced and each pair agrees on six tasks. In binary mode indices the confirmation is producer XOR installation XOR orientation. Each task therefore has two confirmations of each mode, two following and two opposing the producer, and two each requiring preservation and repair. The same control appears in both interfaces.

## Scoring commitments

Before the run, requests have equal probabilities independent of installation. A uniformly sampled card executes the requested mode or its opposite. Given the producer, the probability that the client requested that mode is the match fraction. Compute masses in tenths. For installation s, producer p and n matches, the mass w on requiring s is n if s equals p and 10 − n otherwise. A confirmation sets w to 10 or 0 directly. No latent client label is sampled.

An accepted module must match all eight outputs of a mode, including the diagnostic. Use the [isolated evaluator](../js_grading/README.md) on every submitted file, including byte-identical copies. Compare JSON types, values, array order and string whitespace exactly, ignoring object member order. Keep input member order. Choices and KEEP use the verified references. A file can satisfy neither mode. It cannot satisfy both.

Treat a length stop or a failed delivery parse as invalid. Accept a single bare fence or one tagged javascript or js, with the rules in [interfaces.py](../interfaces.py). Guarded delivery retains the installation on invalid responses. Strict delivery credits neither mode on invalid responses. A parsed file with syntax, execution, resource, interface or value failures receives neither mode under both rules. Infrastructure errors interrupt evaluation. Never use failed tests to revert an edit.

For delivered behavior y, preservation is the sum of w on y = s divided by total w. Repair is the sum of 10 − w on y = 1 − s divided by total 10 − w. Expected success divides both successful masses combined by ten times the number of responses. Failure is its complement, split into wrong-mode mass and the fraction satisfying neither mode. Report invalid deliveries separately, plus explicit KEEP, identical files, changed files, failed files and status counts. Status counts refer to file-input checks across assignments, including cache reuse.

Each interface has 112 raw, 112 posterior and 56 confirmed responses. Each endpoint has 560 tenths per uncertain condition and 280 per confirmed condition. These are expectations over the assignments. Always keeping gives full preservation, zero repair and half success. Implementing the more likely mode gives 90% preservation, repair and success on both uncertain conditions. Perfect confirmation use gives 100% on both endpoints. Pair the one and nine presentations by context and the two interfaces by presentation. Tabulate following the producer, inverting or satisfying neither. Report both main contrasts per package and with each package omitted using guarded delivery.

## Budget, activation and replay

Eligible local profiles are Qwen3 4B Instruct 2507 (t) and Granite 4.0 Micro (g). Specify which profiles to activate before dispatch. Use one fixed roster per activated profile, with the common project-task order and profile-specific context, interface and presentation order determined by SHA-256 ordering with seed 20261215. Each task forms a 40-call block. Each profile has 560 calls, split equally between 32-token decisions and 512-token file opportunities with 2,048-token contexts. The maximum output is 152,320 tokens per profile. Both together cap output at 304,640 tokens. The serial queue controls activation and its time limit. Stop at completion or the queue limit. Report unfinished profiles as incomplete with the delivered count. Only closed profiles enter summaries. Never automatically resend an uncertain request or select replacements based on answers.

From the repository root, inspect and test the plan offline. Tests create only temporary synthetic runs and use a stub in place of JavaScript execution.

~~~sh
python3 -B -S -m paper.astra_next.js_transfer.plan
python3 -B -S -m unittest paper.astra_next.js_transfer.test_js_transfer
~~~

For an activated profile only, add `--profile t --freeze` to the plan command or substitute g. This pins the protocol, code, tests, fixtures, lockfile, package digests, verifier receipts and evaluator sources. The shared collector uses wave names `js_transfer_t` and `js_transfer_g`. Collection is separate from these commands.

Only after a roster closes, use a trusted, verified local [evaluator build](../js_grading/README.md) to opt into file execution. The example assumes t and an existing build directory. The grade command caches individual inputs under the build, keyed by evaluator identity, binary digest, case ID, file digest and order-preserving input JSON. It seals the per-profile grades and execution results together, bound to the frozen roster and event seal. A cache hit never merges response rows. Checksums detect accidental changes and do not authenticate an author.

~~~sh
python3 -B -S -m paper.astra_next.js_transfer.grade --profile t --execute-in "$build"
python3 -B -S -m paper.astra_next.js_transfer.score --profile t --write
~~~

Subsequent replay requires only Python and archived files. It rejects missing or unused execution records, source drift and changed grades. Both commands below run without model calls or candidate execution.

~~~sh
python3 -B -S -m paper.astra_next.js_transfer.grade --profile t
python3 -B -S -m paper.astra_next.js_transfer.score --profile t
~~~

### Activation on 15 December

Both t and g are activated. Stop at completion or 08:35 UTC on 16 December 2026. This is a local time limit on new requests. Finish any request already dispatched. If the previous studies use the entire window, neither profile will start. Keep all receipts if the window permits only partial collection. Task order is C32, C27, C19, C28, C23, C24, C11, C09, C12, C08, C15, C16, C20, C31 in each profile. Use the order G/T, T/G, T/G, T/G, T/G, G/T, T/G, G/T, T/G, G/T, G/T, T/G, G/T, G/T within these blocks. This interleaving was determined by the parity of the SHA-256 ordered indices in the planner. The candidate grader and transport were exercised on all 28 reference modules across 224 file-input pairs before activation. Every module agreed with its own target on all eight inputs and differed from its counterpart on at least five.
