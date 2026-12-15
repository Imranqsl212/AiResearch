# Offline model usage audit

[The frozen budgets](plans.md) and [detailed plan snapshot](plans.json) account for scheduled work. They include the conditional module study. A freeze alone says nothing about whether a call ran.

Run from the checkout root with Python 3.10 or newer. This package uses the standard library, imports no planner, collector or scorer, and never calls a model or executes a reply.

```sh
python3 -B -S -m unittest -q paper.astra_next.usage.test_usage
python3 -B -S -m paper.astra_next.usage --plans
python3 -B -S -m paper.astra_next.usage --plans --write
```

The tests use synthetic fixtures. The plan commands do not inspect seals or events. The first prints Markdown and the second refreshes `plans.json` and `plans.md` here.

Once all waves have closed, generate the complete audit and then compare both files byte for byte.

```sh
python3 -B -S -m paper.astra_next.usage --write
python3 -B -S -m paper.astra_next.usage
```

Both full commands require every wave, including any conditional wave with a frozen plan, to have a valid seal and complete archive. They stop before opening any archive if a seal is absent. The outputs are `usage.json` and `usage.md`. A missing or changed output fails comparison.

When some waves remain unsealed, use an explicitly incomplete view.

```sh
python3 -B -S -m paper.astra_next.usage --partial
python3 -B -S -m paper.astra_next.usage --partial --write
```

These commands print the partial report or write separate `partial.json` and `partial.md` files. An unsealed wave contributes its planned budget and has unknown measured usage. This includes an archive without a seal. A seal without a valid complete archive fails even in partial mode. The reader never opens a live journal, grade file or result summary.

## What the audit verifies

- Every directory in `runs/` needs a freeze and compressed plan. [The protocol table](protocols.py) independently specifies the expected wave names, model tags and manifest digests, seed, service version, context size and assignment counts at each output limit. A missing registered wave fails. An additional wave using the same collector and profiles receives the generic checks and is listed separately until its design is registered.
- The reader checks the current bytes of `record.py`, `collect.py` and each registered protocol against frozen hashes. Other source digests are checked for form only. A canonical freeze digest binds the full header. Hashes detect inconsistencies but provide no independent authentication or proof of preregistration.
- For each canonical plan line, the reader reconstructs the assignment ID from the wave and metadata, the exact user text digest and the wire request digest. The latter covers model, user message, options, optional schema, streaming setting and keep-alive. The output ceiling is the sum of the per-call decoding limits. A repeated wire digest can belong to different assignments. Each assignment counts once. The repeated groups in the JSON identify the relevant waves and arms.
- Sealed replay checks the seal against the header and uncompressed archive. Every position must have one matching start and one terminal receipt in sequence. The reader checks the previous-record chain, first attempt identifier, no-resend flag, model fields, counters, body checksum and UTC ordering. It discards reply text and its digest after validation. The report contains no prompts, responses or performance grades.
- A frozen tag and local manifest digest identify the intended profile. The collector checks local tags and the Ollama version at startup, periodically and at close. The receipt repeats the intended manifest and version and records the returned model name. These records cannot establish which weights or runtime executed every request, or guarantee reproducible decoding.

## How to read the numbers

**Coverage.** Planned totals span all frozen assignments. Observed totals use only fully sealed waves. Compare generated tokens to the ceiling for those same calls. A missing wave's receipts contribute no measured quantity. Totals across models count service-reported tokens under different tokenizers. They convey neither equivalent text lengths nor financial costs.

**Time.** UTC is authoritative. Asia/Bishkek is UTC+06:00 throughout the December 2026 study. Date counts use request starts, so a call starting at 18:00 UTC belongs to the following local date. Freeze order and actual start order are separate. Chronological blocks group adjacent recorded requests from one wave. Their boundaries do not identify service restarts.

Each recorded request must start after or at its freeze, end after or at its start, and finish before or at the next start. Interleaving whole waves is allowed. The span from the earliest start to the latest finish must equal summed request intervals plus intervening gaps. A subset's gaps can contain other waves, pauses or setup. In partial mode those gaps can also include unsealed calls.

The collector timestamps a start before journaling. Its monotonic timer begins just before the local chat request and ends just after recording the UTC finish. The audit keeps these clocks separate and counts negative wall-minus-client differences. It reports nearest-rank p50 and p95, integer microseconds for the client and UTC intervals, and nanoseconds for service load, prefill and decode. Missing service counters stay missing. Service phases are never added to client time. A repeated prefix can benefit from caching even across independent one-turn requests. Timing differences cannot be attributed to model architecture alone.

**Windows.** Recorded starts before a stated opening or at or after a cutoff are flagged. A finish past the cutoff is reported separately. For the [conditional module study](../module_scope/README.md), the launch deadline applies once across both profiles. The audit compares their earliest recorded start with the last receipt from waves frozen earlier. It leaves a comparison unknown when required seals are missing. Receipt times cannot prove when a seal was created or a request reached the service.

**Length and context.** The input counter is the service's `prompt_eval_count`. The output counter is `eval_count`, which the collector stores as zero if absent. The service's `length` reason and hitting the output cap are separate diagnostics. Neither establishes prompt truncation. The audit subtracts reported input plus actual output from the context size, then repeats the calculation using the entire output allowance. It counts equality and overflow separately. Prefix reuse, tokenization, template overhead and service-side clipping can affect what is represented. Positive remaining space cannot prove that all supplied input was visible.
