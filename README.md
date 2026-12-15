# When Should a Model Put the Bug Back?

A run drops the second copy of 8. The installed sorter keeps both. Should a code assistant change it? A truthful example can come from a program the client never asked for.

In a pilot on ten Python projects, a client explicitly requested a change in 40 cases per profile. Given the installed function and two contracts, Qwen3 selected the requested change in **22/40** cases and Granite in **9/40**. Asked instead to return a replacement function, each delivered **0/40** repairs that passed the client and project checks. These counts concern one-turn requests with the original editing instructions. [Inspect the assignments](paper/astra_next/explorer/index.html) or [check the grades](paper/astra_next/file_audit/README.md).

![A sorter keeps two copies of 8 or just one. Changing two letters in the log while keeping the output fixed reverses the preferred decision.](paper/astra_next/article/figures/decision.png)

Imran Zakirov, Nuriya Iosifova, Anna Kramich

[Paper](paper/astra_next/output/pdf/study.pdf) · [Technical supplement](paper/astra_next/output/pdf/supplement.pdf) · [Read in Markdown](paper/astra_next/article/study.md) · [Search the evidence](paper/astra_next/claims/index.html) · [One page for developers](paper/astra_next/fieldguide/developer.pdf)

With Python 3.11 or newer, run the short, offline check from the checkout root.

~~~sh
python3 -B -S -m paper.astra_next.replay --quick
~~~

The quick check exercises the response controls and regenerates the manuscript data in memory. To reproduce the central Python table alone, download the [small ZIP](paper/astra_next/output/replication/table.zip) and run `python3 -I -B -S table.zip --all --projects` from its folder. This checks arithmetic on 4,320 grades. The [full replay](paper/astra_next/README.md#offline-checks) also verifies the recorded responses and test outcomes. Both paths work without accounts or model access.

## What happens between the request and the code?

Each of 40 pairs changes just one character of a binding client order. The complete replacement reply was identical in 36 Qwen3 pairs and all 40 Granite pairs. A downstream service seeing only the reply and fixed context cannot satisfy both orders in an identical pair. Even an ideal implementation is limited to **44/80** and **40/80** successes on these texts. Passing the separately solicited choice to a default-changing tool achieved **50/80** and **45/80**. Passing the original letter directly achieved **70/80**. In the [interactive comparison](paper/astra_next/demo/orders.html), change the cost of breaking working code or omit a project owner. This [post hoc comparison](paper/astra_next/mailbox_control/README.md) depends on [costs and project mix](paper/astra_next/mailbox_control/PRICES.md).

![Preservation and repair counts on explicit orders. The shaded region bounds what can be recovered from the original Edit replies and fixed context.](paper/astra_next/article/figures/handoff.png)

With the request hidden, the tool with a separate choice ties or falls short of that reply bound on raw logs. A [four-task experiment](paper/astra_next/readout/panel.md) tests selection close to a tie. Coder, Granite and Qwen3 chose the lower-risk program on 480, 487 and 482 of 960 decisions. Ignoring the changing history scores 480. Replacing code by the corresponding outputs corrected 97 Qwen3 decisions and spoiled 98.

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
