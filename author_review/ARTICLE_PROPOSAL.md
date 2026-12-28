# When Both Files Pass the Same Test: How Language Models Choose Python Defaults

**Proposed text for the author.** OpenAI Codex (GPT-6) drafted this alternative framing. The [checked article](../paper/xq6eu_tse/output/pdf/manuscript.pdf) and [appendix](../paper/xq6eu_tse/output/pdf/appendix.pdf) retain their original title and disclosure. The wording below draws on the same experiment. It makes no claim of an independent replication.

## Abstract

An assistant can recommend a change that passes a test yet alters what a caller receives. We studied this problem by asking three language model profiles to choose between two client files for each of 30 Python libraries. In the registered comparison, we varied whether the assistant knew how reliably a recorded example reflected a simulated request. We compared each selected file with explicit reference calls on eight withheld inputs. Disclosure raised expected mismatch from 34.17% to 34.92%. The hidden-minus-stated contrast was −0.75 percentage points (paired project bootstrap 95% interval −1.3125 to −0.1944). The interval favors hiding reliability in these configurations, contrary to our prediction. Rnj retained one third of the weight after a loader adjustment and failed a copying control. In an exploratory analysis, reversing two probability rows accompanied a different file choice in 271 of 1,368 pairs. Both files passed a separate check in 191 of those switches. Across five document libraries, 324 of 1,728 paired calls produced different text, yet only 23 differed after parsing. These findings motivate a practical check for AI-assisted maintenance. Find an input that distinguishes the proposed files and specify which differences the caller needs to preserve.

## Opening

A maintainer reviewing a TOML writer sees two versions of the same client. One allows multiline strings. The other escapes line breaks. Both pass a check on the word `short`. On a string containing a carriage return followed by a line feed, the difference reaches the caller. One version preserves both characters after the document is read back. The other returns only the line feed.

In two recorded prompts, the same language model saw the same evidence about these files. Only the order of two probability rows differed. The selected file changed, and so did the string recovered by the reader. A score based on the passed check would miss the change. A score based on every text difference would give equal prominence to changes that vanished on readback. Whether the caller needs exact line endings is a requirement the test alone cannot establish.

This example motivates two distinct questions. Our registered experiment asked whether revealing how often an example reflects the requested setting improves a model’s choice. Our subsequent analyses tracked how a choice can change when the information stays fixed, and which consequences survive a test or a downstream read. Throughout, the models selected supplied files. They did not write patches, and the requested behavior was simulated.

## Results to lead with

### Registered H1 · Reliability disclosure

| Quantity | Result |
|---|---:|
| Replies, including controls | 6,228 of 6,228 |
| Expected mismatch, hidden | 34.17% |
| Expected mismatch, stated | 34.92% |
| Hidden minus stated | −0.75 pp |
| Paired project bootstrap 95% interval | [−1.3125, −0.1944] pp |
| Projects helped, harmed, tied | 7, 14, 9 |

The prediction failed. The entire interval lies below zero and the absolute estimate is small compared with the five-point design benchmark. This is an average over three fixed profiles on a purposive panel. One profile, Rnj, required a loader adjustment and scored 81/120 on a control with a minimum of 90. The effect with its original loader remains unknown.

[Risk estimates](../paper/xq6eu_tse/results/risks.csv) · [Paired estimates](../paper/xq6eu_tse/results/contrasts.csv) · [Controls and deviations](../paper/xq6eu_tse/TRANSPARENT_CHANGES.md)

### Exploratory analyses · Decisions and their consequences

The 684 hidden choices each entered two comparisons, one per reliability level. Of 158 file switches, 66 lowered expected mismatch and changed 341 withheld results. The 82 switches in the opposite direction affected 449 results. Ten switches changed 50 results without changing risk. The difference between 341 and 449, multiplied by the registered weights for this panel, accounts for the negative estimate. The calculation describes the imbalance in behavior. It cannot establish why the models switched.

In a different set of 1,368 pairs, both prompts included the probabilities of the two settings. Expected mismatch was 28.30% with the larger probability first and 33.49% with the smaller first, averaging the two orders for ties. Sixteen layouts of one library do not constitute sixteen replications. A fixed calibration display, changes in run position and profile-specific responses limit the interpretation. The ordering comparison needs its own prospective test.

[Decomposition](../paper/xq6eu_tse/H1_MECHANISM_ANALYSIS.md) · [Row pairs](../paper/xq6eu_tse/DISPLAY_ORDER.md) · [Timing](../paper/xq6eu_tse/SEQUENCE.md)

## Discussion

An assistant’s recommendation can look stable under one check and change the behavior a caller observes elsewhere. In the TOML example, six of eight withheld outputs differed as text. Only the carriage-return case changed the parsed value. Across five document libraries, 55 file switches in 216 paired decisions led to 324 text differences in 1,728 paired calls. The count fell to 23 under native reader equality and to 10 when mapping order was ignored. Those counts include repeated uses of the same inputs. They cannot estimate the number of bugs in the libraries.

For a code review, the question is which comparison reflects the caller’s contract. A writer used for round trips may have to preserve line endings. A consumer interested only in parsed values may accept several serializations. A useful review can show the proposed default, run both alternatives on a distinguishing input and ask the caller to specify the required result at the relevant interface. The experiment measured neither human review effort nor the effectiveness of this proposed practice.

[Executed TOML pair](../paper/xq6eu_tse/DISPATCH.md) · [Five-project reader counts](../paper/xq6eu_tse/results/reader_effects.csv) · [Scope of the reader analysis](../paper/xq6eu_tse/OBSERVERS.md)
