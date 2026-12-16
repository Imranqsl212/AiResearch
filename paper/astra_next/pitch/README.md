# Should we put the eight back?

[Watch the 45-second example](brief.mp4) · [Read the exact values and optional voice part](script.md) · [Try the decision](../demo/index.html)

The starting code sorts numbers. One build discards a duplicate. What did the caller want? The two rows exchange only two entries. This changes the preferred version under the stated rule. Then we show how often three local profiles made lower-risk choices and what two of them delivered on a separate set of explicit orders.

The sorting histories are a worked example from the [equal-count construction](../balanced_history/README.md). The observed choices come from the separate [four-task panel](../PANEL.md). We never treat those choices as outcomes of the illustrated two-row exercise. The final scenes show opposite orders from simulated clients across [ten Python projects](../transfer/README.md). The example uses a random draw from a known deck. It cannot estimate reliability on a live system with changing conditions.

## Local build

The checked-in clip is a private presentation draft. The research archives do not include it. There is no narration. Brief synthesized notes echo the two copies of 8 and the single copy in the log. All numerical information is visible in the frames and in the text companion.

From the repository root, use the [figure environment](../article/README.md) with Pillow 12.3.0, ReportLab 4.4.9, pypdfium2 5.15.2 and ffmpeg with ffprobe, libx264 and AAC (tested with 8.1.2). See the [Bitstream Vera notice](../article/VERA-NOTICE.txt).

~~~sh
python3 -B -S -m paper.astra_next.pitch.story
python3 -B -m paper.astra_next.pitch.encode
python3 -B -m paper.astra_next.pitch.encode --write
python3 -B -m paper.astra_next.pitch.encode --reduced --write --output /tmp/brief-reduced.mp4
~~~

These check the script, verify the existing file, rebuild the motion version and build an alternative using only short dissolves. Each encode checks timing, audio peaks, frame count and dimensions and decodes twelve frames including the swap. The largest mean absolute error in any sampled RGB channel must stay below 4 out of 255. Byte identity across encoders is not expected. The static text alternative needs no media software.
