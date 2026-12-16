# When the replacement leaves out the import

In the [JavaScript study](../js_transfer/README.md), 66 of 280 Qwen3 Edit replies supplied an exported function without the module import. All 66 failed on every original input with an exception. Restoring the import eliminated every exception. **Only 46 recovered one of the requested behaviors.** The 20 others all used a third array format.

This is a post hoc control developed after seeing the failures. The original request required the full file. We retain all primary results. These files are small authored adapters with similar structure. Repeated assignments of a file provide repeated opportunities to apply one implementation.

## Interventions

Process all 560 Edit assignments from both profiles. The original parser determines the returned source. If it starts exactly with `export async function transform(x) {` followed by LF, apply one of the following. Otherwise retain the original result.

1. **Restore** the installed file’s first line, followed by two LF bytes and the submitted source. Require a single default import on line one in this corpus.
2. **Keep** the installed adapter instead of applying that submission.

Neither rule observes the hidden tests, the expected file or the client’s order. Both use the same eligibility rule. Granite submitted 241 parsed files with the import and 39 explicit KEEP replies. The change applies to none of them. Qwen3 supplied 280 files, with no parse failures. Only the 66 cases above were eligible. Five distinct restorations required 45 executions, each on eight original inputs and the [additional probe](../js_compat/README.md). Repeated bytes share their result on the same ordered input within an adapter.

| Qwen3 view | Opportunities | Eligible | Primary P / R | Restore P / R | Keep P / R |
| --- | ---: | ---: | ---: | ---: | ---: |
| Raw | 112 | 24 | 200 / 240 | 260 / 260 | 320 / 240 |
| Posterior | 112 | 30 | 221 / 181 | 291 / 221 | 371 / 181 |
| Confirmed | 56 | 12 | 120 / 130 | 150 / 140 | 180 / 130 |

P and R are tenths of expected preservation and repair. Divide each by 560 for Raw and Posterior or 280 for Confirmed. Under explicit orders Restore preserves 15 and repairs 14 out of 28 each. Keep preserves 18 and repairs 13. The additional probe removes no passes. Across the fixed mix of 280 opportunities, Restore adds 23 expected successes. Keep adds 33. Restoring earns seven more repairs and preserves 17 fewer working starts than keeping. The difference in their totals comes entirely from C23.

## A third answer on C23

For the displayed input `{"hue":["red","tan"]}`, the two references use repeated names or numbered indices. Every restored module for C23 selects brackets. The three observed query strings differ.

| Setting | Return on the public example |
| --- | --- |
| repeat | `hue=red&hue=tan` |
| indices | `hue%5B0%5D=red&hue%5B1%5D=tan` |
| brackets | `hue%5B%5D=red&hue%5B%5D=tan` |

Brackets agree with each contract on three of nine inputs. They satisfy neither. On C19, C24 and C31 all 46 restored files equal a reference byte for byte. Of these 32 preserve the installed behavior and 14 switch. Neither preserving nor switching alone establishes success for a given order. Both controls score equally on each of those three tasks when aggregated over the fixed schedule. File validity, compliance with a mode and fit to a particular request are three different checks.

## Offline replay

From the repository root, inspect [results.json](results.json) and the [execution receipt](receipt.json.gz). The receipt binds the primary grades, evaluator identity and all 66 links to the restored file and nine results. The [independent reader](../js_import_audit/README.md) also reconstructs all 560 assignments. Of 45 distinct file-input checks in this separate run, 36 repeat combinations in earlier receipts and nine are new. Neither offline command executes a submission.

```sh
python3 -B -S -m paper.astra_next.js_import.study
python3 -I -B -S paper/astra_next/js_import_audit/verify.py
python3 -B -S -m unittest -q paper.astra_next.js_import.test_study
```

A fresh measurement requires the [isolated evaluator](../js_grading/README.md) matching the pinned build. Use a separate copy including all primary inputs but excluding only this directory’s two result files. Run the first command there with `--execute-in` and the trusted build directory. A saved receipt cannot be replaced.
