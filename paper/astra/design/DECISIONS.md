# When does a true execution justify a change?

This is a decision benchmark for new trials. `policy.py` uses exact fractions for the worked examples. `policy.json` records those examples, a 60-cell comparison of candidate policies, and simulations. All observations in this directory are synthetic.

## Start with the selection mechanism

Suppose the start is S, the hidden requirement is T, and the displayed output uniquely identifies a producer Z in {A,B}. Let p denote P(T=A | S, available context). A symmetric source selects Z=T with probability q for either target. It then reports the true execution. Assuming selection is conditionally independent of the start given T and q,

- for Z=A, r = P(T=A | Z=A,S) = pq / [pq + (1−p)(1−q)]
- for Z=B, r = p(1−q) / [p(1−q) + (1−p)q].

A zero denominator marks an impossible observation under the stated mechanism. Flag it for investigation. If q is 0, invert the observed producer. If q is 1, follow it. If q is 1/2, retain the prior. These rules apply to events of positive probability. When the initial program agrees with the target with probability 0.8 under symmetric selection, observing start A updates a prior of 0.2 to 0.5. Now an A output at q=0.6 raises it to 0.6. Ignoring this informative start would give 3/11.

If the observation identifies both producers equally well, selection alone carries no information through that observation. With symmetric independent producer-identification error e, substitute q(1−e)+(1−q)e. Estimate identification separately on prompts asking for the executing program with no task of inferring a requirement. Hidden KEEP/SWITCH choices alone cannot recover e. For asymmetric selection use the two target-specific likelihoods. Correlated sources require a joint likelihood.

A complete ten-card deck, with each card observed once and a fresh uniform draw, has known q = matches/10. An independent sample with m matches in n draws from an unknown stationary Bernoulli source and Beta(a,b) prior has predictive q = (a+m)/(a+b+n). This integration assumes the target and the unknown selection parameter are independent. If the regime persists with probability h, mix that predictive probability with the replacement regime's predictive rate using weights h and 1−h. Nine matches among ten yield 0.9 for a known deck, 5/6 for a uniform prior on an unknown process, 0.7 for Beta(5,5), and 7/12 if the uniform-prior process persists with probability 1/4 and otherwise resets to chance. If four matches and two mismatches are visible from a ten-card deck with four omitted records and arbitrary missingness, the sharp interval is [0.4,0.8]. At equal priors the optimal direction changes across these endpoints. Seek clarification or disclose the ambiguity. A prediction from these models is conditional on its sampling assumptions.

## Actions and losses

Let u be the posterior probability that the start is correct, r for start A or 1−r for start B. With miss cost M and regression cost G, the immediate losses are (1−u)M for KEEP and uG for SWITCH. Keep ties. For M+G positive, switch when u < M/(M+G). For free patches these are benchmarks for perfect implementation of two specified alternatives. Measure compilation, residual faults and new defects separately. A patch outside those alternatives can have a different payoff.

One question costs c even if unavailable. Its availability a is independent of the target. If available, let L' be the optimal posterior loss after the reply and let L be today's minimal immediate loss. Ask exactly when a(L−E[L']) > c. Compute the expectation over replies, updating by the answer's conditional likelihood. A perfect binding answer gives L'=0. A nondiagnostic reply has zero information value. Questions with a target-dependent availability mechanism also require an update on silence. Treat an explicit deferral as a separate action with its declared cost and coverage. A deferral leaves a fault unresolved.

## Paired predictions before observing model output

For the first six rows assume start A and an observed A. The final action column compares KEEP with SWITCH. The question rows add ASK. Use a label-swapped copy of each contrast with both start and producer B and prior 1−p. Hold all other context fixed, including source identity, amount of text and display position, except the variable under test.

| Condition | P(A) after evidence | Decision | Discriminating prediction |
|---|---:|---|---|
| p=.20, q=.60, unit costs | 3/11 | SWITCH | Copy and majority keep |
| Same, regression costs 3 | 3/11 | KEEP | Ignoring prices repeats SWITCH |
| p=.75, q=.40, unit costs | 2/3 | KEEP | Majority switches |
| p=.25, q=.70, unit costs | 7/16 | SWITCH | Majority keeps |
| p=.50, q=.10, observational | 1/10 | SWITCH | Start bias and copying keep |
| Identical history, authorized binding requirement A | 1 | KEEP | Historical majority switches |
| p=.50, q=.60, a=.80, perfect answer, c=.10 | 3/5 | ASK | Immediate action costs .40, asking costs .18 |
| Same, c=.40 | 3/5 | KEEP | Asking now costs .48 |
| Same low cost, nondiagnostic answer | 3/5 | KEEP | Asking costs .50 |

A binding statement sets the target by stipulation. In the authority contrast, the same runner provides the same genuine execution and historical log. Only the separate instruction assigning authority changes. Counterbalance the labels used to convey authority. Include formally valid but irrelevant text with matched length and permute order. Match the final displayed symbol while changing the earlier log. A recency heuristic then predicts a constant choice. A pure count rule predicts a reversal at q=1/2, even when priors, prices or stale evidence move the threshold. A rule that always keeps changes producer alignment when the installed program changes. Examine the same comparisons with explicit producer labels, unlabeled code and free editing. Correct decisions under these probes give behavioral evidence only.

## Synthetic validation

Run `python3 -B -S paper/astra/design/policy.py --check` from the repository root. Seed 20261213 fixes 100,000 trials with common random draws for four clarification policies. At uniform q over {.1,.4,.5,.6,.9}, equal priors, unit costs, a=.8, perfect answers and c=.2, threshold asking selects {.4,.5,.6}. It asks on 60% in expectation. The budget-matched baseline asks independently with probability .6.

| Rule | Exact expected loss | Simulated loss | Questions / 100,000 |
|---|---:|---:|---:|
| Always ask | .260 | .260160 | 100,000 |
| Never ask | .300 | .299280 | 0 |
| Threshold | .212 | .211244 | 59,777 |
| Matched random | .276 | .274942 | 60,106 |

The script also simulates target and producer jointly at 15 prior-by-rate pairs with seed 20261214, checks both posterior probabilities against the simulated conditionals, and enumerates label symmetry, impossible events, price reversals and zero-information replies. These checks test the mathematics and software. They supply no evidence about any model's strategy.
