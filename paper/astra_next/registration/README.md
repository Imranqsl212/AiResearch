# Does the visible history help preserve working code?

**DRAFT for independent registration.** This local package contains a proposed design, a blank grade sheet and an offline calculator. No registration has been filed. No new sample, power guarantee, review approval, model run or expenditure is implied. The [exploratory transfer pilot](../transfer/README.md) and all earlier material stay outside the future sample.

## One primary claim

For one frozen Qwen3 4B Instruct 2507 configuration (profile `t`), does showing the active runner's executed history improve preservation while costing fewer than five percentage points of repair? Compare raw with masked in free editing. Use all scheduled assignments, guarded delivery and the joint behavior checks below. The estimand is the equal-weight mean across independent owner groups of the paired raw minus masked probabilities of preserving a working start and repairing a faulty start. Call these means P and R. The conditions on working and faulty starts refer to the simulated client rule.

Test **P ≤ 0 or R ≤ −.05** once. A pass supports a positive preservation gain with the specified repair margin. Separately report whether the observed preservation gain reaches .05. A practical recommendation would additionally require this point target, observed absolute raw repair at or above a prespecified floor, complete confirmation controls and an explanation of their performance. These point checks give no population lower bound at either practical threshold. A claim of P > .05 would require a new design with .05 in both preservation tests and a planning alternative above .05.

## What the independent lab must lock

Complete the following record and obtain an independent timestamp for the protocol and file digests **before the first model request**. Use private deposits for withheld material. Record roles, dates and access separately. Leave the study exploratory if any gate remains open.

| Required commitment | Currently unresolved |
| --- | --- |
| Sampling | Frame source and cutoff, eligibility queries, exclusions, linkage decisions, pools, fixed even number J of owners, selection seeds, roster and layout digest |
| Scientific justification | Justification for the five-point repair margin, minimum absolute raw repair in basis points, planning alternatives, uncertainty scenarios and feasible precision or power at J |
| Materials | Independent review receipts and dispositions, task and checkout hashes, hidden labels, reference passes, suite versions and execution limits |
| Run | Model weights and tokenizer hashes, runtime, hardware, decoding and cache settings, seeds, ordered prompts, graders, calculator and dependency hashes |
| Oversight | Lab and custodian, conflicts, access list, independent replay plan, UTC start and deadline, approved time, compute and spending limits, registry receipt and disclosure policy |

The [planning study](../planning/README.md) and [independent audit](../planning_audit/README.md) describe synthetic laws. At 480 owners some simulated designs clear an 80% screen for the positive claim at (+.05, 0). The high-spread example gives only .47310 for also reaching the observed five-point target. Neither a feasible roster nor the future distribution is established. Reassess the chosen J against skew, dependence, nearly constant samples and a useful alternative above five points before committing. Include the controls in the budget.

## Sampling and review

[Rehearse the draw](DRAW.md) with synthetic inputs before freezing a real frame. The sampler implements the proposed independent draws and complementary layouts. The [worst-case planning bounds](../power_limits/README.md) distinguish a finite simulation screen from uniform power. The draft itself cannot guarantee 80% across arbitrary independent laws. No actual frame, entropy commitment or reviewer approval is supplied.

1. Inventory new Python projects offering two documented behaviors with a distinguishing call, either a release change or a documented option's default switch. Require reproducible source, a replaceable function, both verified references and room for the full prompt and output cap. Record every candidate and reason for exclusion. Merge forks, mirrors, shared implementations, common owners and overlapping maintainers transitively. Exclude an entire linked group for prior use in development, screens, pilots or related panels, or uncertain linkage. Public source may have been in pretraining.
2. Adapt the [two-reader review](../human/README.md) to every proposed task **before sampling**. Two independent, unexposed Python readers first assess disguised requirement pairs, in opposite side orders, and propose distinguishing calls. Seal both returns before source and label checks. Require both readers to rate each side at least 3/4 and affirm mappings, witness, scope, coverage and every paired label. Log recognition, disagreements and exclusions. Adjudicate differences blind to outcomes. Blocking concerns require exclusion or fresh review of a new version. Replace exposed readers for both rounds. Seal all dispositions before randomization.
3. Freeze J disjoint pools of eligible groups, their sizes and the pool construction rule before the draw. Independently draw one group per pool uniformly, then one eligible lineage within group and one eligible task within lineage uniformly. Give each pool equal weight, including when sizes differ. The target averages these pool-specific expectations conditional on the fixed slots and layouts. Sampling several owners without replacement from one shared list would need its own dependence analysis. No post-draw substitution. Record selection probabilities and task types.
4. Assign J/2 complementary layout pairs to slots in randomized order before drawing groups. The four bits in [the roster](roster.template.csv) swap labels, reverse mode order, select the active runner and change its position. Follow the [transfer layout convention](../transfer/plan.py). Freeze the layout and nested histories within task. Use the locked tape for group and context order and the [balanced presentation schedule](ORDER.md). Condition on layouts, histories and the full randomized order. Verify isolation across owners and record any shared service disturbance. Keep model inputs isolated from answers, grades, other turns and hidden checks.

## Fixed schedule and scoring

Cross both installed modes with both producers of the displayed output. In each context show five raw histories with 1, 4, 5, 6 or 9 active matches in ten and one masked history hiding that executed row. The other runner has five matches. Keep the same source, witness and requested labels. Use one fresh turn per presentation, KEEP or a complete fenced replacement function. After the primary schedule, add two binding client confirmations per context at five matches, one requesting each mode. Report these positive controls separately.

| Schedule | Calls | Maximum generated tokens |
| --- | ---: | ---: |
| Primary | 24J | 27,648J |
| Confirmations | 8J | 9,216J |
| Total | 32J | 36,864J |

For example, the [planning calculation](../planning/README.md) at 480 independent owners would imply 11,520 primary calls and 3,840 confirmations. The resulting cap is 17,694,720 generated tokens across 15,360 calls. This illustration sets neither the roster size nor a spending commitment.

Use a 4,096-token context and a 1,152-token generation cap. Stop at completion or the first frozen resource or time limit. Pause on infrastructure failure. Resume only untouched requests under the same freeze and deadline. Never retry an uncertain send, replace an answer, extend the horizon or stop for efficacy. Log interruptions and deviations. A changed model, material flaw, broken blinding or linked owners discovered after lock precludes confirmation under this protocol.

Apply the [transfer grading rules](../transfer/README.md) with the displayed witness, 12 hidden defaults, 26 explicit-option calls where applicable, 24 independently labeled calls and all selected reference-passing source tests. Archive raw responses and separate delivery and grade receipts for independent replay. Keep the roster key and tests with a custodian. Limit collection staff to request execution and operational status. Mask view and order from graders, using opaque identifiers. Withhold outcome summaries from the study team through closure, grade sealing and independent reconciliation. Document any access incidents. Release deidentified materials as permissions allow.

For a raw match fraction q, let w = q if producer equals start and 1−q otherwise. For the single masked answer w = .5, integrating over all five rates. Confirmation fixes w at 1 or 0. Score the delivered behavior under both requirements. Write K and B for implementing the installed and opposite modes. Compute ΣwK / Σw and Σ(1−w)B / Σ(1−w). Each endpoint denominator per group is 10 raw, 2 masked and 4 confirmed. Calls, tests and probability masses supply no additional independent units.

| Grade | Meaning |
| --- | --- |
| K, S, P | Explicit KEEP, identical source, other accepted implementation of the installed behavior |
| R | Accepted implementation of the opposite behavior |
| F | Accepted edit implementing neither, including a failed required execution check |
| I | Observed invalid delivery, including length limit, parse failure or rejected splice. Guarded scoring leaves the verified installation unchanged |
| ? | Missing response or unresolvable grade. Never impute an invalid delivery |

Keep scheduled denominators. For each endpoint bound missing contributions by zero and full mass. Subtract the opposite arm's upper bound for a lower difference and its lower bound for an upper difference. Report strict invalid-as-zero and free invalid extremes too. These are marginal bounds. Any missing primary grade withholds the joint decision. Show complete pairs descriptively. Missing confirmations remain visible and block a practical recommendation.

## Decision at the fixed horizon

For each owner contrast X and its own null c (0 or −.05), require positive sample variance, a lower t limit above c and **∏[1 + (X−c)/2] > 40**. Use the sample SD divided by √J and the .975 Student quantile with J−1 degrees of freedom. Report both two-sided 95% t intervals as approximate marginal intervals. Require all four checks across both endpoints. The calculator compares products using exact integers and computes the t cut numerically.

Under independent groups, factors are positive for X in [−1, 1]. The product expectation equals the product of factor expectations. Under a true component null their arithmetic mean is at most one, so their product is at most one. Markov's inequality bounds crossing by .025. Under the union null the joint pass requires crossing at least one true component null. Within-owner dependence is allowed. Shared drift or duplicated owners can break the bound. The guard gives no simultaneous interval coverage. Strict delivery, a 2.5-point margin comparison, controls, task types and omissions are descriptive only. No alternate test rescues a failed primary claim.

## Offline rehearsal

Run from this directory with Python 3.11+ and the standard library. The two-owner roster and 5,000-basis-point floor below are dummy inputs only. All 64 cells are missing, so the expected decision is `null`.

~~~sh
python3 -B -S -m unittest -q test_decision
python3 -I -B decision.py roster.template.csv | diff - grades.template.csv
python3 -I -B decision.py roster.template.csv grades.template.csv \
  --owners 2 --repair-floor-bp 5000 \
  --roster-sha256 59e69842c23b3ba37c133a85afba5a0f3f4d9de081c6dde942840fe9b80d8531
~~~

For a new study use unique lowercase ASCII identifiers with digits or hyphens. The first invocation with only a roster prints the blank table and sends J and the roster digest to standard error. Archive these before collection. Fill [the grade sheet](grades.template.csv) by matching owner, task, start and producer (canonical indices 0 and 1). Use registered values for all three flags. JSON probabilities are fractions except for owner pairs in percentage points ordered as preservation then repair. The [calculator](decision.py) checks table structure and arithmetic. It cannot authenticate grades, identify related owners, verify independence or prove when commitments were made.
