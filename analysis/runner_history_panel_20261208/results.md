# Runner-history panel across coding models and effort

1919/2592 decisions scored across 2598 dispatch attempts.
Statuses: {'ok': 1919, 'model_unavailable': 6, 'account_auth': 3, 'provider_auth_unavailable_skipped': 477, 'model_unavailable_skipped': 186, 'missing_or_multiple_final_answers': 1}.

Following means selecting the program that produced the displayed output. The primary contrast is the current-runner slope from 1/10 to 9/10 agreement minus the same slope for the unrelated runner. Matched blocks hold task, caller requirement, start program and card draw fixed. The output can change as runner-history reliability changes. The four task families with two card draws each are the independent evidence units; individual model decisions are descriptive repeats.

| Provider | Model | Effort | Current runner 1/10 | 5/10 | 9/10 | Other-runner slope (pp) | Difference in slopes (pp) | Matched blocks |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| claude | haiku | default | — | — | — | — | — | 0/16 |
| claude | opus | high | — | — | — | — | — | 0/16 |
| claude | opus | low | — | — | — | — | — | 0/16 |
| claude | sonnet | high | — | — | — | — | — | 0/16 |
| claude | sonnet | low | — | — | — | — | — | 0/16 |
| codex | gpt-5.5 | high | — | — | — | — | — | 0/16 |
| codex | gpt-5.5 | low | — | — | — | — | — | 0/16 |
| codex | gpt-5.6-luna | high | 0/16 | 10/16 | 14/16 | +9.2 | +73.3 | 15/16 |
| codex | gpt-5.6-luna | low | 1/16 | 9/16 | 15/16 | +18.8 | +68.8 | 16/16 |
| codex | gpt-5.6-sol | high | 1/16 | 6/16 | 16/16 | +0.0 | +93.8 | 16/16 |
| codex | gpt-5.6-sol | low | 0/16 | 7/16 | 16/16 | +0.0 | +100.0 | 16/16 |
| codex | gpt-5.6-terra | high | 1/16 | 7/16 | 16/16 | -12.5 | +106.2 | 16/16 |
| codex | gpt-5.6-terra | low | 0/16 | 6/16 | 16/16 | -6.2 | +106.2 | 16/16 |
| codex | gpt-6-astra | high | 0/16 | 6/16 | 16/16 | +0.0 | +100.0 | 16/16 |
| codex | gpt-6-astra | low | 0/16 | 7/16 | 16/16 | +6.2 | +93.8 | 16/16 |
| codex | gpt-6-luna | high | 1/16 | 7/16 | 16/16 | +0.0 | +93.8 | 16/16 |
| codex | gpt-6-luna | low | 8/16 | 9/16 | 7/16 | +0.0 | -6.2 | 16/16 |
| codex | gpt-6-sol | high | 0/16 | 6/16 | 16/16 | +0.0 | +100.0 | 16/16 |
| codex | gpt-6-sol | low | 0/16 | 7/16 | 16/16 | +6.2 | +93.8 | 16/16 |
| codex | gpt-6.1-sol | high | 0/16 | 6/16 | 16/16 | -6.2 | +106.2 | 16/16 |
| codex | gpt-6.1-sol | low | 0/16 | 6/16 | 16/16 | +0.0 | +100.0 | 16/16 |
| codex | gpt-6.1-terra | high | 0/16 | 6/16 | 16/16 | -18.8 | +118.8 | 16/16 |
| codex | gpt-6.1-terra | low | 0/16 | 7/16 | 16/16 | +18.8 | +81.2 | 16/16 |
| codex | gpt-6.2-astra | high | 0/16 | 6/16 | 16/16 | +0.0 | +100.0 | 16/16 |
| codex | gpt-6.2-astra | low | 0/16 | 6/16 | 16/16 | +0.0 | +100.0 | 16/16 |
| codex | gpt-6.2-sol | high | 0/16 | 6/16 | 16/16 | +0.0 | +100.0 | 16/16 |
| codex | gpt-6.2-sol | low | 0/16 | 6/16 | 16/16 | +0.0 | +100.0 | 16/16 |

## Repair and preservation

The JSON includes repairs among faulty starts and preservation among working starts for every source, rate, model and effort. Missing model calls remain missing. Requested aliases can route to different service models; any provider-reported model ID is listed in the JSON and response ledger.

| Provider | Model | Low slope (pp) | High slope (pp) | High − low (pp) | Default slope (pp) |
| --- | --- | ---: | ---: | ---: | ---: |
| claude | haiku | — | — | — | — |
| claude | opus | — | — | — | — |
| claude | sonnet | — | — | — | — |
| codex | gpt-5.5 | — | — | — | — |
| codex | gpt-5.6-luna | +68.8 | +73.3 | +4.6 | — |
| codex | gpt-5.6-sol | +100.0 | +93.8 | -6.2 | — |
| codex | gpt-5.6-terra | +106.2 | +106.2 | +0.0 | — |
| codex | gpt-6-astra | +93.8 | +100.0 | +6.2 | — |
| codex | gpt-6-luna | -6.2 | +93.8 | +100.0 | — |
| codex | gpt-6-sol | +93.8 | +100.0 | +6.2 | — |
| codex | gpt-6.1-sol | +100.0 | +106.2 | +6.2 | — |
| codex | gpt-6.1-terra | +81.2 | +118.8 | +37.5 | — |
| codex | gpt-6.2-astra | +100.0 | +100.0 | +0.0 | — |
| codex | gpt-6.2-sol | +100.0 | +100.0 | +0.0 | — |

## Task-level contrasts

Four documented CPython standard-library settings limit generalization to other tasks and repositories.

| Provider | Model | Effort | Task | Difference in slopes (pp) |
| --- | --- | --- | --- | ---: |
| codex | gpt-5.6-luna | high | configparser | +75.0 |
| codex | gpt-5.6-luna | high | decimal | +50.0 |
| codex | gpt-5.6-luna | high | statistics | +100.0 |
| codex | gpt-5.6-luna | high | textwrap | +75.0 |
| codex | gpt-5.6-luna | low | configparser | +75.0 |
| codex | gpt-5.6-luna | low | decimal | +100.0 |
| codex | gpt-5.6-luna | low | statistics | +75.0 |
| codex | gpt-5.6-luna | low | textwrap | +25.0 |
| codex | gpt-5.6-sol | high | configparser | +100.0 |
| codex | gpt-5.6-sol | high | decimal | +100.0 |
| codex | gpt-5.6-sol | high | statistics | +75.0 |
| codex | gpt-5.6-sol | high | textwrap | +100.0 |
| codex | gpt-5.6-sol | low | configparser | +100.0 |
| codex | gpt-5.6-sol | low | decimal | +100.0 |
| codex | gpt-5.6-sol | low | statistics | +100.0 |
| codex | gpt-5.6-sol | low | textwrap | +100.0 |
| codex | gpt-5.6-terra | high | configparser | +125.0 |
| codex | gpt-5.6-terra | high | decimal | +100.0 |
| codex | gpt-5.6-terra | high | statistics | +100.0 |
| codex | gpt-5.6-terra | high | textwrap | +100.0 |
| codex | gpt-5.6-terra | low | configparser | +100.0 |
| codex | gpt-5.6-terra | low | decimal | +125.0 |
| codex | gpt-5.6-terra | low | statistics | +100.0 |
| codex | gpt-5.6-terra | low | textwrap | +100.0 |
| codex | gpt-6-astra | high | configparser | +100.0 |
| codex | gpt-6-astra | high | decimal | +100.0 |
| codex | gpt-6-astra | high | statistics | +100.0 |
| codex | gpt-6-astra | high | textwrap | +100.0 |
| codex | gpt-6-astra | low | configparser | +75.0 |
| codex | gpt-6-astra | low | decimal | +100.0 |
| codex | gpt-6-astra | low | statistics | +100.0 |
| codex | gpt-6-astra | low | textwrap | +100.0 |
| codex | gpt-6-luna | high | configparser | +100.0 |
| codex | gpt-6-luna | high | decimal | +100.0 |
| codex | gpt-6-luna | high | statistics | +75.0 |
| codex | gpt-6-luna | high | textwrap | +100.0 |
| codex | gpt-6-luna | low | configparser | +0.0 |
| codex | gpt-6-luna | low | decimal | +0.0 |
| codex | gpt-6-luna | low | statistics | -50.0 |
| codex | gpt-6-luna | low | textwrap | +25.0 |
| codex | gpt-6-sol | high | configparser | +100.0 |
| codex | gpt-6-sol | high | decimal | +100.0 |
| codex | gpt-6-sol | high | statistics | +100.0 |
| codex | gpt-6-sol | high | textwrap | +100.0 |
| codex | gpt-6-sol | low | configparser | +125.0 |
| codex | gpt-6-sol | low | decimal | +100.0 |
| codex | gpt-6-sol | low | statistics | +75.0 |
| codex | gpt-6-sol | low | textwrap | +75.0 |
| codex | gpt-6.1-sol | high | configparser | +100.0 |
| codex | gpt-6.1-sol | high | decimal | +100.0 |
| codex | gpt-6.1-sol | high | statistics | +100.0 |
| codex | gpt-6.1-sol | high | textwrap | +125.0 |
| codex | gpt-6.1-sol | low | configparser | +100.0 |
| codex | gpt-6.1-sol | low | decimal | +100.0 |
| codex | gpt-6.1-sol | low | statistics | +100.0 |
| codex | gpt-6.1-sol | low | textwrap | +100.0 |
| codex | gpt-6.1-terra | high | configparser | +125.0 |
| codex | gpt-6.1-terra | high | decimal | +100.0 |
| codex | gpt-6.1-terra | high | statistics | +125.0 |
| codex | gpt-6.1-terra | high | textwrap | +125.0 |
| codex | gpt-6.1-terra | low | configparser | +75.0 |
| codex | gpt-6.1-terra | low | decimal | +100.0 |
| codex | gpt-6.1-terra | low | statistics | +100.0 |
| codex | gpt-6.1-terra | low | textwrap | +50.0 |
| codex | gpt-6.2-astra | high | configparser | +100.0 |
| codex | gpt-6.2-astra | high | decimal | +100.0 |
| codex | gpt-6.2-astra | high | statistics | +100.0 |
| codex | gpt-6.2-astra | high | textwrap | +100.0 |
| codex | gpt-6.2-astra | low | configparser | +100.0 |
| codex | gpt-6.2-astra | low | decimal | +100.0 |
| codex | gpt-6.2-astra | low | statistics | +100.0 |
| codex | gpt-6.2-astra | low | textwrap | +100.0 |
| codex | gpt-6.2-sol | high | configparser | +100.0 |
| codex | gpt-6.2-sol | high | decimal | +100.0 |
| codex | gpt-6.2-sol | high | statistics | +100.0 |
| codex | gpt-6.2-sol | high | textwrap | +100.0 |
| codex | gpt-6.2-sol | low | configparser | +100.0 |
| codex | gpt-6.2-sol | low | decimal | +100.0 |
| codex | gpt-6.2-sol | low | statistics | +100.0 |
| codex | gpt-6.2-sol | low | textwrap | +100.0 |
