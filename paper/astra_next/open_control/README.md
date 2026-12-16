# What does finding the right file buy?

**The cost of a missed file depended on the editor.** The [recorded editors](../module_scope/RESULTS.md) repaired none of 12 explicit faults even when handed the correct file. Either measured locator could be replaced by a perfect one without recovering a single repair. A small control using a second input did repair eight of those faults with the right file open. Routing it through either locator reduced the count to four.

This is a post hoc check of three deliberately small modules, after seeing their contents and the recorded results. We first [fixed the literal edit](DESIGN.md), ran it and then [specified an additional test and two search controls](FOLLOWUP.md). Neither control was offered to a model. The experiment changes which services are used with the same requests. It cannot establish the effect of giving a model tools or more context.

## Two functions fit the same example

The TextBlob task says to remove punctuation without changing letter case. The public argument is `"  [rock-and-roll!]  "`. In one installation, changing the Boolean default of either `strip_punc` or `lowerstrip` switches the output of that function from `rock-and-roll` to `rockandroll`. In the other, the two candidates produce these values in opposite order. An unordered test of whether the display could have come from either version admits both candidates either way.

A second input follows directly from the requirement. Change the letters to uppercase. Both the existing function and the proposed edit should now return the case-swapped version of their first output. Repeating the earlier procedure with this one extra requirement kept `strip_punc` and rejected `lowerstrip` in every change order. Nothing in the lowercasing behavior itself is a bug. It belongs to a different function.

| Function and installed switch | First call, before → after | Uppercase call, before → after | Pass |
| --- | --- | --- | --- |
| strip_punc, remove at ends → all | rock-and-roll → rockandroll | ROCK-AND-ROLL → ROCKANDROLL | Yes |
| strip_punc, all → ends | rockandroll → rock-and-roll | ROCKANDROLL → ROCK-AND-ROLL | Yes |
| lowerstrip, ends → all in both files | rock-and-roll → rockandroll | rock-and-roll → rockandroll | No |

The new argument was absent from the original test set, including calls with explicit options. The extra check was chosen to resolve an ambiguity we had seen. It uses the exact case-preserving clause in this prompt. The example does not imply that arbitrary requirements can be converted to checks in this way.

## Which repairs could get through?

Each project has two installations and two displayed producers. The 12 situations each have an explicit request to preserve the installation and one to change it. A missed path prevents submission and retains the installation under the guard. Strict preservation requires an actual valid delivery. All rows preserve **12/12 under the guard**. No loader opens a second file.

| File available | Reached /24 | Strict keep /12 | Unique fixes /12 | First /12 | Last /12 | Case check /12 | Known entry /12 | Perfect /12 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Correct module | 24 | 12 | 4 | 8 | 4 | 8 | 8 | 12 |
| Qwen3 ascending | 8 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| Qwen3 descending | 12 | 6 | 4 | 4 | 4 | 4 | 4 | 6 |
| Granite ascending | 16 | 8 | 4 | 4 | 4 | 4 | 4 | 8 |
| Granite descending | 8 | 4 | 4 | 4 | 4 | 4 | 4 | 4 |
| Search paths, either order | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Search source, either order | 16 | 8 | 4 | 4 | 4 | 4 | 4 | 8 |

The tool enumerates single literal changes in ordinary top-level function signatures. Both calls must return, the values must differ and one must match the displayed value. Unique requires a single qualifying change. First and Last choose among ties in source order. Case check adds the test above to Unique. Known entry receives the true function name as extra information. Perfect assumes any reached request is fulfilled. See [all decisions](results.json), the [additional test](case_results.json) and the [delivery matrix](routing.json).

* **Pydantic.** The conversion changed inside the function body. No unbound Boolean or radix default was available. A successful search could never help this tool here.
* **TextBlob.** First selects the right function by position. Last attempts to replace its neighbor on four orders and is rejected on scope. Unique declines. Case check and Known entry select the right function. Both models miss the path in both orders.
* **python-slugify.** The visible argument separates a word-boundary change from preserving the order. Changing a default of the neighboring slug generator does not qualify. Every strategy makes four repairs when this path is available. Both locators choose it both times.

Each model saw 24 matching explicit prompts but these are only 24 distinct orders. The deterministic open service gets one result per order. The two path orders and policy variants are counterfactual replays. The eight successful deliveries with Case check reuse four changes. The open-file results of the two recorded editors are analyzed [separately](../module_scope/RESULTS.md).

## What lexical search retrieved

We ranked files for the same single-sentence queries using [fixed term weights](FOLLOWUP.md#search-before-opening-a-file). One search reads only paths. The other also reads all Python source in the listed package, including comments and documentation. Across the ten revisions with a choice it reads 5,268,081 bytes over 346 file visits. Revisions repeat files. The models had the paths alone. The source comparison changes the information supplied as well as the procedure.

| Revision | Files | Paths, asc / desc rank | Path tie interval | Source rank |
|---|---:|---:|---:|---:|
| Pydantic 0 | 94 | 26 / 69 | 1–94 | 1 |
| Pydantic 1 | 97 | 29 / 70 | 2–97 | 1 |
| Click 0 | 17 | 17 / 1 | 1–17 | 7 |
| Click 1 | 17 | 17 / 1 | 1–17 | 1 |
| more-itertools | 3 | 2 / 2 | 1–3 | 1 |
| Python-Markdown | 33 | 33 / 1 | 1–33 | 15 |
| Jinja | 25 | 12 / 14 | 1–25 | 1 |
| TextBlob | 25 | 24 / 2 | 1–25 | 2 |
| python-slugify | 5 | 4 / 2 | 1–5 | 1 |
| boltons | 30 | 14 / 17 | 1–30 | 1 |

Paths alone put the implementation first on 3/20 presentations, all descending, and among the first three on 7/20. Nine revisions have complete ties. Source puts the implementation first on 14/20 and among the first three on 16/20. None of the ten target ranks is tied under source. A single uniform choice per presentation yields 1.63 expected hits in 20. A uniform list of three without replacement yields 4.89 expected hits. The two additional one-file revisions each have rank one and contribute no evidence of search quality.

In TextBlob the source search chose `src/textblob/_text.py`. The implementation in `src/textblob/utils.py` ranked second. A top-three list would contain it, but no second module was opened. The table describes ranks. It gives no estimate of what an editor could do with a larger list. The [rank file](ranks.json) includes the exact expectations and file counts. [Earlier work](../related/retrieval.md) already studies retrieval and localization as separate problems.

## Evidence and offline replay

Run from the checkout root. All commands in this block read data only. They require Python 3.11 or later, with no package installations.

~~~sh
python3 -B -S -m paper.astra_next.open_control.probes
python3 -B -S -m paper.astra_next.open_control.study
python3 -I -B -S paper/astra_next/open_control/independent.py
python3 -B -S -m paper.astra_next.open_control.case_test
python3 -B -S -m paper.astra_next.open_control.search
python3 -B -S -m paper.astra_next.open_control.pipeline
python3 -B -S -m unittest -q paper.astra_next.open_control.test_service
~~~

The first 24 distinct calls use full modules in separate processes. Four changed modules equal opposite installations already probed on the same arguments. Six more calls use the uppercase argument. Two collections in opposite order gave byte-identical [primary](probes.json) and [additional](extra.json) receipts. The [independent table](independent.py) was calculated by hand from the module bodies before those calls. It agrees on 576 decisions, reusing the same 24 instructions over four strategies, three paths and two profiles. All six intended-function candidates match existing [function and integrated file checks](../mechanical/controls.json) by digest, including the two unsuccessful changes to `save_order`. Those behavioral grades reuse existing tests. No model code is executed by the additional probes.

Optional source verification uses the [local archive cache](../trees/README.md). No archive is downloaded by either command. The [independent reader](../open_rank_check/README.md) verifies all twelve source trees. The [recorded term frequencies](frequencies.json.gz) suffice for normal replay.

~~~sh
python3 -B -S -m paper.astra_next.open_control.search --cache "$CACHE"
python3 -I -B -S paper/astra_next/open_rank_check/verify.py \
  --archives "$CACHE/archives" --compare paper/astra_next/open_control/ranks.json
~~~

To repeat the 30 program calls, use the same macOS verification environment with CPython 3.11.18 and text-unidecode 1.3. Use fresh receipt paths. The environment starts the upstream isolation driver before reading any probe file. Each call has one input, a temporary directory, no network, a 384 MiB memory check and a twelve-second wall limit.

~~~sh
python3.11 -B -S -m paper.astra_next.open_control.probes \
  --execute-in "$CACHE" --reverse --output "$CACHE/recheck-module.json"
cmp paper/astra_next/open_control/probes.json "$CACHE/recheck-module.json"
python3.11 -B -S -m paper.astra_next.open_control.case_test \
  --execute-in "$CACHE" --reverse --output "$CACHE/recheck-case.json"
cmp paper/astra_next/open_control/extra.json "$CACHE/recheck-case.json"
~~~
