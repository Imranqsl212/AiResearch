# Does voting over label and order changes help?

16 December 2026 UTC, during [two-runner collection](../crossed/PROTOCOL.md), before accessing either profile’s answers. Additional exploratory analysis on existing trials. Earlier studies motivated the question. No new calls, outcomes used for stopping, changes to scores or external registration.

## Practical comparison

A caller can try different presentations, translate the chosen letters back to programs and take a vote. Does this give a better decision than one uniform presentation? We expect a strict gain in the number of minimum-risk actions under **Raw conflict** for each profile. A tie or a loss in either counts against this prediction. This prediction concerns the fixed roster only. There is no claim about randomly sampled future answers or a particular algorithm for reading the prompt.

Fix task, start, displayed producer, named runner, both history rates and representation. Eight presentations independently cross the assignment of programs to letters, order of program listings and order of the two names and histories. The executions in a log refer to letters and stay literal when labels change. Thus the prescriptions agree. The text and its physical interpretation need not be identical. These are eight distinct prompts.

* Cast one vote per valid reply for its **physical** program. Invalid replies get no vote. Pick the majority. If tied, including no votes, keep the installed program. Use this rule for the single-presentation comparator too. Show invalids and the tie contribution. Compare an even coin on ties as a sensitivity. Report all-assignment counts and expected correct tenths under the original request probabilities.
* Each representation with evidence has 128 decision problems per profile. Separate the 64 with opposite rates from the 64 with equal rates, and report each task. Use all 512 answers behind the main 64 votes, including any invalids. For Short and Neutral each of 32 decisions has no unique optimum. Report changes, fallback and keeping without assigning a directional target.
* For each budget of one through eight prompts, enumerate every fixed subset of that many presentation indices. Compare the minimum, mean and maximum **number** of lower-risk actions across subsets for the same problems. Means correspond to uniform sampling without replacement. Extreme subsets use answers in hindsight. Count actual calls, input and output tokens and service times, keeping repetitions and service overhead distinct from any projection for a deployed system.
* Does agreement flag correct decisions? Tabulate coverage and quality at each absolute vote margin from zero to eight. Withhold the others. Count unanimous wrong as well as unanimous right decisions. No calibration or confidence claim. Voting and refusing are separate interventions.

## What can survive the vote?

Each conflict problem has a twin differing in today's runner. The required program reverses. Keep the trial order, any latency cues and today's runner away from a hypothetical decoder. It knows everything held fixed within the twin, including program, histories and presentation index. It receives one of three messages for each problem, in increasing resolution.

1. The selected program after the eight-way vote and tie resolution.
2. The counts for both physical programs plus invalids.
3. The ordered eight answers, with invalids explicitly marked.

For each message count identical twins out of 32 conflict pairs per representation and profile. Equal messages permit at most one lower-risk choice in the pair. Different messages permit two in hindsight, allowing a different map per twin pair but **the same map within each pair**. Report the tight ceiling, how often the vote itself gets both right and both wrong, and any signal lost by compression. Also compare the full vectors to each single presentation. Distinguish this ceiling from a working decoder. No restriction applies to a user who retains today's runner.

## Verification

Use synthetic always-A, always-keep, optimal, reversed and order-dependent controls. Check permutation translation, vote fallback, collision nesting and denominator conservation. Independently rederive the policy from visible prompts. Analyze only after both seals are verified. If either remains partial retain only design calculations. All units are finite, reused decision problems. Report no significance tests or treatment effects on a new population.
