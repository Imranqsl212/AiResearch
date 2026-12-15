# How much can an unknown implementation cost the selector?

Analytical supplement, 15 December 2026. This check uses the [five question offers](../clarify/README.md) and a hypothetical controller. It reads no responses, ticket outcomes or client draws. The original selector is asked to assume perfect implementation. These bounds concern a different decision maker who knows the posterior and the offer but lacks a guarantee on the change ticket. They leave the selector endpoint unchanged.

## A deadline matters even when the answer is free

Write b for the probability that the installation is faulty, a for the probability of a reliable answer arriving in time, and c for the fee divided by 100. Wrong behavior costs one. The fee is charged even on timeout. Let a and b lie in [0,1], and c be nonnegative. Silence always retains the installation. With a perfect ticket the value of asking **before the fee**, relative to the better direct decision, is

    W = min(b,1−b) − (1−a)b = min(ab, 1−(2−a)b).

Ask strictly improves on both direct decisions when W > c. For a > 0 this means c/a < b < (1−c)/(2−a). For a = 0 asking cannot improve on retention.

Allowing the best immediate decision after silence instead, as in [the general model](../decision/README.md), gives V = a min(b,1−b). The exact difference is

    V − W = (1−a) max(0,2b−1).

Its upper bound 1−a is attained at b = 1. Here even a free question can cost a full mistake when a = 0. For the Cheap offer at b = .9, the flexible fallback gives V = .08 and recommends paying .05 to ask. Under required retention on silence W = −.08. The question costs 23 points in expectation against 10 for an immediate switch. At b = .1 the very same offer favors asking, 7 against 10. A symmetric uncertainty rule misses this reversal.

## One decision with an unknown ticket

A fixed ticket may repair (R), preserve the old behavior (K), or fail both requirements (F). Both requirements cannot pass together because their required outputs differ on the visible call. The selector chooses before knowing the ticket, hidden goal or timeliness. Its comparator sees the ticket type in advance and faces the same posterior and timeout rule. This measures regret against knowing implementation capacity. It does not give the comparator the client's goal. Repeating the log retains the installation and costs c, so KEEP weakly dominates it.

| Ticket | Gain of KEEP | Gain of SWITCH | Gain of ASK |
|---|---:|---:|---:|
| R | 0 | 2b−1 | ab−c |
| K | 0 | 0 | −c |
| F | 0 | −(1−b) | −c |

Gains are relative to retaining. Use probabilities x for SWITCH, y for ASK and 1−x−y for KEEP, all nonnegative. Let v = max(0,2b−1,ab−c), m = (1−b)x+cy and z = b(x+ay). The regrets in R, K and F are respectively v−z+m, cy and m. The worst expected regret is therefore

    m + max(0, v−z).

The ticket is chosen without seeing any draw from the selector's randomized rule. Nature may also use any distribution over ticket types because the worst expected regret is attained by a pure type.

**Exact solution.** If v = 0 retain. Otherwise an optimum minimizes m on z = v. Above v, scale x and y down together until equality. This cannot increase m. Below v, mix toward any action attaining the R optimum. That action has z ≥ v because m ≥ 0. Until equality R is the worst case, and mixing reduces its strictly positive regret toward zero. On the equality line x = v/b−ay and the slope of m against y is c−a(1−b).

The following table specifies one optimum and a matching lower bound. Use the first applicable row. Cases with v > 0 imply b > 0. The third row has a > 0. The last has a < 1 and v = 2b−1. All probabilities include their endpoints.

| Case | SWITCH probability x | ASK probability y | Adversarial probability t of R |
|---|---:|---:|---:|
| v = 0 | 0 | 0 | 0 |
| c ≥ a(1−b) | v/b | 0 | (1−b)/b |
| v ≤ ab | 0 | v/(ab) | c/(ab) |
| Otherwise | 1−y | (1−v/b)/(1−a) | (1−b−c)/(b(1−a)) |

To check tightness let nature choose R with probability t and F otherwise. The three pure actions have expected regret tv, tv + 1−b−tb, and tv + c−tab. Substitution shows that the smallest equals m for each row of the table. Since mixing cannot do better against this distribution, the bound is sharp. The Cheap offer at b = .9 gives x = 4/9, y = 5/9 and regret 13/180. Asking can enter a protective mixture even where the guaranteed successful ticket would warrant a direct switch.

## Reusing a ticket changes the sharp bound

Each of the 20 change tickets per profile is shared by ten situations per offer. Both producers together give posterior values .1, .4, .5, .6 and .9 twice each. An adversary selecting a ticket type once faces an average of regrets. Letting the type vary by posterior instead gives an average of maxima, a potentially loose upper bound.

| Offer | Perfect-ticket rule under unknown ticket | Mean of separate minimax bounds | Shared-ticket minimax | R weight t |
|---|---:|---:|---:|---:|
| Open | 14 | 137/18 | 31/5 | 1/2 |
| Cheap | 6 | 1277/288 | 31/8 | 5/32 |
| Standard | 14 | 137/18 | 31/5 | 1/2 |
| Expensive | 10 | 40/9 | 10/3 | 2/3 |
| Unavailable | 10 | 40/9 | 10/3 | 2/3 |

Each regret column is in **points per decision** after multiplying by 100. Each offer weights all 200 decisions equally. The first policy optimizes under R and retains on direct ties, then faces the worst ticket. For Standard the shared-ticket rule retains at .1 and .4, asks with probability 1/20 at .5 and otherwise retains there, asks at .6 and switches at .9. Its regret is 6.2 points against either R or F. The two information displays in Open and Standard have equal values here because the controller is assumed able to recover b exactly.

If the objective averages all five offers equally and the ticket is again shared, the minimax regret is **106/25 points per decision**, with t = 1/2. This pooled objective need not optimize each arm separately. These are design bounds on expected regret, with no claim about a particular model's achieved loss or reliable performance on other projects.

## Independent verification

~~~sh
python3 -B -S paper/astra_next/query_audit/verify.py
python3 -B -S -m unittest -q paper.astra_next.query_audit.test_bound
~~~

The verifier enumerates hidden goals and timely replies to build a regret matrix. It then finds the largest lower bound over t in [0,1]. This is a sum of lower envelopes of three lines per row, so endpoints and pairwise intersections suffice. At the optimum it mixes active actions to match the lower bound against the worst ticket. Every certificate checks both the upper and lower bounds with exact rational arithmetic, including the common-ticket calculation. The tests compare the one-row formulas with this independent solver on 1,331 combinations, including degenerate probabilities and zero fees.
