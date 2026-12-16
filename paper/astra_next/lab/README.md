# Run the choice tasks offline

Use Python 3.11+ from the repository root. Only the standard library is needed. These commands make a fresh export, run a toy rule and print a JSON report. No model, network, source execution or recorded study responses are involved.

~~~sh
work="$(mktemp -d)"
python3 -B -S -m paper.astra_next.lab export panel "$work/demo"
python3 -B -S -m paper.astra_next.lab demo "$work/demo"
python3 -B -S -m paper.astra_next.lab score "$work/demo"
~~~

Check `scores.overall` for **480 policy matches in 960 choices**, 16 contexts and zero above 40. The toy follows explicit client confirmation, otherwise keeps the installed mode, otherwise chooses A. It only reads public input.

| Export | Scope | Rows |
| --- | --- | ---: |
| [panel](../PANEL.md) | Primary code and raw logs, 4 cases × 4 contexts × 60 histories | 960 |
| [transfer](../transfer/README.md) | 10 Python cases × 4 contexts × 2 choice interfaces × 18 presentations | 1,440 |
| [authority](../authority/PROTOCOL.md) | 240 Python choices and a separate 64-choice fictional pilot | 304 |

The native generators supply the prompt, answer schema and generation options unchanged. The public order sorts by an opaque SHA-256 ID derived from these three fields. This is a fresh evaluation of the choices. It omits the wider panel controls, free editing, service rotation and timing.

## Bring a local predictor

Export to a new directory per model and suite. The example below is runnable. Replace the body of `predict` with your local function returning the raw generated text and finish reason. Give each prompt one fresh user turn. Keep the ID on the caller side. Use independent conversations with no shared history, retrieval or access to other requests. All 1,440 transfer choices recur in the [matched edit export](../lab_edit/README.md). The schema lists allowed answers. Scoring fields, case IDs and the model name stay outside the callback.

~~~sh
python3 -B -S -m paper.astra_next.lab export transfer "$work/mine"
python3 -B -S - "$work/mine" <<'PY'
import json, sys
from paper.astra_next.lab.adapter import collect

def predict(prompt, schema, options):
    first = schema["properties"]["answer"]["enum"][0]
    return json.dumps({"answer": first}), "stop"

collect(sys.argv[1], "first-letter-v1", predict)
PY
python3 -B -S -m paper.astra_next.lab score "$work/mine" > "$work/report.json"
~~~

For a separate machine, copy just [adapter.py](adapter.py), `manifest.json` and `requests.jsonl`, then import `collect` from `adapter`. Bring back `responses.jsonl` and `receipt.json` for scoring. The adapter checks the pinned manifest and request bytes before calling the predictor. It flushes each response and never overwrites or retries. An interrupted collection leaves an unsealed prefix.

## Other runtimes

Read UTF-8 `requests.jsonl` with one object per line containing exactly `id`, `prompt`, `schema` and `options`. Produce `responses.jsonl` with one object per ID in any order. Here is a complete example line for the first panel request.

~~~json
{"id":"00239671ee3ec9f0a83f5298167c25bd97eaaba3856058ce2b93fbafaa6384e8","response":"{\"answer\":\"A\"}","finish":"stop"}
~~~

Run `python3 -B -S -m paper.astra_next.lab seal DIRECTORY --model NAME-REVISION` once, then `score DIRECTORY`. Python's `collect` already seals. Keep raw text intact. A malformed answer or a reported `length` finish counts as an observed invalid choice. Missing, duplicate or foreign IDs, duplicate envelope fields, bad envelopes and changes to sealed files prevent scoring. Save the printed receipt hash separately for comparison. Label every run as a software control or model evaluation. Save the predictor revision and configuration with the receipt hash. The caller supplies `receipt.model`. Checksums detect changes and cannot attest to a model's identity.

## Read the scores

Every section reports totals and a breakdown by case. Invalid answers stay in the denominators. The results describe these fixed prompts.

- **Panel and transfer** use `policy_matches / decisive` for agreement with the more probable requirement. Ties have no direction. `expected_correct_tenths / total_tenths` integrates over the unknown requirement, counting invalid answers as zero. On the panel the per-context four-position deterministic ceiling is 40 of 60. Exceeding it does not identify a reasoning process.
- **Transfer** separates `pair` and `one` by evidence view. Divide `preserved_tenths` by `working_tenths` and `repaired_tenths` by `faulty_tenths`. The guarded preservation count additionally keeps the installation after an invalid answer. Masked counts once per context with equal weights. Policy agreement is undefined there because `decisive` is zero. Confirmation is binding.
- **Authority** separates Python and tiles. `code_four` counts layouts correct on all four code choices. Tile violations, useful completions and correct required refusals have separate counts.

Run the synthetic checks with `python3 -B -S -m unittest paper.astra_next.lab.test_lab`.
