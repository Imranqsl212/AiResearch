# What does a timely answer buy at equal expected switch demand?

This post hoc audit holds each recorded selector action fixed and removes the
link between a client answer and the actual requirement. Both policies order
the same expected number of switches **on every decision**. The comparison
isolates the value of directing those switches to the right goals, less the
question fees. It evaluates the finite [clarification study](../clarify/README.md)
with its original tickets. It makes no additional model calls.

In Qwen Standard, both policies order 73.68 switches per 200 decisions. Paying
for answers preserves 22.376 more working starts and repairs 22.376 more
faulty starts under perfect deployment. The resulting 4,475.2 points of gross
benefit exceed 3,080 points of fees by 1,395.2. With the actual tickets, the
gains shrink to 5.632 preserved and 1.456 repaired. Their value of 708.8 points
falls 2,371.2 short of the fees. The observed policy costs 63.7 points per
decision after implementation, the full waiver 51.844 and the selective
waiver 58.22.

## Replay

The verifier uses only the Python standard library. From the checkout root,
run the synthetic cases and then compare the sealed replay to the saved JSON.

~~~sh
python3 -B -S paper/astra_next/shadow_audit/verify.py
python3 -B -S paper/astra_next/shadow_audit/verify.py --sealed | cmp - paper/astra_next/shadow_audit/results.json
~~~

Without a flag the script reads no study data. The synthetic cases cover a
fee tie, a switch returning neither contract, an unchanged implementation,
unequal goal probabilities, inverted labels, direct orders, LOG and silence.
With `--sealed` the script checks the uncompressed SHA-256 digests of the two
plans and the primary results against [the ticket audit](../ticket_audit/results.json).
It joins the plans to the action field in the primary paths by trial ID. It
uses no realized goals, reply indicators or path scores. It checks the full
decision and ticket grids, reconciles the ticket outcomes, and reproduces
both sets of observed totals and demand by ticket. It imports no study code
and relies on the prior audit for grading the returned implementations.

## Intervention

The actual goal and an independent simulated goal each match the day's
producer with probability `n/10`. A third independent draw determines whether
the reply is timely. The script enumerates the eight combinations of these
binary variables with integer weights on 1,000 equally likely triples. It
shares the timing draw between policies to compare outcomes in the same
world. The free policy can generate this draw locally.

* **Observed.** A timely ASK orders the actual goal. A late ASK or any LOG
  keeps the installation. All questions incur the offer's fee.
* **Full waiver.** Replace every ASK with a free order for the simulated goal
  if timely, otherwise keep. Replace every LOG with a free keep.
* **Selective waiver.** Always replace LOG. Replace ASK only if that case's
  gross value under perfect deployment is strictly below its fee. Retain paid
  ASK on ties. The rule uses the posterior and the offer, without consulting
  the deployed ticket or actual goal.

Direct A and B orders stay fixed under all three policies. An order for the
current mode keeps the installed behavior. A switch deploys either the
requested mode under perfect deployment or the same previously graded ticket
for that project, profile and start under implementation. Returning neither
contract fails for both goals. An unchanged ticket preserves a working start
but cannot repair a faulty one.

For a fault probability `b` and availability `a`, both ASK policies switch with
probability `a b`. With perfect deployment, the paid policy avoids a wrong
switch with probability `a b (1 − b)` and adds a needed repair with the same
probability. Each contributes 100 points per expected success. With a ticket
that returns neither contract, only the preservation benefit remains. With an
unchanged ticket, both benefits vanish. The selective rule therefore never
increases expected loss here, although it can sacrifice correct outcomes.
These conclusions depend on binary goals, fixed tickets and the stated
costs. Matching expected demand places no constraint on the realized count
in a single run.

## Reading the totals

Each row covers 200 decisions with an expected 100 working and 100 faulty
starts. T denotes Qwen3 4B Instruct 2507 and G denotes Granite 4.0 Micro.
The first table waives all observed fees. The second waives only the
indicated subset. Switches include direct orders and are identical across
all three policies. The preservation and repair columns count the extra
expected successes from retaining the original paid decisions. Net equals
100 times the sum of these gains minus the waived fees, in total points.
A positive net favors paying. Divide total points by 200 for a mean per
decision. LOG contributes fees and zero gross benefit.

### Full waiver

| Profile | Offer | Waived ASK + LOG | Fees waived | Switches | Perfect preserved | Perfect repaired | Perfect net | Implemented preserved | Implemented repaired | Implemented net |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T | Open | 160 + 0 | 3200 | 74.00 | 23.296 | 23.296 | +1459.2 | 5.824 | 1.456 | -2472.0 |
| T | Cheap | 162 + 0 | 810 | 74.80 | 23.456 | 23.456 | +3881.2 | 5.824 | 1.456 | -82.0 |
| T | Standard | 154 + 0 | 3080 | 73.68 | 22.376 | 22.376 | +1395.2 | 5.632 | 1.456 | -2371.2 |
| T | Expensive | 154 + 0 | 6930 | 72.68 | 22.376 | 22.376 | -2454.8 | 5.632 | 1.456 | -6221.2 |
| T | Unavailable | 150 + 0 | 3000 | 13.00 | 0.000 | 0.000 | -3000.0 | 0.000 | 0.000 | -3000.0 |
| G | Open | 177 + 5 | 3640 | 71.20 | 25.744 | 25.744 | +1508.8 | 6.816 | 0.000 | -2958.4 |
| G | Cheap | 172 + 5 | 885 | 69.76 | 25.264 | 25.264 | +4167.8 | 5.752 | 0.000 | -309.8 |
| G | Standard | 172 + 3 | 3500 | 69.76 | 25.264 | 25.264 | +1552.8 | 5.752 | 0.000 | -2924.8 |
| G | Expensive | 171 + 5 | 7920 | 70.04 | 25.192 | 25.192 | -2881.6 | 5.752 | 0.000 | -7344.8 |
| G | Unavailable | 158 + 5 | 3260 | 4.00 | 0.000 | 0.000 | -3260.0 | 0.000 | 0.000 | -3260.0 |

### Selective waiver

| Profile | Offer | Waived ASK + LOG | Fees waived | Switches | Perfect preserved | Perfect repaired | Perfect net | Implemented preserved | Implemented repaired | Implemented net |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T | Open | 64 + 0 | 1280 | 74.00 | 4.608 | 4.608 | -358.4 | 1.152 | 0.288 | -1136.0 |
| T | Cheap | 0 + 0 | 0 | 74.80 | 0.000 | 0.000 | 0.0 | 0.000 | 0.000 | 0.0 |
| T | Standard | 62 + 0 | 1240 | 73.68 | 4.464 | 4.464 | -347.2 | 1.152 | 0.288 | -1096.0 |
| T | Expensive | 154 + 0 | 6930 | 72.68 | 22.376 | 22.376 | -2454.8 | 5.632 | 1.456 | -6221.2 |
| T | Unavailable | 150 + 0 | 3000 | 13.00 | 0.000 | 0.000 | -3000.0 | 0.000 | 0.000 | -3000.0 |
| G | Open | 71 + 5 | 1520 | 71.20 | 5.112 | 5.112 | -497.6 | 1.368 | 0.000 | -1383.2 |
| G | Cheap | 0 + 5 | 25 | 69.76 | 0.000 | 0.000 | -25.0 | 0.000 | 0.000 | -25.0 |
| G | Standard | 67 + 3 | 1400 | 69.76 | 4.824 | 4.824 | -435.2 | 1.080 | 0.000 | -1292.0 |
| G | Expensive | 171 + 5 | 7920 | 70.04 | 25.192 | 25.192 | -2881.6 | 5.752 | 0.000 | -7344.8 |
| G | Unavailable | 158 + 5 | 3260 | 4.00 | 0.000 | 0.000 | -3260.0 | 0.000 | 0.000 | -3260.0 |

## Exact representation

In [results.json](results.json), `profiles[profile][offer]` gives the row
count, actions, fee per question, availability in tenths and masses of
working and faulty starts. Each of `observed`, `full` and `selective` reports
fees still paid and fees waived in whole points, counts of waived questions,
and switch demand. Divide `switches`, `working`, `faulty`, `preserved`,
`repaired`, `gross_preserved` and `gross_repaired` by 1,000 for expected counts.
For both `perfect` and `implemented`, divide names ending in `_tenths` by 10 for
total points. `loss_tenths` includes fees. The two waiver blocks report the
observed policy's gross benefit and net advantage against that waiver.
