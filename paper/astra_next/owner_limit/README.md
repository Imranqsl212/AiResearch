# A sufficient test at 4,126 independent owners

For the [complete-grade problem](../power_limits/README.md), an intersection of two randomized tests achieves **power at least 0.800006612811** at the planning means, with **size at most 0.024999573482** under either null. The owners are independent. Their laws may differ, and the two endpoints within each owner may be arbitrarily dependent. Together with the [three-record impossibility proof at 4,125](../triple/README.md), this establishes an exact minimum of 4,126 for this mathematical problem.

This is an existence proof for a new test. It leaves all draft study decisions unchanged. No model data enter the argument.

* [The test and the size and power proof](#test)
* [Fourier estimates, including the separate bounds near lattice frequencies](fourier.md)
* [Numerical certificate](certificate.json) and [driver](verify.py)

Run from the checkout or review root with Python 3.11+ and the standard library.

    python3 -I -B -S paper/astra_next/owner_limit/verify.py | cmp - paper/astra_next/owner_limit/certificate.json

The four verifier files are `verify.py`, `curves.py`, `kernels.py`, and `enclose.py`. The proof below and the Fourier appendix supply the analytic reductions. The program checks scalar inequalities and encloses the continuous parameter ranges using directed arithmetic and curvature bounds. All finite decimals specifying the test or inequalities are exact.

## Test

Consider the two contrasts X and Y for each owner. Use the ten attainable vertices of their convex hull

    (−1,0), (0,−1), (1,−1), (−1,1),
    (0,1), (.36,.96), (.6,.8), (.8,.6), (.96,.36), (1,0).

To see the hull, a raw grade contributes one of (0,0), (w,0), (0,10−w) in points, with preservation weights 1,4,5,6,9 in each of four contexts. A masked grade contributes (0,0), (−25,0) or (0,−25). Maximizing a linear functional with both coefficients positive uses no masked subtraction and switches raw assignments in order of w, yielding the six points on the second line after division by 100. With both coefficients negative the raw entries can be zero and the masked entries all go on one coordinate. With coefficients of opposite signs each score can simultaneously reach its extremum of the preferred sign. This accounts for every exposed vertex, and axis directions follow by continuity.

Independently randomize each observed score pair to the vertices using any fixed convex decomposition of that pair as its conditional probabilities. This preserves both expected contrasts and independence across owners. Write Z for one coordinate after this reduction. Use the following increasing scores.

| Z | −1 | 0 | .36 | .6 | .8 | .96 | 1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| W | −1 | .0135 | .37330 | .6097436 | .80545585 | .96110 | 1 |

Set n=4126, S=√n and c=11/5. Generate a noise L equal to the sum of an independent uniform on [−1,1] and L₀/c. Here L₀ has symmetric density

    4 cos²(πx/2) / [π² (1−x²)²]

with removable limits at ±1. Its variance is 1. Thus L has variance ν=1/3+1/c². Take fresh independent noise in each component. Reject that component if

    sum W_i + L > n μ + S T.

| Component | μ | T | Alternative θ |
|---|---:|---:|---:|
| X | 0 | 1.960230 | .05 |
| Y | −.05 | 1.958513 | 0 |

Require both rejections. For size it suffices to prove the marginal result at equality of the mean with μ. For a lower mean one may independently replace Z by 1 with a common probability chosen to raise the mean to μ. The rejection probability cannot decrease. For power at higher means, similarly lower each coordinate independently to −1 with a suitable probability. Means can be lowered to the exact planning values. A changed pair has nonpositive sum, and every remaining pair with positive sum is still one of the last six vertices. These are the only support properties needed for power.

## Moments and notation

Use an overbar or “avg” for the average over owners. For a single endpoint, write

    b_i=EW_i,   b=avg b_i,   h=avg (b_i−b)²,
    v_i=Var W_i,   V=avg v_i,   M=nV,   v=V+ν/n,
    D_i=E(1−W_i²),   D=avg D_i,   r=D+h,
    J₁=avg E[W_i(1−W_i²)],   a=avg E(W_i−Z_i).

Then b is μ+a at the null boundary and θ+a at the alternative. Also V=1−b²−r. For interior Z=z in {0,.36,.6,.8,.96}, put w_z=W(z), d_z=1−w_z², α_z=(w_z−z)/d_z, and let p_z be the average probability of z. At the two extremes d_z and the shift are zero. Then

    D=sum p_z d_z,   J₁=sum p_z d_z w_z,   a=sum p_z d_z α_z,
    0≤a≤.01556D,   |b|≤.066,   |b|≤.054 if r≤.20.

For the positive centered direction define K=avg E(W_i−b_i)³ and J=avg [E(W_i−b_i)⁴−3v_i²]. The negative direction replaces K by −K and preserves J. Define

    k(b,D,J₁)=−2b(1−b²)+3bD−J₁.

Expansion gives

    K−k = 2 avg[(b_i−b)²(b_i+2b)] + 3 avg[(b_i−b)D_i].

Consequently for r≤.20, |K−k|≤2.26h+3√(hD) by Cauchy-Schwarz and D_i²≤D_i. For r≤.34 at a null we can use 2.3 in place of 2.26. Also |K|≤.1+4.04r, by bounding the combined term avg E[(3b_i−W_i)(1−W_i²)] by 4D and using 2a≤.04D. Always |K|≤2V.

A useful fourth-cumulant bound is

    −2V≤J≤−2+8(b²+h)+5D.

The lower bound uses E(W_i−b_i)⁴≥v_i². For the upper bound, expand the individual fourth cumulant as

    −2+8b_i²−6b_i⁴+5D_i−3D_i²
       − E[(W_i²−4b_i W_i+12b_i²)(1−W_i²)].

The expectation being subtracted is nonnegative. In particular J≤0 for r≤.20, also implied by the slightly different bound used in the appendix.

## Tail estimates used in the proof

Let φ and Q denote the standard normal density and upper tail. Set

    g(x)=(x²−1)φ(x),   l(x)=(x³−3x)φ(x),
    j(x)=(x⁵−10x³+15x)φ(x).

For x≥1.25 the probability that the centered sum plus L exceeds S√v x is bounded by

    Q(x) + g(x) K/(6 S v^(3/2))
         + l(x) J/(24 n v²) + j(x) K²/(72 n v³)
         + low error + high error.                                  (1)

Here K has the sign appropriate to the direction of the tail. For a coarse bound omit both the J and K² terms, with the corresponding coarse errors. The [appendix](fourier.md) proves the following table.

| Conditions | Low error | High error |
|---|---:|---:|
| r≤.08 | .00000080 | H below |
| r≤.13 | .0000015 | H below |
| r≤.20 | .000003 | .00016 |
| V≥.655, coarse | .000110 | .000175 |
| V≥.505, coarse | .000140 | .000200 |
| V≥.295, coarse | .000240 | .000270 |
| V≥.09, coarse | .000800 | .000650 |

For r≤.13 the high-frequency bound is

    H = H₀(D)+.022h+.00029 p_.96+.006 p_0,
    H₀(D)=.0000071 exp(−180D)+.0000001+max(0,.00175D−.000095).

For V<.09 the centered threshold divided by S is at least 1.958−.01556 S in all cases. Condition on L≤6 for the comparison of thresholds, and bound the remaining noise probability by P(L₀>11). Using the elementary bounded-sum Bernstein inequality with |W_i−b_i|≤2, and integrating an upper bound on the density, gives

    exp(−u²/[2(.09+2u/(3S))]) + 4(121/120)²/(3π² 11³)
      ≤ .022909978179,       u=1.958−.01556 S−6/S.

For completeness, the Bernstein bound follows by expanding the moment generating function of each centered summand, bounding its kth absolute moment by 2^(k−2) v_i for k≥2, and using k!≥2·3^(k−2). The log of the joint moment generating function is at most M t²/[2(1−2t/3)]. Apply Markov's inequality with t=Su/(.09n+2Su/3).

## Size for r≤.20

The continuous nuisance parameters can be reduced to two while paying for changes in h and the less helpful score values. Fit A,B through the two points (w_.6,α_.6) and (w_.8,α_.8), so α=A+B w at those two points. Let

    P=sum p_z d_z(A+B w_z−α_z),  a₀=AD+B J₁,   a=a₀−P.

The two fitted penalties are exactly zero. The other three coefficients of p_z are all positive. Those at 0 and .96 exceed .001937 and .00008636, respectively. The certificate uses their exact values. These penalties are important for controlling concentration near specific lattice frequencies.

At a boundary μ define

    b₀=μ+a₀,   v₀=1−b₀²−D+ν/n,   x₀=(T−S a₀)/√v₀,
    K₀=k(b₀,D,J₁),  J₀=−2+8b₀²+5D,
    F₀=Q(x₀)+g(x₀)K₀/(6S v₀^(3/2))+l(x₀)J₀/(24n v₀²).

Treat F₀ as a function of D and λ, with J₁=Dλ, 0≤λ≤1. The interval checks in [curves.py](curves.py) give 1.955≤x₀≤1.966 and |K₀|≤.26 up to D=.13. Up to D=.20 they give 1.955≤x₀≤1.973 and |K₀|≤.35.

The actual tail argument is x=(T−Sa)/√v. Along the path from h=P=0 to the actual values one has

    ∂x/∂P=S/√v−b x/v≥64,   ∂x/∂h=x/(2v)≥.96.

For the first bound use v≥.795, |b|≤.054, x≤1.961/√.795 and v≤1.001. This also gives monotonicity in P, so x≥x₀ along the path and the second bound follows. Put z=.96h+64P.

If z≥.02 use (1) at x₀+.02. There l is positive, J≤0, and j is negative. Using g≤.17, |K|≤.908, v≥.795 and the errors for r≤.20 gives probability at most .024862692169.

If z<.02 use (1) at x'=x₀+z. Again the K² term is nonpositive. The following two bounds refer to the first three terms of (1) at x', before the errors.

| Range | Bound |
|---|---|
| r≤.13 | F₀+.000026D−.022h−.00029 p_.96−.006 p_0 |
| r≤.20 | F₀+.000070D−.035h |

Here are details for both rows. For v≥w and |K₀|≤k take (w,k,xmax) equal to (.865,.26,1.986) or (.795,.35,1.993). On [1.955,xmax] one has g≤.17, |g'|≤.13, 0≤l≤.13, |l'|≤.4. We have

    |v−v₀|≤h+.108P,
    K−K₀≤2P+2.26h+3√(hD),   J−J₀≤.864P+8h.

The K bound uses the derivative of k in b, whose absolute value is at most 2 here. Bound the upward change of the correction terms by

    cP P + ch h + 3c3 √(hD) + cx z,
    c3=.17/(385 w^(3/2)),   c4=.13/(24n w²),
    cv=1.5k c3/w + 4 c4/w,
    cx=.13k/(385 w^(3/2))+.8/(24n w²),
    cP=2c3+.864c4+.108cv,   ch=2.26c3+8c4+cv.

These are derivative bounds for the changes of K,J, the denominator v, and the functions of x, using 6S>385 and |J₀|≤2. The normal tail decreases by at least φ(xmax)z. With q=φ(xmax)−cx, retaining a credit Hh for h leaves a cost

    (3c3)² D / [4(.96q−ch−H)]

by completing a square. For H=.022 or .035 the coefficient is below .000026 or .000070, respectively. The credit (64q−cP)P pays for the specified p_0 and p_.96 terms in the first row. These checks are in the function near_size.

**Continuous verification.** For r≤.13 add H₀(D) and the low error to the first row, canceling the remaining high-error terms. For D≤.055, h<.02/.96 implies r<.08 and we use .00000080. For larger D we use .0000015. When .13<r≤.20, use the second row and add .000163. If D≤.125, also use h≥.005.

The program checks D in steps of .001 and λ in steps of .5, including all interval endpoints. To bound what happens between nodes it verifies the second derivative lower bounds F₀,DD≥−.25 and F₀,λλ≥−.000001 by interval differentiation on every .001 strip of D with all λ in [0,1]. H₀ is convex, and the other added terms are affine or constant within each range. A second derivative lower bound −C puts a function no more than C times the squared interval width divided by eight above its chord. Applying this successively in the two coordinates adds at most .0000000625 to the greatest node value. The maximum upper bound with this cost included is **.024999573482**. The grid calculation is deterministic and covers both dimensions continuously.

## Size for r≥.20

From a≤.01556D and −b²≤−μ²+.002r one has

    x ≥ f(r)+.95h,
    f(r)=(T−.01556 S r)/√(1−μ²+ν/n−.998r).

The derivative is positive from .20 onward wherever needed. At r=.20, .34, .49 and .70, f exceeds 1.9674, 1.993, 2.056 and 2.28 respectively for both endpoints.

On [.20,.34], V≥.655. For h≥.03 use x≥1.9959. For h<.03 use

    K≤.1+2.3h+1.75√h.

Indeed −2b(1−b²)+3bD≤.1 for b≥−.05, J₁≥0 and 3√D≤1.75. In the coarse bound, write k=.17/(385·.655^(3/2)). Since the density is above .053 from 1.9674 to 1.9674+.95·.03, completing a square gives at most

    Q(1.9674)+.1k+(1.75k)²/[4(.053·.95−2.3k)]+.000285.

For the h≥.03 case and the three remaining ranges starting at .34, .49 and .70, use the coarse table with V floors .655, .505, .295 and .09, respectively. These variance floors follow from V=1−b²−r and |b|≤.05 at a null, with V<.09 already treated. Use |K|≤2V and g≤.18, giving a correction at most .18/(3√(nV)). The largest of the five resulting upper bounds is .024947821307.

## Power at the planning alternative

In this section primes indicate actual population quantities. A profile without primes will be a lower amount of each interior score's probability.

**Six profiles.** For each of the six positive-sum vertices (x,y) put mass .05/(x+y) on that vertex and count only its contributions to the interior scores. There are six resulting joint profiles. The actual marginal interior probabilities dominate the corresponding quantities in some convex combination of those profiles. To prove this, let p(x,y) denote the average probability at a positive-sum vertex, and H the sum of p(x,y)(x+y) over those six. Then H≥.05, since the omitted records have nonpositive sum. Use convex weights p(x,y)(x+y)/H. The resulting mass at each vertex is .05 p(x,y)/H≤p(x,y), proving the claim.

For a component take D, E=Sa, J₁, p_.96 and p_0 from such a convex combination. Define

    b=θ+E/S,   v=1−b²−D+ν/n,   x=(.05S+E−T)/√v,
    K*=−k(b,D,J₁)=2b(1−b²)+J₁−3bD.

Then 0≤D≤.05, 0≤E≤.044, 0≤J₁≤.015, 0≤K*≤.123, .947≤v≤1.001 and 1.25≤x≤1.334. Define

    B = Q(x)+g(x)K*/(6S v^(3/2))−l(x)/(12n·.915)
        +H₀(D)+.00029 p_.96+.006 p_0+.000008D+.0000013.

We show that B bounds the actual failure probability. This is an upper tail in the negative direction, using symmetry and continuity of the added noise. Put u=D'−D+h≥0. Since a'≥a, b'≥b≥0, the argument x' satisfies

    x'≥x√(v/(v−u))≥x+.6u.

For r'=D'+h≤.08 use (1) at y=x+.6u≤1.382. The fourth-cumulant term is at most −l(x)/(12n·.915), since −J≤2V and −l is positive decreasing on this interval. The positive part of j is at most j(1.25). Using |K|/V≤(.1+4.04·.08)/.915, the squared-skewness term plus the low error is below .0000013.

The high error is at most H₀(D)+.00029 p_.96+.006 p_0+.022u. The exponential in H₀ decreases, the maximum term rises by at most .00175(D'−D), and the additional two score charges total at most .0061(D'−D). Also

    0≤v−v'≤1.002u,
    K' negative direction ≤ K*+4u+3√(uD).

For the latter use J₁'−J₁≤D'−D, b'−b≤.01556(D'−D), the bound on |K−k| and √(hD')≤√(uD)+u/2. With w=.915 and c3=.15/(385 w^(3/2)), the increase in the third-cumulant term is bounded by

    [4c3 + c3·.123·1.5·1.002/w + .4·.6·.123/(385 w^(3/2))]u
      + 3c3√(uD).

This uses 0≤g≤.15 and |g'|≤.4 over [1.25,1.382]. The normal tail decreases by at least .15·.6u. After the linear costs and the .022u high-error charge, completing a square bounds the residual by .000008D, as checked in power_errors.

For r'>.08 and V≥.505, x'≥x+.018, so the decrease of Q is at least .15·.018. This exceeds .18/(3√(.505n))+.00034. For .09≤V<.505 one has x'>1.75 and the coarse bound is below Q(1.334). The V<.09 case is also below Q(1.334). This proves the bound B in every case.

**Why checking six points suffices.** In one component, every line between two distinct profiles has slope q=ΔE/ΔD between .62 and 1.04 and |ΔJ₁/ΔD|≤1. These inequalities are checked on all pairs. Along any such direction use D as line coordinate. Let w=−v'=1+2bq/S, here using a prime for differentiation only. The second derivative of Q(x) is

    φ(x) [xq²/v + qw(x²−1)/v^(3/2) + x(x²−3)w²/(4v²)
                  − x(q/S)²/v].

It exceeds .025 on the whole box of values and slopes just specified. The sum of the third and fourth correction terms in B has second derivative greater than −.025 there. These checks use outward interval arithmetic in alt_jet. The remaining terms are convex or affine. Thus the sum of both components' bounds is convex in the direction of every pairwise difference of joint profiles. For any convex combination, fix all but two positive weights and vary those two while holding their sum fixed. Moving to one of the two endpoints cannot decrease the sum of bounds. Repeating eliminates all but one positive weight.

The six bounds on the sum of failure probabilities, in the vertex order from (0,1) to (1,0), are

    .197173424446   .199957579551   .199987538803
    .199993387189   .199975193333   .197200848196

The union bound gives joint power of at least **.800006612811**. This proof uses no assumption about the dependence of the two endpoints within an owner.

## Arithmetic

The interval library represents endpoints by integers in units of 10⁻²² and rounds each operation outwards. Decimal input literals are converted through their decimal strings. It bounds π with Machin's identity and alternating arctangent series, exponentials by Taylor enclosures and repeated squaring, and square roots by integer square roots. Normal tails, densities, sine and cosine use bounded power series. The Jet class carries the function value and two derivatives through the same interval operations, applying the product and chain rules. Essential assertions are explicit, so the checks remain active with Python optimization enabled. Decimal bounds in the output round outwards to twelve places.
