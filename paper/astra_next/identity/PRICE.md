# How much would the tag be worth?

The [two-action counterexample](../identity_audit/README.md#what-passing-implies) passes the directional checks and beats ASK at both fidelities. Would you buy tags for the whole workload on that evidence?

Consider just shared displays with a visible tag. On each fidelity's 116 decisions let c, w and i be counts of correct direct actions, wrong direct actions and invalid responses. All other responses ask. The customer charges 3 points for a perfectly informative answer. A tag costs b per assignment, including when the responder asks afterward. On frozen choices the saving over asking immediately is

$$2c-6w-7i-116b.$$

The tag policy is strictly cheaper at both rates only below the smaller of the two break-even prices. A zero or negative limit leaves no attractive nonnegative price. A single metric cannot stand in for the whole decision table. The content value of the tag under fair reassignment is $4(c-w)/116$. It ignores how many direct choices the buyer could have avoided by asking.

Alternatively, at zero tag fee, the break-even question price on fixed decisions is $(c+9w+10i)/(c+w+i)$ when the denominator is positive. A policy that always asks has the same loss as asking immediately. Neither calculation predicts responses to a prompt advertising a new price. Both assume fixed behavior and the stated costs, including invalids costing ten.

## Sensitivity to the project list

Each project contributes four decisions per fidelity. Take a common set of k project deletions. The smallest fee limit over possible deletions equals the lower of the two limits obtained by removing the k largest project savings *separately* at each rate. The minimum over rates and over deletion sets commutes. Whichever rate gives the smaller value supplies a single witness set for the joint calculation. Divide the remaining savings by 4(29−k). The same criterion can improve after deleting a particular poor project. The sensitivity calculation asks for the worst deletion.

This supplementary calculation was designed before the identity runs, after seeing the written assignments and the [scripted failure](../identity_audit/README.md). It leaves the [original contrasts](PROTOCOL.md) unchanged.

## Scripted policies

| Policy | Break-even tag fee, both rates | Worst after removing one root | Roots beating ASK at both rates |
|---|---:|---:|---:|
| Choose the lower-cost mode with the tag | 2 | 2 | 29/29 |
| Use the tag only for A, else ask | 1 | 1 | 29/29 |
| Make two direct decisions | 1/58 | 0 | 1/29 |
| Ask always | 0 | 0 | 0/29 |
| Copy the tag | −6 | −6 | 0/29 |

In the third row, even a fee of .02 erases the advantage. The second row demonstrates the opposite limitation. A policy can bring value on every project while failing every six-decision set. The [calculator](price.py) enumerates responses on the actual public plans, cross-checks against the independent scorer using only printed questions and delivery strings, and reports both thresholds and the deletion witnesses for complete studies.

~~~sh
python3 -B -S -m paper.astra_next.identity.price
python3 -B -S -m unittest -q paper.astra_next.identity.test_price
~~~

For a completed series add --sealed to the first command. The initial score writer adds --write as well. Replays without --write use saved results.
