# Reconcile the four auxiliary studies

The original scoring implementations and [independent recount](../recount_aux/README.md)
have different output schemas. This offline comparison links their estimates on
the same 4,368 choices. The eight complete waves contain 4,448 assignments including
80 implementation tickets. No model, networking, submitted program or grading
process runs here. Python 3.11 or newer with the standard library suffices.

From the repository root, run the synthetic tests at any time.

~~~sh
python3 -B -S -m unittest paper.astra_next.consistency_aux.test_consistency
~~~

## Reproduction

After all eight seals and the original scores exist, run the following command
to verify both saved files.

~~~sh
python3 -B -S -m paper.astra_next.consistency_aux
~~~

The integrated replay should first reproduce the saved scoring inputs from the
receipts using the original study commands and compare the independent recount
with its own saved JSON. The comparison here reads the original files
~~~text
clarify/results.json.gz
forecast/results.json
priors/results.json
recount_aux/results.json
~~~
under `paper/astra_next/`. It rebuilds both authority scores using the frozen
authority scorer. The independent reader verifies the receipt seals and extracts
the choices again to construct comparable subgroups. The comparison uses the
saved recount directly for matching summaries and its scoring functions where
a specific subgroup was absent from the saved file.

For the first build only, after all four input files exist, use

~~~sh
python3 -B -S -m paper.astra_next.consistency_aux --write
~~~

After agreement this creates `authority/results.json` containing the original
per-profile summaries and `consistency_aux/results.json` containing check counts
and file hashes. Existing outputs are never replaced. With no flag, both generated
files must match byte for byte. A discrepancy stops the command with its field
path. Check counts refer to compared scalars, including identities and repeated
subgroup checks. They measure neither sample size nor statistical evidence.

## Conventions and limits

* **Clarification** compares risk under perfect implementation. It matches
  all five policies, the budget-matched mixture, project and match-count
  strata and the 1,000 realized selection paths per profile. The original
  stores expected outcome masses in hundredths and fees in points. The
  independent recount stores expected counts and mean costs. Transitions
  lie in the direction of a change from the first named arm to the second
  in the original. The independent count subtracts the second arm from the
  first. Each direction is aligned explicitly. Ticket execution, actual
  deployment and correctness of direct implementations have no independent
  counterpart here.
* **Forecasts** compare calibration bins, the Brier decomposition, expected
  and realized loss, invalid-as-one loss, conditional valid denominators,
  projects and paired direction counts. The original groups rates by the
  probability of A. The recount groups them by the displayed producer's
  match count. The comparison recovers probability strata from the choices
  and pools complementary counts 1 with 9 and 4 with 6 before comparing
  published rate strata. The tie stands alone. The paired risk difference
  must equal the difference of means if every pair is valid. With missing
  forecasts the original lacks a separate doubly valid mean.
* **Authority** aligns desk reversals by physical decision maker. It checks
  case-level switches, code quartets, letter and order effects, reminder
  pairs and the scope of refusals. A correct refusal on a blocked fictional
  tile earns decision credit and adds zero completed work. Fixed-name role
  switches appear only in the independent recount.
* **Priors** compare optimal actions, loss and regret bounds, double-label
  contrasts, project exclusions and all six families. Each arm change
  reverses the strict optimum. On valid pairs, one correct answer therefore
  implies an unchanged physical selection. A pure label swap leaves the
  optimum unchanged. Invalidations remain in the denominators. The original
  lacks the recount's valid-only risk and possible upper quartet count.

Integers and rational quantities compare exactly. Mixed comparisons involving
binary floating point allow absolute error up to 2e-12. The durations allow
0.501 milliseconds for the original three-decimal clarification total,
0.501 microseconds for six-decimal totals and 1.01 microseconds for the
difference of two rounded totals. The independent summaries omit truncation
counts. Agreement on parsed choices cannot establish authenticity of the
service or validate the experimental assumptions.
