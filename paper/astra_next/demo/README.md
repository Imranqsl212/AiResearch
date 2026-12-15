# Decide what the sorter ought to do

Open [index.html](index.html) locally in a current browser. It is one standalone file. Use Tab to move between controls, arrow keys to adjust a slider and Enter or Space on a button. The page sends no requests and saves no answers.

1. Try keeping the installed version. Leave the input and display alone. Change today's runner from Iris to Jade and compare the losses. Moving the other runner's slider changes its own log only.
2. Compare **4 matches** with **6 matches**. The two histories come from the [constant-histogram schedule](../balanced_history/schedules.json). Only two letters exchange places. All ten cards appear once and the question is expensive. The best action changes from KEEP to SWITCH.
3. Select **Cheap question** to retain six matches and lower the question fee to five points. Asking then costs 17 in expectation, including the chance of no answer. Set the reply rate to zero. Asking now costs 65 and a direct switch costs 40.
4. Select **Risky edit**. A failed switch breaks both behaviors. Change only the handling of failure to restore the installation. Expected switch loss falls from 70 to 50 while keeping costs 60.
5. Under **Unlikely index**, 6/10 agreements and a prior of 20% imply 3/11 for B. Raising the cost of a missed repair to 300 makes asking attractive. Raise the question fee to 100 and the preferred action becomes a direct switch.

These are analytic illustrations of one specified fallback on timeout. Other policies appear in the [decision appendix](../decision/README.md). The measured section uses the displayed denominators and never interpolates model answers for the settings above.

## Read the evidence

Under **What models chose**, compare V2 with the local decision, copying and output-map tables. V2 and the local models differ on many dimensions. These are separate studies. The local [matched report](../readout/panel.md) gives the complete counts.

The final section covers every primary decision in the local fixed-display panel and both representation controls. Choose the task, installed mode and producer, then change the material shown. Select any of 50 two-letter swaps or 30 full flips per context. The arrows advance one pair. When available, **Show a changed choice** steps through pairs in this context on which at least one model switched answers. The fraction above the user messages reports how often that happened. Pairs can reuse answers. The three models receive the same texts. Open the disclosure to compare their two literal questions. The model replies are shown as parsed A/B choices. The cost sliders do not apply here.

## Check the file

Run these offline from the checkout root. The first command compares the embedded data with the study sources. Append the explicit flag `--write` only to refresh a working copy. The second needs only Node and tests the browser calculation against a separate event enumeration over 178,200 scenarios. The third needs Playwright and a local Chromium build. Set BROWSER_PATH to a compatible executable if it is outside Playwright's cache. Optionally set SHOTS to an existing directory for full-page captures.

~~~sh
python3 -B -S -m paper.astra_next.demo.build
node paper/astra_next/demo/check.cjs
node paper/astra_next/demo/test.cjs
~~~

The full release also supports two checks against the original receipts. Both cover all 8,640 choices and 2,880 user messages.

~~~sh
python3 -B -S -m paper.astra_next.demo.examples
node paper/astra_next/demo/check.cjs --sealed
~~~

The browser check exercises keyboard, touch, evidence swaps, ties, changed costs, priors, delivery and reply rates. It checks 12 responsive widths at and between 320 and 1440 pixels, logs failed geometry checks and rejects attempted external requests or browser errors.
