# How much of a client order has to survive?

This post hoc sensitivity analysis uses the [80 explicit orders](../mailbox_control/README.md) per profile. No new assistant was run. How much can an extra field change a limit that assumes the receiver sees only the common prompt and the editor’s reply?

Qwen3 gave the same Edit reply on 36 of 40 pairs of opposite orders. Even a perfect implementer with those replies can satisfy at most 44 of the 80. It takes just **six** further successes to tie the actual mode choice and tool. Passing the client letter on one sixth of the tied pairs in expectation suffices. If the implementer can change only the 30 contexts served by the tool, the corresponding fraction is six of 26. Both calculations assume perfect lookup on the previously observed distinct replies.

## A visible extra field

Draw a context uniformly and an order uniformly within it. The order asks to keep the installation or to switch. Treat both recorded replies in every context as fixed. Suppose a receiver can implement either behavior in `u` of `n` contexts and must keep elsewhere. Of those `u`, let `j` be the number of pairs with equal replies. Distinct replies identify the order by lookup. The `n−u` unsupported contexts each allow one success. Each switchable tie also allows one. Thus the starting limit is `n+u−j` of `2n`.

Pass an exact order independently with probability `q` on each switchable tie. Otherwise send a blank. The blank probability is independent of the order. This adds at most `jq` expected successes, attainable by obeying every available letter and choosing either behavior on blanks. To match preservation and repair together, choose the mixture on blanks to split errors between the two start classes.

| Profile | Available actions | Switchable | Switchable ties | Starting limit | Required P / R | Minimum echo rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Both everywhere | 40 | 36 | 44 | 34 / 16 | 1/6 |
| Qwen3 | Same tool | 30 | 26 | 44 | 34 / 16 | 3/13 |
| Granite | Both everywhere | 40 | 40 | 40 | 39 / 6 | 1/8 |
| Granite | Same tool | 30 | 30 | 40 | 39 / 6 | 1/6 |

All four distinct Qwen3 pairs are switchable. The tool cannot change ten other contexts, including both release tasks. Passing the order in every context directly to the tool yields 40 preservations and 30 repairs. The smaller rates above are idealized break-even points on this table. Nothing here estimates performance on future calls.

## A noisy field

Let `B` denote the order and `Z` all extra information observable to the receiver. Charge `I(B;Z | context, Edit reply)` in bits per call. Include any shared randomness in the receiver’s observations. This quantity measures statistical dependence. It does not describe the physical length of a signal. The binary result builds on standard [rate–distortion theory](https://web.stanford.edu/class/ee376a/files/scribes/lecture19.pdf#page=2).

For a switchable tied pair let `a` be the chance of preserving a working installation and `b` the chance of repairing a faulty one. The action switches with probability `(1−a+b)/2`. With binary entropy `h` in bits, define

    F(a,b) = h((1−a+b)/2) − (h(a)+h(b))/2.

The information in the action is a lower bound on the information in the extra field by [data processing](https://web.stanford.edu/class/ee376a/files/scribes/Lecture12.pdf#page=1). Sending the randomized action itself attains the bound. Restrict attention to switchable ties. Their context is independent of the uniformly sampled order. Dropping context from a joint observation of context and action cannot increase information about that order. Thus a single channel at the mean rates is optimal. Distinct replies and unsupported contexts need no additional signal. Together they yield `n−j` preservations and `u−j` repairs when used optimally.

For simultaneous lower bounds `P` and `R`, assume `P ≤ n` and `R ≤ u`. If `P+R ≤ n+u−j`, choose a mixture independent of the order on ties for zero cost. Otherwise `j > 0`. Set

    a = (P−n+j)/j,    b = (R−u+j)/j.
    Minimum cost per call = (j/n) F(a,b).

Here `a+b > 1`. The marginal switch probability is between the conditional probabilities `1−a` and `b`. Since the derivative of entropy decreases, increasing either accuracy increases the cost in this region. Equality at both targets is cheapest. To attain the same sensitivities with occasional exact letters, take `q=a+b−1` and on a blank keep with probability `(a−q)/(1−q)`. At `q=1` no blank occurs. These two signal designs can yield the same performance at different information costs.

For a lower bound on total successes alone, average a channel with the one swapping orders and flipping actions. This retains the total and hiding the random orientation cannot increase information. Let `g` be the excess required over `n+u−j`. For `0 < g ≤ j`, both rates can be `(1+g/j)/2`. This gives

    Minimum cost per call = (j/n) [1 − h((1−g/j)/2)].

Higher totals are impossible. A nonpositive excess requires zero information. A deterministic encoder needs to distinguish at least `ceil(g)` tied pairs for a positive excess. Each such pair costs one bit conditional on context. For the integer targets below this gives `g/n` bits per call. In each case distinguish exactly `g` pairs. On the remaining ties the receiver can mix actions to attain the endpoint targets.

| Profile | Actions | Match total only | Match P and R | Deterministic field |
| --- | --- | ---: | ---: | ---: |
| Qwen3 | Both everywhere | 0.018118 | 0.024407 | 0.150 |
| Qwen3 | Same tool | 0.025196 | 0.027981 | 0.150 |
| Granite | Both everywhere | 0.011301 | 0.038819 | 0.125 |
| Granite | Same tool | 0.015098 | 0.039988 | 0.125 |

All entries are bits per call under the specified distribution. Matching the Granite total requires less than matching Qwen3. Matching Granite’s 39 preservations and six repairs requires more than matching both Qwen3 endpoints. The order of the profiles depends on what the receiver must reproduce.

## What was actually recorded?

The [independent recount](../response_count/README.md) groups each context by exact reply, by input and output token counts and finish flag, and by both together. In the explicit-order table the partitions coincide in every context. Adding those fields cannot improve the lookup ceiling. The constructed signals are hypothetical. The [stochastic-service analysis](../reply_law/README.md) addresses a separate question about fresh replies.

## Offline checks

Run at the repository root with Python 3.11 or newer. The [results](results.json) contain the optimal channels as rational probabilities. Tests read the original pairs, count switchable ties using the [eligible edits](../mechanical/controls.json) and compare the formulas against separate binary channels for every feasible integer target up to five contexts. Dynamic programming uses a grid with denominator twice the number of ties, containing both analytic optima. Costs use joint distributions directly. An independent derivation reproduced all four unrestricted thresholds.

~~~sh
python3 -B -S -m paper.astra_next.client_bit.study
python3 -B -S -m unittest -q paper.astra_next.client_bit.test_loss
python3 -I -B -S paper/astra_next/response_count/recount.py | cmp - paper/astra_next/response_count/result.json
~~~
