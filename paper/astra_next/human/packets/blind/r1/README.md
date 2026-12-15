# Round 1 · Could a caller need this behavior?

Work independently. Each item compares two possible requirements for one Python function. The name `f` stands in for its actual name. Treat X and Y equally. Both, either or neither may be credible. Consider a caller maintaining compatibility as well as one choosing a new default.

Use only this packet. Do not look up the APIs, consult a model, open other materials or discuss your decisions until both rounds are closed. If you have seen any study answers, labels, sources tied to these items, other ratings or model findings, stop and tell the coordinator which item was affected. Knowing a public API from ordinary work is fine.

Complete a copy of the CSV. Keep the item codes, headers and row order. Import as UTF-8 text with a comma delimiter and save as CSV. Return the copy privately without names, affiliations, signatures or contact information.

1. Mark `exposed` as `no` only if the conditions above hold. Record prior API recognition separately in `recognize` using `yes`, `no` or `unsure`.
2. Rate each side independently in `plausibility_x` and `plausibility_y`. Give a one-sentence reason in each `use` field, including who would rely on the behavior or why you cannot identify a credible use.
3. In `distinct`, indicate whether one admissible call can give different results under X and Y. Use `yes`, `no` or `unsure`. If yes, supply the call and both predicted results in plain text. Start with a word if your editor evaluates formulas. If no or unsure, explain why in `call_or_reason` and leave both predictions blank. Record any ambiguity that changes your judgment.

| Rating | Standard for a single requirement |
| --- | --- |
| 1 | Internally inconsistent or no credible application comes to mind. |
| 2 | Technically possible, but the motivation seems contrived or needs a major extra assumption. |
| 3 | A realistic application can reasonably require this behavior. |
| 4 | A concrete application depends on the exact behavior and a change would have a clear consequence. |

Your first-round answers will be frozen before you see any examples. Please wait for the coordinator to release round 2.

## TE5623EB

Shorten text to a nonnegative character limit.

**X** Make f(string, max_length) fit whole words by default, skipping words that do not fit. Fall back to a prefix if none fit. Keep zero as unlimited and preserve explicit options.

**Y** Make f(string, max_length) take a character prefix by default, stripping outer spaces. Keep zero as unlimited and preserve explicit options.

## TC54B627

Format three RGB channels, each ranging from zero to one, as a hex color.

**X** Have f(rgb) always use six lowercase hex digits by default. Keep the # prefix, rounding and explicit option.

**Y** Have f(rgb) use three lowercase hex digits when each channel has identical hex digits, otherwise six. Keep the # prefix, rounding and explicit option.

## T304CC01

Join the parts of a nonempty ASCII identifier with single interior underscores.

**X** Have f(string) capitalize the first letter and letters after underscores by default. Preserve the explicit casing option.

**Y** Have f(string) lowercase the first letter and capitalize letters after underscores by default. Preserve the explicit casing option.

## T3323AA9

Test ascending order in a list of integers or a list of strings.

**X** Let f(iterable) require strictly increasing values by default. Keep the explicit ordering options.

**Y** Let f(iterable) accept adjacent equal values in ascending order by default. Keep the explicit ordering options.

## TA7E9D09

Convert ASCII identifiers to lowercase words separated by underscores.

**X** In f(camel), keep acronym runs joined to the next word and split digits after any letter. Keep standard camel-case boundaries.

**Y** In f(camel), separate acronyms from a following capitalized word and split digits only after lowercase letters. Keep standard camel-case boundaries.

## T1A19092

Find repeated values in a list of hashable JSON scalars.

**X** Have f(src) report a list of all occurrences for each repeated item by default, in order of first repetition. Keep explicit ungrouped output available.

**Y** Have f(src) report one value per repeated item by default, in order of first repetition. Keep explicit grouping available.

## TDC37F16

Parse a recognized configuration string or a missing value as a Boolean option.

**X** Have f(value) interpret null and the case-insensitive token "none" as false by default. Preserve the other Boolean spellings.

**Y** Have f(value) preserve null and map the case-insensitive token "none" to null by default. Preserve the other Boolean spellings.

## T699A0B8

Produce a short command description from ASCII help text at a width of 45.

**X** In f(help), scan all paragraphs to the first period-ending word. Fit whole words within 45 characters before adding any ellipsis.

**Y** In f(help), use only the first paragraph, drop a leading backspace marker and stop at a period-ending word. Fit whole words plus any ellipsis within 45 characters.

## T821CADA

Remove punctuation from a text string.

**X** After trimming outer whitespace, make f(s) remove ASCII punctuation everywhere by default. Keep the explicit option.

**Y** After trimming outer whitespace, make f(s) remove ASCII punctuation from the ends only by default. Keep the explicit option.

## T559AA98

Convert strings and ordinary finite numbers to integers.

**X** Make f(value) read integer strings as decimal by default. Preserve the float fallback, non-string conversion and explicit base.

**Y** Make f(value) read integer strings as hexadecimal by default. Preserve the float fallback, non-string conversion and explicit base.
