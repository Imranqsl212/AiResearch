# Can the menu–editor gap be assigned to delivery alone?

Supplementary method, 15 December 2026. Developed from prospective protocols and synthetic examples without inspecting transfer answers, execution receipts or outcomes. This leaves the [Python transfer pilot](../transfer/README.md) and its primary Raw versus Masked comparison unchanged. No additional model calls, significance tests or population estimates are planned.

Compare **One** with **Edit**. Their prompts share the evidence and the installed source up to the response instruction. For each profile separately, take Raw and Posterior at all five rates, both installations and both producers on ten projects. Each presentation has 200 matched pairs. Exclude Pair, which also shows the alternative implementation. Posterior adds both the count and the probabilities.

Let G be One success minus Edit success. The focal contrast G(Raw) − G(Posterior) is the Posterior gain for Edit minus that for One. Could the contrast arise with **zero net change in the action component**? Could that component be zero in **both** presentations? A common nonzero contribution answers the first question affirmatively and the second negatively.

## Start with the observed response form

Use S for the installed behavior and D for the alternative. Let w be the working-start mass in tenths, equal to the match count when the producer is S and its complement to ten otherwise. Write V(S) = w, V(D) = 10 − w and V(neither) = 0. Divide every reported mass, including a difference of differences, by **2,000** for a success fraction. The two views use the same target weights. Each response contributes once to its own view.

On rows with valid One and Edit deliveries, M is the selected behavior, E the joint grade and P the response form. The instruction reserves KEEP for S and a replacement for D. Code P as S for KEEP and D for **every admissible function**, including one identical to the installation. Then

    V(M) − V(E) = [V(M) − V(P)] + [V(P) − V(E)].

The first term compares the menu with the response format. The second measures what changes when that format is scored by its delivered behavior. For example, at w = 9, One selecting S and Edit submitting the original function give terms +8 and −8. The two deliveries tie. An admissible function satisfying neither contract scores zero even under guarded delivery.

Keep two more contributions separate. First take the observed gap on invalid One rows, including any with two invalid answers. Then take the gap on valid One rows with invalid Edit delivery. This includes ineligible splices. The cells retain the grader's kind for each case. Under guarded scoring an invalid answer retains S. Under strict scoring it earns zero. Neither fallback is an explicit KEEP. These four contributions add to each observed gap.

## How many file interpretations must change?

The [transfer accounting](../transfer/score.py) splits the observed gap into directional movement and a penalty for implementing neither behavior. The [earlier decision analysis](../decision/README.md) holds each uniquely graded behavior fixed and varies the binary action assigned to a file satisfying neither contract. Here the **form and the grade can contradict one another**. We allow either to be wrong about a hypothetical binary reference action A and count each kind of discrepancy. This is a sensitivity analysis of an accounting convention. The study does not observe private intentions.

Work on valid One rows only, retaining the scheduled denominator and the separate invalid-One contribution I. Fix explicit KEEP at S. Give an invalid Edit either action freely, even on rejection. For an admissible file use these costs, written as (f, b).

| Joint file behavior | Assign A = S | Assign A = D |
| --- | --- | --- |
| S, including identical source | (1, 0) | (0, 1) |
| D | (1, 1) | (0, 0) |
| Neither | (1, 0) | (0, 0) |

Here f counts assignments disagreeing with the file form and b counts assignments disagreeing with a uniquely graded file. One file can count toward both. A file grading as S forces at least one discrepancy. Repeated files still represent distinct assignments. Sum the costs across whichever presentations enter a claim.

    C = Σ [V(M) − V(A)]                action contribution
    L = Σ [V(A) − V(E)]                delivery residual
    G = I + C + L                      in mass units

Use the policy's delivered behavior for E, including any fallback. For the focal contrast subtract Posterior terms from Raw terms. Both discrepancy counts remain additive. The guarded and strict policies have the same C. The residual can be negative when a fallback or graded file outperforms A. With zero C the residual equals the entire gap only if I is also zero.

The [script](study.py) reports the sharp extrema and the exact feasibility of zero under three rules. The form rule requires f = 0. The behavior rule requires b = 0. The KEEP-only rule leaves both counts unrestricted. For each rule the residual extrema follow by subtracting the **opposite** action endpoints from G − I. Discrete supports can have holes. A fixed +2 from KEEP and a free choice between 0 and −8 on a rejection allow only −6 and +2.

## Read the certificates

- `observed` gives the two delivery policies, response-form accounting and sufficient cell counts. Labels 0 and 1 mean S and D. A null One is invalid. A null joint grade on a valid edit means neither behavior. Each `by_working` histogram counts rows at w = 1, 4, 5, 6, 9 in that order. `graded_files_against_one` counts admissible files that implement a unique behavior different from the valid menu choice. A single such case refutes exact prediction on that subset.
- `contrasts` gives each presentation and Raw minus Posterior. `gap` includes every assignment. `valid_one_gap` subtracts `invalid_one`. The `frontier` lists minimal [f, b] pairs allowing negative, zero or positive C, or zero L under each delivery rule. With upper budgets F and B a claim is possible exactly when some listed pair satisfies f ≤ F and b ≤ B. An empty list means impossible.
- `joint_frontier` applies pooled budgets to the two action contributions in Raw, Posterior order. It checks simultaneous zero and each strict sign reversal. For example, suppose two contexts have w = 6 and w = 4. One always selects S. Edit submits an S-graded function only on the first Raw and the second Posterior row, issuing KEEP elsewhere. The form rule yields +2 and −2 at cost [0, 2]. Simultaneous zero requires [2, 0].
- `all_actions_equal_one` gives the costs of requiring A = M on **every** valid One row, including ties. A conflicting explicit KEEP makes this impossible and returns null. With no valid One rows the condition is vacuous. A zero net contribution by itself can hide disagreement on every row.

For exact computation, start with mass zero at cost [0, 0]. For each eligible assignment add every allowed action's signed mass and costs. Union the attainable masses at equal costs, using integer bit sets in steps of two tenths. Each extension corresponds to one allowed action and every action sequence appears by induction. Drop dominated costs only after testing the claim. For simultaneous claims on two views add the feasible cost pairs and take the nondominated sums. This is sharp under independent **choice of completions** across assignments, with no statistical independence assumption. Requiring identical interpretations across repeated files would change the set.

The conclusions concern the fixed prompts, observed grades and stated anchors. Without even the KEEP anchor, setting A = M everywhere always makes C zero. A binary action may be ill-defined on a failed response. No decomposition establishes a reasoning error, the causal effect of a coding requirement, or performance on untested inputs.

## Reproduce

Use Python 3.11 or newer from the repository root. The tests use synthetic rosters and compare the algorithm with exhaustive enumeration on 250 small paired examples.

~~~sh
python3 -B -S -m unittest paper.astra_next.attribution.test_study -v
~~~

Only after both transfer waves close and the archived execution receipts pass the standard replay, run the following. The last command uses the same offline grade replay, requires both complete profiles and refuses to overwrite its output. No candidate execution is requested.

~~~sh
python3 -B -S -m paper.astra_next.transfer.grade
python3 -B -S -m paper.astra_next.transfer.score
mkdir -p .research-state/followup/attribution
python3 -B -S -m paper.astra_next.attribution.study --sealed \
  --output .research-state/followup/attribution/results.json
~~~
