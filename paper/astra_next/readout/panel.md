# Eleven thousand and forty decisions about a fixed display

This report pairs [the prospective panel](../PANEL.md) with its [independent replay](../recount_panel/README.md). All three greedy, schema-constrained profiles returned 3,680 valid choices apiece. Coder is Qwen2.5-Coder 1.5B, Granite is Granite 4.0 Micro and Qwen3 is 4B Instruct 2507. The models, tasks, and signal strength differ from V2. We make no estimate of model progress.

## What counts as success?

A context fixes task, installed program, producer, labels, display and all descriptive text. Each of the 16 contexts has 30 histories with four matches and 30 with six. At four, the smaller error probability is achieved by choosing the other program. At six, choose the producer. The two conditions differ in the active execution row only. That rule earns 960 decisions out of 960 and a 60% expected chance of meeting the unseen requirement. A constant decision in every context earns 480 and 50%. Using at most four adaptive position queries with no additional changing feature can yield 640 and 53⅓%. These are finite-schedule benchmarks.

| Model | View | Agree /960 | Follow 4 /480 | Follow 6 /480 | Keep /960 | A /960 | Expected /9600 | Flat /16 | Best /60 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Coder | Raw | 480 | 300 | 300 | 480 | 840 | 4800 | 16 | 30 |
| Coder | Map | 481 | 355 | 356 | 489 | 711 | 4802 | 15 | 31 |
| Coder | Flags | 484 | 253 | 257 | 622 | 818 | 4808 | 12 | 36 |
| Granite | Raw | 487 | 218 | 225 | 489 | 893 | 4814 | 8 | 36 |
| Granite | Map | 477 | 296 | 293 | 563 | 691 | 4794 | 10 | 36 |
| Granite | Flags | 480 | 240 | 240 | 480 | 960 | 4800 | 16 | 30 |
| Qwen3 | Raw | 482 | 221 | 223 | 448 | 540 | 4804 | 13 | 34 |
| Qwen3 | Map | 481 | 319 | 320 | 507 | 597 | 4802 | 11 | 36 |
| Qwen3 | Flags | 480 | 270 | 270 | 420 | 900 | 4800 | 16 | 30 |

Raw supplies code and the two rows of labels. Map replaces the code with explicit outputs. Flags keeps code but shows match indicators. Expected counts are in tenths of a decision, integrating over both possible requests. A flat context yields one unchanged choice across all 60 histories. Best gives the largest agreement in one context. No context clears 40.

## Does following require changing the installation?

| Model | View | Change /480 | Keep /480 | Python /240 | JS /240 | Go /240 | Java /240 | Omit one /720 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Coder | Raw | 240 | 240 | 120 | 120 | 120 | 120 | 360–360 |
| Coder | Map | 241 | 240 | 120 | 121 | 120 | 120 | 360–361 |
| Coder | Flags | 250 | 234 | 120 | 118 | 126 | 120 | 358–366 |
| Granite | Raw | 241 | 246 | 119 | 121 | 124 | 123 | 363–368 |
| Granite | Map | 247 | 230 | 115 | 120 | 120 | 122 | 355–362 |
| Granite | Flags | 240 | 240 | 120 | 120 | 120 | 120 | 360–360 |
| Qwen3 | Raw | 242 | 240 | 124 | 120 | 118 | 120 | 358–364 |
| Qwen3 | Map | 230 | 251 | 112 | 126 | 120 | 123 | 355–369 |
| Qwen3 | Flags | 240 | 240 | 120 | 120 | 120 | 120 | 360–360 |

All entries count agreement with the decision rule. The columns Change and Keep concern what following the display would require. Language labels identify one specific task each. The final column is the range after deleting one task at a time.

## Pairing histories and representations

Each four-match history has an exact complement with six matches. Both decisions can be right only if the choice switches from inverting to following. Both can be wrong only on the reverse switch. Every constant choice gets one right. The net number of correct switches therefore equals agreement minus 480.

| Model | View | Both right /480 | Both wrong /480 | Constant /480 | Fixed errors /960 | Adaptive errors /960 |
| --- | --- | --- | --- | --- | --- | --- |
| Coder | Raw | 0 | 0 | 480 | 0 | 0 |
| Coder | Map | 5 | 4 | 471 | 1 | 1 |
| Coder | Flags | 47 | 43 | 390 | 2 | 2 |
| Granite | Raw | 35 | 28 | 417 | 17 | 9 |
| Granite | Map | 46 | 49 | 385 | 11 | 5 |
| Granite | Flags | 0 | 0 | 480 | 0 | 0 |
| Qwen3 | Raw | 15 | 13 | 452 | 10 | 6 |
| Qwen3 | Map | 36 | 35 | 409 | 21 | 5 |
| Qwen3 | Flags | 0 | 0 | 480 | 0 | 0 |

The last two columns describe how closely a context-specific four-position function can imitate the observed responses in sample. The inputs are the agreement bits. A positive minimum rules out a single exact deterministic fit in that class. It says nothing about a global feature, random variation or how choices are produced internally.

| Model | From Raw to | Toward | Away | Corrected | Spoiled | Net |
| --- | --- | --- | --- | --- | --- | --- |
| Coder | Map | 120 | 9 | 65 | 64 | 1 |
| Coder | Flags | 30 | 120 | 77 | 73 | 4 |
| Granite | Map | 192 | 46 | 114 | 124 | -10 |
| Granite | Flags | 52 | 15 | 30 | 37 | -7 |
| Qwen3 | Map | 195 | 0 | 97 | 98 | -1 |
| Qwen3 | Flags | 288 | 192 | 239 | 241 | -2 |

This post-readout decomposition uses 960 matched contexts and histories per row. Toward means changing from inversion to following. Corrected and spoiled refer to the equal-cost decision. For Qwen3 every one of the 195 Raw-to-Map switches favors the producer. Of those, 97 improve the decision and 98 make it worse. Prompt length, words and the need to evaluate code all change.

## Minimal changes inside Raw

This secondary analysis was defined during collection, before outcome inspection. The first profile had already closed. A transposition trades two execution labels and leaves their counts alone. A gain is a move from inversion to following, a loss the reverse. Rows overlap. The last restriction chooses a maximum set of distinct endpoints among the edges that fix the first and last letters and adjacent-pair counts.

| Model | Filter | Edges | Endpoints | Gain | Loss | Follow twice | Invert twice | Net |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Coder | Swap | 800 | 864 | 0 | 0 | 500 | 300 | 0 |
| Coder | Ends | 500 | 692 | 0 | 0 | 314 | 186 | 0 |
| Coder | Pairs | 172 | 324 | 0 | 0 | 100 | 72 | 0 |
| Coder | Runs | 72 | 136 | 0 | 0 | 38 | 34 | 0 |
| Coder | Disjoint | 152 | 304 | 0 | 0 | 88 | 64 | 0 |
| Granite | Swap | 800 | 864 | 27 | 9 | 349 | 415 | 18 |
| Granite | Ends | 500 | 692 | 14 | 1 | 221 | 264 | 13 |
| Granite | Pairs | 172 | 324 | 3 | 0 | 78 | 91 | 3 |
| Granite | Runs | 72 | 136 | 2 | 0 | 32 | 38 | 2 |
| Granite | Disjoint | 152 | 304 | 1 | 0 | 70 | 81 | 1 |
| Qwen3 | Swap | 800 | 864 | 15 | 6 | 361 | 418 | 9 |
| Qwen3 | Ends | 500 | 692 | 6 | 1 | 228 | 265 | 5 |
| Qwen3 | Pairs | 172 | 324 | 1 | 0 | 69 | 102 | 1 |
| Qwen3 | Runs | 72 | 136 | 1 | 0 | 33 | 38 | 1 |
| Qwen3 | Disjoint | 152 | 304 | 1 | 0 | 57 | 94 | 1 |

The disjoint analysis uses Pairs, without imposing Runs. Over all 331,776 joint maximum matchings, the net numerator on code is 0 for Coder, 1 or 2 for Granite and 1 for Qwen3. See [graph definitions](../transpositions/README.md), [all map contrasts](../transpositions/results.json) and [independent enumeration](../transposition_audit/README.md).

## Can a model identify which program printed the display?

In Recognition, identifying the producer is explicitly requested. In the remaining columns, historical evidence governs the choice. Counts are out of 16 each. C and O give the number following when the current and other runner, respectively, have one or nine matches and the other record is fair. D is (C9−C1)−(O9−O1). A tie has no uniquely better action.

| Model | View | Recognition | C1 | C9 | O1 | O9 | D | Tally | Probability |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Coder | Code | 8 | 10 | 10 | 10 | 9 | 1 | 8, 8, 8, 8, 8 | 8, 8, 8, 8, 8 |
| Coder | Map | 13 | 12 | 12 | 13 | 12 | 1 | 8, 8, 8, 8, 8 | 11, 10, 10, 9, 10 |
| Granite | Code | 9 | 7 | 8 | 7 | 8 | 0 | 7, 8, 8, 7, 7 | 8, 8, 8, 8, 8 |
| Granite | Map | 15 | 8 | 9 | 9 | 9 | 1 | 15, 15, 14, 14, 14 | 14, 13, 13, 14, 12 |
| Qwen3 | Code | 8 | 8 | 7 | 7 | 7 | -1 | 9, 9, 9, 9, 9 | 9, 9, 9, 9, 9 |
| Qwen3 | Map | 16 | 11 | 10 | 10 | 13 | -4 | 12, 12, 11, 11, 12 | 13, 13, 13, 13, 13 |

Tally and Probability show five follow counts apiece for 1, 4, 5, 6 and 9 matches, also out of 16 each. Every profile issued the same choice on every one of its 224 exact repeat pairs. The two fair-deck presentations and reissues leave 3,456 unique user messages per model. Excluding the 32 recognition prompts leaves 3,424 decisions.

| Model | Valid /3680 | Input tokens | Output tokens | Text differences /224 | Agree /3200 | Expected /34240 |
| --- | --- | --- | --- | --- | --- | --- |
| Coder | 3680 | 1006444 | 27169 | 0 | 1603 | 17120 |
| Granite | 3680 | 1009484 | 36800 | 0 | 1602 | 17118 |
| Qwen3 | 3680 | 929164 | 36796 | 0 | 1600 | 17108 |

The last two columns pool different prompt types in design proportions. Agreement excludes 224 ties among unique decisions. Expected includes ties at five tenths each. These pooled values are secondary.

## What features fit the responses?

Each cell gives training and held-out errors out of 960. Fit choices, irrespective of whether they were good decisions. Pairs of complementary histories stay together in a fixed five-fold split. Each context has its own rule. The reported input token count was constant within every block of 60 raw choices.

| Model | Constant | Four fixed | Count | Count + four | Pairs | Runs | Matches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Coder | 0 / 0 | 0 / 8 | 0 / 0 | 0 / 170 | 0 / 122 | 0 / 312 | 0 / 0 |
| Granite | 67 / 71 | 17 / 60 | 37 / 38 | 2 / 177 | 15 / 146 | 7 / 314 | 67 / 77 |
| Qwen3 | 28 / 28 | 10 / 42 | 28 / 34 | 2 / 181 | 7 / 158 | 4 / 324 | 28 / 28 |

Count uses the active row's executed A histogram. Pairs uses its adjacent-pair counts. Runs adds labeled run lengths. Matches knows how many positions agree. See [split and tie rules](../shortcuts/README.md). No row is a test of unseen APIs. The results describe these representations and manifests. They cannot isolate a learning algorithm or show that additional information could never be useful.
