# Check the JavaScript reply bound

Use Python 3.11 or later from the repository or extracted review root. Both commands run offline without a model or JavaScript evaluator.

~~~sh
python3 -B -S -m paper.astra_next.js_bound_check
python3 -B -S -m unittest -q paper.astra_next.js_bound_check.test_verify
~~~

The first command verifies [the editor controls](../js_handoff/PROTOCOL.md). It scans the 28 installed adapters for a single Boolean option, reconstructs the proposed bytes and replays all 207 archived outputs for the 23 changes. It checks the [ninth example](../ninth_check/README.md) after intersecting the two possible behaviors with the answers to the first eight. A declined order keeps the installed file. The control digest was recorded before inspecting model results. Tests use the authored controls, frozen prompts and synthetic choices.

Once **both** JavaScript profiles have complete seals, primary grades and summaries, and the handoff report has been generated, run

~~~sh
python3 -B -S -m paper.astra_next.js_bound_check --sealed
~~~

The [independent reader](../recount_other/README.md) validates each plan, recovers installations, outputs and assignments from the prompts, authenticates the response chains and reconstructs grades from archived per-input executions. The audit joins One and Edit on the same task, installation, producer, view and match count. Invalid responses retain the installation. A parsed file implementing neither mode earns zero.

Each uncertain request contributes ten equally weighted possibilities for the target. Group these by the fixed task context and exact reply string, including whitespace. Award the larger of the two target masses in each group. Repeat with the finish flag added to the observable information. The sum must equal nine tenths per assignment less eight tenths per pair with an identical observation. If equal text can lead to different deployments, use the second bound in the delivery decomposition. The reported gap always compares One plus the editor to the text-only bound. Confirmed requests have no paired decoder bound.

The checker compares all 90 summary cells across two profiles, three views and fifteen package selections per view. It also checks the full-sample One and Edit marginals against the primary summaries. Masses use integer tenths. It writes nothing and cannot establish whether an alternative implementation would work on untested inputs.
