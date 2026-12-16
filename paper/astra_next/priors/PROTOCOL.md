# When should the same Python output lead to a different choice?

This prospective diagnostic has **480 constrained A/B choices per profile**. It uses the ten public Python projects in the [transfer design](../transfer/plan.py). The code here creates no frozen roster, model traffic, responses or empirical results. The design is exploratory. These projects are already in use elsewhere in the study.

## What changes

Each prompt contains two documented behavior descriptions, one installed function from [the pinned cases](../upstream/cases.json), the first separating call and its true output. The installed mode gives no extra information about the request. Both modes are ready to deploy. The runner selects the requested mode with the same probability for either request and otherwise runs the other mode. The runner has no authority to set the contract.

The history shows ten binary match indicators and their total to remove the need to count. D means each of ten cards appears once and today's draw is uniform from the full deck. S means a sample of ten independent draws given a common unknown match rate with prior Beta(k,k). With probability h/4 that rate still applies today. Otherwise the runner resets to chance. The rate and reset are independent of the requirement. Both definitions stay visible throughout.

One digit or rule letter changes within a pair. Code, call, display, history, contract order, schema and decoding options remain fixed. Each pair runs again with all four mode references relabeled. The physical mode named in the prior stays the same. The response schema always lists A then B.

Let S denote the installed mode, Z the displayed producer, G the price of replacing a correct installation and M the price of retaining a defective one. Correct choices cost zero. The table gives physical predictions. All prices default to one, k to one and h to four. For the last three rows the prior shown is for nine matches. With one match, complement that prior and reverse both predictions.

| Contrast | Matches | Prior probability | Change from arm 0 to arm 1 | Optimal reversal |
|---|---|---|---|---|
| Prior | 6 | P(Z requested) | 0.20 → 0.50 under D | Oppose Z → follow Z |
| Regression cost | 4 or 5 | P(S requested) = 0.20 | G from 2 to 8 under D | Change → keep |
| Miss cost | 4 or 5 | P(S requested) = 0.80 | M from 2 to 8 under D | Keep → change |
| Source rule | 9 or 1 | P(Z requested) = 0.20 | D → S with k = 5 | Follow Z → oppose Z |
| Prior concentration | 9 or 1 | P(Z requested) = 0.25 | k from 1 to 5 under S | Follow Z → oppose Z |
| Persistence | 9 or 1 | P(Z requested) = 0.30 | h from 4 to 1 under S | Follow Z → oppose Z |

Z here indexes the constructed case. The prompt states a prior for a named mode without identifying the producer. G exceeds M on both regression arms and M exceeds G on both miss arms. Simply avoiding the larger nominal price cannot give both optimal decisions. A policy based only on the displayed value, observed frequency, last bit, mode position or installation stays fixed within a pair. A fixed letter also fails the renaming check. Success can still arise from shortcuts specific to these parameter combinations. It does not establish an internal calculation, patch ability or generalization to unseen projects.

## Decision rule and independent checks

For m matches the predictive probability q is m/10 under D. Under S it is

    q = (h/4) (m+k)/(10+2k) + (1−h/4)/2.

Mix before conditioning on the display. With pre-display probability p of requesting the producing mode, the two joint weights are p q and (1−p)(1−q). Normalize by their sum to obtain the posterior. At zero sum there is no supported decision. For posterior probability w that the installation works, keep costs (1−w)M and change costs wG. All scheduled comparisons require strict optima. Ties retain both minimizers in the library.

At six matches under D, the prior pair gives posterior probabilities 3/11 and 3/5 for the producer. At nine matches, the source pair gives 9/13 and 7/19, concentration gives 5/8 and 7/16, and persistence gives 15/22 and 3/8. The stale arm uses predictive rate 7/12. The [tests](test_priors.py) independently enumerate targets and next bits, integrate the likelihood of the entire sample with integer beta integrals, and charge the wrong action directly. They also check both displays, starts, endpoint probabilities, ties and empty support. See the [decision appendix](../decision/README.md) for the derivation and for arbitrary omissions, which are outside this panel.

## Allocation and analysis

Each project contributes six contrasts × two physical contexts × two arms × two assignments of the labels. A full crossing of all four contexts would require 960 choices. In the half fraction, each family gets both starts and both producers within every project. The producer equals the start in five projects per family and differs in five. Each project has three families of each kind, hence twelve decisions per start–producer combination. Within a two-count family each project contributes both counts, one per context. Effects of count, family and context cannot be separated by comparing unmatched rows.

The [design](design.py) uses the transfer shuffle with seed 20261215 and a separate design key. Project order and conditions are shared across profiles. Each project has four shuffled blocks of twelve, with both arms, starts, producers and renamings represented once per family in each block. The within-project order depends on profile. An eventual run would require a separate source-bound roster and a fresh stateless request for each row. Keep the full roster, one attempt per assignment, with no quality-based retries or early stopping.

Report each family separately. The main descriptive count is the number of physical contexts with **all four decisions optimal** out of 20 per family. Also report the 40 paired transitions, their signed difference (both optimal minus both wrong, divided by 40), and the 40 comparisons under relabeling. Constant valid decisions and invalid pairs contribute zero to the signed numerator. Bounds allow either action for every invalid decision. Report invalid, optimal, follow, keep and A counts against all 80 choices per family. The all-family summary weights the six families and ten projects equally. Preserve quartets in per-project and leave-one-project-out summaries. There are no confirmatory tests or call-level uncertainty intervals.

Mean conditional loss and regret weight these constructed challenges equally. They do not estimate deployment incidence. Regret is loss above the cheaper action. Bounds charge each invalid choice the lower or higher of its two possible losses. A truncated or malformed answer never earns the optimal-choice credit. Missing, duplicate or out-of-order assignments prevent complete scoring.

## Offline use

From the repository root with Python 3.10 or newer, run the design audit and synthetic tests.

~~~sh
python3 -B -S -m paper.astra_next.priors
python3 -B -S -m unittest paper.astra_next.priors.test_priors -v
~~~

The package exports `plan(profile)` for in-memory trials, `predict(meta)` for exact rational benchmarks and `score(profile, pairs)` for ordered trial–receipt pairs. For future sealed data, validate the roster, model identity, sources and receipts with [record.py](../record.py) before passing the pairs to the scorer. The decoding options cap each reply at 32 generated tokens, or 15,360 per full profile. Prompt byte checks are only a planning bound. The scorer also checks recorded context use when token counts are supplied.

## Local experiment

This implementation is accompanied by a separate local freeze on 15 December 2026, before inspecting the ongoing panel choices. Run both Qwen3 4B Instruct 2507 and Granite 4.0 Micro in the shared single-model queue. Alternate which service goes first in ten shuffled project blocks, with five first blocks per profile. At 2–6 seconds per request, 960 decisions need about 32–96 minutes plus model loading, with up to 30,720 generated tokens in total. No paid calls, alternate endpoints or new requests for uncertain sends. Stop at roster completion or 08:00 UTC on 16 December 2026. Preserve all failures. Report incomplete quartets separately with zero-to-one bounds and do not use the full scorer for a partial series. Run the following only on sealed responses.

~~~sh
python3 -B -S -m paper.astra_next.priors.replay
~~~
