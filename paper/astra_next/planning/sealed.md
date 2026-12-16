# Planning with a closed pilot

All rejection rates concern simulated future studies. Each study uses new organizations. See `paper/astra_next/planning/README.md` for the estimand, assumptions and limits.

Each scenario uses 20,000 studies per size. Pairs show preservation followed by repair. All spreads and half-widths are percentage points.

Pilot summary SHA-256 `05eee9adcf34300c5ec408efe11e260be833c684964608b152b19898b49b4a93`.

Ten lineages in nine organizations supplied 2 distinct pairs. The one-project-per-organization SDs are 16.33 / 0.00. Omitting each owner in turn gives SD ranges of 0.00–17.32 / 0.00–0.00. The stressed SDs are 25.00 / 25.00. The two release changes and eight option changes enter the same nuisance pool.

Pilot project averages in percent were 67.60 / 0.00 for raw and 72.50 / 0.00 for masked. The planning effects remain fixed.

**Caution**  At least one constant endpoint. Empirical resampling is disabled.

**Caution**  Sparse support. A few donor organizations may determine the spread.

**Caution**  Omitting one owner more than halves an endpoint SD.

**Caution**  Neither pilot arm repairs a fault. Noninferiority alone has little value.

## Planning point and precision

The planning alternative improves preservation by five points with unchanged repair. The test concerns positive preservation gain. This screen does not require the observed gain to reach five points or a lower bound to exceed five. A screen passes at the first listed size with a lower 95% Wilson limit of at least .80 for simulated joint power. The product column requires both t tests and both bounded products. The strict columns change the repair margin to 2.5 points. A dash indicates no crossing or an unavailable model.

| Scenario | SDs by organization | Correlation | t, J | t + product, J | Strict t, J | Strict t + product, J |
| --- | --- | --- | --- | --- | --- | --- |
| Low spread | 10.00 / 10.00 | -0.50 | 48 | 240 | 144 | 480 |
| Central | 15.00 / 15.00 | -0.50 | 96 | 240 | 288 | 576 |
| Positive correlation | 15.00 / 15.00 | 0.50 | 96 | 240 | 288 | 576 |
| High spread | 25.00 / 25.00 | -0.75 | 288 | 480 | 960 | — |
| Rare losses | 15.00 / 15.00 | -0.11 | 120 | 288 | 384 | 768 |
| Separate flips | 18.77 / 18.77 | -0.95 | 192 | 288 | 480 | 768 |
| Nested flips | 21.65 / 21.65 | -1.00 | 240 | 384 | 768 | — |
| Two layouts, .25 | 11.86 / 11.86 | -0.50 | 72 | 240 | 192 | 480 |
| Two layouts, .80 | 14.23 / 14.23 | -0.50 | 96 | 240 | 288 | 576 |
| Two lineages, .50 | 12.99 / 12.99 | -0.50 | 96 | 240 | 240 | 480 |
| Pilot stress | 25.00 / 25.00 | -0.75 | 288 | 480 | 960 | — |
| Centered pilot | 16.33 / 0.00 | — | — | — | — | — |
| All single-grid scenarios |  |  | — | — | — | — |

Centered pilot omitted. Degenerate endpoint.

J counts independent organizations. Single-grid scenarios use one project and one layout per organization. These screens describe power under listed distributions. Check false positives separately before interpreting any crossing.

| Scenario | J | Joint t | MC 95% | Also estimate ≥5 | t + product | Mean half-width | 90th percentile |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Central | 48 | 0.230 | 0.224–0.236 | 0.230 | 0.000 | 4.36 / 4.36 | 4.40 / 4.40 |
| Central | 96 | 0.818 | 0.813–0.824 | 0.463 | 0.000 | 3.04 / 3.04 | 3.05 / 3.05 |
| Central | 144 | 0.962 | 0.959–0.964 | 0.521 | 0.025 | 2.47 / 2.47 | 2.48 / 2.48 |
| Central | 288 | 1.000 | 0.999–1.000 | 0.524 | 0.971 | 1.74 / 1.74 | 1.74 / 1.74 |
| Central | 384 | 1.000 | 1.000–1.000 | 0.523 | 0.999 | 1.51 / 1.51 | 1.51 / 1.51 |
| Central | 480 | 1.000 | 1.000–1.000 | 0.522 | 1.000 | 1.35 / 1.35 | 1.35 / 1.35 |
| High spread | 48 | 0.003 | 0.002–0.003 | 0.003 | 0.000 | 7.26 / 7.26 | 7.34 / 7.34 |
| High spread | 96 | 0.075 | 0.072–0.079 | 0.075 | 0.000 | 5.07 / 5.07 | 5.09 / 5.09 |
| High spread | 144 | 0.345 | 0.338–0.351 | 0.238 | 0.002 | 4.12 / 4.12 | 4.13 / 4.13 |
| High spread | 288 | 0.865 | 0.860–0.869 | 0.459 | 0.492 | 2.90 / 2.90 | 2.90 / 2.90 |
| High spread | 384 | 0.956 | 0.953–0.959 | 0.500 | 0.764 | 2.51 / 2.51 | 2.51 / 2.51 |
| High spread | 480 | 0.985 | 0.983–0.987 | 0.514 | 0.913 | 2.24 / 2.24 | 2.24 / 2.24 |
| Rare losses | 48 | 0.409 | 0.402–0.415 | 0.288 | 0.000 | 4.28 / 4.29 | 5.47 / 5.47 |
| Rare losses | 96 | 0.694 | 0.688–0.701 | 0.409 | 0.000 | 3.01 / 3.01 | 3.48 / 3.48 |
| Rare losses | 144 | 0.899 | 0.894–0.903 | 0.492 | 0.078 | 2.46 / 2.45 | 2.80 / 2.80 |
| Rare losses | 288 | 0.998 | 0.998–0.999 | 0.482 | 0.934 | 1.74 / 1.73 | 1.90 / 1.90 |
| Rare losses | 384 | 1.000 | 0.999–1.000 | 0.507 | 0.993 | 1.50 / 1.50 | 1.63 / 1.63 |
| Rare losses | 480 | 1.000 | 1.000–1.000 | 0.536 | 1.000 | 1.34 / 1.34 | 1.45 / 1.44 |
| Pilot stress | 48 | 0.002 | 0.001–0.003 | 0.002 | 0.000 | 7.26 / 7.26 | 7.34 / 7.34 |
| Pilot stress | 96 | 0.081 | 0.077–0.085 | 0.081 | 0.000 | 5.07 / 5.07 | 5.09 / 5.09 |
| Pilot stress | 144 | 0.344 | 0.338–0.351 | 0.238 | 0.002 | 4.12 / 4.12 | 4.13 / 4.13 |
| Pilot stress | 288 | 0.858 | 0.854–0.863 | 0.454 | 0.479 | 2.90 / 2.90 | 2.90 / 2.90 |
| Pilot stress | 384 | 0.953 | 0.950–0.956 | 0.502 | 0.759 | 2.51 / 2.51 | 2.51 / 2.51 |
| Pilot stress | 480 | 0.985 | 0.984–0.987 | 0.511 | 0.910 | 2.24 / 2.24 | 2.24 / 2.24 |

## Alternative effects

Each column gives joint t power. Its heading gives the two true changes in points. The last column uses a 2.5-point repair margin. All others use five points.

| Scenario | J | +2 / 0 | +5 / 0 | +8 / 0 | +5 / −2 | +5 / +3 | +3 / −2 | +5 / 0 strict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Central | 48 | 0.035 | 0.230 | 0.509 | 0.067 | 0.508 | 0.015 | 0.067 |
| Central | 144 | 0.327 | 0.962 | 0.982 | 0.641 | 0.980 | 0.375 | 0.512 |
| Central | 384 | 0.744 | 1.000 | 1.000 | 0.977 | 1.000 | 0.954 | 0.898 |
| High spread | 48 | 0.000 | 0.003 | 0.031 | 0.000 | 0.029 | 0.000 | 0.000 |
| High spread | 144 | 0.019 | 0.345 | 0.639 | 0.074 | 0.636 | 0.005 | 0.049 |
| High spread | 384 | 0.340 | 0.956 | 0.978 | 0.616 | 0.978 | 0.305 | 0.455 |
| Rare losses | 48 | 0.170 | 0.409 | 0.573 | 0.165 | 0.571 | 0.065 | 0.165 |
| Rare losses | 144 | 0.387 | 0.899 | 0.950 | 0.595 | 0.948 | 0.383 | 0.493 |
| Rare losses | 384 | 0.701 | 1.000 | 1.000 | 0.956 | 1.000 | 0.908 | 0.889 |
| Pilot stress | 48 | 0.000 | 0.002 | 0.030 | 0.000 | 0.029 | 0.000 | 0.000 |
| Pilot stress | 144 | 0.021 | 0.344 | 0.635 | 0.074 | 0.639 | 0.006 | 0.051 |
| Pilot stress | 384 | 0.339 | 0.953 | 0.978 | 0.613 | 0.975 | 0.301 | 0.455 |

## False positives

At each single boundary the other effect has five points of clearance. The component rate also bounds the joint rate along that face of the location model. The double boundary sets both gaps to zero. Product shows the larger of the two single-boundary joint rates after adding the guard. The nominal level is .025. A displayed zero can reflect rounding. At .025 the Monte Carlo standard error is .0011.

| Scenario | J | P component | P joint | R component | R joint | Both joint | Product |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Central | 48 | 0.028 | 0.004 | 0.028 | 0.003 | 0.000 | 0.000 |
| Central | 96 | 0.026 | 0.014 | 0.026 | 0.016 | 0.000 | 0.000 |
| Central | 144 | 0.027 | 0.023 | 0.027 | 0.022 | 0.000 | 0.000 |
| Central | 288 | 0.026 | 0.026 | 0.025 | 0.025 | 0.000 | 0.000 |
| Central | 384 | 0.024 | 0.024 | 0.024 | 0.024 | 0.000 | 0.001 |
| Central | 480 | 0.025 | 0.025 | 0.024 | 0.024 | 0.000 | 0.001 |
| High spread | 48 | 0.029 | 0.000 | 0.027 | 0.000 | 0.000 | 0.000 |
| High spread | 96 | 0.025 | 0.000 | 0.023 | 0.000 | 0.000 | 0.000 |
| High spread | 144 | 0.025 | 0.001 | 0.027 | 0.001 | 0.000 | 0.000 |
| High spread | 288 | 0.026 | 0.009 | 0.024 | 0.009 | 0.000 | 0.000 |
| High spread | 384 | 0.023 | 0.014 | 0.022 | 0.013 | 0.000 | 0.000 |
| High spread | 480 | 0.026 | 0.022 | 0.022 | 0.018 | 0.000 | 0.001 |
| Rare losses | 48 | 0.034 | 0.020 | 0.034 | 0.019 | 0.001 | 0.000 |
| Rare losses | 96 | 0.072 | 0.056 | 0.074 | 0.057 | 0.004 | 0.000 |
| Rare losses | 144 | 0.042 | 0.038 | 0.043 | 0.039 | 0.002 | 0.000 |
| Rare losses | 288 | 0.046 | 0.046 | 0.045 | 0.045 | 0.002 | 0.000 |
| Rare losses | 384 | 0.042 | 0.042 | 0.042 | 0.042 | 0.001 | 0.001 |
| Rare losses | 480 | 0.037 | 0.037 | 0.035 | 0.035 | 0.001 | 0.002 |
| Pilot stress | 48 | 0.033 | 0.000 | 0.029 | 0.000 | 0.000 | 0.000 |
| Pilot stress | 96 | 0.026 | 0.000 | 0.024 | 0.000 | 0.000 | 0.000 |
| Pilot stress | 144 | 0.028 | 0.001 | 0.026 | 0.001 | 0.000 | 0.000 |
| Pilot stress | 288 | 0.026 | 0.009 | 0.025 | 0.010 | 0.000 | 0.000 |
| Pilot stress | 384 | 0.025 | 0.017 | 0.023 | 0.013 | 0.000 | 0.000 |
| Pilot stress | 480 | 0.028 | 0.024 | 0.023 | 0.019 | 0.000 | 0.001 |

## Dependence among the five raw histories

Each matched context still has one masked call. Conditional on project susceptibility, a separate flip can reverse that choice at each rate. A nested flip acts on all five rates together. Both scenarios have the same marginal switch probability.

| J | Separate joint t | Nested joint t | Separate t + product | Nested t + product |
| --- | --- | --- | --- | --- |
| 48 | 0.032 | 0.008 | 0.000 | 0.000 |
| 96 | 0.469 | 0.235 | 0.000 | 0.000 |
| 144 | 0.779 | 0.574 | 0.000 | 0.000 |
| 288 | 0.989 | 0.948 | 0.840 | 0.671 |
| 384 | 0.999 | 0.990 | 0.979 | 0.911 |
| 480 | 1.000 | 0.998 | 0.998 | 0.979 |

## Equal numbers of edit calls

The central scenario uses independent projects. Repeats use two layouts on the same project. Overlap uses two different lineages under the same owner. Values are joint t power.

| Calls | Independent J | Paired J | Independent | Repeat .25 | Repeat .80 | Overlap .50 |
| --- | --- | --- | --- | --- | --- | --- |
| 1152 | 48 | 24 | 0.230 | 0.180 | 0.064 | 0.096 |
| 2304 | 96 | 48 | 0.818 | 0.643 | 0.373 | 0.494 |
| 3456 | 144 | 72 | 0.962 | 0.895 | 0.679 | 0.794 |
| 6912 | 288 | 144 | 1.000 | 0.999 | 0.976 | 0.993 |
| 9216 | 384 | 192 | 1.000 | 1.000 | 0.997 | 0.999 |

## Resources for one primary model

Each project receives 24 edit calls. Hours assume serial generation including a per-call overhead. The cap scenario assumes every answer reaches 1,152 tokens at 12 tokens per second and a four-second overhead. All durations exclude grading and case construction.

| Projects | Calls | Generated cap | Fast hours | Slow hours | Cap hours | Pilot pace hours |
| --- | --- | --- | --- | --- | --- | --- |
| 24 | 576 | 663,552 | 1.3 | 4.6 | 16.0 | 3.2 |
| 36 | 864 | 995,328 | 2.0 | 7.0 | 24.0 | 4.7 |
| 48 | 1,152 | 1,327,104 | 2.6 | 9.3 | 32.0 | 6.3 |
| 72 | 1,728 | 1,990,656 | 4.0 | 13.9 | 48.0 | 9.5 |
| 96 | 2,304 | 2,654,208 | 5.3 | 18.6 | 64.0 | 12.7 |
| 120 | 2,880 | 3,317,760 | 6.6 | 23.2 | 80.0 | 15.8 |
| 144 | 3,456 | 3,981,312 | 7.9 | 27.8 | 96.0 | 19.0 |
| 192 | 4,608 | 5,308,416 | 10.6 | 37.1 | 128.0 | 25.3 |
| 240 | 5,760 | 6,635,520 | 13.2 | 46.4 | 160.0 | 31.6 |
| 288 | 6,912 | 7,962,624 | 15.8 | 55.7 | 192.0 | 38.0 |
| 384 | 9,216 | 10,616,832 | 21.1 | 74.2 | 256.0 | 50.6 |
| 480 | 11,520 | 13,271,040 | 26.4 | 92.8 | 320.0 | 63.3 |
| 576 | 13,824 | 15,925,248 | 31.7 | 111.4 | 384.0 | 75.9 |
| 768 | 18,432 | 21,233,664 | 42.2 | 148.5 | 512.0 | 101.2 |
| 960 | 23,040 | 26,542,080 | 52.8 | 185.6 | 640.0 | 126.5 |

The next table uses the largest listed independent design within each illustrative window at 29 seconds per edit. Power refers to the five-point target with unchanged repair. Here each pair gives the joint t rate followed by the rate with the product requirement.

| Hours | J | Central | High spread | Rare losses | Pilot stress |
| --- | --- | --- | --- | --- | --- |
| 24 | 120 | 0.919 / 0.000 | 0.254 / 0.000 | 0.824 / 0.004 | 0.257 / 0.000 |
| 72 | 288 | 1.000 / 0.971 | 0.865 / 0.492 | 0.998 / 0.934 | 0.858 / 0.479 |
| 168 | 768 | 1.000 / 1.000 | 1.000 / 0.995 | 1.000 / 1.000 | 1.000 / 0.994 |

Full JSON SHA-256 `d12978a8006f00788e413fcc2c7e0dce03fb5f8aac4589ebedea0dfdf9cb1079`.
