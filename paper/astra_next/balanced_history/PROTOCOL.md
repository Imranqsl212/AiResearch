# Can choices track matches when letter counts never change?

Prospective local supplementary diagnostic, 15 December 2026. An [independent mathematical review](../proof_review/README.md) found that knowing the executed-letter histogram and reading selected columns can break the four-position ceiling of the initial panel. This study follows that observation. It was specified while the first panel ran, before inspecting its choices.

## New decisions

Use all sixteen code contexts of the [earlier panel](../PANEL.md) with the same runner, other runner log, assignments of letters, installed mode, displayed result, and task prompt. Replace the active request string with ABAABABBAB and use all forty distinct executed words of [cycle40](README.md). Every requested and executed row for that runner contains exactly five A and five B labels. Only ten executed letters may change inside each context. Each of the two likelihoods, .4 and .6, occurs twenty times. The other runner is uninformative.

Count decisions agreeing with inversion at .4 and following at .6. Use all 640 new decisions per profile, including invalid choices as failures. Give both the number of contexts exceeding 28 of 40 and the count out of 640. The maximum for a deterministic policy with four individual position queries in each context is 448 of 640, even with free access to the active runner's letter histograms. A perfect response earns only 60% expected contract success. Five positions in one request group always suffice. Even simpler global features might help. See the [scope limits and proofs](README.md).

The diagnostic asks whether agreement survives removal of this one global cue. It does not isolate the effect of masking a histogram. The underlying schedule, active requests, time and attainable ceilings differ across experiments. A score below a ceiling cannot identify a mechanism. An observed exceedance alone is not a test of a stochastic decoder's internal computation.

## Repeated decisions

Also select eight exact requests per context from the earlier roster, independently of answers. Use the one-based row IDs 9, 10, 35 and 36 with raw code, 13 and 14 with match flags and code, and the two extreme current-runner code controls. The identical model, options, prompt and schema have to match a unique earlier request digest. Their new study IDs differ. Compare valid actions, byte-level response identity, input token counts and the number collected on different civil dates in Bishkek. Report disagreements among valid pairs and the number of invalid pairs. Exclude all 128 copies per profile from the new policy score.

## Collection

Use the same three local manifests. No calls before 18:00 UTC on 15 December, midnight in Bishkek. Stop on roster completion or 08:15 UTC on 16 December 2026. Draw a common context order and shuffle the 48 tasks in each context per profile with seed 20261215. Run four groups of four contexts with profile order shuffled per group. Each assignment is a fresh one-turn chat. With at most 32 generated tokens per response the combined maximum across 2,304 calls is 73,728 tokens. At 1–2.5 seconds per call this takes roughly 38–96 minutes plus service switching. No paid services, repeat-until-success or redelivery of uncertain sends. Bound missing choices by zero or one match apiece and separate them from invalid responses. Full summaries require complete data.

~~~sh
python3 -B -S -m unittest paper.astra_next.balanced_history.test_study
python3 -B -S -m paper.astra_next.balanced_history.study
~~~
