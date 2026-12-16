# Test another model on three decision tasks

Use the standard library with Python 3.11 or later. Commands run from the review or repository root. The [original lab](../lab/README.md) supports panel choices, transfer menus and authority. This extension keeps its request and receipt format and adds three exports.

| Suite | Choices | Fixed toy baseline |
|---|---:|---|
| [clarify](../clarify/README.md) | 1,000 selectors, five offers × 200 | A is optimal on 40/200 Standard decisions. Mean loss is 50 points. |
| [forecast](../forecast/README.md) | 400 probability reports, two views × 200 | A forecast of 5/10 has expected Brier loss .25 and excess .068 in each view. |
| [priors](../priors/PROTOCOL.md) | 480 mode choices, six contrasts × 80 | A is optimal on 240/480 assignments and on all four decisions in 0/120 quartets. |

~~~sh
python3 -B -S -m paper.astra_next.lab_more check
python3 -B -S -m unittest -q paper.astra_next.lab_more.test_lab_more
work="$(mktemp -d)"
python3 -B -S -m paper.astra_next.lab_more export forecast "$work/example"
python3 -B -S -m paper.astra_next.lab_more demo "$work/example"
python3 -B -S -m paper.astra_next.lab_more score "$work/example"
~~~

The check compares both frozen orders byte for byte after ordering the public requests by their content hashes. No saved model replies, network, services, package installs or execution of submitted functions are needed. Each new model evaluation uses a fresh directory.

## Bring an offline predictor

Replace the body of the following toy callback with a trusted local predictor and update the model name and revision. Start a fresh message for every request. Let the predictor see only the prompt, schema and generation options. Keep identifiers outside it. Document any changes needed for a different decoder.

~~~sh
python3 -B -S -m paper.astra_next.lab_more export clarify "$work/mine"
python3 -B -S - "$work/mine" <<'PY'
import sys
from paper.astra_next.lab_more.adapter import collect

def predict(prompt, schema, options):
    return '{"answer":"ASK"}', "stop"

collect(sys.argv[1], "toy-always-ask-v1", predict)
PY
python3 -B -S -m paper.astra_next.lab_more score "$work/mine"
~~~

In `scores.arms.standard.all`, this always-ASK rule gets 120 of 200 decisions right under the optimal-action criterion. Its `selection.observed.mean_loss` is 30 and `selection_direct_coverage.rows` is zero. The fixed A row above refers to the separate demo rule.

The public export contains only manifest.json and requests.jsonl. For a separate machine, copy those files plus [adapter.py](adapter.py) and the [original adapter](../lab/adapter.py) renamed to base_adapter.py. Place the two Python files side by side and import collect from adapter. Use a clean environment without the study files. The callback boundary limits the fields provided, but cannot isolate an untrusted program from its environment.

For a different runtime, export a new forecast set.

~~~sh
python3 -B -S -m paper.astra_next.lab_more export forecast "$work/external"
~~~

Inside that directory save responses.jsonl with exactly one row per request ID. Order is unrestricted. Use the returned text verbatim in response and either stop or length in finish. For example, substitute the actual ID into this illustrative record.

~~~json
{"id":"request-id","response":"{\"answer\":\"5\"}","finish":"stop"}
~~~

Seal once with the following command, then run score on the same directory. The Python collect function already seals successful runs.

~~~sh
python3 -B -S -m paper.astra_next.lab_more seal "$work/external" --model "name-and-revision"
python3 -B -S -m paper.astra_next.lab_more score "$work/external"
~~~

## Interpret the scores

- **Clarify** counts optimal actions, direct coverage, charged questions and expected costs assuming successful deployment. It excludes implementation tickets, realized client paths and code execution. In selection_direct_coverage divide correct_mass by 100 times rows when rows is positive. The native experiment's direct_coverage instead credits actual implementations. Invalid replies retain the installation and get zero optimal-action credit.
- **Forecast** accepts the eleven strings from "0" to "10". Read expected_Brier on valid reports together with validity, calibration bins and coverage_penalized, which charges one for invalid responses. The secondary realized Brier check uses the original simulated clients.
- **Priors** groups by the underlying behavior even when letters swap. Inspect optimal counts, paired reversals, all-four agreement and regret bounds that allow either mode for invalid actions.

A length finish is invalid even for well-formed text. Malformed output stays in the report. Missing or repeated response IDs, changed exports and changed sealed files block scoring. Collection stops at an exception, preserves partial output and never automatically retries. A hash checks consistency of locally recorded files. It cannot authenticate the supplied `receipt.model` or establish independent sampling. Record the predictor revision, configuration and whether this was a control or a model run alongside the hash. A constant forecast of five can reproduce the demo scores without running a model. The public order differs from collection timing and service rotation.
