# How much can a receiver recover from a one-letter answer?

A user changes the price of a regression from two to eight. That one character reverses the optimal deployment. Suppose a service receives every common detail of the two prompts, plus the assistant's answer, but cannot see the price. What can the service do?

This post hoc comparison was motivated by the rare reversals on the [priors panel](../priors/PROTOCOL.md). It applies the [same decision rule](../related/handoff.md) used for [opposite confirmations](../mailbox_control/README.md) to unequal costs. Every response was valid. Each comparison holds the naming fixed. This is a calculation on saved replies. We ran no downstream service.

## Four possible inputs

Fit a separate lookup table in each pair with knowledge of the two possible problems, their solutions and **all the recorded answers**. At use time that table receives only its specified input. Give it perfect implementation. Exclude prompts containing the changed byte, timestamps, assignment order, row identifiers and other side information. Each of 240 pairs in a profile has two different, uniquely optimal actions. Half of the pairs are relabelings of the other half.

| Profile | Extra input | Distinguishable pairs /240 | Maximum optimal /480 | Least mean cost | Value retained |
|---|---|---:|---:|---:|---:|
| Either | None | 0 | 240 | .561187 | 0% |
| Qwen3 | Parsed letter | 3 | 243 | .559626 | 1.27% |
| Qwen3 | Complete message | 9 | 249 | .556709 | 3.65% |
| Granite | Parsed letter | 12 | 252 | .555455 | 4.67% |
| Granite | Complete message | 12 | 252 | .555455 | 4.67% |
| Either | The missing byte | 240 | 480 | .438526 | 100% |

Every pair receives equal weight and each member of a pair has probability one half. Mean costs use the loss units printed in the respective questions. Value retained is the reduction in cost from seeing the extra input divided by the reduction possible with the missing byte. The tiny potential gains are **optimistic limits** on these recorded choices. They are distinct from the observed mean costs of .643455 and .653332 on the original action task. Fitting a separate lookup table is a considerable advantage.

A complete answer includes JSON whitespace. Six pairs of Qwen3 responses have identical letters and different formatting. Any difference suffices for the fitted lookup even if the association would never recur. Neither model changed its parsed choice under both namings of any of the 120 contrasts. On renaming, Qwen3 repeated the same letter in 101 of 240 comparisons and Granite in 94. Every such letter was B. These counts describe this panel. They cannot establish a general preference or its origin.

## Price sensitivity and arm proportions

In one pair, let $a$ and $b$ be the absolute gaps between the two expected deployment costs on arms 0 and 1. Weight arm 1 by $t$ and arm 0 by $1-t$. An undistinguished pair must use the same action distribution twice. Always choosing arm 1's optimum incurs excess $(1-t)a$. Choosing arm 0's optimum instead incurs $tb$. A mixture cannot improve on both endpoints. Thus the cost of hiding the arm is

$$
v(t)=\min\{(1-t)a,tb\}.
$$

A distinguishable pair can recover all of $v(t)$ and an identical pair none. At $t=1/2$ with a prior of .2 on a working installation and five matches, a missed repair costs one. Keeping costs .8. Replacing costs .4 at price two and 1.6 at price eight. An informed service averages .6. A service without the price keeps in both cases and pays .8. The difference, .2, is half the smaller gap.

Give every pair the same arm proportion $0<t<1$. The retained share is the sum of $v(t)$ on distinguishable pairs divided by the sum over all pairs. Between consecutive knots $t=a/(a+b)$ both sums are affine. The ratio has derivative with constant sign or is constant. On the two outer intervals it is constant since every term is proportional to $t$ or every term to $1-t$. It therefore suffices to compare the knots. At the excluded endpoints there is no value to divide by.

| Extra input | Qwen3 range | Granite range |
|---|---:|---:|
| Parsed letter | 0.75–1.58% | 3.54–5.05% |
| Complete message | 2.14–4.31% | 3.54–5.05% |

Values are rounded to the nearest .01 percentage point. Within any of the six contrast families the share is at most **10%** for either message and either model. Equality occurs for Qwen3 on the source rule with full messages, and for Granite on prior probability with either input. The pooled share cannot exceed that ceiling even if the mixture and relative weight vary separately by family. The overall ratio is an average of the family ratios weighted by the full value in each family.

The ceiling need not hold if weights vary *within* families. Putting all the mass on a distinct pair permits 100%. A service that can read the original changed parameter can use it directly. The study does not assess its actual ability to compute the decision, future response variation or what a model internally knew.

## Replay

~~~sh
python3 -B -S -m unittest -q paper.astra_next.parameter_value.test_study
python3 -IBS paper/astra_next/parameter_check/check.py --self-test
python3 -B -S -m paper.astra_next.parameter_value
~~~

The last command recomputes [all fractions](results.json) and checks the totals and extrema against an [independent reader](../parameter_check/README.md). The first reader uses the registered assignment generator and its explicit posterior calculation. The second reconstructs costs from the text and enumerates attainable actions. They share the recorded prompts and responses. Neither issues new requests.
