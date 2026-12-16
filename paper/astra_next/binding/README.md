# Does the client order reach a default edit?

[Main comparisons](results.md) · [Change the decoder](../binding_sensitivity/results.md) · [Direct source controls](../source_patch/README.md) · [What the caller observes](../runtime_pairs/README.md) · [Two-person audit](../human_extension/README.md)

The experiment distinguishes a missing requirement from an instruction the implementation fails to realize. For a given installation, keep the output and past cards fixed and change one letter at the end of the request. Check the delivered value against **both** orders, then exchange the two labels. A project passes if all four bindings are right. With a hidden request, test whether the decision reverses correctly as the same displayed result becomes favorable or unfavorable evidence. Each project has one displayed result here. The earlier [paired analysis](../paired_audit/README.md) varied that result too.

## How to reproduce

From the root of this checkout with Python 3.11 or later, run the standard-library replay. It verifies immutable rosters, time ordering within each series, event chains, source digests, candidate bindings, numerical claims and synthetic failure tests. No packages are installed and no questions go to a model.

~~~sh
python3 -B -S -m paper.astra_next.binding.check
~~~

The [independent recount](crosscheck.py) reads raw streams, reconstructs the letter and history from the message, looks up each source destination and enumerates all ten possible cards. It shares the source lookup. The [second scorer](../binding_sensitivity/analysis.py) uses the original parser and computes paired effects under changes to scoring and project inclusion. Neither can authenticate the service. The release frame includes instructions to recheck actual source archives separately.

## Collection boundary

The [literal plan](protocol.md) preceded the development series. Synthetic development informed the [structured switch](switch.md) and [secondary parser](recovery.md). Both were fixed before release collection. Six synthetic runs of 40 responses are separate from the six planned release runs of 600. The study closed early at the user's request over host workload concerns. The [closure record](closure.json) reconciles 2,670 receipts, one unresolved dispatch and 929 unstarted assignments. We retain four whole panels of 600 each. Qwen2.5-Coder had 270 receipts, one unresolved start, and 329 unstarted assignments. Its [unaltered partial journal](runs/release_c/prefix.jsonl.gz) has no completion seal. Across 27 projects it passed all four orders on three. Its full count is bounded by 3 and 36 out of 60. Granite had no release responses. The bounds for Granite span the entire scale. No retry or imputation was made.

Restricting the descriptive comparison to the two profiles with both complete interfaces departs from the original six-roster analysis requirement. No incomplete roster enters a paired comparison. No population inference or ranking across profiles is warranted. The archived design files preserve the original plan. No release response was used to choose another prompt, parser or test case. An internal code review corrected the independent counter's handling of invalid JSON letters before the analysis. The primary rule did not change.

The source [frame](../release_expansion/README.md) contains 61 eligible distributions. We used the first 60, one installation per distribution, with both possible label assignments. Releases, aliases, vendors and owner namespaces are different counting units. Models are local quantized profiles. Use the exact digests and runtime in the headers of the [rosters](runs/). Weight references include [Ministral 3](https://ollama.com/library/ministral-3:3b), [Qwen2.5-Coder](https://ollama.com/library/qwen2.5-coder:7b), [Granite 4](https://ollama.com/library/granite4:micro) and [Qwen3](https://ollama.com/library/qwen3:4b-instruct-2507-q4_K_M). Weights and upstream source trees are separate from the review copies.

## What the measures rule out

For n installations let P and R count the 2n direct orders of each type that succeeded. The number serving all four is between max(0, P + R − 3n) and floor(min(P,R)/2). The lower bound counts failures and the upper bound counts how many successful pairs of each type can fit. Even at 75% in both margins one failure per installation can leave zero complete successes. The gate alone is a development diagnostic.

The low and high decks each contain just one minority card. Any three distinct positions suffice to determine the better decision by majority. With the displayed binding and both options known, even the first card alone gives the right direction on 107/120 distinct project-rate assignments and both directions on 47/60. The [shortcut check](diagnostics.py) exhausts the 120 three-position rules. Success cannot demonstrate repository reasoning.

Let V count valid Raw values among 4n, C the subset choosing the more likely mode, and M valid Masked values among 2n. The expected Raw minus Masked accuracy equals

~~~text
[0.5 (V − 2M) + 0.4 (2C − V)] / (4n).
~~~

The first term measures changes in returning a valid candidate. The second measures alignment with evidence. This retrospective identity separates a reduction in malformed outputs from an improvement in mode choice. The [diagnostics](diagnostics.json) also reject all length stops as a sensitivity check. Candidate lookup selects trusted source bytes. No model text enters a module.

For a separate clean replication use a fresh working copy and an independent destination for results. [plan.py](plan.py) creates exclusive development and release ledgers, [switch.py](switch.py) their structured counterparts and [launch.py](launch.py) runs a single local server against a verified cache. The launch command is opt-in. Existing seals are never overwritten. Tie every fresh comparison to its own frozen sources and use a new profile identifier for different weights. Never append to the delivered copies.

## Score a different model offline

The [external reader](lab.py) exports input-only JSON lines. For a rehearsal in a temporary directory, score a transparent three-card policy. Substitute `switch` in all three commands to test the structured interface. The rehearsal must achieve 60/60 on both joint criteria and a 40-point gain. It uses no weights or service.

~~~sh
work=$(mktemp -d)
python3 -B -S -m paper.astra_next.binding.lab export literal "$work/prompts.jsonl"
python3 -B -S -m paper.astra_next.binding.lab example literal "$work/example.jsonl"
python3 -B -S -m paper.astra_next.binding.lab grade literal "$work/example.jsonl" > "$work/scores.json"
~~~

For a new model use a clean worker with no access to this checkout, reference responses or grading data. Deliver only the prompt and optional grammar per independent chat. Preserve settings if supported and log the actual model revision, parameters, timing, cost and any substitutions in a separate local record. Return one JSON object per assignment in input order with the original `trial_id` and `prompt_sha256`, one consistent `model` identifier, status `received` and the exact `response` string. For a missing answer set status to `unavailable` with a blank response. Use the grade command on that new file. Missing assignments explicitly coded this way fail the deployed-value criterion. Empty strings can collide, so exclude external collision counts from communication claims when responses are unavailable. The reader checks completeness and alignment. It cannot attest to the endpoint or isolation.
