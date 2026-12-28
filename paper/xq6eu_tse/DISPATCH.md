# Did each answer select the program that was scored?

**Retrospective execution check, 26–27 December 2026 UTC.** The original study executed the two clients and explicit calls on a fixed split, then looked up the selected file's recorded outcomes. The measured task asked the models only to select between supplied files. The [new verification plan](DECISION_REPLAY_PLAN.md) was committed after the results were known and before this execution. It asks whether running the selected file for every main inference answer reproduces that lookup. It cannot provide independent experimental units or repair a loader deviation.

## From one reply to a series of calls

Take OLMo at sequence 1686. The [original S8 file](../caller_study/output/Intent/S8_File.zip) contains `Inputs/Runs/c22m1/result/panel/olmo.jsonl.gz`. The launch and terminal occupy lines 3371 and 3372 after decompression. The UID `P03.posterior.0.0.0.9.0.-1` denotes the first probability-row order, with letter A mapped to file zero. The recorded JSON answer `"A"` selected the wrapper whose default is `multiline_strings=False`.

Line 10 of [the new receipt](evidence/dispatch.jsonl) identifies that batch. Each decision lists the original sequence number, chosen file index and nine indices into the batch's outcome dictionary. The reference and keyword-override arrays have ten entries. The initial entry is calibration and is absent from the nine default calls. The check matches either reference. On the withheld inputs, the returned results differ from the other setting at positions 2, 3, 4, 6, 7 and 8 in one-based withheld order. The original request masses give expected loss (1/10)(6/8) = 3/40 and a joint false-pass probability of 1/10.

At 1689 only the order of the probability rows changes. The JSON answer `"B"` selected `True`. The check still passes and the expected loss becomes 27/40. A readback of the carriage-return case makes the outcome difference visible to a TOML reader. These two posterior decisions are outside H1. Inspect 1684 for a hidden reply under the same observation. The trace separately lists its risks at each of the two stated rates. At 1560 the calibration is ambiguous. Both latent rates give loss 5/16. At 794 the selected client raises an allowed `ValueError` on five withheld calls.

```sh
python3.11 -ISB paper/xq6eu_tse/dispatch.py
python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace olmo 1686
python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace olmo 1689
python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace olmo 1684
python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace olmo 1560
python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace olmo 794
```

## Coverage and result

The three original client-driver failures recurred before the adapted batches. P01 raised `PermissionError` during `uname`, P15 raised `ValueError` during the original type check and P23 raised `NotADirectoryError` opening package data. The exception and final frame in each case agree with the private logs. Only the file basename, function and line are retained here. A failed driver is an unscored attempt. A specified exception returned to a working driver is a scored outcome.

The 117 fresh adapted processes cover the ordered 30 projects and three profiles. Each project and profile used a single batch except P15, which used nine batches of six decisions and one of two. The [summary](results/dispatch.json) separates the three failed attempts from successful batches. Call counts in the latter are as follows.

* **4,788 decisions.** All main inference decisions, including those of the profile that missed a control margin. There were 1,440 controls and 8,306 supplementary prompts outside the replay.
* **43,092 selected-file calls.** One check and eight withheld inputs per decision. All checks returned values. On withheld inputs, 812 calls produced allowed exceptions. Repeated uses of the same input do not represent distinct tests.
* **2,340 explicit references and 2,340 overrides.** Each candidate was called with the other file's setting supplied by keyword. Its result always matched the explicitly supplied setting. The interventions cover calibration, check and all eight withheld inputs.
* **47,772 calls overall.** No arguments changed in place under the measured before/after encoding. No code from a reply was invoked. We observed no mismatch of a selected file with its own explicit setting.

The [270 project, profile and condition summaries](results/dispatch.csv) reproduce the archived loss, probability of passing and joint false-pass probability. The new runs do not enter any original score. Counts of calls or file selections are useful for verification. Pooling them would weight observations, batches and projects differently from the registered contrast.

## How the check works

The [collector](dispatch_run.py) verifies the original driver, package metadata, wheel digests, dependent packages, panel, generated sources and split. For each batch it commits to the ordered UID, prompt and request hashes, raw reply, profile, source hashes, sequence and file index. The child receives the indices and no answer key of expected outputs. It calls the same functions in a shared process within batch, using a fresh deep copy of each argument. See the [three specific adjustments](DEVIATIONS.md). The original driver enforces read-only confinement, forbids network access, limits CPU time to six seconds and caps open descriptors at 96. The parent uses a 20-second timeout per child. Time spent waiting for resource checks is outside client run time. The maximum child peak was 103,984 KiB. Minimum disk space observed immediately before a launch was 14,966 MiB. The receipts retain the four reported pre-launch counters. The swap and reclaimable-memory gates were also evaluated at runtime.

A separate [reader](dispatch.py) reconstructs the order from the original journal and checks the binding, every reference and override, and each actual sequence of typed results. A returned value is stored as the digest of an ordered typed tree. For a raised exception the retained key is its registered class name. A fully qualified outer type is also compared between new calls. Input mutation is checked separately. The verifier rejects missing or unused outcome codes, disagreement under a keyword override, unlinked positions, incomplete batches and changed sources. It computes probabilities from request masses and compares all three quantities with the stored blocks. The [negative tests](test_dispatch.py) perturb copies of real records and check artificial edge cases.

The original S8 traces, the [two-order replay](evidence/reexecution.json) and this check all use the same library as both implementation and reference. Agreement cannot detect a defect shared by all three wrappers, prove correctness on unobserved inputs or identify what a caller actually wants. Reusing a process within a batch tests that order only. Retained digests attest equality relative to these records and cannot certify the remote machine or arbitrary future runs.

## Optional new client execution

This requires the full original checkout on macOS with CPython 3.11 and the existing macOS isolation mechanism. The portable package supports the read-only comparisons above. The following opt-in command uses a fresh directory and fetches 36 hash-pinned pure Python wheels, totaling 3,492,515 bytes. To avoid the download append `--wheel-dir DIRECTORY` to the first Python command, pointing to the complete set of local pinned wheels. No inference service is needed.

```sh
work=$(mktemp -d)
python3.11 -ISB paper/xq6eu_tse/dispatch_run.py --measure "$work/dispatch.jsonl"
python3.11 -ISB paper/xq6eu_tse/dispatch.py --check "$work/dispatch.jsonl"
```

Use `--progress --check "$work/dispatch.jsonl"` to validate only a recorded prefix after a resource interruption. This prints coverage, never writes study outputs and skips summaries of incomplete arms. The default check requires all batches. A different host can reject a driver or produce different failure details. Keep its log separate. A failure to reproduce a platform-specific error warrants inspection.
