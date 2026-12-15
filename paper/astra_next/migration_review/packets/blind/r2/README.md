# Round 1 · Are both requirements credible?

Work independently on the four items below, in order. Each item gives two possible requirements for the same Python function `f`. Judge each on its own merits. A caller may depend on compatibility with earlier behavior. Either, both or neither requirement may be plausible.

Use only this folder. Avoid lookups, model assistance, other readers and all other study materials. If you have seen study sources, expected answers, prior judgments or study results, stop and tell the coordinator privately. Recognizing an API from ordinary work is fine.

Fill a copy of the CSV. Import all columns as UTF-8 text, keep the headings and row order, then save as comma-separated CSV. Start free text with words to avoid formula interpretation. Return the copy privately without personal details.

1. Enter `no` in `exposed` only if the conditions above hold. Record ordinary recognition in `recognize` as `yes`, `no` or `unsure`.
2. Score X and Y separately in `plausibility_x` and `plausibility_y`. In each `use` field give a concrete use case or explain why you cannot identify one.
3. Can an admissible call distinguish X from Y? Enter `yes`, `no` or `unsure` in `distinct`. If yes, put the call in `call_or_reason` and each expected result in its prediction field. Quote strings to show whitespace. If no or unsure, explain why and leave both predictions empty.

| Score | Standard |
|---|---|
| 1 | Inconsistent or lacks a credible use. |
| 2 | Feasible, but needs a contrived scenario or a major unstated assumption. |
| 3 | A realistic application could reasonably require this behavior. |
| 4 | A specific application relies on this behavior and changing it has a clear consequence. |

Wait for the coordinator to close both first-round returns before opening round 2.

## P518A29E

`f(text, allow_unicode=False)` makes a URL slug. By default apply NFKD and discard non-ASCII characters. With the option enabled use NFKC. Lowercase and remove everything except Python word characters, whitespace and the ASCII hyphen.

**X** After slug filtering, collapse each run of whitespace or hyphens to one hyphen, then strip outer hyphens and underscores. Keep the Unicode option.

**Y** After slug filtering, strip outer whitespace, then collapse each run of whitespace or hyphens to one hyphen. Keep edge hyphens and underscores and the Unicode option.

## P900DBA7

`f(text)` returns a Boolean for a table cell. The ordinary test attempts Python float conversion. It accepts finite results and accepts nonfinite results only when the entire lowercased input equals `inf`, `-inf` or `nan`.

**X** Treat a field as numeric if it passes the ordinary numeric test or contains commas and converts to a float when all commas are deleted.

**Y** Use only the ordinary numeric test for fields. Leave any commas in place when testing for a number.

## PC38F296

`f(text)` prepares a string for insertion into markup. Judge the returned string. No particular renderer is assumed.

**X** Quote markup literally by prefixing each opening square bracket with one backslash. Leave closing brackets alone.

**Y** Quote markup literally by doubling each square bracket.

## PA9D7B0D

`f(text)` prepares a platform label. Preserve case and all characters outside the stated replacements. An ordinary space means U+0020.

**X** For a platform label, replace each period and hyphen with an underscore. Preserve spaces.

**Y** For a platform label, replace each period, hyphen and ordinary space with an underscore.
