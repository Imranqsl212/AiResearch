# What would the same service do on another day?

**The six- and five-order advantages hold on the archived answers. They do not establish a positive mean advantage for a stochastic service.** This note constructs counterexamples on the very same orders. No model was called. The percentages below describe mathematical examples, not estimates of service variability.

[Observed confirmations](../mailbox_control/README.md) · [Exact results](results.json) · [Construction](study.py) · [Checks](test_law.py)

## Two different decision problems

Fix one profile, 40 contexts and two equally weighted client confirmations per context. A context specifies a Python project, installation and displayed producer. Take one One response and one Edit response on each order. The evidence here comprises 160 strings in their named slots, with no timing or external state. These are among the outcomes of a fixed-seed exploratory pilot.

On those strings, any fixed receiver of just the Edit text and context can satisfy at most one order per identical pair and two per distinct pair. With $J$ identical pairs the bound is $80-J$. One with the unambiguous default tool actually satisfies $M$ orders. In 30 contexts the tool can switch. It keeps either way in the other ten. Thus it can never earn fewer than ten successes across all 80 orders.

| Profile | J | Edit lookup maximum | M | Observed gap | Two correct One decisions and identical Edit replies |
|---|---:|---:|---:|---:|---:|
| Qwen3 | 36 | 44 | 50 | 6 | 8 contexts |
| Granite | 40 | 40 | 45 | 5 | 5 contexts |

Now allow the service to vary. The **mean null** says that One with this tool has no greater expected total than the best fixed decoder of one Edit reply and its context. Both policies face the same set of orders. The decoder knows the reply laws but cannot read the order, other replies, metadata or the service's random state. The service may give each distinct prompt its own response distribution. This asks about fresh answers on these prompts only.

If $P,Q$ are the two Edit reply laws in a context, the decoder's best expected count per pair is $\sum_z\max(P(z),Q(z))=1+\mathrm{TV}(P,Q)$. This is the binary testing identity in [Polyanskiy and Wu, §7.3, Theorem 7.7(a)](https://people.lids.mit.edu/yp/homepage/data/itbook-export.pdf#page=147). One observed pair cannot determine these two distributions. All examples below specify a **single** decoder in advance of the repeated draw.

## A concrete counterexample

Change only the contexts in the last column of the table. Draw independently across contexts, but allow the four responses inside a context to depend on each other. Elsewhere reproduce every observed response.

* With probability $1-r$, return the four observed responses. The tool satisfies both orders. The identical Edit string can serve only one.
* With probability $r$, give the wrong One decision on both orders and two fresh, different Edit strings. Both tool decisions fail. A decoder that maps the original string to keeping and the two new strings to their respective orders satisfies both new orders. Distinct strings are possible even with valid files, for example by adding different harmless comments. The decoder can implement the correct reference on recognizing an order.

An alternative outcome reduces the expected comparison by three times its probability. For Qwen3 take $r=1/4$ in the eight contexts. For Granite take $r=1/3$ in the five. These exactly erase the gap.

| Profile | Mean successes of each policy /80 | Chance of the entire observed response vector under this null |
|---|---:|---:|
| Qwen3 | 46 | $(3/4)^8$ = 10.0113% |
| Granite | $125/3$ | $(2/3)^5$ = 13.1687% |

Any deterministic test that rejects on this response vector must reject with at least this probability for the corresponding null law. It therefore cannot have size at most 5% uniformly over this family of laws. The same obstruction applies to claiming that **both** profiles improve on average. Set one profile to its null construction and the other to its observed answers with certainty. This does not require dependence across profiles.

The counterexample allows dependence **within** context. It does not specify how a particular runtime would induce that dependence. The observation vector omits all service-side evidence. A reproducibly deterministic service on exactly these inputs, a justified restriction on response laws or new independent observations would pose a different problem.

## What if every call is independent?

Keep the observed Edit replies deterministic. On the 60 orders in the 30 switchable contexts let each One decision be right independently with probability $p$. The ten remaining pairs always contribute one tool success each. Set $p=(70-J)/60$. The mean tool score then equals the observed Edit maximum. The chance of meeting or exceeding the **observed gap** is

| Profile | Probability of a correct eligible decision | Tail under the constructed law |
|---|---:|---:|
| Qwen3 | $17/30$ | $\Pr[\mathrm{Bin}(60,17/30)\ge 40]$ = 7.4738% |
| Granite | $1/2$ | $\Pr[\mathrm{Bin}(60,1/2)\ge 35]$ = 12.2530% |

Here the statistic is just the total comparison at fixed Edit texts. This prevents interpreting a large positive gap alone as uniformly significant at 5% under a monotone upper-tail test. Unlike the preceding argument it does not rule out tests using more detailed features of this response vector. These are explicit lower bounds on worst-case tail probabilities. We have not estimated the actual probabilities, performed a planned significance test or treated model calls as independent projects.

## Why the exact vector probabilities are sharp

Partition contexts into independent blocks. Within a block allow arbitrary dependence. For block $i$ let $p_i$ be the probability of reproducing the complete observed block, $n_i$ the number of contexts, $M_i$ the observed One plus tool hits, $J_i$ the identical Edit pairs and $u_i$ the unavailable switches. On a match the gap against any fixed decoder is at least $M_i+J_i-2n_i$. On the complement it is at least $u_i-2n_i$. The mean null implies

$$
\sum_i b_i p_i\le 70,\qquad b_i=M_i+J_i-u_i.
$$

Every feasible vector is attainable by using the original responses with probability $p_i$ per block and otherwise making all available One decisions wrong and supplying new Edit strings that separate the orders. One fixed decoder handles both outcomes. Thus maximize $\prod_i p_i$ under the constraint. Pick $t$ such that $\sum_i \min(b_i,t)=70$ and set $p_i=\min(1,t/b_i)$, with $p_i=1$ for $b_i=0$. For any other feasible $q$, we have

$$
\sum_i(q_i/p_i-1)\le \sum_i b_i(q_i-p_i)/t\le 0.
$$

At a capped entry the factor $q_i-p_i$ is nonpositive. The arithmetic–geometric mean inequality proves optimality.

| Independent blocks within each profile | Qwen3 maximum | Granite maximum |
|---|---:|---:|
| One block of 40 contexts | 0.921053 | 0.933333 |
| Nine owners | 0.578571 | 0.607500 |
| Ten projects | 0.501476 | 0.568889 |
| Forty contexts | 0.100113 | 0.131687 |
| Each response independent | 0.001930 | 0.005659 |

The last row needs a separate argument. Each of $M-10$ successful One calls in switchable contexts contributes at least its repeat probability. Each of the $J$ identical Edit pairs reduces the decoder’s maximum by at least the product of its two repeat probabilities. These factors use disjoint sets of calls. Their sum is at most 70 under the null, and the probability of the whole vector is no larger than their product. With $b=M-10+J$ factors the sharp bound is $(70/b)^b$. Set each relevant One probability to $70/b$, make one message in each identical Edit pair vary with the same probability of repetition, and leave all other calls fixed. A new Edit string always distinguishes its order and every changed One decision loses its success. The bound is attained. A small probability of one particular vector does not imply a small upper-tail probability for the observed score.

## Both services at once

This section considers the stronger null that **neither** profile achieves an advantage in expectation. Assume independent contexts and allow dependence across profiles inside each context. Let $p_i$ now be the probability of matching both response vectors in context $i$. The same argument gives two inequalities with the same $p_i$, one for each profile. Simultaneous variation attains both limits.

In the order Qwen3, Granite the counts of contexts with weights $(1,1),(1,2),(2,2),(2,3),(3,2),(3,3)$ are $10,2,16,4,7,1$. Put $x,y,z$ on weights $(3,2),(2,3),(3,3)$ respectively and one on the remaining contexts. Both inequalities bind with

$$
y=(17+\sqrt{673})/48,\qquad x=(2+4y)/7,\qquad z=20(1-y)/3.
$$

The maximum is $x^7 y^4 z$ between .0918641861 and .0918641862. To check optimality, use the positive multipliers $\lambda=(3/x-2/y)/5$ and $\mu=(3/y-2/x)/5$. The sum of weighted coefficients equals $1/p_i$ on each uncapped entry and is at most one elsewhere. The same arithmetic–geometric mean argument applies. The program checks the bounds independently with rational numbers. For positive multipliers let $a_i=\lambda b_{ti}+\mu b_{gi}$ and $c_i=\max(1,a_i)$. Bound $\sum_i c_i p_i$ by $70(\lambda+\mu)+\sum_i(c_i-a_i)$. Divide by 40, take the fortieth power and divide by $\prod_i c_i$. The program obtains the lower bound from a feasible rational vector.

If the 80 profile-specific contexts are all mutually independent, the maximum probability of the **two exact vectors** is their product $27/2048$. A test based on the two gaps alone is different. Give each switchable context gap +1 with probability $2/3$ and gap −2 otherwise, independently. Use two correct One decisions and one common Edit string in the first case, two wrong One decisions and fresh separable Edit strings in the second. Give the unavailable contexts one identical Edit reply per pair and zero gap. The null holds separately in every context. The chance of reaching or exceeding both observed gaps is $\Pr[\mathrm{Bin}(30,1/3)\le 8]^2$, or 8.1805%. This calculation allows dependence between calls inside a context.

## Reproduce

~~~sh
python3 -B -S -m paper.astra_next.reply_law.study
python3 -B -S -m unittest -q paper.astra_next.reply_law.test_law
~~~

The study reconstructs pairs from the sealed records and checks against the earlier lookup bounds. The additional tests compute the two service means over explicit finite response distributions, verify that all decoder decisions are fixed, and enumerate independent success counts by recurrence. All calculations use exact fractions. No restart, sampling or service access is needed.
