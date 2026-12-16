# Which behavior should survive an upgrade?

16 December 2026 · [Scope and prior work](README.md) · [Additional references](compatibility.bib)

The [Pydantic comparison](../usage_evidence/README.md) exposes two different uncertainties. Seeing `to_snake("XMLParser")` return `xml_parser` identifies 2.6.4 within the pilot pair. The 2.8.0 function gives the same answer and passes all 71 selected test and revision pairs when inserted into the two pilot revisions. Yet it disagrees with 2.6.4 on 11 of 37 client calls and with 2.5.3 on 14. On `SomethingV2`, 2.6.4 returns `something_v2` and 2.8.0 returns `something_v_2`. Identifying the function that ran still leaves open which spelling the caller wants.

## Who decides whether a difference is a regression?

[Pradel’s Testora, ICSE 2026](https://doi.org/10.1145/3744916.3764527), [§§2.5–2.6 and Table 2](https://software-lab.org/publications/icse2026_Testora.pdf#page=5), compares executions before and after a pull request. A classifier uses the description, discussion, commit messages and diff to judge intent. The study distinguishes 19 regressions from 11 incidental fixes. A change outside the stated purpose can benefit users. Even a correct reading of maintainer intent leaves a separate question about downstream dependencies. The [Pydantic reports](../usage_evidence/main.md) support particular acronym and digit rules. They provide little basis for assigning equal demand to the two complete behaviors.

[Juntao Chen et al., BBCFixer, preprint v1, 7 October 2026, §§2.1 and 3.1–3.2](https://arxiv.org/html/2610.09267v1) trace a failing downstream test under two library versions and use differing returns to select evidence for an LLM repair agent. They explicitly address old tests that would reject a correct adaptation. Across 100 Python and JavaScript cases, their evaluator pins the upgraded dependency and applies test changes from the reference fix. Two reviewers independently check each case. This gives stronger evidence of downstream breakage than a pair of executable functions alone.

In the [ten-project pilot](../upstream/README.md), only Pydantic and Click pair releases. Eight tasks change a documented option’s default. In the [upstream experiment](../article/blind.md), each proposed behavior has its own project checks. The candidate must pass every selected test that its target reference passes at that revision. In a separate Rich comparison the sole calling test at each revision rejects the opposite release. Preserving it would prohibit the intended switch. Waiving it leaves no calling test there. For Rich and the other three [migration pairs](../usage_evidence/migration.md), evidence that callers want both directions under comparable conditions remains missing. The [independent review](../migration_review/README.md) is pending.

## What does a passing edit establish?

[Xin and Reiss, DiffTGen, ISSTA 2017](https://doi.org/10.1145/3092703.3092718), [§3.4.1 and pp. 6–7 of the author copy](https://cs.brown.edu/people/qxin/papers/testgen_issta17.pdf#page=6), test for overfitting by asking an oracle to judge differing values, allowing both to be wrong. Their evaluation uses the human repair from Defects4J as the oracle. [Li et al., PROBE, ASE 2026](https://doi.org/10.1145/3832783.3837534), [Tables 3 and 7](https://arxiv.org/html/2604.01518v2), use surviving variants to strengthen tests, then regrade agent patches. For each of ten agents, 21–45 previously accepted patches fail the added tests.

The [Python audit](../article/blind.md) illustrates why those two stages deserve separate counts. Twenty-one of 100 deliberately faulty functions survived the original combined checks. Additional calls exposed all 21. All 502 Qwen3 and 576 Granite replies that passed strict grading still passed. Many repeated the installation.

[Xiaobo Chen et al., preprint v3, 4 December 2026, §6 and Table 17](https://arxiv.org/html/2611.08269v3) add one example derived from release notes to typical inputs. Among gpt-oss-20b programs that ran cleanly but failed hidden checks, acceptance fell from 0.517 to 0.114 averaged across 22 clusters. Wrong releases per attempt fell from 0.120 to 0.029.

In our [JavaScript controls](../js_evidence/README.md) all eight examples together miss 19 of 26 observable changes to a second option with the requested setting held fixed. For instance, a CSV parser can type fields correctly while silently dropping a row beginning with `#batch`. One added input per task exposes all 19 constructed changes. Preserving that second option can exceed the written requirement. The [secondary grading protocol](../js_compat/README.md) measures lost passes among previously matching files and separately scores expected success over all edit opportunities. A lost pass costs zero expected success if the client explicitly requested the other behavior.

## What would remove the distinction?

The narrow comparison holds the installation and truthful display fixed, changes how often the runner honors requests and measures both choices and executable edits. An earlier study crossing those conditions and grading edits against both possible requests would make this design a replication. The [pilot’s explicit orders](../article/blind.md), also limit what can be inferred about interpreting logs. Neither model delivered a repair even when told exactly which change to make.

The Pydantic reversal also depends on a testable assumption. Give each behavior equal prior probability. The runner honors 40% of requests and otherwise samples uniformly among the alternatives. After seeing `xml_parser`, the probabilities of requesting 2.5.3 and 2.6.4 are 0.60 and 0.40. Admitting the 2.8.0 behavior changes the probabilities to 0.30, 0.35 and 0.35 in release order. A service restricted to the original two behaviors for both requests and execution would lose this reversal. Checking that restriction against deployment records would establish where this example applies.

[PROBE](../article/article.bib) · [Xiaobo Chen et al.](sources.bib)
