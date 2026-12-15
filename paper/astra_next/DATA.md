# What one observation means

A model call is one delivery. A project, a history, a delivery, a returned file and an execution of one test are different units. Several delivered files can be byte-identical. A selected implementation can be evaluated for two possible clients. Neither event adds a model call.

## From request to score

A directory under [runs](runs) is one study and one profile. The keys q, g and t denote Qwen2.5-Coder 1.5B, Granite 4.0 Micro and Qwen3 4B Instruct 2507. The q and t models are different checkpoints in a related family. All profiles share the same local inference software. The artifact does not count them as independent providers. [Model identifiers](profiles.py) and [settings](usage/plans.md) record the intended conditions.

| File | Contents and verification |
|---|---|
| freeze.json | Study and profile, local UTC freeze, seed, service version, model manifest, count and cap. Its source hashes refer to paths relative to this directory's package root. The [header inventory](integrity/rosters.sha256) checks each file. |
| plan.jsonl.gz | Ordered trial records. SHA-256 of the decompressed bytes must equal the plan digest. Position begins at one. Trial ID consists of 24 hexadecimal characters from a hash of the wave and metadata. |
| events.jsonl.gz | Alternating start and received records in trial order, compressed after completion. Both records bind trial ID, attempt ID, settings and digests. A completed response records model report, stop reason, exact answer text, answer digest, token counts and elapsed time. |
| seal.json | Count, freeze digest and digest of uncompressed event bytes. Complete waves have one terminal receipt per trial. |

The [canonical writer](record.py) serializes UTF-8 JSON with sorted keys, no extra whitespace and one LF per JSONL record. The response digest covers the text before trimming. The first start carries the freeze digest. Subsequent starts carry the preceding receipt digest. An undetermined send must be reconciled before any continuation. Preserving a truncated model completion with finish reason "length" is different from tolerating a physically truncated journal.

Only the public prompt, optional response schema and generation options enter the single-message request, together with model and runtime fields. Trial IDs, scoring metadata, assignment order, test results and prior conversation are absent. The request hash binds the full wire object. Some rows intentionally repeat a prompt. A second success for the same trial is an error. Local digests cannot establish public priority, identify physical hardware independently or rule out all shared inference state.

## Inspect one sealed observation without running code from the model

From an extracted review edition or checkout, this script checks one complete wave and prints identifiers and lengths only.

~~~sh
python3 -B -S - <<'PY'
from paper.astra_next.record import RUNS, finished
header, pairs = finished(RUNS/'screen_t')
row, end = pairs[0]
print(header['wave'], len(pairs), row['trial_id'], end['attempt_id'])
print(end['finish'], end['input_tokens'], end['output_tokens'])
PY
~~~

[Quick checks](replay.py) use both interface screens. The [external lab](lab/README.md) generates new study IDs from public inputs for a different model. Their order and IDs differ from the archived calls. Use [additional suites](lab_more/README.md) for clarification, probability forecasts and prior or cost changes. Export a new directory. Do not expose the research checkout to an evaluated model.

The [trial viewer](explorer/README.md) can reconstruct any Python transfer assignment and its matched One, Pair and Edit calls from a complete copy. Use its 24-digit trial search for an individual observation.

## Reading the main contrasts

- **Panel** compares a four-match to a six-match history. The minimum-risk choice inverts at four and follows at six. Policy agreement counts correct directional choices over 960 per view. Expected success instead integrates each delivered mode over the unobserved request. The [transposition subsets](transpositions/README.md) reuse the same prompts. Do not add their edge counts to the observation count.
- **Transfer** carries integer tenths of expected working and faulty start mass. For each project and interface, Raw has twenty calls and 100 tenths of each type. Masked has four calls and 20 tenths of each type. In the [grade archive](transfer/README.md), the field joint indexes the unique behavior that passed both the client and revision-specific tests, or is null. Guarded delivery retains the installation when valid is false. A valid submission with no passing behavior fails even under that rule. The first two screens use a different field convention documented in the [independent audit](recount_edges/README.md).
- **Clarification** integrates over both hidden request and timely delivery, using hundredths of an observation. Compare [selector choices](clarify/README.md) and [actual ticket deliveries](ticket_audit/README.md) separately. A switch opportunity can be reused across offers. Query fees are decision points. Elapsed seconds and generated tokens measure computing resources.
- **Uncertainty** depends on what varies. Complementary rows, repeated prompts and alternative layouts share context. Project deletions and equal weights for repository owners describe sensitivity. The [future design](planning/README.md) evaluates additional sampling assumptions. Its simulated probabilities do not convert this pilot into a population sample.

To trace particular procedures, start at [cross-checks](integrity/README.md), the [history recount](recount_panel/README.md), [edit agreement](consistency_edit/README.md), [auxiliary comparisons](consistency_aux/README.md) or [later studies](consistency_other/README.md). These independent implementations reuse stored responses and execution outputs. The offline path never executes submitted model code.
