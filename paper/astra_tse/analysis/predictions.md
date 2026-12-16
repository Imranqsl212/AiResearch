# Which caller differences can expose a decision?

These two checks were motivated by the results of the [new inputs](../holdout/protocol.md). We examined the recorded assignments and the observed loss matrices before writing this analysis. Neither calculation is a prediction made before data collection. In particular, the second calculation reuses replies made for a different purpose. It cannot tell us how a model would respond to a caller result.

## Separate what the client can request from what the files can deliver

On a given input write R for the set of two reference observations under explicit settings, allowing duplicates to collapse. Write D for the observations after omitting the argument on the two destination files. A traceable exception contributes its class. First compare the actual sets. If one is contained in the other there are four possibilities.

| Reference settings give | Destination files give | Consequence for this input |
|---|---|---|
| Same result | Same result | Both files work for both settings. |
| Same result | Different results | Exactly one file works and it is independent of the setting. |
| Different results | Same result | Neither file works for one setting. Both work for the other. |
| Different results | Different results | Each setting requires a different file. |

In general, sets can be disjoint. Two two-element sets can also share only one result. Neither situation permits a strict reduction from learning the setting on that input in isolation. In the first case every action fails. In the second, choosing the one file that can match meets every attainable target. The [support table](../results/support.csv) measures overlap before assigning a class. The [summary](../results/projection.json) records how often the classes occur, and the losses of the already fixed policies *within* each class. A file selected for a set of inputs can still face a tradeoff across them.

The counts and rates come from the [raw caller record](../holdout/calls.jsonl.gz) via the [call table](../results/holdout_calls.csv). The score ledger supplies the measured performance of the preselected policies. This check never treats the two client settings or different draws of a card as additional software inputs.

## What would the files selected by the earlier replies do on these inputs?

All four complete model and interface combinations have one fixed installation and display per package. Select all seven packages in the follow-up. Keep the installed release, the displayed binding and each assignment of labels. Use only the primary parser. Keep each masked trial once.

1. Take the actual **file** selected by each earlier reply. Link the declaration and destination version by project and the two source hashes. For an invalid reply record no file. Count that outcome as a failure to deliver, with a separate tally. Credit cannot come from silently keeping the file.
2. Condition on the displayed binding in the original prompt. An order has one requested setting of probability one. On high and low decks the display has probability 0.9 and 0.1 of being the requested setting. The masked case averages the two laws. These weights come from the prompt, even when a measured output could not identify the binding.
3. For each of the four new inputs, use the result measured on the selected file with the default omitted. Compare it to the result measured with the requested setting explicitly supplied. Do this on the installation itself and, separately, with the opposite release as reference. The latter is a different objective from the original order. The model was never asked for a migration policy.
4. Compare always keeping, always switching, following the displayed binding, taking the most probable requested binding and minimizing loss on the earlier two inputs conditional on the *binding*. Retain the installation on a tie. Only the last policy has access to calibration outputs. Controls are evaluated once on the common prompt schedule, irrespective of the number of model series.

Each [projected trial](../results/projection.csv) has a denominator of ten for binding loss and forty for each behavioral loss (four inputs and ten probability units). A trial does not become four new replies. The aggregate includes every original trial on a selected installation and all four new inputs. The two behavioral columns answer different questions. The new-input experiment itself used both releases as destinations and averaged over both producers. This projection fixes one installation and one displayed producer. Its denominator, observation and weighting therefore differ.

Run `python3.11 -B -S -m paper.astra_tse.analysis.projection` to recompute the files. The [second implementation](../checks/projection.py) reads the caller receipts and the independent prompt recount. It does not depend on a live model, source tree or test execution.
