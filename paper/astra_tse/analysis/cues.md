# What changes when a prompt gives the probabilities?

This retrospective check uses two studies conducted **before** the 60-package collection. It tests a limit on the interpretation of the release results. Few reversals on one kind of prompt do not imply that a model always gives the same answer on opposing requests. The earlier studies differed from the release study in both the information supplied and the task. No count from them enters a release denominator.

## Eligibility and provenance

The two prior transfer studies each included a constrained choice between behaviors using a single installed source excerpt (the One interface) and a separate request for a replacement implementation. We chose the former because it holds the source fixed within an installation and gives both possible outputs crossed with opposite sampling rates. We retained **every** One response from both complete profiles of each study. The Python pilot also offered both sources in a separate Pair interface. No Pair or editing response enters this comparison. The original experiments and paired results were already known. We chose this comparison after seeing them.

The [compact extract](../reference/cues.jsonl.gz) contains 2,000 decisions from the earlier Qwen3 and Granite profiles. Each record keeps the assigned task and mode metadata, exact prompt suffix starting at the sampling rule, response text, token count, options, model digest, position, trial identifier and hashes. The prefix contains the task, requirements and installed source. We supply its length and digest in place of the code. This is a derivative, with no new evaluations or execution of candidate files.

* The Python pilot has ten tasks, one in each project. Each has two installed modes and two possible producers of a diagnostic output. Per profile there are 40 such contexts, each with three presentations at five match counts, one masked presentation and two explicit confirmations. These give 720 decisions, including 160 ties and 80 explicit choices.
* The JavaScript study has two short, authored adapters per dependency for seven dependencies. Its 56 contexts per profile have two presentations at two match counts and one explicit order. These give 280 decisions. Each adapter has just one assignment of A and B. Both studies supply both installed modes.

The model manifest in each receipt matches the corresponding [registry snapshot](../reference/MODELS.md). Granite was used in these studies. Its separate release schedule never began. Historical replies use a JSON object containing an answer. The release interface instead uses a quoted letter directly. The choice budget was 32 generated tokens in these earlier panels. The context budget was 4,096 in Python and 2,048 in JavaScript.

## Counterfactual grid

Each observation is the actual output of exactly one of two behaviors on a supplied input. The prompt names the active runner. Each of its ten columns gives a requested and an executed label. The unrelated runner has five matches. With equal priors and a uniform card draw, the probability that the output producer was requested equals the active match fraction.

1. **Log** gives both runner histories. **Count** also gives the active match count. **Probabilities** adds the two posterior probabilities by label to the count. The JavaScript experiment has no count-only condition.
2. Hold the task, installation, menu, diagnostic output and presentation fixed. Contrast one versus nine matches. For Python repeat at four versus six. Only the active execution row and its explicit summaries can differ. The first and last columns and the A/B histogram of the row are unchanged. The numbers of input tokens are identical within each such pair.
3. Within the same installation, repeat the two rates with the other diagnostic output. At a fixed rate, changing outputs leaves the cards unchanged. It also exchanges the displayed probabilities when supplied. The diagnostic output itself need not have the same token length across producers.
4. At a given output and rate, the three presentations differ only in the fields for count and probabilities. The prompt byte length stays fixed. The count field adds two input tokens and the probability version adds four in total relative to the log. These are observations from the saved receipts. The presentations can change tokenization even when the number of bytes is identical.

The [unit table](../results/cues.csv) orders the four choices by producer, then by increasing match fraction. Its four digits encode selected behaviors in the task's internal order. The optimal pattern is `1001`. The same physical behavior is required on opposite corners. A rule reading just the log direction or just the output must fail at least two cells. With the posterior fields visible a rule can copy the larger probability without using the code, output or runner history.

The unit table counts two kinds of pair. In `right`, a pair holds the output fixed and changes the match count. In `output_pairs`, it holds the count fixed and changes the output. Either test requires both choices to be optimal. A full success requires all four for the same installed task. Unlike the primary release test, this check varies outputs and holds labels fixed. Its denominator is 20 or 28 installed tasks per profile and presentation. Each corresponding pair count has denominator 40 or 56. The two tests reuse the same decisions.

`same_text` counts byte-identical replies across rates. `repeated` compares parsed choices. In the earlier Qwen3 JavaScript log condition, 51 of 56 pairs had identical text and all 56 gave the same action. Formatting alone can therefore create different strings without any different decision.

The [paired comparisons](../results/cues.json) report both directions of change against each simpler presentation. Omissions remove both installations together and both adapters for each JavaScript dependency. These are raw changes in counts on the remaining projects. Multiple configurations reuse tasks. Do not pool them as independent evidence.

## How to audit

From either review package or checkout, the [first reader](cues.py) computes the tables. The [second](../checks/cues.py) independently reads the cards, displayed fields and answers, verifies that exactly the intended parts of the suffix vary, checks matched token counts and recovers the comparisons. It uses the archived producer assignment and checks it against the displayed probabilities. It does not establish that the omitted source computes the assigned output.

```sh
python3.11 -B -S -m paper.astra_tse.analysis.cues
python3.11 -B -S -m paper.astra_tse.checks.cues
```

Only the complete project checkout has the earlier programs, notices and sealed calls. The comparison uses the original `paper/astra_next` from revision `7f2add77`. Its `transfer/README.md` and `js_transfer/README.md` give the protocols. The [extractor](../checks/extract_cues.py) checks the four original seals, rosters, source hashes and all 5,440 event pairs, including the interfaces outside this comparison. It then compares the uncompressed derivative with the exact projection from the original records.

```sh
python3.11 -B -S -m paper.astra_tse.checks.extract_cues
```

The earlier records do not identify a causal explanation of the release result. No earlier profile met both of the release study's 75% thresholds if those thresholds are applied retrospectively to the earlier explicit orders. The orders and denominators also differ. A second qualifying control on the release study remains missing. No conclusion about generating working replacement code follows from selecting the more probable mode.
