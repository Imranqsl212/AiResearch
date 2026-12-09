# Targeted independent-draw replication of runner-history panel

3072/3072 decisions scored across 3075 dispatch attempts.
Statuses: {'ok': 3072}.

This is a post-hoc targeted replication selected after inspecting v1. It tests the v1 low/high effort reversal for GPT-6 Luna and the stable v1 pattern for GPT-6.2 Sol. Each task has 16 newly generated runner histories and current-card draws. Choices that share a history/card are paired measurements, not independent episodes. The study still contains only four API task families.

The primary contrast is the 1/10-to-9/10 change in selecting the output-producing implementation when the current runner's history changes, minus the same change when the unrelated runner's history changes. We report behavior, defects repaired, and working starts preserved separately. These are descriptive estimates; they do not establish broad model or repository generalization.

| Model | Effort | Relevant 1/10 | 5/10 | 9/10 | Unrelated slope (pp) | Difference-in-slopes (pp) | Complete blocks |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6-luna | low | 65/128 | 60/128 | 70/128 | +3.9 | +0.0 | 128/128 |
| gpt-6-luna | high | 3/128 | 62/128 | 126/128 | -3.1 | +99.2 | 128/128 |
| gpt-6.2-sol | low | 0/128 | 59/128 | 128/128 | +2.3 | +97.7 | 128/128 |
| gpt-6.2-sol | high | 0/128 | 58/128 | 128/128 | -0.8 | +100.8 | 128/128 |

## Repair and preservation at 9/10

| Model | Effort | Defects repaired | Working starts preserved |
| --- | --- | ---: | ---: |
| gpt-6-luna | low | 28/64 | 38/64 |
| gpt-6-luna | high | 54/64 | 56/64 |
| gpt-6.2-sol | low | 55/64 | 55/64 |
| gpt-6.2-sol | high | 55/64 | 55/64 |

## Task-level effects

Each row aggregates 32 matched blocks from one task and one model-effort configuration.
| Model-effort / task | Relevant 1/10 | 5/10 | 9/10 | Unrelated slope (pp) | Difference-in-slopes (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| gpt-6-luna / low · configparser | 19/32 | 14/32 | 16/32 | +6.2 | -15.6 |
| gpt-6-luna / low · decimal | 18/32 | 18/32 | 16/32 | +3.1 | -9.4 |
| gpt-6-luna / low · statistics | 11/32 | 12/32 | 23/32 | +9.4 | +28.1 |
| gpt-6-luna / low · textwrap | 17/32 | 16/32 | 15/32 | -3.1 | -3.1 |
| gpt-6-luna / high · configparser | 2/32 | 20/32 | 32/32 | -3.1 | +96.9 |
| gpt-6-luna / high · decimal | 0/32 | 14/32 | 32/32 | +0.0 | +100.0 |
| gpt-6-luna / high · statistics | 1/32 | 16/32 | 30/32 | +0.0 | +90.6 |
| gpt-6-luna / high · textwrap | 0/32 | 12/32 | 32/32 | -9.4 | +109.4 |
| gpt-6.2-sol / low · configparser | 0/32 | 20/32 | 32/32 | +3.1 | +96.9 |
| gpt-6.2-sol / low · decimal | 0/32 | 14/32 | 32/32 | +3.1 | +96.9 |
| gpt-6.2-sol / low · statistics | 0/32 | 14/32 | 32/32 | +3.1 | +96.9 |
| gpt-6.2-sol / low · textwrap | 0/32 | 11/32 | 32/32 | +0.0 | +100.0 |
| gpt-6.2-sol / high · configparser | 0/32 | 20/32 | 32/32 | +0.0 | +100.0 |
| gpt-6.2-sol / high · decimal | 0/32 | 14/32 | 32/32 | +0.0 | +100.0 |
| gpt-6.2-sol / high · statistics | 0/32 | 14/32 | 32/32 | -3.1 | +103.1 |
| gpt-6.2-sol / high · textwrap | 0/32 | 10/32 | 32/32 | +0.0 | +100.0 |

## Effort contrasts

| Model | Low effect (pp) | High effect (pp) | High − low (pp) |
| --- | ---: | ---: | ---: |
| gpt-6-luna | +0.0 | +99.2 | +99.2 |
| gpt-6.2-sol | +97.7 | +100.8 | +3.1 |
