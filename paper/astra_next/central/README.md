# A small, offline check of the pilot table

The [reader](reader.py) accepts one derived CSV containing 4,320 file and selection grades, with no model text, code, test inputs, project files or external services. [Field definitions and arithmetic](READ.md) travel with it. The [builder](derive.py) only admits a complete independent ledger and checks the resulting guarded and strict totals against the main scorer. Distinguish reproducing arithmetic from verifying the grades themselves. Use the full package and [independent recount](../recount_transfer/README.md) for the latter.

In the repository or a full review copy with Python 3.11 or newer, from its root, use

~~~sh
make -f paper/astra_next/Makefile central
~~~

This constructs and runs the archive in a temporary directory. It checks that running directly from the ZIP or extracting it yields the same table. To keep a new copy, use the following in a writable workspace with no previously exported table. Retain the entire study for receipt checking.

~~~sh
python3 -B -S -m paper.astra_next.central.derive --write
python3 -I -B -S paper/astra_next/output/replication/table.zip --all --projects
~~~

The separate ZIP uses six uncompressed entries and fixed metadata. It is not nested in scientific review packages. Verify its digest against a trusted copy. Extract the files to inspect the program and all rows in plain text. Unusable replies, denied splices and failures on both tasks remain distinct. The [synthetic controls](test_table.py) check corrupted data, exact treatment weights, altered tables and cross-implementation agreement without opening a response log.
