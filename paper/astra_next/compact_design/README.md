# Can short edits express the Python switches?

**All 20 directions can reproduce the other pinned excerpt byte for byte.** On the 16 option changes, the shortest JSON replies take 16–180 bytes. The release migrations are much harder to compress. Click requires at least 1,508 bytes for exact reproduction in this language. Correct behavior might admit much shorter solutions.

This is an offline feasibility check after the [transfer pilot](../transfer/README.md). It contains a design suggestion only. There are no calls, responses, executions, new grades or registrations here.

## Interface

Use a JSON array of literal search and replacement pairs. An empty array keeps the installation. For a toy price function, `[["unit=3","unit=4"],[" + SCALE",""]]` changes a default and deletes a term. A search must occur exactly once in the original function, counting overlapping matches. Search spans must be disjoint. Apply them simultaneously. Include neighboring text in a search to insert text or resolve ambiguity. Reserved punctuation, line numbers, regular expressions and fuzzy matching play no role.

[Delivery](patch.py) receives the installed excerpt, entry name and response. It searches only the function from `def` through its last line, excluding its terminal LF. The [existing splice](../upstream/splice.py) checks size, syntax, signature, decorators and top-level structure. A final byte comparison additionally rejects text silently discarded on insertion, such as an extra leading comment. An unchanged substitution is allowed and can be distinguished from an empty array. These checks constrain structure. An admitted program may still be incorrect or unsafe to run.

## Two independent constructions

[The checker](feasible.py) reads the [pinned excerpts](../upstream/README.md), checks their digests, and constructs two patches per direction. The first minimizes the UTF-8 size of compact JSON. The second replaces runs of changed lines, anchoring an insertion on its preceding line. Each leaves some original text untouched. For both, it checks the full inserted excerpt in either pair order, verifies KEEP, then independently applies replacements to raw function bytes from right to left. Only the offline witness builders receive the other implementation. The command emits counts and lengths.

Cells show **bytes (pairs)** for start 0 / start 1. The number of pairs describes one witness for the reported size. The last column separately targets the other option implementation with the installed docstring restored and verifies equality of the remaining syntax trees. Documentation is observable and [can become stale](../doc_examples/README.md).

| Project | Minimum, exact | Whole lines, exact | Minimum, old docstring |
|---|---:|---:|---:|
| U01 | 552 (5) / 532 (5) | 830 (1) / 830 (1) | — |
| U02 | 1526 (23) / 1508 (22) | 2022 (6) / 2080 (3) | — |
| U03 | 97 (5) / 91 (5) | 577 (5) / 577 (5) | 36 (2) / 36 (2) |
| U04 | 46 (2) / 44 (2) | 220 (2) / 220 (2) | 20 (1) / 22 (1) |
| U05 | 20 (1) / 20 (1) | 234 (1) / 234 (1) | 20 (1) / 20 (1) |
| U06 | 29 (2) / 31 (2) | 271 (2) / 271 (2) | 15 (1) / 17 (1) |
| U07 | 18 (1) / 16 (1) | 70 (1) / 70 (1) | 18 (1) / 16 (1) |
| U08 | 90 (3) / 90 (3) | 272 (3) / 272 (3) | 16 (1) / 22 (1) |
| U09 | 26 (1) / 20 (1) | 76 (1) / 76 (1) | 26 (1) / 20 (1) |
| U10 | 180 (5) / 162 (5) | 636 (4) / 636 (4) | 16 (1) / 22 (1) |

For a changed file, compact JSON costs one byte plus eight bytes per pair and the escaped contents of both strings. Sort edits in source order. At offsets `i,j` any solution either copies a matching character or replaces a uniquely occurring source span `[i,k)` with target span `[j,l)`. Every end at or beyond the first unique end `u(i)` is legal. This covers empty replacements and insertions with context.

Let `D(i,j)` be the remaining minimum pair cost, excluding the single outer byte. Let `A,B` count escaped bytes in the two prefixes and `F(i,j) = D(i,j) + A(i) + B(j)`. The replacement branch for `F` costs `8 + min F(k,l)` over `k ≥ u(i), l ≥ j`. A matching character can instead use `F(i+1,j+1)` minus twice its escaped byte length. The terminal remaining cost is zero. Reverse rectangle minima give a quadratic table for comparable lengths. Exhaustive short-string tests check the minimum, including overlaps, escapes and multibyte text. A minimum may split identifiers or use obscure anchors. It says little about natural model output or tokenizer length.

## Suggested comparison

Use the existing 40 contexts per profile. Ask for a patch directly at all five Raw rates, Masked, and both Confirmed orders, giving **640 new calls** over two profiles. Preserve the public One prefix and binding letters. Tell the editor that defaults and body may change while parameter names, order and explicit options must work. Specify the pair format and literal matching rule. Supply neither a location nor a solution example. Keep the alternative source, option metadata, computed patches, reference lengths and hidden grading labels outside the message and schema.

A separate choice can use the very same editor. In each context the two Confirmed patches form an implementation table keyed by the requested letter. For each archived One decision use its chosen letter to select the corresponding table entry. Only the letter carries the choice into that table. Its other evidence is the fixed fair history, even when the selector read Raw. Route both letters symmetrically, including orders for the installed behavior. Record a missing decision as invalid. This replay describes a controller that presents its choice as binding. It estimates no fresh second-turn variability. It also avoids embedding either the real order or the changing history alongside the selected letter.

* Cross the actual One choice and the prescribed choice with this table and a perfect implementer. Use the prescribed letter on confirmations and the more probable mode otherwise, retaining on ties. Compare direct patches under the same evidence. Wrong choices and wrong implementations can cancel. Report both stages and their joint outcomes. The prescribed Confirmed table lookup is exactly the direct Confirmed result.
* Distinguish malformed or truncated replies, failed searches, rejected splices, explicit retention, unchanged bytes, admitted changes and behavior under the [original joint tests](../transfer/README.md#scoring). Keep invalids in strict and guarded denominators. Never revert a failing admitted change using hidden tests. Include always-keep and the [unambiguous tool](../mechanical/README.md). Bypassing the editor on installed orders could itself raise preservation.
* Pair opposite confirmations by context. Report identical raw replies, identical applied files and the [reply-only ceiling](../mailbox_control/README.md) separately. The original full-function ceiling applies to its own replies. Solution length, JSON constraints, instructions and evidence available to the second stage can all affect delivery. No comparison with the earlier full-function interface isolates just output length.
* Retain all ten projects. Split releases, the recursive option and the seven other options. Use project totals, owner sensitivity and the original probability masses. Table reuse creates no new observations. These familiar tasks informed this interface.

A 384-token cap gives at most 245,760 generated tokens. An average of 60–110 would cost 38,400–70,400 tokens. Neither length nor fit is established for either tokenizer. Expose truncations by project, especially Click. Before field use, a 16-call transport check could cross two profiles and two binding letters on four unrelated toy functions covering one literal, two sites, escaped text and repeated substrings. Check that the service accepts nested arrays with two strings per pair, permits `[]` and records completion reasons. Retain both profiles regardless of correctness. Keep this small screen separate from the project evidence.

## Where did a confirmed order fail?

For each **direct** Confirmed pair, use a fixed deterministic parser and grade under both requirements. Count distinct receipts `r` (finish reason and exact text), distinct inserted files `f`, distinct successfully implemented modes `m`, and correctly served orders `s`. Under strict scoring a rejection contributes no file. Under guarded scoring it contributes the installation. A file satisfying neither contract adds no mode.

Each stage can merge or lose distinctions. The [accounting](accounting.py) checks that equal receipts yield equal files and equal files yield equal grades. Thus `2 ≥ r ≥ f ≥ m ≥ s`. The total loss splits exactly as

    2 − s = (2 − r) + (r − f) + (f − m) + (m − s).

The terms count indistinguishable orders, lost or duplicate files, failed or duplicate behaviors, and correct behaviors assigned to the wrong order. For instance, two distinct patches that implement each other's orders lose both successes at the last step. A controller that knows the true orders and can only reassign these two files attains exactly `m` successes by selecting one file per available mode. This is an oracle diagnostic. Because a truncation can alter delivery even with identical text, also retain the original text-only bound separately. The decomposition does not identify intent.

## Reproduce offline

Run from the repository root with Python 3.11 or newer. The second command also compares every table row above.

~~~sh
python3 -B -S -m unittest -q paper.astra_next.compact_design.test_design
python3 -B -S -m paper.astra_next.compact_design.feasible
~~~
