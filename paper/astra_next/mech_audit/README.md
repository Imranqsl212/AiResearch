# Independent recount of mechanical switches

The [standalone audit](audit.py) reconstructs the [control](../mechanical/PROTOCOL.md) with the standard library. It reads the two public One prompt schedules, published references, fixed behavioral tests, selected upstream test records and mechanical receipts. It imports no evaluator, runs no candidate code and opens no model replies or grades.

~~~sh
python3 -I -B -S paper/astra_next/mech_audit/audit.py
python3 -I -B -S paper/astra_next/mech_audit/test_audit.py -q
~~~

With the [upstream module cache](../upstream/README.md#reconstruct-and-check-the-original-source-layout), add `--cache "$cache"` to the first command to verify all 23 integrated module hashes by replacing function bytes directly. The default run verifies the recorded test memberships and outcomes without requiring the cache. This is an independent computation on shared evidence.

## What one displayed value establishes

The visible rule compares the displayed output with the installed output on the same arguments. If these disagree, it requires the displayed value. Otherwise it can only exclude edits that leave the value unchanged or fail to run. Additional information, such as the contract's explicit requirement for ascending order, could help someone choose between surviving edits.

For the original display, both `reverse` and `strict` change the U04 installation's result on `[3, 5, 5, 7]` from true to false. This ambiguity affects both displayed producers for start 0. On 32 option presentations, One abstains twice and repairs 30. First repairs 30 and delivers two failures. Last and Named repair all 32. Literal repairs 30 and fails twice on U03.

The sensitivity analysis uses **181 of 302** calls with empty keyword arguments. The other 121 have equal reference outputs. Two installations and two producers give 724 presentations. There are 40 ambiguities, 24 in U04 and 16 in U09. Both candidates agree in 30. In the remaining 10, the display shows the installation and the two candidates give distinct alternatives. For example, truncating `one elephant ox` at six characters gives `one ox` under the installation, `one el` under the intended switch and `one` after the competing `save_order` edit.

## Checks and limits

* The 23 distinct edits use 1,071 new file and input receipts and 17 new source-tree runs. Six edits reproduce an existing reference. Sixteen edits satisfy one joint target. Four fail the behavioral checks alone, two fail the selected upstream checks alone and one fails both. Counts across edits reuse test nodes.
* The U03 literal flip has **46 recursion errors in 63 calls**. There are 29 omitted settings and 17 explicit false settings. All 17 true settings succeed. The similarly sized 46 diagnostic presentations for that start arise separately from 23 distinguishing inputs and two producers.
* The documentation screen flags five forward and three reverse directions. Five projects have different docstring text across their two files, which is ten directional text differences. Seven examples gain explicit arguments and three projects change explicit default statements. Six directions lack examples or a specific default claim. This is a static cross-check of the [example analysis](../doc_examples/README.md).
* Parsing the 720 One prompts per profile reproduces every [public policy summary](../mechanical/policies.json). On Raw, success is 64.5% for Literal and First, 65% for One, and 66% for Named and Last. These are policy calculations on shared prompts. They do not measure model decisions.
