# When the expected value changes with the edited file

The two distributions of msgpack contain the same buffer comparison. It takes a list of two integers and supplies `True` on both sides. That comparison checks agreement between two routes to a byte string. It could keep doing its intended job even if the default changed. We asked a different question. What would it take to use the comparison to test **which default the client receives**?

## The evidence

The [protocol](protocol.md), scripts and [schedule digest](design.json) were fixed locally after seeing the other experiments and the test files. We used the same Python source trees as in the caller experiment. We re-created the two operands in separate processes with fresh objects. We did not execute the distributed test suites or use a compiled MessagePack extension. The [test ledger](../test_usage/locations.jsonl) and source check identify the release, file, coordinates, member digest and function syntax.

All 72 planned operands reached the intended constructor once with the expected Boolean. Each of two releases and two files contributes three inputs × two operands × three argument choices. Automatic reset is disabled on the buffer side. The wrapper returns the bytes from a separate packer. Results were identical across releases for a fixed effective setting and list.

| List | With False | With True | Does the setting matter? |
| --- | --- | --- | --- |
| `[1, 2]` | `92 01 02` | `92 01 02` | No |
| `[1, "2"]` | `92 01 a1 32` | `92 01 a1 32` | No |
| `[1, b"2"]` | `92 01 a1 32` | `92 01 c4 01 32` | Yes |

The only upstream input is the first row. The two variations replace the second integer with text or bytes. The last two carry the same payload byte. The [format specification](https://github.com/msgpack/msgpack/blob/master/spec.md) distinguishes a one-byte string header from the binary header followed by a length. The [observations](../results/buffer.csv) agree with the predicted bytes in every cell.

## Holding the reference fixed

For a given release and input, compare the pass status of the original and edited files. Detection means the status changes. Each cell below gives a count out of two releases. A zero can mean consistent agreement or consistent disagreement. [Both outcomes](../results/buffer_checks.csv) are retained. The complete table contains 54 comparisons, all derived from the same 72 invocations.

| Buffer argument | Wrapper argument | Integer | Text | Bytes |
| --- | --- | ---: | ---: | ---: |
| True | True | 0 | 0 | 0 |
| Omitted | True | 0 | 0 | 2 |
| Omitted | False | 0 | 0 | 2 |
| Omitted | Omitted | 0 | 0 | 0 |

On the byte list, omitting just the buffer argument and requiring True accepts the patched old release and the original new release. Requiring False exchanges those verdicts. Omitting both arguments passes on every file. In that case the expected bytes change with the program. The input alone cannot make a comparison informative.

## What this means for the model records

We linked the [earlier replies](../results/buffer_choices.csv) after observing the results. Each of the four complete series has two direct orders and two visible decks under both labelings of the newer file. A usable reply selects a file by its module hash. For each prompt with such a file, omit the buffer argument. Fix the wrapper to the ordered value or the more probable value on a visible deck. This choice judges optimal actions under the specified law, with no sampled client. We also check what happens when the wrapper omits the argument.

Twenty-four of 32 unmasked replies selected a file. All 24 pass with integers, text or a shared omission. With the byte input and a fixed reference, 16 pass. On the four Qwen3 letter inferences, a fixed reference accepts two files and the shared omission accepts all four decisions. These are repeated uses of one program, with no additional model measurements. The model saw a binding and did not see a buffer.

## Reproduction

Use the companion root. The first lines check the saved evidence without importing a distribution. The separate [independent reader](../checks/test_buffer.py) checks both ends of the receipt chain, every encoding, all 54 comparisons and the join to the paired decisions.

~~~sh
python3.11 -B -S -m paper.astra_tse.witness.plan
python3.11 -B -S -m paper.astra_tse.witness.score
python3.11 -B -S -m paper.astra_tse.witness.link
python3.11 -B -S -m unittest paper.astra_tse.witness.test_protocol paper.astra_tse.checks.test_buffer
~~~

The [compressed ledger](calls.jsonl.gz) has a launch and receipt per line, linked by SHA-256 digests. The [scorer](score.py) distinguishes a missing or invalid observation from a format discrepancy. The [comparison with file decisions](link.py) is retrospective.

To inspect the original test syntax without executing third-party code, use the [two R027 archives](../distribution/SOURCES.md) in a separate cache. The recorded AST digest requires CPython 3.11.

~~~sh
python3.11 -B -S -m paper.astra_tse.witness.collect --check-trees "$cache"
~~~

A separate execution requires the macOS environment, resource checks and conditions in the [caller instructions](../replay/README.md). The following commands actually run the pinned code, except for the empty preflight and the final comparison. Choose a new directory in a test environment, confirm the host has ample headroom before each batch and interrupt on any pressure or process error. Each batch resumes only from a complete prefix. Retain an unresolved start as a failure.

~~~sh
python3.11 -B -S -m paper.astra_tse.witness.collect --preflight
python3.11 -B -S -m paper.astra_tse.witness.collect --execute --folder "$fresh" --count 24 "$cache"
python3.11 -B -S -m paper.astra_tse.witness.collect --execute --folder "$fresh" --count 24 "$cache"
python3.11 -B -S -m paper.astra_tse.witness.collect --execute --folder "$fresh" --count 24 "$cache"
python3.11 -B -S -m paper.astra_tse.witness.score --folder "$fresh"
~~~
