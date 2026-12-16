# Evaluate another model from choice to code

This is the portable companion to the [Python transfer experiment](../transfer/README.md). Run the example from the review or checkout root with Python 3.11 or later. The public collector uses only standard Python. There is no model download, service, hidden answer, runtime dependency or code execution in the ordinary data replay.

~~~sh
python3 -B -S -m paper.astra_next.lab_edit check
work="$(mktemp -d)"
python3 -B -S -m paper.astra_next.lab_edit export mini "$work/example"
python3 -I -B -S "$work/example/adapter.py" example "$work/example"
python3 -B -S -m paper.astra_next.lab_edit score "$work/example"
~~~

### Read the example

A user of an integer filter may want decimal or hexadecimal conversion. The visible input is the string 20. A printed 32 identifies a hexadecimal execution. The worked rule reads the actual prompt, counts agreements for the relevant runner, inverts for one or four, follows for six or nine, honors the client if present and keeps on ties. When a change is due the rule rewrites the default and its documentation. It knows this one function and never receives a grading label.

| View | Edit assignments | Preservation | Repair | Expected success |
|---|---:|---:|---:|---:|
| Raw | 20 | 80/100 | 60/100 | 140/200 |
| Masked | 4 | 20/20 | 0/20 | 20/40 |
| Confirmed | 8 | 40/40 | 40/40 | 80/80 |

The last three columns use **tenths of expected cases**, conditional on the installation for the first two. The responses meet one exact reference behavior each. For example, `views.edit.raw.guarded.success` gives `[140, 200]` for 14 expected successes in 20 attempts. Guarded scoring retains the installation on a rejected submission. Strict scoring gives no credit for that rejection. Passing the delivery check and then failing both behaviors earns zero under both rules. Pair and One have matching scores. These are software controls. No model produced them. The check also replays a separate [refactor](fixture/) whose two edited functions store the intermediate float before converting. It verifies recorded results for 126 new file and input combinations, two additional project runs, and reference results for 126 combinations. Both refactored functions were run in isolation. Replaying the checks does not execute the files again.

### Choose the schedule

| Export | Requests | Choices | Edits | Maximum generated tokens |
|---|---:|---:|---:|---:|
| mini | 96 | 64 | 32 | 38,912 |
| matched | 2,160 | 1,440 | 720 | 875,520 |

The small example uses Jinja, both starts, both displayed producers, three interfaces and eight presentations per context. The full version uses ten projects and all 18 presentations. Both retain the relative order and exact messages of the Qwen3 assignment. They omit the original rotation between services. The project descriptions include third-party material. Keep the [notices](../distribution/NOTICES.md) with the evaluation materials. Do not put the grading tree in the model's working directory.

**Keep sessions separate.** Give the predictor only the current prompt, schema and options. Reset conversation and retrieval state between requests. Keep other requests, replies, examples, adapter source and study files out of reach. The prompt for an edit omits the alternative. In the public order, a Pair prompt for that project has already shown both implementations before 24 of 32 mini edits and 630 of 720 matched edits. The `check` command compares the actual source listings and reports this exposure under `shared_session_risk`. A [reconstruction of four orders](../carryover/README.md) counts how often earlier messages actually supply the alternative bytes.

All 96 mini requests and all 1,440 [transfer choices](../lab/README.md) occur again in matched. The 64 mini choices occur in both other exports. Count each request once when combining records. If a predictor was tuned on mini, disclose the exposure and exclude that project from any held-out estimate.

### Use a private local predictor

Start with one Jinja task, 96 requests and 32 edits. If your model might produce new functions, plan for the [pinned macOS evaluation environment](../trees/README.md) before collection. Scoring without it requires a known implementation or a stored evaluation. For only three decision requests, use depth 1 with `--one-error` in the [shorter choice control](../depth_lab/compact.md). Replace the callback body with your own authorized local predictor for real evaluation. Choose an unused output directory per model and setting. The callback receives only the three shown public fields and must issue one fresh turn per request. Neither the directory nor the request ID belongs in the model context. The local example callback performs no inference.

~~~sh
work="$(mktemp -d)"
python3 -B -S -m paper.astra_next.lab_edit export mini "$work/other"
python3 -I -B -S - "$work/other" <<'PY'
import sys
from pathlib import Path
folder = Path(sys.argv[1]).resolve()
sys.path.insert(0,str(folder))
from adapter import collect, keep

def predict(prompt, schema, options):
    return keep(prompt, schema, options)

collect(folder, "hold-control-v1", predict)
PY
python3 -I -B -S "$work/other/adapter.py" verify "$work/other"
~~~

Choose a scoring path after verification. The scripted control above returns only known implementations. Score it offline with the next command. If a predictor supplies any new functions, go to [isolated grading or saved grades](#when-the-submission-is-a-new-function). The default scorer stops on unseen source, even when that source is correct.

~~~sh
python3 -B -S -m paper.astra_next.lab_edit score "$work/other" > "$work/report.json"
~~~

Change `mini` to `matched` for the ten-project run. The callback returns a tuple of raw text and finish reason (stop or length). A third dictionary can supply input_tokens, output_tokens and reported model identifier. Missing provider counters remain absent. Pin the runtime, model identity, parameters and any deviations independently. Label the report as a scripted control or model run and keep that description with its source hash. The `model` value is a caller-supplied label. A matching score or hash cannot establish that inference occurred.

Copy only the clean exported adapter, manifest and requests to the collection machine. A trusted caller must keep them outside the tested model's access. Preserve the original export for scoring. Return only events.jsonl and seal.json. The adapter appends a durable start before each call and a chained terminal record with UTC times, hashes and usage after it. The seal binds the bytes and profile. Hashes can catch changes but cannot authenticate the sender. Do not put sensitive information into a profile string.

For an interrupted run, first confirm the process has ended. Preserve the entire journal and check the last pair with adapter.inspect(directory, model) using a Path. A stale collector.lock requires manual reconciliation. Only a fully paired, unsealed prefix qualifies for explicit collect(..., resume=True) with the same model. An unmatched or uncertain attempt stops recovery. Never repeat that trial or replace an invalid answer.

### When the submission is a new function

Keep the original export and sealed collection at `$work/other`. If the corresponding saved checks are already at `$work/private`, run just the second command below. For new evaluations first prepare the [pinned macOS environment](../trees/README.md#replay-and-acquisition). Its setup sets `ENVIRONMENT` to a separate directory. Neither the environment nor the checks may contain the collection or be inside it. The two `mktemp` commands here and in the setup keep these locations separate. Use a previously unused destination for the new grades. Run both commands from the review or checkout root.

~~~sh
python3 -B -S -m paper.astra_next.lab_edit evaluate "$work/other" "$work/private" --execute-in "$ENVIRONMENT"
python3 -B -S -m paper.astra_next.lab_edit score "$work/other" --grades "$work/private" --full
~~~

The first command explicitly executes admissible files under the study's isolated macOS runner. Never run unreviewed third-party evaluator environments. The execution path has the [original scope restrictions](../trees/README.md) and requires the same pinned source assets. Scoring from a sealed collection plus private audit.json and execution.json.gz is portable. A new grade directory collects only its own nonreference results. The callback never receives a test outcome or a follow-up prompt. On a completed matched run, --full includes row grades and the primary scorer's paired contrasts, strict and guarded scores, task and owner sensitivities and diagnostics. The [separate choice lab](../lab/README.md) and [question and forecast lab](../lab_more/README.md) remain available for shorter studies.
