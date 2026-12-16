# When Should a Model Put the Bug Back?

Open the [editable PowerPoint](astra-next.pptx) or rehearse with the [three-minute script](script.md). Each paragraph in the script also appears as a speaking cue in PowerPoint. Each slide has its own sources in the notes. The cover and typography follow the [earlier ASTRA talk](../../astra/talk/astra.pptx).

The four tables use native PowerPoint cells. On slide 5, select the chart and choose **Edit Data** to inspect the embedded counts in cells A2:B6. The source note sits below the plotted range in A8.

## Verify the saved deck

Run this command from the repository root with Python 3.11 or later. It uses only the standard library.

```sh
python3 -I -B -S paper/astra_next/talk/talk.py verify
```

The check compares the saved slide text and notes with the local sources. It also checks table values and contrast, the two swapped letters, the chart ranges and their embedded values. It reads the reports below without opening model runs or sending any requests.

| Slide | What to check | Evidence |
| --- | --- | --- |
| 1 | Title and author order | [Study](../article/study.md) |
| 2 | The runner matches four requests before the swap and six after it. The percentages assume equal prior odds and a fresh uniform draw. | [Figure 1](../article/figures/decision.png) and [sorter claim](../claims/README.md#sorter) |
| 3 | For each setting, subtract the unrelated runner’s change from the active runner’s change, divide by 76 and multiply by 100. The script reads the conditional intervals from Table 1. | [Study, Table 1](../article/study.md) and [V2 rematch](../claims/README.md#producer_rematch) |
| 4 | Enumerate all 120 triples of columns. Only the extreme histories guarantee a particular majority among the four match counts shown. | [Three-column rule](../claims/README.md#three_columns) |
| 5 | The Raw rows give 960 choices per profile. The two reference counts are 16 × 30 and 16 × 40. Expected success equals 40% plus 20% times the fraction of decisions agreeing with the lower-risk choice. | [Panel](../readout/panel.md) and [four-read bound](../claims/README.md#four_reads) |
| 6 | The client gives each of two opposite orders in 40 contexts. Subtract repeated Edit pairs from 80 to get the reply limit. Add preservation and repair to score actual files. The ceiling uses only the reply and the fixed context. A second call can give different replies. | [Text-only ceiling](../mailbox_control/README.md), [counterexample](../reply_law/README.md) and [Table 6](../article/study.md) |
| 7 | Compare the paid policy with independent orders at the same expected rate in each situation. Recount positive gains by project and price each mistake at 100. | [Clarification](../fee_value/README.md) and [Table 8](../article/study.md) |

## Revise and rebuild offline

Edit the titles and narration in [script.md](script.md). Keep the time ranges contiguous. [talk.py](talk.py) prepares the evidence, copy and source notes. [slides.mjs](slides.mjs) defines the shared PowerPoint layouts and draws the editable tables and chart.

The build used the local Codex primary runtime and Presentations skill version `26.1130.10127`, Node.js 24.22.3, `@oai/artifact-tool` 2.8.194, JSZip and Helvetica Neue. If those files live elsewhere, set `SKILL_DIR`, `RUNTIME_NODE`, `RUNTIME_NODE_MODULES`, `RUNTIME_PYTHON` and `RUNTIME_BIN_DIR` to their local absolute paths. The build installs nothing.

```sh
python3 -I -B -S paper/astra_next/talk/talk.py build
```

The command prints a private review directory under `.research-state/followup/talk/`. Inspect the slide previews there. Each build creates a fresh directory with the input values, exported presentation, validation report and final renders. The PowerPoint exporter assigns new timestamps and identifiers on each run. Verify the content with the command above instead of comparing file hashes across builds.

To rebuild and replace this folder’s PowerPoint after reviewing changes, run the following command. It also verifies the saved copy.

```sh
python3 -I -B -S paper/astra_next/talk/talk.py build --save
```

For a seventh slide on editing outcomes, add a timed section before the closing question and rebalance the script to three minutes. Set `SLIDE_COUNT` to 7, add the new evidence in `content()` and move the closing material to `slides[6]`. Insert the corresponding renderer before `engineering` in the JavaScript `renderers` list. A native table can reuse `table()` and the existing verification checks. Keep the mechanical control separate from any measured model edits.
