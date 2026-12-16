# What can a single visible example safely veto?

Prospective replay rules, 15 December 2026. These supplementary analyses were designed after the Python transfer and clarification protocols but before inspecting any answers to those studies. They do not alter the [primary comparisons](../transfer/README.md). No new completions are needed.

## A necessary condition for repair

Suppose the task admits two possible requirements. An installed program is known to satisfy one of them. On the displayed input x the two reference results differ, and today's displayed value d was truthfully produced by one of the two. The other program and the user's true requirement are unavailable. Run the installation on x to obtain u. Run the proposed replacement on the same input to obtain v.

1. Retain the installation if the edited program cannot return a value on x.
2. Retain it if v equals u.
3. If d differs from u, retain it unless v equals d.
4. Otherwise admit the proposal. Admission says only that it might implement the other requirement.

These checks use the visible example and do not need the history, the second implementation or a target label. In particular, when d equals u, the screen permits **any** different value. Without a further restriction, any such value could be the other output. When d differs from u, the alternative output must be d. The [implementation](rules.py) explicitly distinguishes null, false and zero.

**Guarantee on this task definition.** Every rejected program fails a necessary condition for the alternative requirement. Replacing it with the installation cannot forfeit a successful repair. If the current installation was correct, retaining it cannot make it incorrect. Thus on these fixed proposals the screen preserves every credited repair and weakly improves preservation, for every weighting of compatible hidden goals. The size of any actual improvement depends on how often the proposals fail in a detectable way. The result is a consequence of the test definition. It is not evidence of source reasoning by a model.

For example, suppose the displayed value is the installed value and the required change is to a distinct output. A hard-coded third answer passes the visible screen and may fail every hidden test. Conversely, if two permissible behaviors coincide on x and differ on a later input, a perfectly repaired implementation can fail step 2. The conclusion needs distinct diagnostic results, a known correct installation under one requirement, stable deterministic evaluation and the same input/output criterion at deployment and scoring.

## Explicit options and likelihood

Eight tasks have two public settings that realize the possible defaults. As an additional check, execute the installed function with each explicit setting on x. The new default must be among those outputs. A replacement must still honor both explicit settings. This adds four executions on the same visible input, without any new test example. The checks are necessary because the tasks preserve caller-specified options. The two release pairs receive only the initial screen. Public option names and values are configuration metadata for the controller, separate from the material supplied to the model.

For each evidence view evaluate fixed proposals under direct application, the visible screen, the added explicit-option check and always retaining. Report working and faulty probability mass, proposal counts, blocked failures and which checks fired. A rejected no-op may already have satisfied the current requirement. Count a preservation gain only when deployment would have failed that requirement. Report results by project.

Next, after the option check, require posterior probability of a faulty start at least .6 or at least .9. Read the active record in the prompt, infer the producer by comparing d and u, and use equal prior odds. Masking gives .5 in the prescribed mixture. At unequal mistake costs or when the editor may fail, these cutoffs need not be optimal. These gates **can** sacrifice repairs. Compare each with the unconditional check and report both coordinates, including negative tradeoffs.

## A second way to deploy

For each actual choice from Pair and One, keep if it selects the installed mode. Otherwise use the corresponding explicit [implementation ticket](../clarify/README.md). Also replay never switching, always switching, copying the displayed behavior and applying the two likelihood thresholds. Count change orders and check both possible requirements. This reuses one implementation per requested task and starting mode. The comparison is conditional on those fixed, measured responses. It cannot estimate repeated-sampling behavior or the effect of running interactive agents.

## Replay

~~~sh
python3 -B -S -m unittest paper.astra_next.deploy.test_rules
python3 -B -S -m paper.astra_next.deploy.study
python3 -B -S -m paper.astra_next.deploy.study --tickets
~~~

The second command needs sealed transfer data. The third additionally needs sealed clarification data. Neither runs model code. All checks use recorded returns through a restricted data path. Synthetic tests reject even one accidental use of a second input and verify that only 52 distinct reference file and input combinations are consulted on this ten-task corpus.
