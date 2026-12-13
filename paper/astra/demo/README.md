# An execution-history decision

Open [index.html](index.html) directly in a browser. The single file contains all styles, logic and observations. No server, account, model, font download or build is needed.

Choose KEEP, SWITCH or ASK. At the default prior and costs, use the arrow keys to change Mica from nine matches to one and then five. The minimum-loss action moves from KEEP to SWITCH to ASK. Jade's independent history has no bearing on that calculation. A separate selector below the example switches between the two sources in the archived V2 data.

To reproduce a counterexample to a majority rule, set Mica to six matches, the prior to 20%, and the question fee to 1. With equal error costs, SWITCH minimizes loss even though Mica usually runs the requested program. Raising the wrong-change cost alone to 10 favors KEEP. This teaching example assumes an uninformative start, symmetric decks and certain clarification.

## Rebuild and check

Run from the repository root. The generator reads the independent V2 recount and checks four settings, six cells per setting and 128 decisions per cell. Every recorded bar is a proportion of choices following the output producer. The controls in the sorting example never change observations.

```sh
python3 -B -S paper/astra/demo/build.py
python3 -B -S paper/astra/demo/build.py --check
node paper/astra/demo/test.cjs
```

The optional last command requires Node and Playwright with Chromium. Set `BROWSER_PATH` to use an existing Chromium executable. [Browser test output](browser-test.txt) was obtained with Playwright 1.62.1 and a headless Chromium-based browser in an offline context. It covers keyboard input, control invariance, posterior arithmetic, changes in optimal action, the observed counts selector, reset, errors, external requests, document overflow, minimum control height and clipping at six widths. These are browser viewport tests. Physical mobile devices and assistive technology were outside this run.
