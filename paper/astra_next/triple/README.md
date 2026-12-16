# Three grade records rule out 4,125 owners

Even for a single alternative distribution, **4,125 owners cannot guarantee 80% power**. For that particular alternative against all identically distributed independent nulls, a test at 4,126 works. The latter statement is deliberately limited to one alternative and a smaller null class. See the [owner problem](../power_limits/README.md) for the full question.

All inputs are artificial. One observation is the entire paired grade record from a repository owner. X and Y measure the change from masked to visible history in preservation and repair. The null is the union of two conditions, mean X at most zero or mean Y at most −.05. A valid test rejects with probability at most 1/40 throughout that union. The planning means are (.05,0).

## An obstruction with no asymptotic approximation

Use one complete record for each state. Within a context, read the five raw grades by increasing agreement, followed by masked, confirmation to keep, confirmation to repair. K and R indicate the corresponding behaviors. F satisfies neither. Use equal for contexts 00 and 11, unequal for 01 and 10.

| State | Equal | Unequal | (X,Y) |
|---|---|---|---|
| A | KKKKKRKR | KKKKKRKR | (1,−1) |
| B | RRRRRKKR | RRRRRKKR | (−1,1) |
| C | RRKKKFKR | KKKRRFKR | (.8,.6) |

In C the K weights are 5,6,9 and the R weights are 9,6 in each of four contexts. The masked grade earns zero on both. The [integer check](../power_limits/sharp.py) sends all records through the draft calculator.

Use independent draws with these probabilities in A,B,C order.

    P    = (69, 66, 5)/140
    Q(u) = (.5−.9u, .5−.1u, u)
    R(v) = (.525−.2v, .475−.8v, v)

P has the planning means. Under Q, mean X is zero. Under R, mean Y is −.05. Set u=.03433, v=.03459. Let p,q,r denote the joint probability masses from J draws under P,Q,R respectively. For any randomized rejection rule f, set λ=3.04, μ=2.98. Add and subtract the two weighted null expectations. Since 0≤f≤1,

    E_P f ≤ (λ+μ)/40 + Σ max(0, p − λq − μr)
          = 1 + (λ+μ)/40 − Σ min(p, λq + μr).

The choices of states, probabilities and weights were informed by a numerical search. Validity requires only the inequalities above and correct evaluation at the printed values. Ordering contributes no likelihood information within a cell of counts a and c of A and C. This bound holds for tests that see the full grade record and all auxiliary fields fixed across the three laws.

At J=4,125 the [exact sum](../power_limits/integer.json) puts the displayed upper expression between **.799998799624894406 and .799998799624894407**. All three masses have common denominator 7,000,000 raised to J. The program sums integer numerators on 1,700≤a≤2,380 and 34≤c≤275. Every adjacent division is exact. Ignoring all other cells gives an upper bound. Subtracting the omitted P probability gives a lower bound on the expression. These endpoints enclose the bound itself, not the unknown optimal power.

The [separate computation](verify.py) rounds masses down in units of 10⁻³⁸ in a different rectangle and starts near the center. It also yields a bound below .8. Any smaller test valid against both these nulls could simply ignore extra observations up to 4,125, so the obstruction rules out every smaller sample too.

## Exact threshold in a restricted problem

For 4,126 iid draws, reject only when all observations equal one of the three specified records. Require 94≤c≤201 and L(c)≤a≤H(c). Brackets denote indicators.

    L(c) = ceil((21258 − [c≥113] − [c≥134] − [c≥175] − 9c)/10)
    H(c) = floor((10519 − c)/5) + [c in {150,155,160}] − [c in {127,164}]

We tuned these integer cutoffs numerically. The subsequent inequalities use directed arithmetic. This rule has power at least .800022977195 under P. Its probability of rejection under any iid X null is at most .024999932690 and under any iid Y null at most .024999929038.

**Reduction.** Replace every other record by B for the X null, by A for the Y null. This preserves the corresponding null and iid sampling, and cannot lower rejection. Let t denote the common probability of C. For t≤.015 use Markov's inequality on (3/2) raised to c. The probability of c≥94 is at most (1+.015/2)^4126 divided by (3/2)^94. For t≥.075 use (2/3) raised to c. The probability of c≤201 is at most (1−.075/3)^4126 divided by (2/3)^201. Both bounds are below .001.

**Eliminating the second parameter.** Elsewhere the conditional law of a given c is binomial with 4,126−c trials and probability of A divided by 1−t. For the X null this probability cannot exceed (.5−.9t)/(1−t), decreasing in t. For the Y null it is at least (.525−.2t)/(1−t), increasing in t. At t=.015 these bounds are respectively below L(c)/(4,126−c) and above H(c)/(4,126−c) for each allowed c. Each accepted point mass therefore increases toward the boundary of its null. It suffices to bound Q(t) and R(t).

**Between grid points.** On [l,r] in the remaining interval each non-C probability is affine with absolute slope at most one and value at least 2/5. For every accepted count cell, the second derivative of the log of its mass m(t) is at least −K with K=25×4,126/4 + 201/l². The function log m(t) + Kt²/2 is convex. Interpolation and the arithmetic–geometric mean inequality bound each mass by the linear interpolation of its endpoint masses times exp(K(r−l)²/8). On summing, use the larger of the two endpoint rejection probabilities. Bisect until h=K(r−l)²/8 is below one and division by 1−h gives an upper bound below 1/40. The [certificate](certificate.json) records the number of endpoint evaluations for each side. Its power sum rounds down and all its size sums round up.

The argument establishes sharpness for this P against iid nulls, even if mixtures of such nulls are added. A mixture preserves size. Different alternative distributions and independent owners with different laws require a separate construction.

## Attainable scores and the general result

For each raw response of weight w, its two point contributions are (0,0), (w,0) and (0,10−w). Each masked response contributes (0,0), (−25,0) or (0,−25). Confirmations do not enter the contrast. Adding one such triangle at a time and retaining extreme points gives the convex hull of all sums. This works because a convex combination of partial scores followed by a fixed contribution remains the same mixture after translation. Every retained extreme is a sum of actual choices.

The [separate enumeration](../power_limits/geometry.py) keeps all attainable partial sums. The 3²⁴ contribution strings reduce to [29,459 distinct pairs](../power_limits/geometry.json). Ten are vertices. It sends witnesses for all ten through the draft calculator. Splitting the polygon into triangles from one fixed vertex gives each score a mixture of at most three vertices with the same conditional mean. The verifier checks positive integer weights and both coordinates exactly for every score. The [full upper proof](../owner_limit/README.md) exploits this geometry at 4,126. Its different test covers arbitrary independent owner laws.

From the checkout or review root, run the following offline.

~~~sh
python3 -B -S -m paper.astra_next.power_limits.geometry
python3 -B -S -m paper.astra_next.power_limits.sharp
python3 -I -B -S paper/astra_next/triple/verify.py | cmp - paper/astra_next/triple/certificate.json
~~~
