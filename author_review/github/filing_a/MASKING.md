# Masking, input overlap and the OLMo context limit

**Proposed attachment A.** [The checker](masking.py) is offline. It has no retrieval, model, execution, submission or permission function. The [accelerated rules](../accelerated/RULES.md) govern timing, eligibility, access and missingness. This document fixes the mechanical checks. Two independent source curators still have to justify the packet and verify the preserved evidence.

## Status and reproducibility

The synthetic regression suite uses CPython 3.11 and the standard library. Run it from the directory containing this file.

```sh
python3.11 -ISB test_masking.py -q
```

The suite checks extraction, layout identities, fingerprint failures, token counting on a tiny artificial vocabulary, the exact 8,168-token boundary, duplicate evidence and the single replacement rule. One test substitutes synthetic pins inside a scoped mock. Another verifies that the actual pinned path rejects synthetic materials. The tests read only the public profile and request fields from the sibling design manifest. Passing these tests does not provide any of the required authorizations or attest to a working host.

The separate [static artifact checker](artifacts.py) can replay the same synthetic task with the pinned OLMo metadata prefix and renderer source. The [recorded projection](synthetic.json) contains 151 wrapped input tokens in each of four distinct layouts. It uses the historical template fingerprint. The prefix check does not verify the full installed model. The installation check inspects staged files. Both still require independent physical host verification.

## Evidence for the context check before A

Archive the authorized profile on the approved physical host under the [manifest](../accelerated/manifest.json). Independently verify the complete model layers, engine, registry identity, software environment and rights. Obtain all three materials below using the approved offline installation. Keep their provenance and exact bytes in the restricted store.

1. Supply `tokenizer` as the full dictionary of keys beginning with `tokenizer.` from the pinned verbose model information. Keep the integer score representation used by the recorded projection. Exclude the separate chat template. A GGUF-derived projection is useful for independent reconciliation. The historical OLMo projection had 100,278 tokens and 100,000 merges.
2. Supply `template` as the exact UTF-8 bytes of the reported template field. Do not add a newline, strip whitespace or substitute the Go renderer source. Its digest is separate from the framing digest.
3. Supply `framing` as the tuple of prefix and suffix strings emitted around a single user message by the locked OLMo renderer, with no supplied system message, functions, history or tools. The prefix contains the renderer's default system text, no-functions text, empty function list and user header. The suffix includes the assistant header. Reconstruct it from the pinned release source and compare with the authorized installation. Do not send an inference request to obtain this information.

The historical pin for the rendered pair is the `main/olmo` framing commitment in the XQ6EU token audit. The three material fingerprints and the design fingerprints in the checker are fixed. The dictionary and pair encodings use compact sorted-key UTF-8 JSON without a trailing newline. The template uses its bytes directly. Missing data, parser failures, a digest mismatch or an unsupported profile leave the check incomplete. A metadata prefix or count match cannot prove the identity of installed weights or actual served tokens.

The counter implements the locked GPT-2 byte alphabet with llama-bpe splitting and leftmost minimum-rank adjacent merges. It maps Unicode letters and numbers to matching categories for splitting and encodes original substrings. Marker tokens are counted separately in the trusted wrapper. Automatic beginning and end markers are disabled for this profile. The earlier audit covered a restricted alphabet. Before A, compare tokenization and framing against the approved offline implementation on synthetic text, including whitespace, escaped JSON, Unicode categories, marker boundaries and near-limit inputs. Preserve the versioned results and any disagreements. A discrepancy blocks a verified fit. Never choose the smaller count. This file alone cannot verify the physical host, loaded template, Unicode tables of another tokenizer, absence of truncation at runtime or equivalence of two token streams with the same length.

## From preserved sources to the four layouts

During the authorized screen, keep the raw issue-specific requirement, explicit endorsements, applicable API documentation and both original candidate files separate. Record immutable source locations, dates, author authority and allowed uses in the private ledger. Both source curators must check the smallest complete paragraph set against the originals, including all qualifications, and resolve possible recognition or leakage before ranking. The second curator verifies each omission against the entire record. If the requirement depends on the implementation, an original example cannot be removed safely or comparable provenance is missing, follow the exclusion and uncertainty rules. Never ask the model to resolve an ambiguous contract.

Use `Source(raw, digest, selections)` for each permitted requirement or documentation source in its recorded order. The digest is the previously verified lowercase SHA-256 of the exact source bytes. Separate paragraphs by one or more blank lines, ignoring spaces and tabs on blank lines. Number nonempty paragraphs from one. Keep original internal line endings. Supply a tuple of ascending pairs `(paragraph_number, cuts)`. A cut is a tuple `(start_byte, end_byte, reason)` in that paragraph, with zero-based, half-open UTF-8 offsets. Cuts must be ordered and disjoint. The allowed reasons are identity, link, age, recommendation, example and authorship. Each cut becomes the same literal marker `[redacted]`. Use an empty tuple for no cuts. Keep the complete cut ledger private. Never redact either candidate file. Preserve both file byte strings and their separately verified hashes.

The checker prefixes retained paragraphs with neutral labels such as `[R1]` and `[D1]`. It joins them using two newlines. The labels reveal no source sequence gaps. Keep the curator codes, forbidden phrases and source-to-paragraph map out of packets. The curator's case-specific forbidden list must include known names, private identifiers, answer-bearing references, disallowed outcome snippets and residual markers. Automatic checks also flag control characters, common provenance clues, links and special tokens. A flag requires resolution before any use. Do not silently remove code or disregard a flag. A clean lexical scan cannot certify the absence of contextual clues, personal details or embedded instructions. Log residual cues, conflicts and reviewer recognition independently.

The private calling convention is shown below. All inputs must come from verified, authorized records. The `approved` flag records the curator decision only. The function cannot authenticate the people, signatures or scope.

```python
audit = masking.inspect(
    requirement_sources, documentation_sources,
    ((base_bytes, base_digest), (merged_bytes, merged_digest)),
    forbidden=sealed_phrases, curators=(first_code, second_code), approved=dual_review,
    profile_target=design["profile_target"], request=design["request"],
    tokenizer=tokenizer, template=template_bytes, framing=(prefix, suffix),
)
```

Each source collection, the phrase list and the curator pair are tuples. Each curator code has 32 lowercase hexadecimal characters. `messages` takes the same source arguments and private mask controls. It reconstructs exactly the four pre-chat strings with [the frozen renderer](../accelerated/protocol.py). The payload contains only the requirement, API excerpt and two labeled source strings. The first layout bit changes the assigned file and the second changes the first printed letter. No field carries a task ID, source hash, timestamp, private review, test, expected output or runtime observation. Reconcile later test overlap before B without changing the original messages.

Each wrapped layout must fit **8,168 input tokens including the wrapper**, leaving 24 tokens in an 8,192-token context. Reject the case if any layout exceeds that limit. Do not truncate, paraphrase, retry or average lengths. Store the per-layout content and wrapped hashes and counts privately. The model request envelope and ordered dispatch commitments are separate checks. Never give the operator the layout key. Publish only the permitted aggregate salted commitments under [B](../accelerated/COMMITMENT_B.md).

## Input overlap after selection

During the oracle window, independently inventory all candidate literals, prompt inputs, implementation examples, prior cases and tests in both trees. Work with bounded, isolated offline parsers. The helper reads Python syntax trees without importing or invoking candidate code. It extracts supported literals and nested literal components. Dynamic expressions, constructed fixtures, text examples and equivalent behavior under different arguments require human review. Protect tracebacks and parser diagnostics as restricted material. A parse failure cannot establish absence.

For `collisions` and `disposition`, supply the same two bound files, a dictionary of proposed inputs with keys `primary`, `boundary`, `invariant`, and an inventory with exactly the keys `prompt`, `implementation_examples`, `prior_cases`, `upstream_base`, `upstream_merged`. Each input record is a pair of exact original bytes and typed value. Each inventory value is a tuple of records, empty only for a documented absence. Include no expected outputs. Set `complete` only after auditing coverage. Record material-equivalence review separately in `equivalence_resolved`.

The checks compare bytes, typed values and a secondary normalized projection. Scalars retain their types. Lists and tuples remain distinct. Mapping order is preserved for exact comparison. The extra projection normalizes Unicode to NFC, converts line endings to LF in text and disregards mapping order. Preserve a reason for each flag. Unsupported values require an unresolved disposition until their status can be established under the frozen rules.

A single affected input permits at most one blinded replacement for the whole task. Tell the writer only that the original input overlapped. Supply the new complete input dictionary as `replacement` alongside the original inputs using the same inventory. Recheck independent expectations and log both versions. Multiple affected inputs, residual collisions or unresolved material equivalence leave the selected case unavailable. Record all four unavailable positions. An absence of a comparable optional upstream check is a separate secondary status. Never replace a case or an input because of an observed verdict.

## Reproducible tokenizer parity vectors

[The vector generator](vectors.py) builds eleven artificial strings without a model. It reads the same approved header and renderer source as [the artifact check](PUBLIC_GUIDE.md). Run `python3.11 -ISB vectors.py "$PREFIX_DIRECTORY"` here and compare the output with [vectors.json](vectors.json). A scan-based reference implementation and a heap-based implementation agree on counts. They share the pretokenization rule and byte alphabet. This check does not establish agreement with the production tokenizer.

For the independent host check, use the approved offline tokenizer with the fixed user-message wrapper from the renderer, special-token parsing enabled and no extra beginning or end token. Do not invoke chat or generate text. Use the eight UTF-8 message strings in `cases()`. For each boundary value N of 8167, 8168 and 8169, let E be the empty wrapped message token count. Use the two ASCII bytes ` z` repeated N−E times. The fixture with internal role markers is solely a tokenizer boundary check. Reject such markers in actual user content. Compare SHA-256 of the entire wrapped UTF-8 string and SHA-256 of the ordered integer token ID list encoded as compact JSON without whitespace, as well as the count. The 8169-token example deliberately fails the study context rule. Do not truncate it to claim parity. Require approval and a signed independent record of any comparison. A mismatch blocks filing.
