# Verify the ten-project Python table from sealed responses

Run this from the extracted copy or checkout root with Python 3.11 or later. Both transfer profiles and the execution records suffice. Later experiments can still be open. The [checker](verify.py) needs the standard library and writable temporary space. It uses no Git checkout, project installation, model, network service or TeX installation.

~~~sh
python3 -I -B -S paper/astra_next/table_check/verify.py
~~~

A successful run prints the table number and all six rows of the table called **delivered** in the [article index](../article/index.json). The checker compares the header, row labels and 66 numerical cells with the index, the [anonymous Markdown](../article/blind.md) and the [LaTeX](../article/blind.tex). The table number comes from the index so a change in section order does not change the check. A mismatch exits with a nonzero status.

The checker puts the new count report and trial ledger in a private temporary directory and removes it on exit. To choose the parent directory, set WORK to an existing writable folder outside the review copy and run

~~~sh
python3 -I -B -S paper/astra_next/table_check/verify.py --temp-dir "$WORK"
~~~

## What enters this calculation

1. A fresh Python process runs the [independent transfer recount](../recount_transfer/recount.py) on both complete transfer waves. It uses the seven pinned reference files listed in that script, the plan, freeze, event and seal files for each wave, and the saved transfer execution observations. See the [recount protocol](../recount_transfer/README.md) for the checks on assignments, answer parsing, project tests and receipts. The checker matches each profile name and model digest to the printed model label.
2. The checker reads the newly generated ledger, requires all 4,320 distinct assignments and recalculates both client probabilities in tenths. For Raw, Count and Post the producer gets one unit per matching card. Masked splits the ten units evenly. A binding reply places all ten on the requested mode.
3. Invalid replies and rejected edits retain the installation. An admitted edit satisfying neither mode earns zero. Mask P and Mask R each use 200 units. Raw P and Raw R each use 1,000. The two gains subtract Masked from Raw in percentage points. Each E divides the sum of both credits by 2,000. Told P and Told R count successful binding orders out of 40 each. All displayed values are computed with integers.

The checker reads no archived grades, count report, trial ledger or primary score table. It runs no submitted program. It relies on the archived execution observations and cannot authenticate their origin. It checks the table in the text sources. The [PDF check](../article/README.md) and complete review manifest are separate checks. For arithmetic alone, see the [small grade archive](../central/README.md).

## Synthetic controls

~~~sh
python3 -B -S -m unittest -v paper.astra_next.table_check.test_verify
~~~

The [tests](test_verify.py) use artificial replies and execution results. They check unequal gains, guard behavior, failed edits, swapped profiles, missing and repeated assignments, and changed document cells. One test runs the command in a temporary review copy containing only the two scripts, reference fixtures, synthetic records and three article files. It compares the full file inventory before and after the run.
