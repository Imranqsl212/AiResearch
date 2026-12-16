# Spoken alternative for the 45-second clip

The video carries its argument in the frames. The audio uses brief pitched cues. The following optional voice part is unrecorded.

**0:00.0–0:05.5**   The build dropped a duplicate eight. Should we put it back?

**0:05.5–0:12.0**   A keeps duplicates. B removes them. Assume equally likely goals and equally costly mistakes.

**0:12.0–0:18.5**   The runner draws a random card. Four honor the request. B ran. Keep A.

**0:18.5–0:25.0**   Swap two letters. Six cards now match. Choose B. The output stays the same.

**0:25.0–0:33.0**   On four tasks, three local models chose the lower-risk program about half the time.

**0:33.0–0:39.5**   In ten Python projects, opposite client orders often got identical replies from the editor.

**0:39.5–0:45.0**   Neither model repaired a faulty start. Test the delivered change.

## Exact values on screen

Sorted list A gives −2, 8, 8. Unique keys B gives −2, 8. Both histories show the latter. The requests are ABAABABBAB. The first history reports AAABABABBB, and the second reports AAABABBBAB. The chances of wanting B are 40% and 60% respectively, conditional on the stated draw rule, equal prior odds and a log identifying B.

The worked histories exchange columns seven and nine. Each card was observed once in this illustration. A new uniform draw honors the request on matching cards and does the opposite otherwise.

Lower-risk choices per 960 with code shown. Qwen2.5-Coder 1.5B made 480, Granite 4 Micro made 487, Qwen3 4B made 482. Always keeping the installed program gives 480.

The four-task panel counts decisions aligned with the lower expected loss. We did not observe customer preferences. See the [paired counts](../readout/panel.md) and [model identifiers](../profiles.py).

In a separate ten-project Python pilot a simulated client gives opposite orders by changing a single letter. Qwen3 returned identical replies on 36 of 40 pairs. The delivered files preserved 32 of 40 working starts and repaired 0 of 40 faulty ones. Granite returned identical replies on 40 of 40 pairs. The delivered files preserved 34 of 40 working starts and repaired 0 of 40 faulty ones. The totals include fallback to the unchanged file after rejected submissions. See [Table 6 and Figure 3](../article/study.md) and the [pair counts](../mailbox_control/README.md).
