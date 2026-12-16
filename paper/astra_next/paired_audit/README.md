# Does an editor serve both orders on the same installation?

Post hoc reanalysis of fixed replies. No new model calls or execution of supplied code. The same installation can need preservation for one client and a change for another. We count installations where the system served **both** clients. This prevents a success on one installation from compensating for damage to another. The comparison targets the archived prompts, profiles and scoring rules.

## Python with a binding order

For each [installation](../transfer/README.md) we crossed two orders with two true displayed outputs. We verified that, within each quartet, only the client letter and the JSON output varied. The order alone determines the target. The display may still help an editor implement it.

“Order” counts exact reply changes on reversing the order at a fixed display. “Display” reverses the display at a fixed order. The two counts reuse the same 80 replies. “Both” requires delivering both requested modes at one fixed display. “All four” requires doing this at **each** display for that installation. “Decodable” counts installations where even a lookup fitted to these data could get all four right. It receives the installation, fixed context, display and exact reply, with no access to the client letter, trial metadata or presentation order. Such a lookup exists exactly when both within-display pairs have distinct texts.

| Profile and interface | Order /40 | Display /40 | Both /40 | Decodable /20 | All four /20 |
|---|---:|---:|---:|---:|---:|
| Qwen3 Edit | 4 | 10 | 0 | 0 | 0 |
| Qwen3 One | 18 | 2 | 16 | 8 | 8 |
| Qwen3 Pair | 23 | 8 | 19 | 10 | 8 |
| Granite Edit | 0 | 0 | 0 | 0 | 0 |
| Granite One | 8 | 2 | 8 | 3 | 3 |
| Granite Pair | 4 | 2 | 4 | 1 | 1 |

Edit must return working code or KEEP. One selects a reference behavior with only the installed source visible. Pair sees both sources. Selection scores assume perfect deployment. Both and All four agree under guarded and strict scoring here. Rejected code retains the installation under the guard and earns no strict credit.

* **Prompt length matters to interpretation.** Qwen3 Edit's excess of six display changes comes from Click (four) and colour (two). Omitting any single owner leaves an excess of two to six. Omitting both responsible owners eliminates it. Restricting to the 12 installations where all four prompts have equal reported input token counts gives **1/24 order changes and 1/24 display changes**. The unmatched contrast cannot establish that outputs distract the model.
* **Label and action are entangled.** Qwen3 One served all four on 7/10 installations labeled A and 1/10 labeled B. Granite One did so on 3/10 A and 0/10 B. Installation labels were fixed within a project direction. These splits cannot identify a letter effect.
* **Owner sensitivity.** Click and Jinja share an owner. Removing each of nine owners in turn leaves 16 or 18 installations, with 6–8 complete successes for Qwen3 One, 2–3 for Granite One and zero for both editors. On the two real release comparisons alone One scored 2/4 and 1/4. The remaining eight projects use altered defaults. These ranges are deletion checks, with no sampling model for new owners.

## Shorter tasks and other instructions

The [development screen](../SCREEN.md) used a single changed letter and fenced code on short authored functions. Both profiles returned distinct replies in all eight pairs. Qwen3 served both orders on 8/8 and Granite on 5/8. In the [open-module check](../module_scope/README.md) on three of the Python projects, neither profile served both on any of 12 fixed-display pairs.

On [implementation tickets](../clarify/README.md) for the same 20 Python installations without a log or displayed example, both profiles gave distinct texts in 11/20 pairs. Qwen3 served both orders on 1/20 and Granite on 0/20. Changing the entire instruction in the incomplete [wording comparison](../wording/README.md) gave the following counts. Cell 111 states the target behavior, requires a replacement and permits a changed default.

| Profile | Distinct 000 | Distinct 111 | Both 000 | Both 111 |
|---|---:|---:|---:|---:|
| Qwen3 | 4/10 | 10/10 | 1/10 | 2/10 |
| Granite | 5/10 | 7/10 | 0/10 | 3/10 |

The ten unobserved installations per cell could add zero to ten successes. Cell 000 repeats earlier tickets. Conditions differ in wording, context, length or time. A change in text alone need not implement either behavior.

## JavaScript with only two observed cells

The [adapter study](../js_transfer/README.md) gave each installation opposite orders under **different** displays. Every installation therefore has one preservation and one repair trial, but no fixed-display reversal. “Both observed” requires passing those two trials. To count all four, the two unissued trials for an installation would also have to pass. Under unrestricted missing outcomes the sharp lower bound is zero and the upper bound is Both observed. Failing every missing trial or passing every missing trial realizes these endpoints.

| Profile and interface | Preserved /28 | Repaired /28 | Both observed /28 | Feasible both from package totals | All four /28 |
|---|---:|---:|---:|---:|---:|
| Qwen3 Edit | 12 | 13 | 3 | 3–8 | 0–3 |
| Granite Edit | 23 | 6 | 1 | 1–6 | 0–1 |
| Qwen3 One | 15 | 25 | 12 | 12–15 | 0–12 |
| Granite One | 27 | 15 | 14 | 14–15 | 0–14 |

Within a package of four installations with P preservations and R repairs, the overlap can range from max(0, P + R − 4) to min(P, R). Summing those endpoints across seven packages gives the feasible ranges in the table. Both editors achieved the lowest overlap compatible with the package totals. After omitting any one package, joint successes range from 2 to 3 of 24 for Qwen3 Edit and 0 to 1 of 24 for Granite Edit. Distinct JavaScript replies can reflect either changed field. The assignments cannot isolate an order effect or a language effect.

## Verification

From the repository root, with Python 3.11 or later, run

~~~sh
python3 -B -S -m paper.astra_next.paired_audit
python3 -B -S -m unittest -q paper.astra_next.paired_audit.test_audit
~~~

[Input checks](records.py) use the repository receipt reader for the seals, plans and response chains, including the archived partial prefix. They join existing functional grades by trial ID, check metadata and independently decode selector answers. The development screen uses recorded aggregate grades because all eight preservation trials passed. [Aggregation](audit.py) verifies the matched cells and computes the [stored counts](results.json), with t for Qwen3 and g for Granite. The optional `--print` flag writes the regenerated JSON to standard output. No model outputs are run, no grades are changed and no trials are treated as independent replications.
