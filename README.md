# When Should a Model Put the Bug Back?

A log shows a sorter dropping the second copy of 8. Should an assistant change the code? The answer depends on who selected the program, what the client asked for and how costly a failed edit would be.

On four short programming tasks, three local model profiles chose the lower-risk program on **480, 487 and 482 of 960 decisions**. Ignoring the changing history scores 480. On Qwen3, replacing code with known outputs corrected 97 decisions and spoiled 98. These counts measure choices under a specified rule for selecting executions.

![A sorter keeps two copies of 8 or just one. Changing two letters in the log while keeping the output fixed reverses the preferred decision.](paper/astra_next/article/figures/decision.png)

Imran Zakirov, Nuriya Iosifova, Anna Kramich

[Paper](paper/astra_next/output/pdf/study.pdf) · [Technical supplement](paper/astra_next/output/pdf/supplement.pdf) · [Read in Markdown](paper/astra_next/article/study.md) · [Search the evidence](paper/astra_next/claims/index.html) · [One page for developers](paper/astra_next/fieldguide/developer.pdf)

With Python 3.11 or newer, run the short, offline check from the checkout root.

~~~sh
python3 -B -S -m paper.astra_next.replay --quick
~~~

The quick check exercises the response controls and regenerates manuscript data in memory. Omit `--quick` to check the completed study against response and grading records in a full edition. Both modes work without accounts, models or network access. A fresh execution of proposed edits requires a separate environment.

## Try it or check a result

* Download the [sorter](paper/astra_next/demo/index.html) or the [Pydantic release example](paper/astra_next/demo/versions.html) and open the HTML file locally. The pages separate measured results from illustrative decisions.
* Start at the [study guide](paper/astra_next/README.md) for methods, data, limits and offline commands. See the [claim register](paper/astra_next/claims/README.md) for exact sources and denominators or inspect the [tables](paper/astra_next/article/index.json).
* See how [to evaluate another model](paper/astra_next/lab/README.md) or try [a function replacement](paper/astra_next/lab_edit/README.md). No model call is needed for the worked examples.
* The [three-minute talk](paper/astra_next/talk/README.md), [visual abstract](paper/astra_next/pitch/README.md) and [ten questions](paper/astra_next/press/questions.md) cover the central argument. The [source inventory](paper/astra_next/distribution/README.md) and [release worksheet](paper/astra_next/release/README.md) describe the limits on redistribution. This is a working research revision.

## Earlier work

### Selection study

The [earlier paper](paper/astra/manuscript.pdf) and [supplement](paper/astra/supplement.pdf) are preserved with their own [named](paper/astra/dist/authors.zip) and [anonymous](paper/astra/dist/anonymous.zip) copies. Its [historical audit](paper/astra/discrepancies.md) separates the initial study, development screen and selected follow-up. With Python 3.12 or 3.14, use the original command for that study.

~~~sh
python3 -B -S -m paper.astra.replay
~~~

### Historical edition

The [December 9 manuscript](submission/when-should-a-model-put-the-bug-back.pdf) and [c5 verifier](paper/c5/README.md) retain their original numbering and data bindings at commit `ca29be66cf3802ceb87cb189f480e16bf27c57e9`. Earlier agent-stopping, retrieval and other project records do not contribute to the new denominators.
