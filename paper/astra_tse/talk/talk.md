# Three-minute research talk

[Slides](default-decisions.pptx) · [One-page guide](developer.pdf) · [Questions](questions.md) · [Sources and checks](README.md)

## 0:00–0:15 · A default for whom?

A service upgrade changes how MessagePack writes bytes. An old reader wants the earlier encoding. A new reader needs to distinguish bytes from text. Either developer might send you the very same trace. Which default should you ship?

## 0:15–0:42 · How the example was chosen

Suppose each choice is equally likely. The new default is True, and the trace shows False. One runner uses the requested setting nine times in ten. Another does so only once in ten. The first trace favors switching. The second favors keeping True. Qwen3 chose B, meaning keep, both times. We also swapped the labels to check whether it chose the same file.

## 0:42–1:12 · Orders and inferences

We tested one default in each of sixty Python packages. A complete success means choosing correctly for both opposite requests under both assignments of the letters. With direct orders Qwen3 passed at fifty installations. When it had to infer the request, it passed at none. The difference also appears at the level of one reply. We chose this contrast after collection, and only this interface passed both direct control thresholds.

## 1:12–1:34 · The missing distinction

In 107 of 120 inference pairs, the same letter came back twice. The six correct reversals almost balance seven reversals in the wrong direction. Suppose another tool receives just the reply and everything the two prompts share. Even a lookup fitted to the answers cannot turn one identical input into both required decisions.

## 1:34–2:01 · A passing test

Now try to check the file. A MessagePack test compares two ways to pack integers. Either setting gives the same bytes. Replace one integer with a byte string and the settings separate. There is a catch. If both sides use the same changing default, they still agree. For four recorded choices, that comparison accepts all four. Fix the reference independently and only two pass.

## 2:01–2:34 · What could the observation buy?

In a separate experiment, we chose a file before testing four new inputs in each direction across seven packages. A deterministic rule got the observation. The models never saw it. With equal demand for both settings, expected mismatch fell from twenty-five percent to fifteen. Fourteen of fifty-six comparisons account for all of that gain. Reading the runner probabilities backward raises overall mismatch to thirty-five percent.

## 2:34–3:00 · A test worth adding

Before counting a pass, give the assistant the opposite request and check the chosen file. Then run both files against the same fixed expectation on an input that can distinguish them. The open question is whether several models could do this from a caller result on new projects. Our current study cannot answer it.

The timing assumes about 135–145 spoken words per minute, with brief pauses at the tables. All times are rehearsal targets. [Study record](../analysis/decisions.md) and [future design](../future/PROTOCOL.md).
