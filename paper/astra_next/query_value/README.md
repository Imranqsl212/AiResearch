# How much is a question worth when code can fail?

Secondary analysis fixed locally on 15 December 2026 before collecting any implementation orders. This is a policy replay of the [clarification experiment](../clarify/README.md). The selector is explicitly told to assume successful deployment. Its primary score keeps that instruction. Here a controller can account for the quality of delivered code. It cannot see the client's hidden goal.

## A deadline changes the decision

Let b be the probability that the installation is faulty given the display and active history. Use a correct client reply with probability a independent of the goal. A question costs c even on timeout. Failure costs one. The original loss scale is 100 points. In this experiment **silence forces KEEP**. A policy allowed to take its best immediate action on silence has a [different value of asking](../decision/README.md).

A switch ticket may repair a faulty start with probability p and damage a working one with probability d. The same file is evaluated against both mutually exclusive suites. A rejected delivery retains the installation. Hence 0 ≤ p ≤ d ≤ 1. For fixed p and d, the gains over retaining are

    SWITCH     b p − (1−b) d
    ASK        a b p − c

ASK is strictly preferable to both direct actions exactly in the open interval

    c/(a p) < b < (d−c)/(d+(1−a)p).

The inequalities follow by comparing each gain. If a p is zero there is no interval. Otherwise it is nonempty exactly when c < a p d/(p+d). The highest willingness to pay occurs where the two direct decisions tie at b = d/(d+p). Equal maxima favor ASK, followed by KEEP, as in the frozen selector benchmark. On a timeout the opportunity to switch can be lost, which lowers the upper endpoint.

**Example.** Take b = .6, a = .8 and c = .2. A perfect switch gives expected losses of 60, 40 and 32 points for KEEP, SWITCH and ASK. If one in four tickets implements the change and the other three fail both checks, the losses are 60, 85 and 68. Keeping is optimal. This is a worked example. The empirical replay estimates p and d separately.

## Without an estimate of ticket quality

There are three possible ticket outcomes. R implements the alternative, K preserves the original and F fails both. An oracle that knows the ticket outcome still has uncertainty about the client's goal and timing. In state R its best gain over KEEP is v = max(0, 2b−1, ab−c). In K and F its best gain is zero.

Consider a lottery with probability x of a direct switch, y of asking and 1−x−y of retaining. Define z = b(x+ay) and m = (1−b)x + cy. The largest expected regret relative to that oracle over the three states equals

    max(v − z + m, m).

The terms are the regrets for R and F. K costs cy and never exceeds F. Any distribution over the three states gives a weighted average of state regrets, so one of the two extremes attains this maximum. The ticket must be independent of the lottery and the unobserved client.

When v = 0, KEEP attains zero regret. Otherwise one optimal lottery satisfies z = v. Above this line scale both masses down until the regrets tie. This does not increase the larger F regret. Below it move toward an action attaining v in state R. That action has R regret zero. By continuity the regrets tie before or at the endpoint and the larger R regret cannot increase.

On the line put h = v/b. Minimize (1−b)h + [c−a(1−b)]y. For a nonnegative coefficient take x = h, y = 0. Otherwise take y = h/a and x = 0 if h ≤ a. In the remaining case take x = (h−a)/(1−a) and y = (1−h)/(1−a). This includes all boundary cases without dividing by zero. In the example, asking with probability 7/12 and keeping otherwise caps regret at 7/60 of a failure. The best deterministic cap is 1/5.

## One file can be used by many decisions

One implementation ticket applies to multiple histories and offers. Let V, M and Z be the weighted sums of v, m and z over situations sharing a single hidden ticket. The adversary fixes the type once. The regret bound becomes max(V−Z+M, M) for weights summing to one. The previous line argument applies to these sums by mixing with the vector of state R maximizers. Thus it suffices to minimize M subject to Z = V.

The three points (z,m) for a situation are (0,0), (ab,c) and (b,1−b). Their lower convex hull contains a direct segment from KEEP to SWITCH when c ≥ a(1−b). Otherwise it goes through ASK. Skip zero-width segments. Scale segment lengths by the situation weights. Starting at KEEP everywhere, buy horizontal length in order of increasing slope until Z reaches V, taking a fraction of the last segment as necessary. Each situation's later segment has higher slope than its first. A costlier purchase in place of a cheaper available one could be exchanged to reduce cost. This gives a solution in O(n log n) for n situations with positive weights.

Every reported solution has an exact dual certificate. When V = 0 put t = 0. Otherwise t is the last slope purchased. It lies in [0,1] because maximizing z−m separately takes only segments of slope at most one and supplies at least V of total horizontal length. Use R with probability t and F otherwise. The best possible expected regret against this distribution is

    t V + weighted sum of min(0, 1−b−tb, c−tab).

The greedy solution attains this value. Each situation minimizes m−tz by taking every segment with negative adjusted cost and possibly part of a zero-cost segment. This proves optimality against an adversary who does not observe the lottery draw. The implementation checks all three ticket types and this lower bound exactly. Another [implementation and proof](../query_audit/README.md) enumerate the intersections of the regret functions independently. Tests compare both solutions on the five offers, their union and 100 additional weighted finite games.

## Replay on the fixed deliveries

Use all 20 change tickets per profile, two per project. Each offer has 200 decisions with an equal mix of five posterior values for each ticket. The replay compares keeping, the ideal-execution rule, calibration using other owners, minimax per decision, minimax per shared ticket within that offer and the oracle. The oracle only supplies a lower bound on loss. The two minimax rules integrate their lottery probabilities analytically. No additional random draws enter. None of the controllers uses the selector response. We assume exact recovery of the posterior b from the history, so Open and Standard must agree.

The calibrated rule leaves out all repositories of the evaluated owner before calculating either rate. Give each remaining owner the same weight and each switch ticket within that owner the same weight. Estimate p by the fraction of repair tickets and d by the fraction outside the retain class. The rule uses these two numbers unchanged on the omitted owner's tickets. Estimates may be very noisy and their training folds overlap. This is a descriptive exercise on nine selected owners. Actual ticket grades enter the policy only through calibration on other owners or the explicitly labeled oracle. No policy can observe the hidden client before deciding.

After the two clarification waves close, reproduce their scores first. On initial export use the final command with --write. Replays use no write flag.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.query_value.test_rules paper.astra_next.query_audit.test_bound
python3 -B -S paper/astra_next/query_audit/verify.py
python3 -B -S -m paper.astra_next.clarify.score
python3 -B -S -m paper.astra_next.query_value.study
~~~

The report gives probabilities and integrated masses as exact fraction strings. For each offer divide totals by n = 200 for per-decision quantities, or use working and faulty masses of 100 each for conditional rates. Loss includes the fee and is in failure units. The field mean_points converts to points per decision. Owner means weight the nine owners equally. The comparison uses the full guarded joint grade with the frozen fallback. A low regret bound is compatible with high absolute losses. The oracle cannot correct a task either if the available implementation cannot repair it.
