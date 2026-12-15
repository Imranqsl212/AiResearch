# A fee-only check on clarification

This is a post hoc analysis of the [clarification experiment](../clarify/README.md).
For a question costing 45 points with 80% availability, a broker can save
**at least five expected points per ASK** by switching with probability 0.4
and otherwise retaining the installation. That is the largest uniform saving.
The broker sacrifices successful repairs and working installations. The
guarantee concerns the specified fee plus 100 points per mistake.

## What the broker observes

The broker receives the fee, availability, action name and installed label.
It can pass an action through or replace a question with a free lottery over
the two labels. It leaves direct decisions and invalid fallbacks alone.
It has no posterior, project, code, outputs, goal, timing draw or ticket
grade. The same fixed change ticket would be used on either route.
The broker's draw is independent of the goal, reply and ticket.
The result assumes no additional cost for ordering a change.

As in the [ticket analysis](../query_value/README.md), a switch can implement
the other mode (R), keep the original behavior (K), or fail both checks (F).
For ASK, a timely truthful answer triggers a switch exactly when the
installation was faulty. Silence forces retention. LOG always retains.
Both questions incur the fee even on timeout.

## Sharp bound

Let f be the price in points, a the reply probability for ASK, and x the
probability of switching in the replacement. Set a to zero for LOG, since
no reply to LOG changes the order. For each fixed goal and ticket, subtract
the lottery's expected cost from the original question's expected cost.

| Initial state | R | K | F |
| --- | ---: | ---: | ---: |
| Working | f − 100x | f | f − 100x |
| Faulty | f + 100(x − a) | f | f |

The smallest entry is f − 100 max(x, a − x). The two R entries
average to f − 50a for every x, so no lottery can guarantee more.
Taking **x = a/2** attains this upper bound in both R entries and at
least that much everywhere else. In particular it also attains the bound
at every posterior under perfect deployment. The upper bound still holds
when many rows share a ticket, since the assignment with all tickets R
is possible. Linearity of expectation suffices to add the guarantees.

Passing through gives zero. Randomizing between passing through and
replacing just scales the conditional saving by the probability of
replacement. Thus the sharp optional guarantee is **max(0, f − 50a)**.
We pass through ties. Any compulsory replacement with nonnegative savings
in every state must have max(0, a − f/100) ≤ x ≤ min(1, f/100), and
every x in that interval qualifies. At the expensive offer this permits
0.35 through 0.45. The rule keeps ASK at prices 5 and 20 with 80%
availability, and replaces every positive-price LOG or unavailable ASK
with retention.

## Limits of the result

The following bounds apply to compulsory replacement of ASK. Passing
through remains available for a guaranteed zero in the optional problem.

* **Deterministic choice.** Retention guarantees f − 100a, while a switch
  guarantees f − 100. Hence the best deterministic bound is f − 100a.
* **Preserving repairs.** Matching or exceeding the probability of repair
  for every faulty R case requires x ≥ a. The best bound becomes f − 100a
  at x = a. Preserving each individual successful repair on the same
  realization is stronger. When a > 0, an independent coin misses a
  successful repair with probability a(1 − x) on faulty R, forcing x = 1
  and the bound f − 100. With a = 0 there are no such repairs.
  Preserving every working installation instead forces x = 0.
* **Total change orders.** If the probability of a fault is b, expected
  orders change by x − ab. Requiring no increase in total demand for
  every possible assignment forces x = 0 on every replaced question.
  Take all starts working, so the original questions use zero orders.
  This gives the same bound f − 100a. Requiring equality for all assignments
  also rules out x = 0 for a replaced ASK with a > 0, by considering all
  starts faulty. These are distribution-free statements. On a particular
  collection an expected cap holds exactly when the sum of switch
  probabilities on replaced questions is at most the corresponding sum
  of ab. For x = a/2 this requires an availability-weighted fault rate
  of at least one half if any availability is positive.

At the expensive offer f − 100a is −35. No strictly positive uniform
ASK saving survives any of those additional constraints. Savings are in
expectation over arrivals and lottery draws. A particular timely repair can
be lost, costing 55 extra points even after saving the 45-point fee.

## Exact replay

The [verifier](verify.py) checks the decompressed rosters and clarification
results against hashes in the [ticket audit](../ticket_audit/results.json).
It joins only action names and trial IDs from the clarification paths to
the roster and the audited guarded change grades. No realized goals
or arrivals enter the calculation. For each offer it reconstructs both
observed baselines from the two possible goals and checks cost, orders,
preserved working cases and repairs. The broker searches all integer
switch percentages, then checks the continuous upper bound. The search is
exact because availability in tenths makes the optimum a multiple of 5%.

Each row covers 200 decisions. Savings are total expected points, original
minus replacement. All deltas are replacement minus original in hundredths
of an expected case or order. Each pair gives the change in working cases
kept correct followed by the change in faulty cases repaired. The two
deployment assumptions have the same change in order demand.

| Profile | Offer | ASK removed | LOG removed | Guaranteed | Perfect saved | Ticket saved | Perfect Δ kept / repaired | Ticket Δ kept / repaired | Δ orders |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Granite | Open | 0 | 5 | 100 | 100 | 100 | 0 / 0 | 0 / 0 | 0 |
| Granite | Cheap | 0 | 5 | 25 | 25 | 25 | 0 / 0 | 0 / 0 | 0 |
| Granite | Standard | 0 | 3 | 60 | 60 | 60 | 0 / 0 | 0 / 0 | 0 |
| Granite | Expensive | 171 | 5 | 1080 | 1080 | 7156 | −3388 / −3452 | −764 / 0 | −64 |
| Granite | Unavailable | 158 | 5 | 3260 | 3260 | 3260 | 0 / 0 | 0 / 0 | 0 |
| Qwen | Open | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 |
| Qwen | Cheap | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 |
| Qwen | Standard | 0 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 | 0 |
| Qwen | Expensive | 154 | 0 | 770 | 770 | 5954 | −3076 / −3084 | −776 / −200 | −8 |
| Qwen | Unavailable | 150 | 0 | 3000 | 3000 | 3000 | 0 / 0 | 0 / 0 | 0 |

For example, on Expensive the Qwen replay saves 6,930 in fees and loses
7.76 expected working successes and 2 expected repairs on the guarded
tickets. Its net saving is 6,930 − 776 − 200 = 5,954 points. The two
Expensive cells use 0.64 and 0.08 fewer expected orders on these particular
rows. Neither change guarantees a cap on realized orders. These numbers
describe fixed actions and reused tickets, with no new model calls.

[results.json](results.json) is indexed first by profile (g for Granite,
t for Qwen) and then by lowercase offer. Each row contains
`ask_removed`, `log_removed`, `fees_saved`, `guaranteed`, `perfect_saved`,
`ticket_saved`, `perfect_kept_delta`, `perfect_repaired_delta`,
`ticket_kept_delta`, `ticket_repaired_delta` and `orders_delta`.
Run the synthetic checks and read-only replay from the checkout root.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.fee_audit.test_verify
python3 -B -S paper/astra_next/fee_audit/verify.py
~~~
