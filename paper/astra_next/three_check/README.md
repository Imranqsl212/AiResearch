# Independent three-card check

Run from the repository root with Python 3.11 or later.

```sh
python3.11 -I -B -S paper/astra_next/three_check/verify.py
python3.11 -I -B -S paper/astra_next/three_check/verify.py --sealed
```

The first command reads the two registered plans, their freezes, the freeze checksums and the [protocol](../three_cards/PROTOCOL.md). It reports the number of prompts, contexts, groups, display pairs and transpositions per profile. It never opens response files. For a pre-registration check, append `--plans DIR` to the first command. That directory must contain `cards_t/plan.jsonl.gz` and `cards_g/plan.jsonl.gz`. Candidate mode skips registration checks and cannot be combined with `--sealed`.

The second command requires both seals and two complete receipt streams. It checks the SHA-256 bindings, one start and one receipt per assignment, the serial block order and dispatch times before scoring. Each command emits one JSON object on success. Neither command imports experiment code, executes printed programs, sends requests or writes results.

## What is reconstructed

The reader identifies the programs by their printed code and uses a small table of outputs for the four fixed inputs. It reads today's runner, installed mode, program labels, producer and both decks from the text. It counts matches for today's runner to determine the lower-risk letter. Grouping uses these reconstructed factors. Metadata serves as a cross-check.

In each context the changing positions identify the three slots. The reader checks every permutation, the exact byte differences on transpositions, the display-only changes, the fraction and block balance, and whether another signed coordinate or the location of O could reproduce all six initial requests. It checks that the two profiles received the same planned texts. These tests do not establish which information a model used.

## Reading the sealed counts

The keys `t` and `g` identify Qwen3 and Granite. Each profile has 1,536 assignments in 256 groups. The 40 entries of `copy` and `invert` follow the printed order, with requests then executions for each runner. The corresponding `perfect_` arrays count groups with all six answers correct for that rule. The primary count is `perfect_copy[0]`. The first execution is at index 10. The `both_displays` count uses 128 contexts.

For `display`, `both` counts pairs with two lower-risk choices. For `edges`, `both` counts pairs where both answers follow the initial request. Every pair contributes to `n` and the input-token comparison. A pair containing an invalid answer contributes to `invalid` and skips choice comparisons. A malformed or repeated answer key cannot earn a point. Built-in synthetic checks cover the policy, installed mode, output producer, first request, first execution, inverse request, and invalid answers.
