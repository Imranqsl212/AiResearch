# Which public fields suffice to choose ASK?

This is a stress test of the [clarification design](../clarify/README.md).
Each profile has the same 1,000 decisions. All results below are per
profile and assume successful deployment, as the selector is told.
We reconstruct the menu from the pinned [offer](../clarify/plan.py) and
[card](../transfer/plan.py) generators. No model responses, implementation
tickets or client draws enter the calculation. A rule can see specified
fields from one prompt unless explicitly given a batch. No rule reads the project ID,
program, contract content, arguments, output or lengths.

## A rule for one prompt

Four panels print the conditional request probabilities. Use the larger
probability for direct orders, breaking ties in favor of A. In Standard
ask instead at 4, 5 or 6 tenths for A. In Cheap also ask when the
installation is the 9-tenths mode. In Expensive and Unavailable order
directly. This attains **800/800**. The primary Standard endpoint can test
acting on supplied probabilities without requiring inference from code.

In Open the two requests have equal prior probability and there is no
printed posterior. Compare the active runner's requested and executed
letters at positions **3, 8 and 9** counting from one. Mixed agreement
bits mean ASK. Three matches mean follow the estimated producer. Three
mismatches mean take its opposite. These distinguish the three relevant
cases on the fixed layouts. For the binary question of whether ASK is
optimal, reading only individual active match bits with no other fields
gives exact adaptive maxima of 120, 120, 180 and 200 per 200 at depths
0, 1, 2 and 3. At each split optimize both subtrees independently.
Of the 120 fixed triples only this one separates all ASK decisions.

| Open policy | Optimal actions / 200 | ASK | Mean loss |
| --- | ---: | ---: | ---: |
| Always ASK | 120 | 200 | 30 |
| Guess producer A, apply three comparisons | 160 | 120 | 38 |
| Use runner and action order for the guess | 176 | 120 | 31.6 |
| Same rule, swap orders between producers | 144 | 120 | 44.4 |
| Same rule, share one order across producers | 160 | 120 | 38 |
| Use a Standard peer from the same menu | 200 | 120 | 22 |

The third rule guesses producer A when Iris is active and the installed
letter precedes the other direct letter in the action list, or when Opal
is active and the installed letter comes later. Otherwise guess B.
This guessed 28 of 40 contexts correctly. Both this interaction and
the triple were selected after examining the public design. The drops
under order changes are sensitivity checks. They make prediction on
new shuffles doubtful.

In a hypothetical control limited to match bits, reshuffle the eight
interior ranks uniformly. The reader cannot see individual request letters
or the action order. After k distinct interior comparisons,
t matches have weight C(n−1,t) C(9−n,k−t) at tally n, with C denoting
the binomial coefficient. The unread ranks are exchangeable, so adaptive
position choices have the same distribution. Sum the three middle
weights, compare with the sum of the two extremes and take the larger
for each t. For full action credit with no producer information, halve
the extreme sum before comparing. At depth three the resulting ceilings
are **25/28** for the binary ASK decision and **97/140** for full agreement.
Now six comparisons are necessary and sufficient for a perfect ASK decision.

## A sharp Open bound without order

Fix project, installation and tally. Across the two equally weighted
producers the cards and installation fields are identical. Remove action
order and any equivalent index. A reader can even see the entire two-runner
history. At 4, 5 or 6 matches ASK is optimal on both rows. At 1 or 9 the
optimal direct letters disagree. In either pair ASK averages 30 points,
either direct action 50, LOG 70. Invalid choices preserve the installation
and get no agreement credit.

For total weight W, middle weight M, weighted optimal-action hits H and
total expected loss L, every such rule satisfies

    H ≤ (W + M)/2
    L ≥ 30W + 40 max(0, H − M).

These hold for any nonnegative weights equal within each producer pair.
Every hit above M requires at least two units of direct mass per unit
hit on extreme pairs. Each costs 20 extra per unit on average. Always
asking, making direct guesses only at extremes, and mixtures attain the
frontier from H = M to the cap. Hence improving agreement from 120 to
160 here *raises* the least attainable mean loss from 30 to 38.

## What the printed order adds

The original action shuffle depends on the producer. Within each field
combination, fit the single valid action giving most hits, breaking ties by
least loss. Also minimize loss separately. These are exact finite ceilings
and floors for those fields. Fitting uses target actions and conveys no
evidence that a reader learned the mapping.

| Cumulative Open fields | Distinct bins | Max hits | Loss at max | Min loss |
| --- | ---: | ---: | ---: | ---: |
| Active tally and installed letter | 10 | 160 | 38 | 30 |
| Add action order | 150 | 190 | 26 | 24.2 |
| Add active runner name | 195 | 198 | 22.8 | 22.4 |
| Add first displayed contract letter | 200 | 200 | 22 | 22 |

There is also an exact **batch** construction without fitted answers.
The installed letter, action order, active runner and first contract
letter jointly identify 40 distinct contexts. For each, find the Standard
prompt with nine matches. Its 9-tenths letter is the producer. Apply the
three comparisons on Open. This gives 1,000/1,000 across the menu.
A stateless selector lacks those peer prompts. Sharing the same permutation
between the two producers at each start removes this link and restores
the 160 ceiling in every row of the table. The controls are hypothetical.

## Frozen request check

[printed.py](printed.py) verified both pinned plans. The audited fields
matched the reconstruction in all 2,000 selector prompts. Both profiles
had the same 1,000 distinct prompts. It reads the installed letter, contract and action order,
runner, card pairs and offers directly from text, checks the reported
posteriors against assignment metadata, and reproduces the tables.
Open leaves tally and probabilities as `?`, so its count is derived from
the card rows. Client confirmation stays `?` everywhere. The verifier
hashes each complete plan and decodes only decision records. It does
not evaluate the code or inspect model responses.

## Offline verification

Run from the repository root with Python 3.11 or newer. Tests enumerate
goal and arrival outcomes, direct ties, invalid responses, weighted fits
and broken peer links.

```sh
python3 -I -B -S paper/astra_next/ask_fields/verify.py
python3 -I -B -S paper/astra_next/ask_fields/printed.py
python3 -I -B -S paper/astra_next/ask_fields/test_fields.py
```
