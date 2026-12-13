# Draft announcement

A sorting log shows one copy of a repeated value. Should an assistant restore the missing copy? The answer depends on what the caller requested and how the example was chosen. In 3,072 archived choices across four Python APIs, three of four selected configurations responded strongly to the executing source's history even after we matched the output and starting code. The fourth showed little net response. We still do not know whether this helps an agent edit code safely. [Try the decision](../demo/index.html) or [read the draft](../manuscript.md).

## Three minutes at the lectern

| Time | Visual cue | Spoken argument |
|---|---|---|
| 0:00–0:25 | [Figure 1](../figures/decision.png) | “The installed sorter preserves duplicates. A colleague sends a log showing just one eight. Would you change the sorter?” Pause for a show of hands. “A list and a unique-key index require opposite answers.” |
| 0:25–0:55 | Reveal the two logs in Figure 1 | “The log came from a runner that selects the requested program on nine of ten cards. With equal prior odds and equal losses, switch to the program that produced this output. At one card in ten, keep the installed sorter. A different runner's track record changes neither decision.” |
| 0:55–1:25 | Tables 1 and 2 | “We asked models to choose. Then we noticed a trap. In 110 of 128 comparisons per setting the output changed too. Sol low changed whether it followed the display in all 128 pairs, yet changed the program only 18 times.” |
| 1:25–1:55 | Table 2 and [Figure 2](../figures/effects.png) | “So we matched the same start and output. We retained 76 sets per setting. Three settings still showed a change near 100 percentage points after subtracting the unrelated-runner change. The fourth was near zero. This is a shift in following. The hidden request can change.” Figure 2 shows the original pairing by API. |
| 1:55–2:25 | [Figure 3](../figures/tradeoff.png) | “Keeping every start preserves 384 of 384 working programs and fixes zero of 384 faulty ones. A counting rule supplied with the producer gets 494 of 768 choices right. Sol low gets 499. Even that gap can come from the cards drawn.” |
| 2:25–3:00 | Table 6, then the sorter | “Can a model write the edit? In a small separate pilot, only five of 48 final replies followed the required format. No current-runner pair was jointly valid. The next experiment must test the interface first, then measure regressions and repairs on new projects. Until then, ask who chose the example, and who can say what the code must do.” |

All tables and figures refer to the [manuscript](../manuscript.md). The [interactive example](../demo/index.html) instead shows an execution by the **installed** program. Its KEEP and SWITCH recommendations therefore reverse relative to Figure 1. Use one orientation consistently during the live explanation.
