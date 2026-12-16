# Independent check of the ninth example

From the repository root, use Python 3.11+ with the standard library. The default and `--self-test` use public examples and synthetic records in memory. They exercise repeated files, invalid deliveries, failed edits, losses to another mode or value, timeouts, zero-cost losses and corrupted records.

```sh
python3 -I -B -S paper/astra_next/ninth_check/verify.py --self-test
```

After both [primary](../js_transfer/README.md) grade archives and results files and the [secondary](../js_compat/README.md) archive exist, run the read-only check.

```sh
python3 -I -B -S paper/astra_next/ninth_check/verify.py --sealed
```

The verifier rebuilds both rosters and checks the archive bindings. It compares every file's recorded returns to both references, checks each trial's three modes (eight, ninth alone and combined), then verifies the primary edit counts and all 180 secondary summary cells. A file retains credit only for its original mode. Loss fractions use passing files as the denominator. Guarded and strict success use all edit opportunities. The command prints overall totals for each profile and the pooled sample.

The check trusts delivery parsing, source digests and recorded executions. It reads no response logs, imports no study code and runs no JavaScript. Checksums can detect accidental changes. They cannot authenticate an execution.
