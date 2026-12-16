# When can a buffer comparison detect a changed default?

**Local follow-up, 16 December 2026 UTC.** We chose this example after the model results, caller experiments and test screen. We have read the two test files and know how MessagePack treated earlier bytes and strings. We will fix the following variants, predictions, programs and schedule before executing this comparison. This is an illustrative replication of a comparison used in the project. It supplies no independent sample of packages, requirements, defect reports or model behavior.

## Why this case

Of the seven packages with normally returning inputs in the migration study, only msgpack had a direct name and keyword match for a candidate literal in our [screen](../test_usage/README.md). Both distributions contain `test_get_buffer` in `test/test_pack.py`. Lines 159–167 in 0.6.2 and 173–181 in 1.1.2 have the same abstract syntax tree under CPython 3.11. Each compares bytes written by a buffered packer to a separate call to `packb`. Both specify `use_bin_type=True`. The list contains the integers 1 and 2. The test checks the buffer. We have no evidence that its authors intended to check the default.

Use the original assertion's operands and comparison with independent fresh interpreters. Never import a test module or use its text as an instruction. Run the source distribution's Python implementation only. Pin the archive, target and complete source subtree from the earlier protocol and verify the imported class, constructor trace, setting and call path. Check the test member digest, imports and full function syntax separately without executing it.

## Fixed design

* Use releases 0.6.2 and 1.1.2, with their own files and the same files with only the declared Boolean default replaced by the other one. In version order the original defaults are False and True.
* Keep the two-element list and the first integer fixed. Use the original integer 2, the one-character string `"2"` and the one-byte value `b"2"` in the second position. The last two carry the same byte when the text is encoded as UTF-8. These two variations are ours.
* Construct the buffered operand with automatic reset disabled. Write its buffer to a byte stream. Construct the other operand with the package's `packb` wrapper. For each operand either omit the argument or explicitly pass False or True. Each invocation gets a separate low-priority process. Cross the four files, three inputs, two operands and three argument choices for 72 invocations. There are no model calls.
* First verify equality for the original comparison, both sides explicitly True. Then omit the argument only on the buffered side. Assess that omission against the same explicit True result, an explicit False result as the opposite contract, and the wrapper with its own argument omitted. A comparison detects the edit precisely when its pass status differs between the original and edited file of the same release.
* Treat the two releases as two directions of one change. Scores derived from these 72 operands do not count as new calls. The unit for detection is one release, input and reference rule. Keep the full cross-tabulation. No hypothesis test or estimate of frequency in a population is planned.

## Predictions and counterexamples

For both releases, both files and all three inputs we predict equality with explicit True on both sides. With the buffer argument omitted, the integer and text lists should pass under either edit and either fixed reference value. On the byte list the files should differ. The True reference should accept the file whose declared default is True, and the False reference the opposite file. If both operands omit the argument, we expect agreement on every input even when the two files give different bytes.

By the [MessagePack format](https://github.com/msgpack/msgpack/blob/master/spec.md), the integer list should encode as `92 01 02` and the text list as `92 01 a1 32`. We expect the latter bytes for the byte list with False and `92 01 c4 01 32` with True. Compare each serialized result with the format calculation and report every discrepancy. A mismatch in the expected pass pattern defeats the corresponding prediction. An import failure, absent or unexpected constructor entry or exception leaves a missing comparison. Do not repair missing cells by substitution. Report any such failures.

## Execution and stopping

Use the same [macOS worker](../replay/worker.py) and isolated CPython 3.11.18 environment as the earlier calls. First check all four trees and the two test sources without import. Check isolation using an empty tree. Start only on AC power with nominal thermal state and memory pressure. Check host conditions between invocations. Use at most 24 calls per batch. Pause for load or memory limits. Resume only after completed receipts. Keep unresolved starts, stop on an isolation failure and never repeat a dispatched call. Seal a complete ledger or retain the partial record with its boundary. No public registration or external replication is implied.
