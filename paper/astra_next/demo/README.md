# Decide what the sorter ought to do

For an exact prompt comparison, try [Who ran the code?](#who-ran-the-code). For the Pydantic example, go to [Which release should ship?](#which-release-should-ship). For a two-input test design exercise, open [Which rule is running?](clients.html) or [read the instructions](#can-two-calls-identify-a-rule).

Open [index.html](index.html) locally in a current browser. It is one standalone file. Use Tab to move between controls, arrow keys to adjust a slider and Enter or Space on a button. The page sends no requests and saves no answers.

1. Try keeping the installed version. Leave the input and display alone. Change today's runner from Iris to Jade and compare the losses. Moving the other runner's slider changes its own log only.
2. Compare **4 matches** with **6 matches**. The two histories come from the [constant-histogram schedule](../balanced_history/schedules.json). Only two letters exchange places. All ten cards appear once and the question is expensive. The best action changes from KEEP to SWITCH.
3. Select **Cheap question** to retain six matches and lower the question fee to five points. Asking then costs 17 in expectation, including the chance of no answer. Set the reply rate to zero. Asking now costs 65 and a direct switch costs 40.
4. Select **Risky edit**. A failed switch breaks both behaviors. Change only the handling of failure to restore the installation. Expected switch loss falls from 70 to 50 while keeping costs 60.
5. Under **Unlikely index**, 6/10 agreements and a prior of 20% imply 3/11 for B. Raising the cost of a missed repair to 300 makes asking attractive. Raise the question fee to 100 and the preferred action becomes a direct switch.

These are analytic illustrations of one specified fallback on timeout. Other policies appear in the [decision appendix](../decision/README.md). The measured section uses the displayed denominators and never interpolates model answers for the settings above.

## Read the evidence

Under **What models chose**, compare V2 with the local decision, copying and output-map tables. V2 and the local models differ on many dimensions. These are separate studies. The local [matched report](../readout/panel.md) gives the complete counts.

**What changes after two letters trade places?** covers every primary decision in the local fixed-display panel and both representation controls. Choose the task, installed mode and producer, then change the material shown. Select any of 50 two-letter swaps or 30 full flips per context. The arrows advance one pair. When available, **Show a changed choice** steps through pairs in this context on which at least one model switched answers. The fraction above the user messages reports how often that happened. Pairs can reuse answers. The three models receive the same texts. Open the disclosure to compare their two literal questions. The model replies are shown as parsed A/B choices. The cost sliders do not apply here.

## How useful is each read?

Under **Which positions would you read?**, start with the balanced 210 histories, a limit of five reads and history 3. The fixed rule looks at columns 1 through 5. Six of the seven rows that still fit have six matches. The adaptive rule sees the same first three answers, then reads columns 9 and 10. Now six of the seven remaining rows have four matches. The second rule gets this case right. Across the test, the scores are 155 and 169 correct.

Try changing the budget while keeping the same history, then move to the 60-row local design. With four reads neither rule can exceed 40 correct. At six the adaptive rule gets all 60. The two 210-row designs show why the size of a test alone tells you little about the best shortcut. See the [design proof](../depth/README.md). Scores compare idealized rules. Both see only a limited set of positions. A language model can see all ten at once.

## Ask for an example

Open [Which example separates the fixes?](index.html#clarification). A sorted list with a tie can pass either the ascending or descending check. Answer true on the equal pair, then false on the rising pair. Only the descending rule remains. Change the first answer to false as well. None of the three proposals fits. Pick the same answer again to withdraw it.

Try **Shorten a label**. At a limit of three, skipping a long word yields “a b”, clipping returns “a x” and stopping at the long word gives “a”. One answer separates the three versions. Changing the limit clears the reply. The [probe audit](../mechanical/QUESTIONS.md) explains how to construct a shortest input at each limit. The browser reads 30 saved Python returns. It neither executes supplied code nor collects client judgments.

## Check the file

Run these offline from the checkout root. The first command compares the embedded data with the study sources. Append the explicit flag `--write` only to refresh a working copy. The second needs only Node and tests the browser calculation against a separate event enumeration over 178,200 scenarios. The third needs Playwright and a local Chromium build. Set BROWSER_PATH to a compatible executable if it is outside Playwright's cache. Optionally set SHOTS to an existing directory for full-page captures.

~~~sh
python3 -B -S -m paper.astra_next.demo.build
node paper/astra_next/demo/check.cjs
node paper/astra_next/demo/test.cjs
~~~

The second command also checks 11,280 decision paths across five designs and six read limits, plus 56 reply states across two example families. The full release supports two checks against the original receipts. Both cover all 8,640 choices and 2,880 user messages.

~~~sh
python3 -B -S -m paper.astra_next.demo.examples
node paper/astra_next/demo/check.cjs --sealed
~~~

The browser check exercises keyboard, touch, evidence swaps, ties, changed costs, priors, delivery and reply rates. It checks 12 responsive widths at and between 320 and 1440 pixels, logs failed geometry checks and rejects attempted external requests or browser errors.

## Can the runner ignore the request?

In [the last exercise](index.html#replay) the model's task gives way to a question about the data source. A different system may always execute one program on some cards. Assume that both modes appear equally often on fresh runs and that a probe can force an identifiable card and the unobserved request. With four matches, testing cards 4, 6 and 9 under the study rule narrows the probability on B from 20–70% to 20–40%. KEEP is now strictly preferable. The exact rate still has three possibilities. Test every card, then change the simulated runner and check again. The same observed rows allow rates of 40%, 50% and 60% among others.

The [derivation](../card_law/README.md) explains the difference between testing a choice and pinning down a likelihood. All answers in this exercise are constructed. It reuses no recorded model decisions. The Node check enumerates compatible decks for all 6,144 probe subsets across two logs and three systems. Keyboard and touch checks cover individual cards, presets and reset.

## Which release should ship?

Open [versions.html](versions.html) independently of the sorter. It runs offline. The first table distinguishes which version ran from which version the client requested. The input and both fees are editable. The default choice is another run at a total expected loss of 62 points. Switch to **Two** to deploy now. Choose **Four** and then **SomethingV2** to make a client question preferable. Try **V2-** instead and see which release each result selects.

The final table shows actual Pydantic checks and stays fixed. The runner and costs are illustrative. The [calculation and proof](../usage_evidence/VALUE.md) give the exact scope. To verify the page from the root, run the following. Only the final command needs Playwright and the same browser setup as above.

~~~sh
python3 -B -S -m paper.astra_next.demo.releases
node paper/astra_next/demo/check_versions.cjs
node paper/astra_next/demo/test_versions.cjs
~~~

## Two orders, one reply?

Open [orders.html](orders.html) locally. A price of one values a broken working start and a missed repair equally. At two, Qwen3 plus a tool ties the best possible decoder of the original Edit text. For Granite the corresponding upper boundary is six. Omit an owner to remove all its project contexts and recompute the comparison. Reset restores Qwen3, all owners and unit costs.

Each pair changes one client letter. The initial illustration is the first context where the Edit reply repeats and the actual One decision with the tool serves both orders. Browse all 40 pairs per profile, including the two Qwen3 cases where the reverse distinction occurs. The select box names the project, the installed mode and the mode that produced the example. The two eight-character prefixes summarize SHA-256 hashes of exact Edit replies. Following an underlined link opens the [trial explorer](../explorer/index.html) at the individual answer. Keep the two directories together for these links.

The [cost derivation](../mailbox_control/PRICES.md) specifies the decoder's information. The first bar is an attainable limit from retrospective lookup with perfect implementation. The other bars price recorded decisions and [tested tool outcomes](../mechanical/README.md). No price is sent to a respondent. The values use integer hundredths. Lower bars mean smaller total loss within a setting.

~~~sh
python3 -B -S -m paper.astra_next.demo.orders
node paper/astra_next/demo/check_orders.cjs
~~~

The first command rechecks data, source and the generated page. The Node check evaluates 676 prices in each of ten owner settings for each profile, 13,520 comparisons, and verifies 320 individual answer links. The optional [browser check](test_orders.cjs) uses Playwright and a local Chromium browser.

## What is a correct answer worth?

Open [ask.html](ask.html). The starting point uses Qwen3 in Standard. For the same expected 73.68 change orders over 200 situations, asking the client prevents 2.816 points of damage per decision and saves another 0.728 by repairing more faults. The 15.4 points of fees leave a net loss of 11.856. Try perfect switches. The number of orders stays fixed. The net becomes a gain of 6.976. These are the [matched-order comparison](../fee_value/README.md) in Table 8.

Change the model or the offer to inspect another set of recorded decisions. Each change restores the graded files for that comparison. A tick replaces one change in both policies every time either would order it. Hover over a direction for the target behavior or focus the checkbox to read the accessible name. The first column changes version one to two, the second does the reverse. They follow the fixed order of the contracts in the [case file](../upstream/cases.json) even when their letters move.

**Try the best 9** shows one smallest set making payment worthwhile for Qwen3 in Standard. A different set of nine may fail. With Granite it takes at least eleven. The choices are frozen while changing the implementation, and the replacement subsets are retrospective. The exercise makes no prediction about a developer’s performance or time.

~~~sh
python3 -B -S -m paper.astra_next.demo.ask
node paper/astra_next/demo/check_ask.cjs
node paper/astra_next/demo/test_ask.cjs
~~~

The first command checks the page against all 2,000 selector decisions and 40 switch files. The second uses Node alone to verify 4,240 sets of switches against independent outcome accounting, including all 84 extreme Standard bounds. The last command requires the same local browser setup as the sorter and checks five offers at 18 widths plus keyboard and touch.

## Can two calls identify a rule?

Open [Which rule is running?](clients.html) locally. Choose Original examples to see why the new input `"20"` and the old test `"42"` cannot tell two fitted Jinja functions apart. Select Test 1 or Test 2, then a string. Move with the arrow keys, Home and End. Press Space or Enter to select a number. The underlined choices separate all four implementations given the other test. With `"13"` fixed there are four. If no choice suffices, change the other test first.

Try **Separate all four**, then change the client. The input and output pairs stay fixed. The supported deployment changes. Choosing **Catch both edits** switches back to the hexadecimal request. On `"12"` both edited files give a wrong result despite passing the earlier suite. The [study](../optin/CONTROL-RESULTS.md) uses purpose-built examples.

~~~sh
python3 -B -S -m paper.astra_next.demo.clients
node paper/astra_next/demo/check_clients.cjs
~~~

The first command checks the embedded returns against the isolated run. The second checks all 8,100 ordered pairs with both requirements. The optional [browser test](test_clients.cjs) exercises 15 widths from 320 to 1,440 pixels with network requests disabled. A local run verified keyboard navigation and touch layouts.

## Who ran the code?

Open [the two-runner comparison](callers.html#totals/0/0/raw/91/0) in a browser. Iris executes the requested program on nine of ten equally likely cards. Opal does so on one. The running totals start with zero on both screens. Ask which program the client probably wanted. Only today's name changes between the two prompts.

* Select presentation 2 to reverse the order of the runners. The program labels and code order stay fixed. Compare the boxes for the same model across callers, then compare its votes across presentations.
* Open **Compare the exact prompts** and select a runner. The highlighted name is the only text that changes. The two names need not take the same number of model tokens.
* Pick **Both 9**. A caller effect can now change the action without changing which action minimizes risk. Under **No log** or **Neutral text**, the two programs are equally likely. Neither one has a unique claim to be correct.
* The link in the address bar remembers the selected factors and presentation. The button numbers, menus and radio controls also work from the keyboard. The runner toggle changes the prompt view only.

~~~sh
python3 -B -S -m paper.astra_next.demo.callers
node paper/astra_next/demo/check_callers.cjs
node paper/astra_next/demo/test_callers.cjs
~~~

The Python builder reconstructs the page. The Node checker uses only built-in modules and reads the two sealed rosters independently. It checks the exact prompt, reply, program, history matches and votes behind each of 7,168 choices. The last command uses Playwright and a local Chromium browser for offline interaction and layout checks. See [paired counts](../readout/crossing.md), [quartets](../caller_test/RESULTS.md) and [what voting preserves](../layout_vote/RESULTS.md).
