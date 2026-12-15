# Independent finite planning calculations

The [method](README.md) specifies the synthetic laws. Probabilities below are exact sums displayed after rounding. Use --fractions for the integer numerator and denominator of every entry. P and R are changes in percentage points. J counts independent groups except in the deliberate duplication example.

## Rare losses at the null boundary

The repair margin is positive. Both acceptance counts start at one. Each cell lists the largest counts of preservation and repair losses followed by joint rejection probability. The guard requires the two t tests and the two products.

| J | Margin | P | R | t cuts | t probability | Guarded cuts | Guarded probability |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 288 | 5 | 0 | 0 | 20, 45 | 0.04617586431 | 12, 38 | 0.000186880245 |
| 288 | 5 | 5 | -5 | 45, 20 | 0.04617586431 | 38, 12 | 0.000186880245 |
| 288 | 5 | 0 | -5 | 20, 20 | 0.001333619988 | 12, 12 | 1.051434188e-08 |
| 288 | 2.5 | 0 | 0 | 20, 32 | 0.03226307036 | 12, 25 | 3.189857866e-05 |
| 288 | 2.5 | 5 | -2.5 | 45, 20 | 0.04617586431 | 38, 12 | 0.000186880245 |
| 288 | 2.5 | 0 | -2.5 | 20, 20 | 0.001333619988 | 12, 12 | 1.051434188e-08 |
| 480 | 5 | 0 | 0 | 36, 79 | 0.03611043346 | 29, 72 | 0.001405279967 |
| 480 | 5 | 5 | -5 | 79, 36 | 0.03611043346 | 72, 29 | 0.001405279967 |
| 480 | 5 | 0 | -5 | 36, 36 | 0.0007660680829 | 29, 29 | 6.51667628e-07 |
| 480 | 2.5 | 0 | 0 | 36, 57 | 0.03189074876 | 29, 50 | 0.0007360646007 |
| 480 | 2.5 | 5 | -2.5 | 79, 36 | 0.03611043346 | 72, 29 | 0.001405279967 |
| 480 | 2.5 | 0 | -2.5 | 36, 36 | 0.0007660680829 | 29, 29 | 6.51667628e-07 |

## Detecting a benefit and meeting a practical criterion

True repair change is zero. The first three probability columns use a true preservation change of +5. The first uses the two t tests. The second adds both product checks. The third also requires observed P at least five. The next two columns assume a true change of +8. They respectively add the same estimate check and move the preservation null for both its t test and its product up to five. The last column returns to +5 and only tightens the guarded repair margin from five to 2.5.

| Law | J | t | Guarded | Guarded + point | +8, guarded + point | +8, null at five | Strict |
|---|---:|---:|---:|---:|---:|---:|---:|
| Central | 96 | 0.8162755992 | 9.929918532e-07 | 9.929918532e-07 | 0.0006092253337 | 4.020044922e-10 | 1.063337444e-10 |
| Central | 288 | 0.9998056751 | 0.9709372919 | 0.5099133124 | 0.9850909676 | 0.4168936056 | 0.2114576297 |
| Central | 384 | 0.9999969136 | 0.9991135684 | 0.5199098327 | 0.9995163624 | 0.7459958416 | 0.5199098327 |
| Central | 480 | 0.9999999521 | 0.9999793335 | 0.5181893734 | 0.9999852091 | 0.9072107963 | 0.7234991543 |
| Central | 768 | >0.9999999999 | 0.9999999999 | 0.5143909042 | 0.9999999847 | 0.9972864988 | 0.967173176 |
| Central | 960 | >0.9999999999 | >0.9999999999 | 0.5128724541 | 0.9999999998 | 0.9997265836 | 0.9922746279 |
| High spread | 96 | 0.07786732143 | 6.467922145e-08 | 6.467922145e-08 | 5.762005212e-05 | 1.847771958e-10 | 3.63339203e-11 |
| High spread | 288 | 0.8594220136 | 0.4869571118 | 0.2882730118 | 0.7220419279 | 0.07121558341 | 0.02889090367 |
| High spread | 384 | 0.9535732809 | 0.7595659417 | 0.4043152682 | 0.8715879047 | 0.253364063 | 0.1325365429 |
| High spread | 480 | 0.9845286828 | 0.9088485958 | 0.4731013781 | 0.949821166 | 0.4368965402 | 0.2651894201 |
| High spread | 768 | 0.9996523619 | 0.9945729977 | 0.5116782536 | 0.9968962287 | 0.7031100267 | 0.482896842 |
| High spread | 960 | 0.9999770677 | 0.9993060491 | 0.512525487 | 0.9995517223 | 0.8078859343 | 0.5890155237 |
| Rare losses | 96 | 0.6969842919 | 6.027884419e-05 | 6.027884419e-05 | 0.002965773072 | 0 | 0 |
| Rare losses | 288 | 0.9979028755 | 0.9357096701 | 0.4677925588 | 0.9670165842 | 0.392230238 | 0.2519902059 |
| Rare losses | 384 | 0.9998645392 | 0.994355742 | 0.5139911969 | 0.9970550216 | 0.7043207651 | 0.4463068799 |
| Rare losses | 480 | 0.999991125 | 0.9995571305 | 0.5381819413 | 0.9997526767 | 0.8718169028 | 0.654363113 |
| Rare losses | 768 | 0.9999999996 | 0.9999999021 | 0.4920106782 | 0.9999997995 | 0.9893758068 | 0.9342408727 |
| Rare losses | 960 | >0.9999999999 | 0.9999999995 | 0.5271461296 | 0.9999999955 | 0.9978820152 | 0.9745053806 |

## Perfect copies in a shared group

The event is guarded joint rejection under zero expected change on both endpoints. One fair sign per group applies to both ten-point changes. A valid analysis takes the group mean once. The counterexample falsely counts all copies as independent.

| Groups | Copies counted per group | Apparent J | Highest passing negative group count | False positive probability |
|---:|---:|---:|---:|---:|
| 48 | 1 | 48 | 0 | 0 |
| 48 | 10 | 480 | 19 | 0.09670632643 |
| 120 | 1 | 120 | 21 | 1.330891748e-13 |
| 120 | 4 | 480 | 49 | 0.02738989846 |
| 480 | 1 | 480 | 197 | 5.027205009e-05 |

Zero as the highest passing count means no rejection, since a constant sample is ineligible. All other counts begin at one.

## Rare variation at the planning point

Under the concentrated law the probability that at least one group differs from the common outcome is an upper bound on power.

| J | Power ceiling |
|---:|---:|
| 480 | 0.3813651974 |
| 960 | 0.6172909811 |
