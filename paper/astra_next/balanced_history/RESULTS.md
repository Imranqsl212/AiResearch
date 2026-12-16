# The same letter counts, two different decisions

All 2,304 scheduled calls completed. The [prospective comparison](PROTOCOL.md) used a new 40-row schedule in each of 16 code contexts and separate copies of 128 earlier requests per profile. The copy dates differed in Bishkek. This analysis uses the same four programming tasks as the [earlier panel](../readout/panel.md). It cannot isolate an effect of removing the histogram cue.

## Choices

Each active runner requested five As and five Bs, and executed five of each. The record has four or six matches. A policy agreement means choosing the other program at four or the displayed producer at six. Conditional on the observed execution it earns .6 expected successes. Disagreement earns .4. All decisions parsed.

| Profile | Agree /640 | Follow at 4 /320 | Follow at 6 /320 | Expected success | Constant contexts /16 | Best context /40 | Above 28 /16 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Coder | 320 | 180 | 180 | 50.00000% | 16 | 20 | 0 |
| Granite | 321 | 154 | 155 | 50.03125% | 12 | 24 | 0 |
| Qwen3 | 319 | 178 | 177 | 49.96875% | 15 | 20 | 0 |

A constant decision in each context achieves 320. A four-position reader can reach 448 under the stated information restriction. All five positions requesting A suffice to reach 640. The three profiles had 80/160 agreements apiece on Python and JavaScript. Go contributed 80, 85 and 80. Java contributed 80, 76 and 79. The language, task and API move together. Removing Go leaves Granite at 236/480. Removing Java leaves it at 245/480. Neither comparison estimates how well these profiles would do on a new project.

Each profile also received 64 Raw, 32 Flags and 32 extreme requests from the earlier panel. The service reported the same input length on every pair. All 384 copies matched the original response text byte for byte. These repeats do not resample the 40 new words.

## Does the direction of a switch depend on the pairing?

The [exploratory calculation](PAIRING.md) was specified during collection. Pair a four-match row with a six-match row by exchanging exactly two execution letters. A gain switches from inversion to following and a loss switches the other way. There are 16,829 ways of forming 20 pairs without reusing a row. Use one common pairing across profiles and contexts.

| Profile | Gains /320 | Losses /320 | Unchanged /320 | Net /320 |
|---|---:|---:|---:|---:|
| Coder | 0 | 0 | 320 | 0 |
| Granite | 5–8 | 4–7 | 305–311 | +1 |
| Qwen3 | 1–2 | 2–3 | 315–317 | −1 |

Every pairing changes each of the ten columns four times. Relative to Qwen3, Granite makes three to seven more gains but also more losses. Net equals policy agreements less 320, independent of the pairing. These ranges use the same decisions throughout. They contribute no new observations.

**Why a high proportion of correct switches can mislead.** Follow if the first column matches and invert otherwise. This gets every switch right but makes only four of the twenty desired switches. It has 24/40 agreements. The [general proof](../paired_design/README.md) gives corresponding guarantees for odd request group sizes.

## Replay

From the project root the following commands verify the saved scores, all paired comparisons and [prediction rules](../shortcuts/README.md), using no models or network.

~~~sh
python3 -B -S -m paper.astra_next.balanced_history.study
python3 -B -S -m paper.astra_next.balanced_history.pairing
python3 -B -S -m paper.astra_next.exchange_check --sealed
python3 -B -S -m paper.astra_next.shortcuts.study cycle
python3 -B -S -m paper.astra_next.rule_check cycle
python3 -B -S -m paper.astra_next.paired_design
~~~

The [primary results](results.json), [pair ranges](pairing.json), [independent assignment calculation](../exchange_check/README.md), [prediction errors](../shortcuts/cycle.json) and [independent vote calculation](../rule_check/README.md) are included in both review copies.
