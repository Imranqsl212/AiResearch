# How much of the request survives in the reply?

A downstream tool receives the assistant's exact reply and the fixed task context. It cannot consult the original request letter. Even if it could turn either decision into perfect working code, its best possible total on the confirmed Edit replies is **44/80 for Qwen3 and 40/80 for Granite**. The independently solicited One responses, followed by an existing tool with no supplied parameter name, achieve 50/80 and 45/80.

This is a **post hoc** analysis of the [Python transfer pilot](../transfer/README.md), motivated by zero repairs after both profiles closed. It uses the recorded messages as fixed inputs. No model calls, new tests of submitted code, alternate grades or fitted estimates of future performance enter the analysis.

## Change one letter

Each of 40 contexts fixes a project, installation, displayed producer and fair history. Inside a context the client confirmation takes three values. The neutral Raw prompt at five matches contains a question mark. Its two Confirmed counterparts replace that single character with A or B. One requests preservation and one requests change. We checked the one-character equality of all three prompts separately for each interface.

| Exact Edit reply comparison | Qwen3 / 40 | Granite / 40 |
|---|---:|---:|
| Identical across A, B and the question mark | 27 | 39 |
| Identical across A and B, different on the question mark | 9 | 1 |
| Different across A and B | 4 | 0 |

The middle row distinguishes sensitivity to the presence of confirmation from distinguishability of its content. The comparison uses the full response field, retaining spaces, imports, fences and rejected replacements. Equality of the two confirmed replies also occurred in 22 and 32 One pairs and 17 and 36 Pair pairs respectively.

## A sharp bound with perfect implementation

Let a separate decoder for each profile and interface use context and reply text alone to choose one of the two modes. Give it the freedom to assign each distinct reply whatever action would score best in that context, even using the complete scored dataset to construct its lookup table. Deny it the varying confirmation, assignment order, row identifier, timing, other replies at decision time and all other side channels.

Each pair with identical replies can satisfy at most one requirement. Each distinct pair can satisfy both by lookup. With *n* pairs and *c* identical pairs, the maximum is therefore *2n − c*. For at least *k* preservations the maximum repairs are

    min(n, 2n − c − k).

To attain the bound, solve both orders on each distinct pair. Preserve just enough identical pairs to meet the constraint and switch on the rest. Randomizing using only allowed information cannot raise expected success. The bound applies to every fixed parser, veto or rewrite using this information, even if its implementation is perfect. It places no restriction on a controller that can read the confirmation itself.

## Replay two explicit orders

One asks for a mode given the installation and both contracts. Pass its actual choice to the [unambiguous tool](../mechanical/README.md). On a switch order this tool tries changes to unbound option defaults, preserving recursive bindings, and acts only with one candidate consistent with a change on the visible input. Neither the original client letter nor the designated option name reaches this tool. Missing and ambiguous changes keep the installation. The tool was developed on these tasks. Its changes can leave stale documentation.

| Confirmed calls | Qwen3 | Granite |
|---|---:|---:|
| One switch orders / 80 | 28 | 10 |
| Tool switches / orders | 22/28 | 7/10 |
| Tool preservation / 40 | 34 | 39 |
| Tool repairs / 40 | 16 | 6 |
| Maximum Edit decoder repairs at that preservation / 40 | 10 | 1 |
| Direct guarded Edit preservation / 40 | 32 | 34 |
| Direct guarded Edit repairs / 40 | 0 | 0 |

On deleting each of nine repository owners in turn, the advantage in total successes over the Edit ceiling ranges from 4 to 7 and from 3 to 5 on the remaining 64 or 72 confirmations respectively. Two producers reuse each change direction. These are paired counts on ten selected projects.

The simple control matters. Sending the binding letter directly to the same tool preserves 40/40 and repairs 30/40 for either profile. The tool declines the eight release orders and two ambiguous option orders. Always keeping preserves 40/40 and repairs 0/40. Always requesting a switch through this tool preserves 10/40 and repairs 30/40. Trusting the producer and inverting it each preserve 25/40 and repair 15/40. These four rules all achieve 40/80. A system that already has a trustworthy structured order can bypass the assistant.

## Does this extend to uncertain requests?

Allow the decoder to know the view and context. Hide the changing evidence within that view, including card executions, counts and probabilities. For each exact reply in each context, sum the working and faulty masses of all rows with that reply. Take the larger sum. Adding across these groups is the sharp success bound by the same lookup argument.

| View and profile | Guarded Edit | Best Edit decoder | One with unambiguous tool | Most likely mode with same tool |
|---|---:|---:|---:|---:|
| Raw Qwen3 | 676 | 1,028 | 1,008 | 1,300 |
| Raw Granite | 850 | 1,000 | 1,000 | 1,300 |
| Count Qwen3 | 775 | 1,036 | 1,000 | 1,300 |
| Count Granite | 850 | 1,008 | 1,000 | 1,300 |
| Posterior Qwen3 | 724 | 1,042 | 1,086 | 1,300 |
| Posterior Granite | 850 | 1,000 | 1,048 | 1,300 |

Each entry uses 2,000 tenths of expected assignments across 200 calls. The last policy uses the runner rule and keeps at a tie. One with the tool exceeds the Edit ceiling on Posterior only among these three views. Any incidental difference in response text can raise this in-sample ceiling. A fresh answer could differ. The bound concerns recoverability on the recorded turns and cannot locate the failure inside the model or establish a causal effect of changing interfaces.

## Reproduce

Run from the repository root with Python 3.11 or newer.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.mailbox_control.test_study
python3 -B -S -m paper.astra_next.mailbox_control.study
~~~

The [reader](study.py) verifies the two seals and complete 4,320-call grid. It uses the [file audit](../file_audit/README.md) and [mechanical audit](../mech_audit/README.md) to reconstruct deliveries from shared receipts. It checks the resulting totals against [paired](../paired/README.md) and mechanical results. The [full report](results.json) uses tenths for view masses and physical counts in the separate confirmation analysis. It includes ideal, named and unambiguous execution for every control. The synthetic tests enumerate all 52 partitions of five histories and every decoder for the tested confirmation pairs.

[Changing prices and projects](PRICES.md) gives exact cost thresholds, every nonempty subset of owners and examples where the same menu action accompanies different Edit replies.
