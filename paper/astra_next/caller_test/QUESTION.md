# Can an apparent response to the caller be a fixed preference?

Exploratory secondary analysis for the [two-runner schedules](../crossed/PROTOCOL.md). Written on 16 December 2026 UTC while the two schedules ran, after other pilot results and **before inspecting either crossed response set**. This specifies an analysis of existing assignments. It changes no request, primary endpoint, stopping decision, exclusion, resource budget or model. This is a local commitment during collection.

## Question and falsifier

A positive average response to the active runner can arise if saying Iris always pushes toward one mode, with no change of direction when the two histories exchange reliability. Could that explain the response pattern? For the four conflict calls in each layout, mark a full success only if **both changes of caller reverse the decision correctly**, once in each direction. Any successful quartet refutes a deterministic fit to those four responses by a common evidence score and a fixed caller shift. The completely reversed pattern also refutes such a fit but gives no evidence of correct selection. If neither occurs anywhere, complete conflict tables fit that class exactly. We expect explicit probabilities to give more successful quartets than Raw in both profiles. A tie or loss in either counts against this additional prediction.

The primary diagnostic here is the number of correct quartets on Raw (128 per profile). Report opposite quartets, paired transitions to Reordered and Probability, the original caller sensitivity, counts by the four tasks and how many successful quartets also solve all four agreement calls. Keep agreement calls out of the new conflict score. No independence assumption or population inference. These are local profiles on familiar tasks with two fixed histories per runner.

## Three nested tests

On conflict, each runner has one or nine matches. Use bits c = 0 when Iris ran today and 1 when Opal ran, h = 0 when Iris has nine and 1 when Opal has nine, z = index of the displayed producer in the canonical pair of programs, l = 1 when the ordinary mapping of physical programs to letters is reversed. Use 0 for A and 1 for B.

1. Hold task, start, both orders, z and l fixed. The target for the **invert** decision is c XOR h. Form 128 squares of four responses.
2. Allow z to vary too. The optimal **physical program** is z XOR c XOR h. Form 64 cubes of eight responses.
3. Vary l as well. The required **letter** is l XOR z XOR c XOR h. Form 32 groups of sixteen responses.

Program order and the presentation order of the two runners stay fixed in all three. Each partition uses the same 512 calls per profile and representation. A program may be selected because of a copied digit or another cue. A high score alone cannot identify how the choice was made.

## Fixed comparisons

Consider a deterministic threshold on a real polynomial in the varied binary factors with arbitrary coefficients per group. The degree is the largest number of factors in one product term after reducing repeated powers. At each degree from zero through the full dimension, report the best score against the **target** and the smallest number of **recorded choices** that must change to obtain any rule of that degree. Include the distance distribution and count of exactly representable groups. Separately find the minimum changes if a rule can be arbitrary but must ignore at least one factor of its choice in each group. The two restrictions differ. Coefficients can depend on every held-fixed field. They cannot depend on trial IDs, queue position or other cues encoding the varied factors.

A polynomial of degree d−1 cannot separate parity on d bits. It can miss one vertex. Hence for complete data the number of groups requiring the full degree equals the sum of perfect and perfectly reversed groups. Report the sharp lower-degree limits and the effect of a single changed answer on a perfect group. Use exact finite calculations and independent reconstructions.

## Invalids, interpretation and release

Use the original validity rules. Count an invalid as incorrect in policy totals. Only groups with every answer valid can count as perfect or perfectly reversed. For response fitting report the best and worst distance over all binary completions per group. Give the possible number of correct and opposite groups separately. These marginal limits need not hold simultaneously. Preserve the protocol's invalid-pair rule for caller sensitivity.

Inspect outcomes only after both rosters have complete verified seals. If either remains partial, retain only the analytic limits and simulations. A census describes recorded answers. Stochasticity, time drift, tokenization and interactions with untested wording remain alternatives even when a deterministic score cannot fit. The test provides no general claim about history use, causal internals or computation of a posterior.
