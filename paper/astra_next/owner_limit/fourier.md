# Fourier estimates for the 4,126 construction

This appendix proves the error bounds used in the [main proof](README.md). Write S=√n, M=nV, σ²=M+ν=nv. The centered summands U_i are W_i−b_i or their negatives. The third cumulant K has the sign of the selected direction. In both directions J is the average fourth cumulant. All sums of probabilities below refer to unconditional laws of the independent owners.

## Characteristic functions

The autocorrelation of the unit-norm function √(2/π) cos t on [−π/2,π/2], zero outside, is

    C(t)=(1−|t|/π)cos t + sin(|t|)/π    for |t|≤π,
    C(t)=0                                  otherwise.

The squared modulus of its unitary inverse Fourier transform is 4 cos²(πx/2)/(π²(1−x²)²). Hence this density has characteristic function C. Differentiating at zero gives variance 1, also evident from the squared norm of the derivative of the cosine function on its support. Consequently the test noise L has characteristic function

    H(t)=(sin t/t) C(t/c),   c=11/5.

Let F be the characteristic function of the sum of the U_i. A comparison characteristic function G corresponding to a signed density of mass one gives a tail error bounded by

    integral from 0 to infinity of |HF−G|/(πt) dt.                     (2)

This follows by Fourier inversion for the density difference integrated over a finite interval, then sending the lower endpoint to minus infinity. The quotient by t is integrable in the comparisons below, so the oscillatory contribution at the moving endpoint tends to zero. The estimates split (2) at t=1/4. The “low error” includes the comparison function's tail above 1/4. The “high error” is the integral of |HF|/(πt) from 1/4 to cπ.

For two different support values u,w of W, put d=|u−w|/2. Write p_i(u) for the probability of u at owner i and write avg for the average over owners. Squaring each characteristic factor and using 1−z≤exp(−z) gives

    |F(t)| ≤ exp[−2n sum_{u<w} avg(p_i(u)p_i(w)) sin²(dt)].            (3)

Also V=4 sum avg(p_i(u)p_i(w)) d². For 0≤t≤π, decreasing sinc on [0,π] implies |F(t)|≤exp(−M sin²(t)/2).

## Low frequencies

In the coarse bound take

    G₂(t)=exp(−σ²t²/2)(1−i nK t³/6).

For the more precise bound take

    G₄(t)=exp(−σ²t²/2)(1−i nK t³/6+nJ t⁴/24−n²K² t⁶/72).

Differentiating the normal density verifies that the associated upper tail at σx is Q(x)+g(x)K/(6S v^(3/2)) for G₂, with the two further terms l(x)J/(24 n v²) and j(x)K²/(72 n v³) for G₄. This is just an identity for a signed density.

For 0≤t≤1/4 the following bounds hold.

    |F(t)|≤exp(−.48 M t²),
    |H(t)−exp(−νt²/2)|≤.016 t³.

For the first use sin(1/4)/(1/4)>√.96 in (3). For the second, both sinc t and exp(−t²/6) are between 1−t²/6 and that quantity plus t⁴/72. For u=t/c, cos u and exp(−u²/2) are between 1−u²/2 and that quantity plus u⁴/8, and 0≤sin u−u cos u≤u³/3. Add the two approximation errors for the product. Thus replacing H by the corresponding Gaussian function costs at most .016 t³ exp(−.48 M t²) in the numerator of (2).

Write z_i=E exp(itU_i)−1. Then |z_i|≤v_i t²/2 since the variables are centered. Take log F to be the sum of the individual log(1+z_i) series continued from zero. The following two remainders are useful, with K₅ the average fifth cumulant.

    log F=−M t²/2−i nK t³/6+nJ t⁴/24+R₅,
    |R₅|≤M t⁵/4,

    log F=−M t²/2−i nK t³/6+nJ t⁴/24+i nK₅ t⁵/120+R₆,
    |R₆|≤.22 M t⁶.

To verify the first, use |U_i|≤2 and v_i≤1. Truncating z_i at order four costs at most v_i t⁵/15. In −z_i²/2 the substitution of the quadratic term for z_i costs at most v_i t⁵/6, since the omitted terms of z_i have modulus at most v_i t³/3. The log terms starting with the cube cost at most |z_i|³/[3(1−|z_i|)]≤v_i t⁵/93. The three coefficients sum to less than 1/4.

For the second, the corresponding coefficient of v_i t⁶ from truncating z_i is at most 16/720. In its square use the order-three approximation with remainder bounded by 4v_i t⁴/24. After dividing by two, the square's error plus the discarded cubic-term square costs at most

    (4/24)(1+1/12)/2 + 4/72

in the same units. The log terms starting at degree three in z_i cost at most 1/23 in those units. The sum is below .22.

Let m≥|K|/V and k≥|J|/V. Always m=2 and k=4 work. In fact J≤(4−3V)V by the fourth moment bound E U_i⁴≤4v_i and Jensen, while J≥−2V. Thus k=2 works for V≥2/3.

For the precise bound we use V≥.795, |b|≤.054 and r≤.20. Here J≤0. For example, expanding the fourth centered moment gives

    E(W_i−b_i)⁴ = E W_i⁴ + 2b_i² + 4b_i E[W_i(1−W_i²)]
                    −6b_i² D_i −3b_i⁴
                 ≤ 1+4(1−v_i).

Thus J≤5−4V−3V²<0. To bound the fifth cumulant, the fifth centered moment for the positive direction is −4b_i+4b_i⁵ plus terms of total absolute value at most 32D_i. Indeed, writing L_j=E[W_i^j(1−W_i²)] for this owner, those terms are

    −L₁−L₃+5b_i(D_i+L₂)−10b_i² L₁+10b_i³ D_i.

Also |avg v_i E U_i³|≤|K|+2(1−V). Since K₅=avg[E U_i⁵−10v_i E U_i³] and avg |b_i|⁵≤avg b_i²≤1−V, a valid m₅≥|K₅|/V is

    [.216+4(1−V)+32r+10(.1+4.04r+2(1−V))]/V.

In the precise estimates use m=(.1+4.04r)/V. The certificate substitutes upper bounds on r and lower bounds on V.

### Integrating the bounds

Define I_j as the integral from zero to infinity of y^j exp(−.48 y²) dy. In particular I₀=√(π/.48)/2, I₁=1/(2·.48) and I_j=(j−1)I_{j−2}/(2·.48).

For G₂, replace log F by the quadratic and cubic terms. Both real parts are at most −.48 M t², so integrating along the line segment between the two exponents bounds the difference of their exponentials by the difference in exponents times exp(−.48 M t²). For the cubic phase, the linear approximation to its exponential has error bounded by half the squared phase. Altogether the bound on |HF−G₂| is

    exp(−.48 M t²)[.016 t³+kM t⁴/24+M t⁵/4]
      +exp(−M t²/2) m²M² t⁶/72.

After division by πt, extending the integrals to infinity gives

    [k I₃/24+(I₄/4+.016 I₂)/√M + m²/9] /(πM).

For G₄, keep the quartic term of the log as well. The real part bound still holds since J≤0. Replacing log F costs at most

    exp(−.48 M t²) [m₅ M t⁵/120+.22 M t⁶].

For the remaining exponential write a=nJ t⁴/24≤0 and b'=−nK t³/6. The absolute error in exp(a+i b') relative to 1+a+i b'−b'²/2 is bounded by

    a²/2 + |a b'| + |b'|³/6.

This follows by expanding exp(a) through the first order, using |exp(i b')−1|≤|b'| for the linear cross term, and expanding the pure phase through the second order. Consequently the integral contribution below 1/4, again bounded by extending error integrals to infinity, is at most

    [(m₅ I₄/120+.016 I₂+mk I₆/144+m³ I₈/1296)/√M
        +(.22 I₅+k² I₇/1152)/M] / (πM).

For the comparison functions above 1/4, set u=M/32. Using 1/t≤16t and t²≤4t³ there, their contribution is bounded by

    exp(−u) [16+8(1+u)/3+extra]/(πM),

where extra=0 for G₂ and extra=k(1+u)/12+m²(u²+2u+2)/18 for G₄. These bounds decrease with M. This completes the low-error calculation.

## High frequencies by averaging pair distances

By convexity of the exponential, (3) yields

    |F(t)| ≤ sum_{u<w} λ_{uw} exp[−M sin²(dt)/(2d²)],
    λ_{uw}=4d² avg(p_i(u)p_i(w))/V.

These weights sum to one. We bound the integral against |H|/(πt) on [1/4,cπ]. For a fixed distance d consider intervals of radius R≤1/4 about τ_j=jπ/d. At most j=1,2 need consideration. Outside them, |sin(dt)|/d≥sin R by the distance to the nearest multiple of π and decreasing sinc. The integral outside is at most

    1.1 exp(−M sin²(R)/2),

since the integral of 1/(πt) on the whole range is log(4cπ)/π<1.1. Within an interval,

    exp[−M sin²(dt)/(2d²)] ≤ exp[−A(t−τ_j)²/2],
    A=M(sin R/R)².

The integral of the right side on the entire real line is √(2π/A), and its integral with the factor |t−τ_j| is 2/A.

The weight function is

    w(t)=C(t/c)|sin t|/(πt²).

The following caps extend to cπ from the starting points shown.

| Starting point | Cap |
|---|---:|
| π−.25 | .00445 |
| π−.20 | .0034 |
| 2π−.25 | .000018 |

They are checked in high_grid on intervals of length .005. Both C(t/c) and 1/t² are decreasing there, and the increase in |sin t| from its value at the left endpoint is at most .005. These three caps only concern the positive t range needed here.

For the uniform bounds, use the first two caps as appropriate on the first interval and the last cap on the second. For variance floors .795, .655, .505, .295, .09 use respective radii .125, .15, .16, .20, .25. Adding the outside integral proves the high errors of .00016, .000175, .00020, .00027 and .00065.

## Sharper high errors when r≤.13

Now V≥.865 and |b|≤.054. For the rest of this appendix put

    G=sum_{z in {.36,.6,.8}} p_z d_z,     p_g=p_.36+p_.6+p_.8,
    p=p_g+p_.96+p_0,                    D=G+d_.96 p_.96+d_0 p_0.

Here p_i(w_z) is an individual owner's probability at the transformed score, while p_z denotes the average probability at the corresponding original score. The following estimate will be shown in all cases.

    High error ≤ .0000071 exp(−180D)+.0000001+max(0,.00175D−.000095)
                     +.022h+.00029 p_.96+.006 p_0.                    (4)

### When many scores are interior, or when the means vary substantially

Use the pair-distance bound above with R=.09. The integral for an individual distance is at most

* .000145 for distances between −1 and any of w_.36,w_.6,w_.8,
* .000044 for the distance between −1 and w_.96,
* .000009 for all other distances.

For the first group use the weight caps .0034 and .000018. For d=1 and d=(1+w_.96)/2 use |sin t|≤|τ_j−jπ|+|t−τ_j| in each interval, giving a bound

    C((τ_j−R)/c) [|τ_j−jπ|√(2π/A)+2/A] / [π(τ_j−R)²].

All remaining distances are at most .507. Their first interval already lies above 2π−.25 if present and their second is absent. The certificate adds the outside bound in each case.

For any group of interior scores, let p_{ig} be the total probability of that group for owner i, and p_g its average. Since p_i(−1)≤(1−b_i)/2,

    avg p_i(−1)p_{ig} ≤ [(1−b)p_g+√(h p_g)]/2.

Applying this to the first two distance classes with 2d bounded by 1.806 and 1.962, the weighted high error is at most

    .000009+.000271 p_g+.000083 p_.96
        +.00026√(h p_g)+.00008√(h p_.96).                             (5)

For p≥.31 use .022h from (4) to pay for the square-root terms, at an additional cost at most (.00026²+.00008²)/(4·.022)<.000001. After subtracting the two score charges from (4), the residual is at most

    .000010+.000478 p_g−.000207 p.

Since D≥.35 p_g+.076(p−p_g), this is at most .00175D−.000095. For p≤.31 and h≥.003, use .004h for the square roots at a cost at most .31(.00026²+.00008²)/(4·.004). The remaining .018h and max(0,.00175D−.000095) pay for the constant, this cost, and .000271 p_g. To check that last inequality use p_g≤D/.35. The worst difference is at D=.000095/.00175.

### When p≤.31 and h≤.003

The pair distances 1 and the distances to the middle three scores suppress different parts of the integral. Keeping them together in (3) gives the necessary gain. Write

    B=2 avg p_i(−1)p_i(1).

The following bound holds, where p_i denotes the total interior probability for owner i.

    B≥(1−b²−h)/2−(1+|b|)p−√(hp)
      ≥.498−1.1p−7h ≥ .135.

For the first inequality use 2p_i(±1)=1±b_i−sum_z p_i(w_z)(1±w_z), multiply the two expressions, and discard the nonnegative product of the two sums. For the second use √(hp)≤.045p+h/(4·.045).

Thus |F(t)|≤exp(−nB sin²t). Near π, with |t−π|≤.09, we have additional attenuation from (3). For z in {.36,.6,.8} and either sign endpoint, 2 sin²(dt)≥.28d_z. One can check the lower angle (1−w_z)π/2−.09(1+w_z)/2 in all three cases. Here d denotes the pair distance and d_z=1−w_z². Also, for each owner,

    p_i(−1)+p_i(1) ≥ [w_.36−b_i−(w_.36−w_0)p_i(w_0)]/(1+w_.36)
                      ≥.23−.73|b_i−b|−.27 p_i(w_0).

The first inequality follows by lower bounding the contribution of the interior scores to b_i. Multiply by the sum over the middle three states of p_i(w_z)d_z and average. Its second moment is at most G. Thus the additional factor in |F| is bounded above by

    exp(−n max(0,.047G−E)),    E=.61h+.076p_0.

Indeed, the extra exponent divided by −n is at least .28(.23G−.73√(hG)−.27 p_0), and completing a square gives the claim.

Use the radii .09 and .25 around π, and .25 around 2π. For |t−jπ|≤R use |sin t|≤|t−jπ| in the weight and |sin t|≥(sin R/R)|t−jπ| in the exponential. After integrating the Gaussian times |t−jπ|, the coefficient multiplying 1/B is at most

    C((jπ−R)/c) (R/sin R)² / [π(jπ−R)² n].

This gives .00000345 for (.09,π), .0000043 for (.25,π), and .0000000145 for (.25,2π). For the annulus starting at radius .09 multiply the second coefficient by exp(−qB), where q=n(sin(.25)/.25)²·.09². Outside these neighborhoods the integral is at most e₀=1.1 exp(−.135n sin²(.25)). In total it is at most

    k exp(−n max(0,.047G−E))/B + W(B) + e₀,
    k=.00000345,   W(B)=[.0000043 exp(−qB)+.0000000145]/B.

If G≥.08, replacing B by .135 and the first exponential by one already yields less than .00175D−.000095. Otherwise let

    b₀=.498−(1.1/.35)G ≥ .246,    Δ=1.1(p_.96+p_0)+7h.

Now B≥b₀−Δ. Replacing B by b₀ in the upper bound costs at most C_B Δ, with

    C_B=k/(.135·.246)+|W'(.135)|.

This follows by subtracting reciprocals for the first term and the mean value theorem for W. Also W(b₀)+e₀≤.0000001.

For the numerator exponential, increasing E from zero costs at most .033E after multiplication by k/b₀. At G=0 the numerator is constant. For G>0 use the chord of the exponential on [0,.047G]. Its slope is at most min(n,1/(.047G)), and the function is constant thereafter. For G≤.02 use n with b₀≥.498−(1.1/.35)·.02, and for G>.02 use 1/(.047·.02) with b₀≥.246. At E=0 we have

    (k/b₀) exp(−.047nG) ≤ .0000071 exp(−180G).

Indeed k/.498<.0000071, and the logarithmic derivative of 1/b₀ is at most (1.1/.35)/.246<.047n−180. Replacing G by D in the last exponential costs at most .0000071·180(.077 p_.96+p_0). Adding this cost, C_B Δ and .033E gives at most .022h+.00029 p_.96+.006 p_0. This finishes (4) and the error proof.

All numerical constants in these integral estimates are checked by [kernels.py](kernels.py) using the outward arithmetic in [enclose.py](enclose.py).
