# Grading compact Python edits

The [adapter](grade.py) handles one direct project response at a time. The toy transport checks are separate. All [tests](test_grade.py) use fabricated replies, files and bank results.

## One response

`grade(r, end, bank)` expects a frozen trial with `trial_id` and `meta` from the [project plan](../compact/design.py). Each profile has 40 contexts with five Raw rates, one Masked assignment and both Confirmed orders. The caller verifies the roster and event chain. A received `end` supplies `finish` (`stop` or `length`) and UTF-8 response text in `response`. The adapter checks `trial_id` and `response_sha256` when present. Missing events, corrupt envelopes, mismatched files and missing execution receipts are errors outside the delivery counts.

Only the installed excerpt, entry name, finish reason and exact text enter [delivery](../compact_design/patch.py). An admissible file goes to `bank.evaluate(uid, start, source)` before assigning credit. Neither step receives the order, the producer or the evidence. The caller supplies and closes the [transfer Bank](../transfer/grade.py), which owns isolated checks and tree integration. Use the compact study's own execution receipt for replay. The adapter never constructs a bank or executes code itself.

The flat result retains the transfer metadata, optional profile, arm and block, trial ID and finish reason. SHA-256 covers exact response bytes (`text_sha256`), canonical [record.dump](../record.py) of `[finish, response]` (`receipt_sha256`) and UTF-8 excerpt bytes (`installed_sha256`, `file_sha256`, `guarded_file_sha256`). It records the decoded pair count when available and a failure reason on rejection.

| `kind` | Delivery | Strict | Guarded |
| --- | --- | --- | --- |
| `truncated`, `invalid`, `location`, `rejected` | Length limit, malformed reply, failed search, or inadmissible splice | No file or mode | Installed file and mode |
| `keep`, `same` | Empty array or nonempty edits leaving bytes unchanged | Verified installation | Same |
| `change` | Admitted change | Inserted file and its joint result | Same, including failed checks |

`valid` indicates admission. `strict` equals `joint` and `guarded` applies the delivery rule above. Both use numeric sides 0 or 1, with JSON null for neither. Admitted records retain `details`, `integration`, and the original primary, independent, complete, upstream and joint scores. A suite passing both sides can support a unique complete result even when the upstream score alone is null.

## Direct Confirmed pairs

`confirmed_losses(rows)` accepts two direct grades in either order from the same profile and context. It orders them by the displayed A/B letters and returns `strict` and `guarded` dictionaries with [loss counts](../compact_design/accounting.py) for `receipt`, `insertion`, `behavior` and `assignment`. They sum to the number of unserved orders. Hash equality stands for byte equality. Use `text_sha256` separately for the text-only comparison. Two identical replies can lead to different deliveries if only one hit its output cap.

Run from the repository root with Python 3.11 or newer.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.compact_eval.test_grade
~~~
