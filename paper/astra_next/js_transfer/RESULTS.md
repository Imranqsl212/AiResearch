# Choosing and editing JavaScript adapters

**Stating the request probabilities improved mode selection but did not improve the submitted files on any of the seven dependencies.** Here the submitted module could also succeed on an explicit change order. The original ten-function [Python pilot](../transfer/README.md) recorded no such repairs. File size, contracts, projects, wrappers, interfaces and programming language all differ.

Both profiles closed with all 560 scheduled replies on 16 December 2026. The [protocol](README.md) uses 14 short authored adapters around seven released packages and excludes the adapter used in the earlier decision panel. Raw has one or nine matches out of ten cards. Posterior adds the match count and both request probabilities. Confirmed has **one** explicit order per context, split evenly between preserving and changing. Its assignments cannot show how an editor would have replied to the opposite order in the same context.

## Results on all applications

Each column reports successes, integrating over the unknown request on Raw and Posterior. The decimal is an expected count. Confirmed reports exact counts. No response was malformed. A parsed module that fails execution stays a failure.

| Model | Output | Raw /112 | Posterior /112 | Confirmed /56 | Preserved /28 | Repaired /28 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | One | 56.0 | 75.2 | 40 | 15 | 25 |
| Qwen3 | Edit | 44.0 | 40.2 | 25 | 12 | 13 |
| Granite | One | 56.8 | 64.0 | 42 | 27 | 15 |
| Granite | Edit | 56.0 | 55.2 | 29 | 23 | 6 |

Preserved and Repaired refer to Confirmed only. Always keeping scores 56, 56 and 28 in the three views. The best scores using the two references are 100.8, 100.8 and 56.

**The predicted Edit gain did not appear.** We expected higher Edit success with Posterior. It fell on two packages for Qwen3 and one for Granite and was unchanged everywhere else. One improved on six and five packages, respectively, and tied elsewhere. We also considered whether the gap between One and Edit would be wider with Raw evidence than when the client explicitly specified a mode. It was smaller for both profiles. The [per-package differences](../supplement/notes.md#s-js_deltas) use a common scale.

**A further prediction about lost information.** After the Python study and during adapter collection, we [specified](../js_handoff/PROTOCOL.md) a comparison before inspecting any adapter replies. Allow an ideal implementer to read a recorded Edit reply and the fixed prompt context. It can fit lookup tables on those same assignments. Compare its maximum to the actual One selection followed by a literal Boolean change when available. The table gives expected successes per 112 assignments. A tie of text means an identical reply to both evidence presentations in a context.

| Profile | View | Equal text /56 | Reply limit | One and tool | Gap |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 53 | 58.4 | 56.0 | −2.4 |
| Qwen3 | Posterior | 51 | 60.0 | 70.4 | +10.4 |
| Granite | Raw | 55 | 56.8 | 56.8 | 0.0 |
| Granite | Posterior | 49 | 61.6 | 64.0 | +2.4 |

Each equal pair costs 0.8 expected successes relative to 100.8. Neither model beat that limit on Raw. On Posterior, both exceeded it as predicted. Qwen3 kept a positive difference under every single-package omission. Granite tied after excluding either Papa Parse or Prettier and won in only two of seven package-level comparisons. The [one-column dispatch rule](../js_handoff/README.md) has access to varying evidence and exceeds both model pipelines on Raw. A controller receiving the original client order directly can bypass a bound on Edit replies.

**Where did the direction change?** With Posterior, One chose the lower-risk program on both sides in 24 of 56 Qwen3 pairs and ten Granite pairs. Edit repeated exactly in 23 and nine of those cases. The one correct reversal by Edit came on a task where One never reversed correctly. [Pair every call](../coupled_modes/README.md) and [check 18 comparisons](../joint_pairs/README.md).

**Which files actually worked?** A ninth input preserved all 214 Qwen3 and 241 Granite file passes. Granite also returned KEEP 39 times. [Reinstating an omitted import](../js_import/README.md) recovered the exact bytes of one of the two reference modules on 46 of Qwen3’s 66 failures. The remaining 20 all returned a third query-string format on the public example. Both the successful restorations and this counterexample were found after the primary evaluation.

**Could another lab verify the difference without running model files?** The [portable evaluator](../lab_js/README.md) hides outcomes beyond the authored controls. On these responses, the One gains of 19.2 and 7.2 exceed even the highest compatible Edit gains of 12.0 and 1.2 per 112. This later diagnostic still needs checks to identify whether editing gained or lost. The [shared-history control](../carryover/README.md) shows why each new request needs a clean context.

## Offline verification

Run from the repository or extracted review root. These commands read the evidence without invoking a model, loading npm packages or executing submitted code.

```sh
python3 -B -S -m paper.astra_next.js_transfer.score
python3 -B -S -m paper.astra_next.js_handoff.score
python3 -B -S -m paper.astra_next.js_bound_check --sealed
python3 -I -B -S paper/astra_next/ninth_check/verify.py --sealed
python3 -B -S -m paper.astra_next.js_import.study
python3 -B -S -m unittest -q paper.astra_next.supplement.test_adapters
```

See the [Qwen3](results_t.json) and [Granite](results_g.json) counts, [tool comparison](../js_handoff/results.json), [additional example](../js_compat/README.md) and [assignment-level study](../supplement/notes.md#s-js_primary). The authored references and mechanical checks do not resolve questions about human interpretation of these tasks. The [two-reader kit](../js_review/README.md) remains unfilled.
