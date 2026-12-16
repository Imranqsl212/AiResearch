# Check another model on JavaScript without running its files

A maintainer can ask for a decision or a whole adapter. Does printing request probabilities help the second task as much as the first? These [14 short adapters](../js_transfer/RESULTS.md) use seven dependencies. All steps below except explicit evaluation use Python 3.11 or later with its standard library. Run from the checkout or extracted review root.

## See a complete result first

~~~sh
work="$(mktemp -d)"
python3 -B -S -m paper.astra_next.lab_js export "$work/demo"
python3 -I -B -S "$work/demo/example.py"
python3 -B -S -m paper.astra_next.lab_js score "$work/demo" > "$work/report.json"
python3 -I -B -S - "$work/report.json" <<'PY'
import json, sys
with open(sys.argv[1]) as f:
    result = json.load(f)
for mode in ("one", "edit"):
    cells = result["primary"][mode]["strict"]
    print(mode, {v:c["success"] for v,c in cells.items()})
PY
~~~

The worked rule keeps the installation on Raw, reads the probabilities on Posterior and follows the explicit letter on Confirmed. When an edit is due it changes a single Boolean option if it can find exactly one. It never sees an answer key. This is a software control.

| Output | Raw | Posterior | Confirmed |
|---|---:|---:|---:|
| One letter | 56/112 | 100.8/112 | 56/56 |
| Whole file or KEEP | 56/112 | 92.8/112 | 51/56 |

The report expresses each cell as `[lower numerator, upper numerator, denominator]` in **tenths of expected cases**. For instance, `[928,928,1120]` gives 92.8 expected successes across 112 assignments. A width of zero identifies a score on these calls. Sampling uncertainty and other inputs are separate questions. The worked example uses only previously verified files.

## Connect a local predictor

Budget **560 fresh requests** and up to 152,320 generated tokens per profile. The export uses the Qwen3 order. Both archived profiles received the same set of prompts, schemas and generation settings, in different orders. The export omits their original interleaving. Use a separate fresh directory and pin model, revision, runtime and deviations for each run.

~~~sh
work="$(mktemp -d)"
python3 -B -S -m paper.astra_next.lab_js export "$work/lab"
python3 -I -B -S - "$work/lab" <<'PY'
from pathlib import Path
import runpy, sys
lab = Path(sys.argv[1])
api = runpy.run_path(str(lab/"adapter.py"))

def predict(prompt, schema, options):
    # Replace with one fresh turn of a local model. This default never calls a model.
    return api["keep"](prompt, schema, options)

api["collect"](lab, "keep-control-v1", predict)
PY
python3 -I -B -S "$work/lab/adapter.py" verify "$work/lab"
python3 -B -S -m paper.astra_next.lab_js score "$work/lab" --full > "$work/analysis.json"
~~~

The callback returns `(raw_text, finish)` with `stop` or `length` and optionally a third dictionary with `input_tokens`, `output_tokens` and `reported`. A null schema requests a whole file or KEEP. An object schema requests a decision. The collector records starts, finishes, timestamps, hashes and optional usage, then seals the chain. A seal detects changes but cannot establish that a particular model was called. Follow the [recovery rules](../lab_edit/README.md#use-a-private-local-predictor) before any resume. Never replace an invalid or uncertain attempt.

**Use one clean context per request.** Keep the full directory and codes on the controller side. The model sees only the current message and settings. Clear any retrieval or conversation state. In a shared history the alternative would already be available for 190/280 Edit requests in this order. The [carryover calculation](../carryover/README.md) reconstructs it from public messages alone. On another machine use trusted copies of `adapter.py`, `requests.jsonl` and `manifest.json`. Return `events.jsonl` and `seal.json` to the original export for scoring. Run only trusted controller scripts.

## Interpret a partial result

The ordinary scorer never runs a submitted program. It recognizes both installed versions of each adapter and the 23 independently [tested literal edits](../js_handoff/README.md), of which 22 duplicate a reference. Other valid files initially have unknown behavior. A format rejection or length stop preserves the installation under `guarded` and earns zero under `strict`. An accepted file that satisfies neither mode earns zero under both rules. The primary endpoint uses the original eight cases. The extended one requires the additional ninth case too. Each cell gives separate bounds for preservation, repair and total success.

One unknown label represents an exact parsed byte string **within a task**. This matches the evaluation cache. It can mean mode zero, mode one or neither. For each possible label, sum the signed contributions over all appearances of that file before taking the minimum and maximum. For the display contrast use +1 on Posterior and −1 on Raw. Add these extrema to the known total. The resulting bounds are sharp under unrestricted labels because files can be assigned independently. Different endpoints may need different assignments. If identical files could behave differently across requests this tightening would be unjustified.

`--full` includes per-request decisions and `priorities`. A verified file removes its entire contribution to the width of the **Edit Posterior minus Raw success** interval regardless of the revealed label. Sorting by descending width therefore minimizes remaining width for any fixed number of files with equal costs. Ties use task ID and then the source digest. This does not generally minimize time, or the number of files needed to establish the sign. A zero-width file can still matter for absolute scores.

## Optional local evaluation

For a new file, check that a trusted [macOS build](../js_grading/README.md) is available before planning exact execution. The runner is for ordinary bounded exercises and has no guarantee against hostile submissions. Only the next `evaluate` command executes submitted files. Use a collection with at least one pending file, a fresh private receipt path and a prepared build outside that collection. Set `build` to its absolute path.

~~~sh
python3 -B -S -m paper.astra_next.lab_js evaluate "$work/lab" "$work/one.json.gz" --execute-in "$build" --files 1
python3 -B -S -m paper.astra_next.lab_js score "$work/lab" --grades "$work/one.json.gz"
~~~

Omit `--files` to verify all pending files. Increase the budget using a new receipt path in the same build. Each budget covers a prefix of the original ranking. The cache is specific to the seal and evaluator. Share the compressed receipt with the exact sealed collection for portable replay. Keep the build and its caches private. The [fixture](fixture/) records eight deliveries of two authored adapters with added comments, with nine and eighteen checks respectively. Their Raw success interval narrows from 52–56 to 54–56 to exactly 56 out of 112.

## Test the bounds against known results

~~~sh
python3 -B -S -m paper.astra_next.lab_js check
python3 -I -B -S paper/astra_next/lab_js/verify.py
~~~

This retrospective diagnostic withheld outcomes of all files beyond the authored controls. The [independent reader](verify.py) enumerates possible labels within each task before opening the primary grade files. It checks all 96 endpoints and all subsets of unrecognized files against the [recorded reconstruction](results.json). The archived `cells` triples here are lower, measured and upper numerators in tenths.

| Posterior minus Raw, expected successes /112 | One | Edit interval before checking files | Measured Edit | Unknown files / rows |
|---|---:|---:|---:|---:|
| Qwen3 | +19.2 | −7.3 to +12.0 | −3.8 | 19 / 108 |
| Granite | +7.2 | −0.8 to +1.2 | −0.8 | 1 / 5 |

Both selection gains exceed the largest compatible editing gain, even before checking these files. The direction of the editing effect still requires file outcomes. For Qwen3, the first eight checks bring the upper limit to −0.9. Other tie orders require eight or nine. No subset of seven works, and only 35 of 75,582 subsets of eight do. A uniformly random ordering needs 134,824/9,009 ≈ 14.97 files on average. Fourteen suffice to identify the exact contrast under the width ordering. The remaining five still affect individual cells. Granite needs one file. These are fixed-roster results. The ordering and question were chosen after the measurements.
