# Does the position of ASK matter more than the possibility of an answer?

Local exploratory follow-up specified on 15 December 2026 UTC for collection on 16 December. This uses familiar projects and the same two local models. It tests the behavior of the complete request and service. It is neither a public registration nor an independent project sample.

## Reason for the follow-up

We examined the [clarification panel](../clarify/README.md) first. Under the Standard offer, Qwen3 chose ASK in 0 of 40 decisions with ASK first and 154 of 160 with ASK elsewhere. Granite chose ASK in 25 of 40 and 147 of 160. The [recount](trigger.py) checks that the corresponding positions in the action definitions, final list of names and constrained JSON enum were always the same. Each installed mode and producer within a project received one fixed order reused at all five match rates. The Standard decision stayed constant across those rates in 38 of 40 situations for Qwen3 and 36 of 40 for Granite. This association cannot distinguish order from the particular code, proposal or context that received it. The follow-up question and profile choice were selected after observing that association.

## Intervention

Use ten Python functions, two installed modes, both displayed producers and the posterior history with five agreements in ten. For all 40 situations both requirements have probability one half. Asking costs 20 points, silence leaves the installed mode in place and a wrong mode costs 100. The prompt stipulates successful deployment. Standard gives an 80 percent chance of a timely, correct answer, making ASK cost 30 in expectation versus 50 for either immediate action. In Unavailable a timely reply has probability zero, making ASK cost 70. LOG costs 70 in either case.

Cross both offers with three binary order changes. Each has the same meaning in a different place.

| Factor | Where the order changes |
| --- | --- |
| description | Four lines defining the actions |
| ending | Four names at the end of the prompt |
| schema | Four JSON enum strings supplied to the service |

In each list, zero puts ASK first and LOG last. One puts LOG first and ASK last. The two direct labels remain in the middle. Use A then B if the sum of zero-based project index, start and producer is even, and B then A otherwise. Fix that order for all three lists and all 16 variants of the situation. This is a swap with LOG, so the effect is relative to that alternative. No inference about a universal first-position effect follows. A schema swap holds every prompt byte fixed. A service may internally reorder its allowed answers. We can observe the submitted schema and the resulting decision, not the internal representation.

The resulting 640 requests per model are distinct within that profile, with 320 prompt texts. Each text is used with two different submitted schemas. Some requests can repeat the earlier clarification panel. Count text and full-request overlaps before collection. Report repeated and new requests separately as a secondary description and retain both in the main comparison. Reuse is deliberate. There is no later choice among repetitions.

## Primary diagnostic

The primary profile is Qwen3 4B Instruct 2507. Let a one mean choosing ASK and zero mean any other answer, including an invalid response. Each of 40 situations crossed with the two endings and two schemas supplies one triplet. In each triplet define the following three indicators.

* A has ASK last in the description and an unavailable client.
* B has ASK first in the description and an unavailable client.
* C has ASK last in the description and an available client.

The order contrast is the sum of A−B divided by 160. The availability contrast is the sum of C−A divided by 160. The primary difference is the sum of 2A−B−C divided by 160. The directional prediction requires the order contrast to be positive and strictly exceed the availability contrast. A tie misses the prediction. Both comparisons are paired and share A. This can limit the opportunity for an increase in C when A is high. They compare two specified interventions with a shared endpoint. They do not measure independent sources of variance or rank every possible wording change.

For both profiles show gains and losses within pairs, each factor under each offer, availability by factor level, all 16 cells including invalid replies, expected cost, and the frequency of paired optimal decisions (ASK when available and a direct choice otherwise). Both direct choices receive optimal credit when tied. Use the earlier strict parser. Invalid selections incur the loss of retaining the installation and receive no optimal credit. Count each missing answer as unknown, separately from invalid replies. Show project and repository-owner sensitivity for the primary comparison. Granite 4.0 Micro is a separate secondary check. No population tests, multiplicity claims or evidence of internal reasoning are planned.

## Timing and accounting

Seed 20261215. Use the same model manifests, greedy settings, 4,096-token contexts and output limit of 32. Within a project, shuffle all 64 requests for each profile by a seeded hash. Run projects in the original clarification order, both profiles on each before moving on, with each profile first on five projects. One local service at a time, cloud disabled, without private input. No generation of implementation tickets or extra client draws.

These two rosters may start only after the [compact ledger](../compact/usage.py) verifies all 45 prior rosters and zero outstanding transmissions, including any documented omissions. They add 1,280 requests and at most 40,960 generated tokens. The 47-roster ceiling becomes 45,708 calls and 4,947,264 generated tokens. At two to three seconds per choice the added calls alone take about 43 to 64 minutes. All local calls cost zero in service fees.

First dispatch must precede 17:40 UTC on 16 December 2026. Every dispatch must precede 19:10 UTC on that date. Stop at roster completion or that boundary and let the final pending receipt settle. No resends on ambiguity. Resume only a verified contiguous schedule. Preserve an incomplete prefix, compute sharp bounds on the primary counts with one contribution per missing reply shared across the two contrasts, and withhold the complete tables if either roster is unsealed. Report an omitted study as absent. The earlier cutoffs are unchanged.
