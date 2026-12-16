# Independent check of the JavaScript import control

Run from the repository root with Python 3.11+ and the standard library.

```sh
python3 -I -B -S paper/astra_next/js_import_audit/verify.py
python3 -I -B -S paper/astra_next/js_import_audit/test_verify.py
```

The verifier checks the two sealed JavaScript rosters and event chains, extracts the 560 Edit replies, and rebuilds the original and restored source bytes. It looks up the recorded returns by evaluator, binary, task, source digest and ordered input. It checks all eight original examples plus the ninth probe, including repeated submissions. It recomputes preservation and repair in tenths for every task, view and profile, then compares the trial links and both copies of the [report](../js_import/results.json).

Of 66 eligible Qwen3 calls, restoring the import retained the installed behavior on 32, switched it on 14 and matched neither reference on 20. Granite had no eligible calls. The ninth example removed no passes. Relative to the original submissions, restoring gained 23 expected successes and keeping the installation on those same calls gained 33.

The 45 restored file-input checks include 36 IDs also found in the earlier receipts. The verifier checks shared returns for agreement and pins the combined raw return map to detect changes that leave scores unchanged. This is a consistency check on the sealed pilot. It cannot authenticate the executions. Neither command runs JavaScript, imports study code or writes evidence. The tests corrupt copies in memory.
