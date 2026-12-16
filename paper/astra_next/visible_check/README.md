# Independent recount of public-example decisions

Run with Python 3.11+ and the standard library. These examples start at the archive root. The reader locates its inputs relative to its own file, so an absolute script path works from any directory.

```sh
python3 -I -B -S paper/astra_next/visible_check/verify.py
python3 -I -B -S paper/astra_next/visible_check/verify.py --compare /path/to/report.json
```

The first command prints the dictionary returned by `recount()`. The second requires exact agreement with the supplied report’s `totals` field across all 36 cells.

The reader verifies both sealed rosters and event chains. It extracts 521 files and 39 KEEP replies from 560 Edit assignments. It reconstructs the installed return from the [recorded public checks](../js_handoff/installed.json) and reads the displayed return from each prompt. Raw follows the display when the active runner matched more than five times. Posterior uses the printed probabilities. Confirmed follows the client’s order.

When the decision calls for change, Blind ships any parsed file. Exact requires a successful return matching a displayed alternative. If the displayed value equals the installed value, Contrast also accepts any successful different return. Otherwise the installation stays in place. KEEP, incomplete and malformed replies supply no file. Each policy runs with and without [restoring the import](../js_import/README.md).

Only after choosing does the reader compare the full return vectors with both modes. `ship` counts accepted files, including unchanged source. `keep`, `fix` and `other` partition **all** assignments by delivered behavior. `p` and `r` are preservation and repair in tenths. The suffix `9` adds the ninth input to the original eight. No classification changed on adding it.

With restoration, Qwen3’s Contrast policy accepted 67 files across the three views. Five matched neither mode, all on C23. The displayed value equaled the installed value on those five assignments, so the prompt gave no example of the requested alternative. A further five changed returns contradicted a displayed alternative and were rejected.

This post hoc check reads saved values without importing the study code or running JavaScript. Checksums bind the evidence but cannot establish how the executions were obtained or how the files behave on untested inputs. In-memory tests rejected altered prompts, replies, rehashed returns, inputs, duplicate fields, conflicting returns and a one-unit change to a report count. Synthetic checks covered malformed fences, exceptions, distinct JSON values such as `false` and `0`, and a ninth-input failure after eight passes.
