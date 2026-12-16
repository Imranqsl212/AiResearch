# Independent check of the caller test

From the repository root, run the frozen-plan check with

~~~sh
python3 -IBS paper/astra_next/caller_check/verify.py
~~~

This reads only the two frozen plans and headers. It reconstructs each assignment from the displayed code, output, runner names and counted log matches, compares it with the metadata, and checks synthetic perfect, reversed, constant and incomplete choices. The two header digests pin the original rosters. The reader uses only the standard library.

After **both runs have verified seals**, add `--sealed` to emit one JSON object on stdout. Both seals, stream hashes and counts must match before decoding any events. Both receipt chains must pass before scoring. The reader accepts a stopped response whose JSON object contains only `answer` with value A or B.

* `caller.up` counts switches from inverting to following as the active runner goes from one match to nine. `down` is the reverse. Invalid pairs contribute zero to `net`. The two signs in `joint` give the Iris-high and Opal-high results in that order. `all_eight` requires success on conflict and agreement. `raw_to` pairs conflict quartet successes by layout.
* `dimensions` uses 128 squares, 64 cubes and 32 four-dimensional cubes per arm. A layout can have its own coefficients. A degree below the dimension by one excludes precisely parity and its complement. For an omitted factor, each edge along that axis needs one edit exactly when both endpoints have equal correctness, since the target flips. The reader minimizes over axes for each completion.
* `changes` and `exact` give lower and upper totals across completions. `best` and `worst` give histograms of minimum and maximum distance by group. The possible perfect and opposite counts are separate upper bounds.
