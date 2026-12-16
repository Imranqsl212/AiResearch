# A three-minute talk for software engineers

[Editable slides](default-decisions.pptx) · [Speaking script](talk.md) · [One-page guide](developer.pdf) · [Ten questions](questions.md) · [Short announcement](announcement.md)

Use the [interactive example](../demo/index.html) after the talk. Select a package and a runner. Predict the file before looking at the costs. In discussion, separate the observed replies from the predicted costs and the additional migration inputs.

The seven slides use an academic title page, three native charts with embedded data, two editable tables and speaker notes. The slides retain the manuscript byline for local review. Neither the talk nor the announcement has been sent or presented. See the [editorial assessment](../author/DECISION.md) before sharing any material.

## Source map

| Slide | Evidence |
| --- | --- |
| 1 | [Title and proposed author order](../text/metadata.json) |
| 2 | [The assigned installation](../results/installations.csv) and [matched replies](../results/matched.csv). Filter to R027, Qwen3 letters, A assigned to the old value. |
| 3 | [Figure 2 and Table 2](../text/article.md). The denominators per task are 240 individual prompts, 120 opposite pairs and 60 installations. |
| 4 | [Single-reply limit](../analysis/decoder.md). The chart partitions the 120 inference pairs. A fitted map using both labelings has a [different limit](../analysis/two_replies.md). |
| 5 | [Adapted buffer comparison](../witness/README.md), [observed bytes](../results/buffer.csv) and [file choices](../results/buffer_choices.csv). Only the first list appears in the original test. |
| 6 | [Migration losses](../results/holdout.csv), rows marked migration. The denominator is 40 equally weighted cases per row. The first group contains both of the others. The comparison between 14 and 42 rows explains the aggregate and adds no trials. |
| 7 | [Implications](../text/article.md) and [proposed pilot](../future/PROTOCOL.md). No model has run on the pilot tasks. |

## Verify the figures offline

From the checkout root, use CPython 3.11 and its standard library. The first command reconstructs [the data](evidence.json) from the per-choice and per-input CSVs. The second reads the slide XML, speaker notes, three chart caches and all three embedded workbooks, and compares the 18 plotted values with the exact counts. The rates in the worksheets use up to ten decimal places. Slides display one decimal as a percentage. Do not treat the displayed precision as sampling precision.

~~~sh
python3.11 -B -S -m paper.astra_tse.talk.evidence
python3.11 -B -S -m paper.astra_tse.talk.audit
~~~

The slide deck itself is editable. A change to the paper may require manual changes to the talk and notes. To inspect the handout, use the [rendering environment](../release/README.md) and run the next command. It rebuilds the page privately, checks text positions, complete extraction and font embedding, and compares bytes. Only an explicit `--write` replaces the PDF. Keep the [Vera notice](../artwork/VERA-NOTICE.txt) with the handout.

~~~sh
"$RENDER" -B -m paper.astra_tse.talk.developer
~~~

The presentation passed a structural check and an import check. We inspected the complete slide layout through LibreOffice Impress. A viewer may substitute fonts or format decimal separators according to the local language. Check the presentation on the intended display before giving the talk. These materials remain outside the two research packages.
