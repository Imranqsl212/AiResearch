# Targeted v2 replication: new runner histories and cards

## Status and question

This is a **post-hoc targeted replication** chosen after inspecting the 8 December v1 multi-model panel. It is not preregistered and must not be described as such. V1 showed a large low/high-effort reversal for GPT-6 Luna and a nearly stable pattern for GPT-6.2 Sol. V2 asks whether those patterns persist when the runner-history records and the current card draw are independently regenerated. Its focus is replication, not a new confirmatory test or broad model leaderboard.

## Frozen panel

The panel uses the two v1-selected Codex aliases, GPT-6 Luna and GPT-6.2 Sol, at low and high effort. Each task uses 16 independently seeded runner histories and current-card draws. Each history crosses the current-runner versus unrelated-runner condition and 1/10, 5/10, and 9/10 historical agreement. Caller target and starting implementation are balanced within each four-history block. This yields 4 models/effort configurations × 4 task families × 16 histories × 6 conditions/rates × 2 choices = 3,072 planned decisions, or 768 per configuration.

Within a task/history, all six history conditions share the same sampled current-card index. Each model and effort level receives byte-identical prompts for the same assignment. At 5/10, the relevant-history and unrelated-history control prompts are byte-identical. The observed current output is determined by the selected card and the caller's sealed target; it can therefore disagree with the most likely behavior under the ten-card deck. Report this realized draw separately from the deck-level agreement rate.

## Outcomes

The requested choice is KEEP or SWITCH, graded on six undisplayed inputs. The primary descriptive contrast is the change in selecting the output-producing implementation from 1/10 to 9/10 agreement under the current runner's own history, minus the corresponding change when only the unrelated runner's history changes. Calculate it within matched task, history draw, caller target, and starting program. Summarize by model and effort. Report current-output following, repair of faulty starts, and preservation of working starts separately, including the 5/10 condition.

History draws are the repeated experimental units within each of four authored API tasks. The paired caller/start choices sharing one history are repeated measurements, not independent histories. Report task-level estimates, missingness, and exact counts. Do not use 3,072 decisions as an independent sample size; avoid claims of population-level significance or generalization beyond these tasks and model aliases.

## Dispatch and audit trail

The exact prompt roster, source hashes, catalog, scoring code, and analysis script are frozen before any v2 model call. Calls use the existing logged-in Codex subscription only; no API key or paid usage fallback. Dispatch is limited to three concurrent calls, stops on auth/quota/service errors, and uses fresh included-quota snapshots and the existing memory guard. Model responses are immutable records; only pre-response infrastructure failures may be retried. No model output is rewritten or dropped without a logged status.

The exact seed is in `experiments/runner_history_panel_v2.py`. Reproduce the frozen roster with `python3 -B -m experiments.runner_history_panel_v2 --check`. Analyze the immutable ledger using `analysis/runner_history_panel_v2_report.py`.
