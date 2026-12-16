# Which default should ship?

Open [index.html](index.html) in a browser with JavaScript enabled. It is a single offline file. No server, installation or account is required. The page stores no answers and includes no third-party code, fonts or tracking. Local browser settings can prevent scripts from running.

## A three-minute exercise

1. Leave msgpack at version 0.6.2 → 1.1.2. The file at the destination uses `use_bin_type=True`. The reference run encodes the bytes `b'ab'` as `a26162`. Only `False` gives this result in the reference trace. Iris selects the client's setting on nine of ten cards. With an equal prior, the probability of `False` is 90%. KEEP has expected cost 45 points and SWITCH has expected cost 5. The mismatch costs 100 points, and only one of the two inputs distinguishes these settings. Choose SWITCH.
2. Activate Jade. The result is unchanged. The runner now selects the other setting nine times in ten. The risks reverse. Choose KEEP. Alter the inactive deck to check that it has no effect.
3. Select the string `'ab'`. It also encodes as `a26162`, this time under both settings. Both risks are now 25. The answer fee starts at 12 points. Choose ASK. Raising the fee to 25 produces a three-way tie. Change the prior to see which assumption supplied the equal risks.
4. Select Click and compare both directions. A test can reveal the setting while leaving the two candidate files tied. For simplejson, a traced exception class can be the result. Try a one-sided prior and an extreme sampling rule. A display with zero probability has no posterior here.
5. Scroll to the recorded choices and choose a regime and compare reply interfaces for one package or all 60. Changing a fee or a prior in the exercise never generates a model response.

## What is calculated

The exercise takes its observations and loss table from the two earlier [calibration inputs](../holdout/calibration.json). The runner and the distribution of client intentions are stipulated. The law is the share of cards selecting the client's setting. A mismatch is disagreement with the recorded projection, including the class of a traced exception. The user can change how much a mismatch costs for each action. Every risk is an expected cost per input. The value of clarification assumes a perfect answer about the desired setting. A remaining mismatch can still occur when the files differ in other ways. Calculations use integer masses before rounding for display. Equal optima are all highlighted.

The fixed four-input rates come from the [migration follow-up](../holdout/README.md). Its deterministic rule has a uniform prior, equal losses and a fixed probe. It retains the installation on a tie and asks only for a strict improvement in its question variant. Its fee of 0.2 corresponds to 20 points with both mismatch costs at 100. The exercise starts at 12 to illustrate a tie threshold. The four-input comparison shown on the page uses the variants **without** a question.

The table at the bottom summarizes the earlier [model pairs](../results/pairs.csv) only. The recorded models saw a displayed binding and a description of its selection. That experiment did not supply a reference output, charge the cost of an error, or allow questions. The display and installed value in those prompts do not change when the exercise moves to another direction. Rows include both label assignments and every invalid response.

## Rebuild and check

Run from the checkout or the root of the extracted study. The first command is included in the standard-library verification. Add `--write` only when rebuilding in a checkout.

~~~sh
python3.11 -B -S -m paper.astra_tse.demo.build
node paper/astra_tse/demo/check.cjs
node paper/astra_tse/demo/test.cjs
~~~

The second command uses only Node.js built-ins. It enumerates the cards independently of the page logic, checks the frozen actions and compares the original four-input rates. The third command is an optional offline browser test for an existing Playwright installation and Chromium. Set `BROWSER_PATH` to the browser executable if it is outside the Playwright cache. The test launches an isolated temporary browser profile. It checks four viewport widths, keyboard activation, changes in the runner, zero-probability evidence, three-way ties, the model table and the absence of remote requests. Set `SHOTS` to an existing local directory to save desktop and phone previews.
