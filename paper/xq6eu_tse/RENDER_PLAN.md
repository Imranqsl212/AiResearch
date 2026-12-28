# Diagnostic plan for recorded prompt lengths

Written on 26 December 2026, after the original results, the stream checks
(including the length extrema), the renderer source inspection and the initial
OLMo tokenizer hash comparison. This is a retrospective consistency check.
It cannot identify tokens uniquely or extend the registered comparison.

1. Use only archived requests, public metadata and source. Never start the
   models, run third-party templates, retrieve tensor values or send prompts.
   Check the engine archive against the GitHub release. Check small registry
   objects against the frozen manifest pins. Use byte ranges and bounded parsing
   to compare tokenizer metadata with the worker's reported fingerprints.
2. For every matching profile, attempt a clean-room count using the vocabulary,
   merge ranks or scores, special-token flags, and wrappers specified in the
   release source or the pinned template. Restrict scope to these messages,
   with no tools or caller-provided system message. Derive framing from the
   source before comparing to journal lengths. Document unsupported cases,
   ambiguity and any changes after examining failures.
3. Tabulate exact length matches and residuals (recorded minus reconstructed)
   per lane. Compare with just the user content under the same tokenizer.
   Separately pair repeated and main requests by profile and UID and compare
   wire hashes and counts. Keep every logged count, including invalid replies.
   Report all nonzero differences even when the direction is constant.
4. Do not use a fitted offset, change a registered prompt, select cases by
   response or use this to rule out model-side truncation, hidden state, or
   unobserved differences in the binary. Matching counts cannot demonstrate a
   byte-identical token stream. Do not use agreement to validate the Rnj
   attention override or reinterpret the primary estimate.
