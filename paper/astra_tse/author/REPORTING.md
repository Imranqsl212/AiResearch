# Empirical reporting review for the authors

17 December 2026, Bishkek · [Paper](../output/article.pdf) · [Supplement](../supplement/guide.md) · [Decision](DECISION.md)

This review uses selected ACM SIGSOFT guidance to look for weaknesses in the study. The [journal checklist](JOURNALS.md) covers IEEE procedures. This document is an internal assessment. Neither the journal nor SIGSOFT reviewed this manuscript.

## What the results answer

The [general standard](https://github.com/acmsigsoft/EmpiricalStandards/blob/master/docs/standards/GeneralStandard.md) motivates checking that each question has an identifiable method, observation and conclusion. The following pairs of possible conclusions and counterexamples were checked against the current paper.

| Question | Observation and unit | What would overstate it |
| --- | --- | --- |
| RQ1. Can the assistant follow the request? | In [Table 1](../text/article.md) the unit is a package with four orders. Letter outputs for Qwen3 succeed at 50 of 60. [Keep and switch](../results/summary.json) are separate margins. | Correctly choosing a supplied value need not involve locating or understanding the code. Always keeping or always switching satisfies half the orders. |
| RQ2. Can it infer a request? | [Tables 2–4](../output/article.pdf) and [S74–S76](../supplement/guide.md#allocation) separate the four-choice score, paired responses, the display assignment and targeted corrections. The lookup in Section 2.2 observes the reply and a fixed key. | The ordered and inferred tasks have different difficulty. A system given the changing deck as well can solve both. Repeating a reply in one run cannot identify the distribution of future replies. |
| RQ3. What would a caller test establish? | [Tables 5–6](../output/article.pdf) distinguish entry, return and cross-release agreement. The [buffer experiment](../witness/README.md) fixes a reference setting independently and also shows what happens when both sides inherit the same default. | Tests are restricted to returning inputs for the main release comparison. Some files agree on one input and differ on another. A static literal or a passing comparison cannot establish what a client intended. |
| RQ4. Can an observation improve migration? | The [local protocol](../holdout/protocol.md) fixes inputs and policies. [Table 7](../text/article.md) and [the overlap analysis](../analysis/behavior_value.md) separate measured outputs and assumed probabilities. | A ten-point expected gain is compatible with no benefit on 42 of 56 input–direction combinations. The [client mix](../analysis/reliability.md) can reverse it. The rule received caller data unavailable to the models. |

## Sampling and source evidence

The [sampling guidance](https://github.com/acmsigsoft/EmpiricalStandards/blob/master/docs/supplements/Sampling.md) makes the distinction between a frame and a target population consequential here. S6 starts with 240 convenience selections, 202 usable version pairs and 61 eligible distributions. The cap left one eligible site unused. Assignment of the display was balanced after selection. It does not randomize selection into the study. The unit is one named site per package. Namespace sensitivity checks address some clustering. Neither equal weights nor deleting one namespace makes this a representative sample of library upgrades.

The [repository mining standard](https://github.com/acmsigsoft/EmpiricalStandards/blob/master/docs/standards/RepositoryMining.md) provides useful questions about selection, extraction and validation. This study draws on release archives. It makes no estimate about commit or developer behavior. [Archive provenance](../distribution/SOURCES.md), [the second source reader](../checks/source_audit.py) and [independent token checks](../test_usage/audit_tokens.py) cover different errors. The static search cannot establish dynamic reachability or count external clients. The examples in S10 were selected after inspecting passages. Nobody independently rated them as a representative set. No human judgment enters an endpoint.

## Stability and comparisons

The [benchmarking standard](https://github.com/acmsigsoft/EmpiricalStandards/blob/master/docs/standards/Benchmarking.md) raises two concerns for any performance claim.

* **Replication of the measurement.** All 288 repeats in fresh interpreters agree under the [replay criteria](../replay/README.md), including failures to enter the target. These are library calls on the same machine. Model responses were collected once per prompt. The [minimum replacement calculation](../analysis/replacements.md) sets a deterministic boundary, leaving run-to-run stability open.
* **Comparability of configurations.** The interfaces change wording and decoding together. Collection occurred in blocks and stopped early. Only one complete primary series clears both control margins. The contrast describes saved choices within a profile. A further comparison needs pinned models, interleaving, separate control margins, repeated calls and an explicit treatment of failures. The [proposed pilot](../future/PROTOCOL.md) covers interleaving and qualification. It still uses one response per prompt. Repeated independent collections would need their own plan and budget.

## Consequences and remaining work

A maintenance tool could introduce an incompatible edit or retain the wrong default despite a passing test. Before using an observed result as a requirement, check which setting generated it, whether both files pass, and whether a client needs to clarify the intended behavior. Keep any measurement of developer outcomes separate. Consult the [author sheet](CONFIRMATIONS.md) and [source permissions inventory](../release/RIGHTS.md) before distributing files. Do not treat the offline reanalysis as independent evidence of model execution.

The highest-priority new evidence would come from independent projects where callers actually distinguish the choices. The [planning scenarios](../planning/README.md) show how many independent projects could be needed to test a directional tendency across two families. No number of additional rescoring rules can substitute for those observations.
