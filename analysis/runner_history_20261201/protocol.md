# Can a truthful execution warrant editing away from its output?

This prospective, exploratory within-model study extends the eight-task caption study. A separate Codex collaborator locked four documented CPython APIs and hidden expected outputs before collection. No human maintainer adjudicated these constructed caller settings.

## Assignment and sampling

One requested configuration (hosted Codex GPT-6.2 Astra, low reasoning) receives 96 fresh, tool-disabled sessions in seeded shuffled order. Four API families each cross two starting implementations, both possible displayed outputs, three agreement rates (1, 5 or 9 cards in ten), and two assignments of the history that varies (current runner or unrelated runner). Each decision uses the same two authored, executable alternatives for its task. Today's numerical or textual output always comes from an actual execution of the displayed producer.

Each runner has its own ten-card deck. A card directs it to run the requested program or the other program. The calibration transcript enumerates its cards once on separate historical installations. In the relevant condition we change the agreement rate of today's runner and leave the other runner at five. In the unrelated condition today's runner stays at five and the other runner varies. No prompt labels a runner reliable or tells the model which way to act. Input, output, initial code, instructions, positions and amount of calibration text stay fixed within a matched comparison. At the 50% midpoint the two prompts are byte-identical, and are collected separately.

Today's card index is drawn by a seeded uniform generator assigned once per task, independently of calibration shuffle. The same index is reused across conditions to couple potential deployments. For each task we cross the two equally likely sealed caller requests with both starts. Thus each simulated draw has the stated marginal match probability, both producer identities appear in each arm and each arm has exactly eight repair and eight preservation opportunities. The realized accuracy of simulated deployments need not equal the nominal deck reliability. A task family and its reused card are one cluster. The four families limit generalization.

## Outcomes fixed before dispatch

An exact KEEP or SWITCH answer (ignoring outer whitespace) selects an executable candidate. Grade it against all six undisplayed, independently authored cases for the sealed request. Retain malformed model replies and transport failures, report coverage and use only scorable decisions in behavioral numerators and denominators. Retry infrastructure failures only, without selecting for answer content. Use included hosted subscription only.

The primary contrast is the within-task change from 10% to 90% in selecting the program that produced the observed output, minus the corresponding change when the same variation belongs to the unrelated runner. Match task, model, starting code and displayed producer across all four cells. Give the per-task contrasts and counts for starts that require an active switch to follow or oppose the display. The equally reliable midpoint has no unique optimal action. Report achieved repairs among failing starts and preservation among passing starts separately by arm. The empirical reversal criterion is less than half following at 10% and more than half at 90% for the current runner, together with the matched control contrast. Always keeping, always copying the display, and ignoring the runner identity give distinct baselines. All inferences are descriptive for this panel. Do not use individual decisions as independent repository replications.

## Reproduction

Run `python3 -m experiments.runner_history --check` to regenerate the schedule and check the pre-collection digests. The collector consumes only the prompt for each native model request. Hidden fields in the roster are for offline scoring. The local freeze is content-addressed and timestamped, without an external registration service.
