# A small, offline check of the pilot table

The [reader](reader.py) accepts one derived CSV containing 4,320 file and selection grades, with no model text, code, test inputs, project files or external services. [Field definitions and arithmetic](READ.md) travel with it. The [builder](derive.py) only admits a complete independent ledger and checks the resulting guarded and strict totals against the main scorer. Distinguish reproducing arithmetic from verifying the grades themselves. Use the full package and [independent recount](../recount_transfer/README.md) for the latter.

To rebuild the six delivery rows from sealed responses and execution records, use the [independent table check](../table_check/README.md). It consumes neither the distributed grade ledger nor the study's score tables. The following target runs this check first and then checks the smaller grade-only ZIP.

In the repository or a full review copy with Python 3.11 or newer, from its root, use

~~~sh
make -f paper/astra_next/Makefile central
~~~

The second step constructs and runs the archive in a temporary directory. It checks that running directly from the ZIP or extracting it yields the same table. To keep a new copy outside the review package, choose a fresh destination. Retain the entire study for receipt checking.

~~~sh
WORK=$(mktemp -d)
python3 -B -S -m paper.astra_next.central.derive --output "$WORK/table.zip"
python3 -I -B -S "$WORK/table.zip" --all --projects
~~~

The separate ZIP uses six uncompressed entries and fixed metadata. It is not nested in scientific review packages. Verify its digest against a trusted copy. Extract the files to inspect the program and all rows in plain text. Unusable replies, denied splices and failures on both tasks remain distinct. The [synthetic controls](test_table.py) check corrupted data, exact treatment weights, altered tables and cross-implementation agreement without opening a response log.
