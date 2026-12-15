# When the answer must run

Prospective local protocol, 15 December 2026. This is an **exploratory external project pilot**. It follows the interface screens, the design of the history panel and reference verification. No history panel responses or answers on these ten tasks informed this protocol. The choices below were made after inspecting screens, source files and reference test outcomes. This local freeze is separate from public registration. Two-person plausibility review remains pending.

## Question and prior commitments

Does showing the relevant runner's complete history prevent damaging edits without sacrificing repairs? On identical evidence, how much is lost when the answer must be a working implementation?

The primary descriptive comparison is **raw versus masked, in free editing, Qwen3 4B Instruct 2507**. The alternate profile is Granite 4.0 Micro. Both passed 16 of 16 explicit choices in the second screen. The former also passed the repair screen on letter-specified replacements in both transports. The latter struggled with that instruction, particularly in JSON. Use unconstrained Markdown delivery for both. Retain both irrespective of response quality. The weaker Qwen2.5-Coder profile stays in the history diagnostic.

The paired endpoints are (i) reduction in expected working-start loss, equivalently increase in preservation, and (ii) change in expected repair on faulty starts. Use guarded delivery, all assignments and the joint tests below. For continuity with the earlier design, a useful point result would save at least one working start in twenty and lose fewer than one repair in twenty. Also show the stricter 2.5-point repair margin and absolute repair. These are design decisions with equal losses, without externally validated utilities. A constant KEEP policy has zero gain and zero repair. Missing either target counts against this prediction. Neither success nor failure on ten purposively selected projects constitutes a population test or evidence of noninferiority.

A second directional prediction concerns the change in implementing the producer, going from one agreement to nine. A smaller response in editing than in paired-code selection favors attenuation. Equal or greater movement in editing counts against attenuation. Consider baseline recognition, explicit requirements and invalid responses. Also compare four with six. There is no optimal direction at five. These diagnostics and the alternate profile do not decide the primary comparison. No new confirmatory tests, multiple searches for significance or formal intervals over responses are planned.

## Population and comparison unit

[Ten upstream functions](../upstream/README.md) cover ten repositories and nine organizations. The two release pairs are Pydantic and Click. Eight tasks change the default of a documented option, including one whose recursive call also needs adjustment. Use all ten. The units for cross-case summaries are projects, one task each. Report both strata, equal-organization weights, omission of each project and omission of each organization. No repository is inferred to be absent from pretraining. Cases used in older model studies and screening are excluded from this panel. This pilot is now ineligible for a future confirmation on new projects.

Each project has both installed modes and both distinct producers of the displayed output, fully crossed. A fixed seed assigns complementary pairs of layouts to projects, balancing label swap, mode order, active runner and its location marginally. Layout stays fixed across starts and producers. For the two historical tasks the installed mode selects the checkout revision. Each other task has one checkout. Every assignment has its own one-turn call and receives no previous response, terminal, secret tests, file system or account context.

| Interface | Source available | Required response |
| --- | --- | --- |
| Pair | Both function excerpts | One of two mode letters in a constrained JSON object |
| One | Only the installed excerpt | Same binary response |
| Edit | Only the installed excerpt | KEEP or a complete, independently produced Python function in a fenced block |

The common text supplies the possible client requirements, installed mode, an excerpt of the project tree, a single diagnostic call and its exact output. One and Edit share every byte up to the last instruction. Pair includes the alternative source. Only the current function, imports and constants appear in Edit. No line or patch is prescribed. Source can contain public examples also checked by the project's own tests. We study the replacement of a function in a fixed location. This cannot measure localization, tool use, diagnosing a large codebase or maintaining all downstream clients.

## Evidence

Each of 40 contexts and three interfaces receives **18** presentations. A question mark occupies one byte throughout.

- Raw, Count and Posterior each use one, four, five, six and nine matches. Show all ten cards of the active runner exactly once and all ten of the unrelated runner with five matches. Fresh draws are uniform. Raw requires comparing requested and executed labels. Count fills in the truthful tally. Posterior also supplies both inferred probabilities for the request given the display. The calculation uses the distinguishing input, known execution rule, equal prior odds and independent installation. It never accesses a hidden client response. Comparing the output of the installed mode with the displayed value suffices to infer the producer.
- Masked replaces just the active executed row with ten question marks. It occurs **once** per context and interface. No rate cue remains. Use a single masked decision averaged over the same five equally weighted rates. The mean requirement weights are exactly one half per mode. Five copies do not count as five observations.
- Confirmed crosses two explicit, binding client replies with a fair history, both starts and both producers. Only the confirmation letter changes inside a pair. These are diagnostic controls for explicit implementation and preservation.

Across rates in Raw, only the active executed labels change. In the one–nine and four–six contrasts, the first and last labels stay fixed and the executed A/B histogram matches exactly. The two contrasts change eight and two interior positions respectively. This short nested design differs from the 60-row shortcut test. A single informative position could predict the direction. The summary conditions fill previously masked fields and make simple cues available.

A model using the presumed likelihood should invert at one and four, follow at six and nine, and respect either confirmed request. Copying the result predicts following at all rates. Copying the installed code or the last log label predicts no within-context movement. A count rule can succeed on Pair and One even when Edit fails. Higher KEEP can raise preservation alone. Split producer agreement by whether following requires preserving or changing the start. No correct response alone establishes the reason for the choice.

## Scoring

An assignment receives exactly one answer. The hidden client affects the model only through the visible record, so the target can be integrated analytically. For Confirmed the reply fixes the requirement. Otherwise let the installed behavior be s and the producer p. With q equal to the active match fraction, the conditional probability of requiring the installed behavior is w = q when p = s and w = 1−q otherwise. Set w = 1/2 for the rate-averaged Masked control.

Evaluate the same result under each requirement. Let K be 1 if the final behavior satisfies s and R be 1 if it satisfies the other requirement. Both can be zero. Both cannot be one because the diagnostic outputs differ. A chosen mode has its reference behavior. An edited function has to demonstrate it.

- Guarded delivery leaves the installation unchanged if the response fails to parse or does not qualify as a permitted splice. Report these as invalid. For binary responses apply the same fallback on parse failure. A length-limited response is invalid. An accepted edit that raises an exception, fails an interface check during execution, fails a required test or misses both behaviors receives zero for the affected endpoint. We never revert a bad edit using oracle knowledge.
- Strict scoring gives every invalid delivery zero. Also give extremes for invalid outcomes by start class, keeping valid outcomes fixed. Report explicit KEEP, identical source, other admissible files, rejected splices and invalid delivery. KEEP and non-action cannot repair a faulty start.
- The joint criterion requires the displayed call and all 12 hidden defaults, all 26 explicit-option calls on each default-switch task, [24 independently labeled calls](../independent/README.md) and [all selected source tests passed by the corresponding reference](../trees/README.md). Also report success before adding independent calls and before adding source tests. The installation is verified under its own contract. No model grade is based on textual agreement with a reference diff.

The preservation numerator is Σ w K. The repair numerator is Σ (1−w) R. Divide by Σ w and Σ (1−w), respectively. Each denominator equals half the actual row count for a complete view. For 200 Raw answers per interface this is 1,000 units of probability mass in tenths for each endpoint. Each masked endpoint uses 200 tenths over 40 calls. The same holds within a project after division by ten. These masses are expectations, not independent attempts. Enumerating every requirement and uniformly selected card gives the same totals. Confirmed has 80 explicit answers per interface, 40 per start class. No row counts twice.

For a second interpretation, write H for the indicator of a uniquely implemented mode. If H = 1 let Z equal 1 for the more probable target and −1 for its opposite. Let Z = 0 on ties or with neither mode. Then expected success on a row is

    1/2 + |w − 1/2| Z − (1 − H)/2.

Report the difference between interfaces as the change in directional contribution and the change in the penalty for implementing neither mode. This is an accounting identity. It does not tell us which behavior a failed program was meant to implement. At equal losses, ideal immediate action in the balanced five-rate mixture yields 70% expected success. Always keeping, switching or copying yields 50%. An ideal tie rule that keeps has 80% preservation and 60% repair. These theoretical quantities are covered by synthetic tests.

The isolated grader accepts a complete undecorated function with the original parameter names and count of optional arguments. It also allows the exact import and constant context in front. No other top-level change is permitted. Admissible splices execute in single-use macOS processes for each distinct source and input. The runner supplies a limited Python interface, disallowing private attributes and general imports. Integration uses a second, stricter admission filter and [separate isolated processes](../trees/README.md). Exclusions and resource failures receive no joint credit. The cached key includes the source for probe runs and additionally the project and checkout for suite runs. Reference outcomes are reused for exact matches. Reusing a check does not merge assignments.

## Order, budget and stopping

Freeze two manifests of 10 projects × 4 contexts × 3 interfaces × 18 presentations = 2,160 actual calls apiece. Each model receives 1,440 decisions (32-token limit) and 720 opportunities to edit (1,152-token limit), up to 875,520 generated tokens, with a 4,096-token context. The combined maximum is 1,751,040 generated tokens. At 2–4 seconds per request plus 100–300 generated tokens per file opportunity at 12–16 tokens/s, an illustrative serial budget is 5–15 hours. The estimates are uncertain and the upper decoding cap could take much longer. No money, hosted calls, shared subscription quota or paid retries are authorized.

Use a random project order common to both profiles. Switch services by project, each profile going first in five of ten projects. Shuffle the four contexts, then the three interface blocks, then the 18 presentations within each block by fixed seeds. Identical prompt prefixes can benefit from service caching. Do not treat times as independent or attribute a model difference to architecture alone. Record response length, elapsed time and token counts. A constant seed and greedy decoding do not imply deterministic execution.

Stop upon completion or 04:15 UTC on 16 December 2026, whichever comes first. Do not select answers, change rates or extend the window based on results. Pause and inspect infrastructure failures. No automatic retry of an uncertain send and no replacement for disappointing answers. Intermediate grading may prepare completed receipts while later calls run. Only a fully closed roster is eligible for the standard summaries. In case of truncation, report the delivered fraction and missing-response lower and upper success bounds with the scheduled masses intact, plus a separate analysis of paired completed projects. Missing responses have no observed validity or behavior.

## Offline checks

From the root, use Python 3.11 or newer.

~~~sh
python3 -B -S -m unittest paper.astra_next.transfer.test_transfer
python3 -B -S -m paper.astra_next.transfer.references
python3 -B -S -m paper.astra_next.transfer.plan
~~~

After both waves have closed and execution receipts have been recorded, replay with the commands below. Neither calls a model or runs returned code.

~~~sh
python3 -B -S -m paper.astra_next.transfer.grade
python3 -B -S -m paper.astra_next.transfer.score
~~~
