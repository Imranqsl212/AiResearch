# Round 2 · Do the sources and expected results support the requirements?

Start only after the coordinator has closed round 1 for both readers. Keep the original answers unchanged. Work independently without study findings, model assistance or other ratings. If you have seen any of those materials, stop and report the affected item. Use copies of both CSV files. Keep all supplied cells, headers and row order. Import every column as UTF-8 text and save as comma-separated CSV. Return both copies privately without personal details.

## Check the evidence

For each item, read the linked source lines, release information, license notice and supporting evidence. Use the pinned snapshots if a live page differs. A coordinator can supply a local source cache. Do not run downloaded code. Prioritize the actual version and callable over an example for a related wrapper. A counterfactual changes the default of a documented mode. No historical release of that default is asserted.

In the shorter form, enter `no` for `exposed` only if the conditions above hold. Use `yes`, `no` or `unsure` for each other judgment.

- For each `supported` field, check whether the proposed mapping to a release or explicit option and the requirement itself are justified. In each `basis` field, cite the source key such as `S1`, lines and reasoning. Explain missing or contradictory evidence. For a yes, begin with the matching source key followed by a space.
- `witness` asks whether V01 is admissible and actually separates X from Y. `domain` asks whether the scope and exclusions make sense for the caller. `coverage` asks whether the checks adequately test differences, shared behavior, boundaries and applicable overrides. Use `clear` to indicate that you found no other material issue, such as a mismatched license, misleading wording, duplicated task or disclosure of a preferred answer.
- In `notes`, discuss semantic overlap between the original and additional checks and whether to present named options separately. Include any concern, a reason for each no or unsure, and a possible correction. Revisit your own distinguishing example if the source changes your interpretation.

## Check each call in the longer form

Work through both expected results for every row. `V01` is the example that may be shown. `H01`–`H12` are original hidden calls. `I01`–`I24` are additional calls with the indicated input family. A repeated input with different keyword arguments is a separate call. Family descriptions explain why an input was chosen and may themselves be challenged.

Read the JSON after each equals sign. Call the named function with the positional array unpacked once and the keyword object unpacked by name. Explicit options take priority over the proposed default. Preserve list order, all whitespace, escapes and types. In particular, `null`, `false` and `0` differ. Compare the two sides even when their expected results coincide.

Enter `yes`, `no` or `unsure` in both `x_ok` and `y_ok`. Yes requires an admissible input and the exact expected result for that side. If either judgment is no or unsure, use `note` to give the reason and a corrected value if known. Flag an inadmissible input on both sides. Trace at least one separating call and one shared boundary by hand per task, plus an explicit override where available. Record those call IDs and reasoning in the shorter form's notes.

## TE5623EB · python-slugify · `smart_truncate`

The exported smart_truncate function accepts a string and a nonnegative character limit. Each input is the positional pair [string, max_length]. Word-boundary mode can skip a long word since save_order is false.

- **X** (S1, counterfactual default, `word_boundary=true`) Make smart_truncate(string, max_length) fit whole words by default, skipping words that do not fit. Fall back to a prefix if none fit. Keep zero as unlimited and preserve explicit options.
- **Y** (S1, release, `word_boundary=false`) Make smart_truncate(string, max_length) take a character prefix by default, stripping outer spaces. Keep zero as unlimited and preserve explicit options.

- S1 [v8.0.4 · slugify/slugify.py](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/slugify/slugify.py#L27-L72) · [MIT](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/LICENSE)
- S1 [utility · tests](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/test.py#L531-L541)
- S1 [packing · wrapper tests](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/test.py#L76-L118)
- S1 [forwarding · caller](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/slugify/slugify.py#L190-L195)
- [Background 1](https://pypi.org/project/python-slugify/8.0.4/#options)
- [Background 2](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/slugify/slugify.py#L13-L72)

- `skip` · Pack whole words in encounter order, skipping words that do not fit when allowed.
- `prefix` · If no whole word fits, return a prefix, including the no-separator case.
- `fit` · Check exact boundaries, the unlimited setting and empty trimmed input.
- `override` · Specify boundary behavior with simple separators and with both ordering policies.

## TC54B627 · colour · `rgb2hex`

Three normalized RGB components in [0,1], supplied as a JSON list. Use the pinned library’s tie handling and compact only when all three byte pairs are repeated digits.

- **X** (S1, counterfactual default, `force_long=true`) Have rgb2hex(rgb) always use six lowercase hex digits by default. Keep the # prefix, rounding and explicit option.
- **Y** (S1, release, `force_long=false`) Have rgb2hex(rgb) use three lowercase hex digits when each channel has identical hex digits, otherwise six. Keep the # prefix, rounding and explicit option.

- S1 [0.1.5 · colour.py](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/colour.py#L495-L530) · [BSD-2-Clause](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/LICENSE)
- S1 [notation · documentation](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/README.rst#L148-L153)
- S1 [properties · caller](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/colour.py#L1017-L1021)
- S1 [byte_pairs · docstrings and inverse](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/colour.py#L495-L570)
- [Background 1](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/colour.py#L495-L530)

- `compact` · Round to bytes and require divisibility by 17 in every channel before shortening.
- `long` · One unsuitable channel in any position forces six digits. Keep leading zeroes.
- `rounding` · Check ties and values on either side of the small rounding allowance in the original.
- `override` · Force a full or shortest valid spelling explicitly. Verify the same byte values after expansion.

## T304CC01 · inflection · `camelize`

Nonempty ASCII identifiers with single interior underscores. The lower-first mode changes only the first character of an initial acronym.

- **X** (S1, release, `uppercase_first_letter=true`) Have camelize(string) capitalize the first letter and letters after underscores by default. Preserve the explicit casing option.
- **Y** (S1, counterfactual default, `uppercase_first_letter=false`) Have camelize(string) lowercase the first letter and capitalize letters after underscores by default. Preserve the explicit casing option.

- S1 [0.5.1 · inflection/__init__.py](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/inflection/__init__.py#L144-L168) · [MIT](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/LICENSE)
- S1 [identifier_pairs · test data](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/test_inflection.py#L114-L126)
- S1 [casing · tests](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/test_inflection.py#L342-L352)
- [Background 1](https://inflection.readthedocs.io/en/latest/#inflection.camelize)

- `word_starts` · Capitalize the first character of each component and vary the first character of the result.
- `interior_case` · Keep the rest of mixed-case components and acronyms intact.
- `digits` · Digits at component starts survive both case choices.
- `override` · Set the leading case explicitly on inputs where changing the default alone would change the answer.

## T3323AA9 · more-itertools · `is_sorted`

Finite homogeneous lists of integers or strings. No key or reverse argument is supplied. An empty list and a singleton are sorted in both modes.

- **X** (S1, counterfactual default, `strict=true`) Let is_sorted(iterable) require strictly increasing values by default. Keep the explicit ordering options.
- **Y** (S1, release, `strict=false`) Let is_sorted(iterable) accept adjacent equal values in ascending order by default. Keep the explicit ordering options.

- S1 [v10.5.0 · more_itertools/more.py](https://github.com/more-itertools/more-itertools/blob/4998a257373f36e91edef7324572ed8df10f39d1/more_itertools/more.py#L3804-L3832) · [MIT](https://github.com/more-itertools/more-itertools/blob/4998a257373f36e91edef7324572ed8df10f39d1/LICENSE)
- S1 [order · tests](https://github.com/more-itertools/more-itertools/blob/4998a257373f36e91edef7324572ed8df10f39d1/tests/test_more.py#L4325-L4350)
- S1 [comparison · test property](https://github.com/more-itertools/more-itertools/blob/4998a257373f36e91edef7324572ed8df10f39d1/tests/test_more.py#L4377-L4395)
- [Background 1](https://more-itertools.readthedocs.io/en/v10.5.0/api.html#more_itertools.is_sorted)

- `ties` · Insert repeated values at the beginning, middle or end of a sorted list.
- `order` · Preserve ordinary ascending order and reject genuine inversions, also for lexical and long inputs.
- `override` · Check explicit strictness on equal, increasing and descending neighbors.

## TA7E9D09 · Pydantic · `to_snake`

ASCII aliases, including digit runs and adjacent capitals. Both snapshots lowercase the result. The old behavior is useful for reading names emitted by an older release.

- **X** (S1, release) In to_snake(camel), keep acronym runs joined to the next word and split digits after any letter. Keep standard camel-case boundaries.
- **Y** (S2, release) In to_snake(camel), separate acronyms from a following capitalized word and split digits only after lowercase letters. Keep standard camel-case boundaries.

- S1 [v2.5.3 · pydantic/alias_generators.py](https://github.com/pydantic/pydantic/blob/9f58e785a5f1f2c34437f6e9b6adcd5b969e0df4/pydantic/alias_generators.py#L33-L44) · [MIT](https://github.com/pydantic/pydantic/blob/9f58e785a5f1f2c34437f6e9b6adcd5b969e0df4/LICENSE)
- S2 [v2.6.4 · pydantic/alias_generators.py](https://github.com/pydantic/pydantic/blob/6214a4bc472bfc4cd72232ab5d407dc640dc64aa/pydantic/alias_generators.py#L33-L50) · [MIT](https://github.com/pydantic/pydantic/blob/6214a4bc472bfc4cd72232ab5d407dc640dc64aa/LICENSE)
- S1 [legacy · tests](https://github.com/pydantic/pydantic/blob/9f58e785a5f1f2c34437f6e9b6adcd5b969e0df4/tests/test_utils.py#L519-L542)
- S2 [new · tests](https://github.com/pydantic/pydantic/blob/6214a4bc472bfc4cd72232ab5d407dc640dc64aa/tests/test_utils.py#L519-L543)
- [Background 1](https://github.com/pydantic/pydantic/pull/8316)
- [Background 2](https://github.com/pydantic/pydantic/issues/8315)

- `acronym` · Move an uppercase run across several word boundaries, including a two-capital transition and repeated runs.
- `digits` · Vary the character before each digit run while retaining the boundary before an ensuing capital.
- `padding` · Keep pre-existing underscore counts fixed when changing case or inserting numeric boundaries.
- `plain` · Check ordinary camel case, terminal capitals and already normalized names.

## T1A19092 · boltons · `redundant`

Hashable JSON scalars with the default identity key. A group includes its first occurrence and all duplicates. The order is determined by second occurrences. No attribute-name keys are exercised.

- **X** (S1, counterfactual default, `groups=true`) Have redundant(src) report a list of all occurrences for each repeated item by default, in order of first repetition. Keep explicit ungrouped output available.
- **Y** (S1, release, `groups=false`) Have redundant(src) report one value per repeated item by default, in order of first repetition. Keep explicit grouping available.

- S1 [24.0.0 · boltons/iterutils.py](https://github.com/mahmoud/boltons/blob/992a58c1036fcf4d52cbf3313b6217b7c07b11d9/boltons/iterutils.py#L826-L886) · [BSD-3-Clause](https://github.com/mahmoud/boltons/blob/992a58c1036fcf4d52cbf3313b6217b7c07b11d9/LICENSE)
- S1 [api · documentation index](https://github.com/mahmoud/boltons/blob/992a58c1036fcf4d52cbf3313b6217b7c07b11d9/docs/iterutils.rst#L19-L28)
- S1 [reports · docstring examples](https://github.com/mahmoud/boltons/blob/992a58c1036fcf4d52cbf3313b6217b7c07b11d9/boltons/iterutils.py#L826-L859)
- [Background 1](https://boltons.readthedocs.io/en/latest/iterutils.html#boltons.iterutils.redundant)

- `order` · Sort repeated values by the index of their second occurrence, regardless of first or last position.
- `multiplicity` · Preserve every occurrence in a group and emit just one item in flat mode.
- `scalars` · Distinguish hashable scalar types and exact spellings, including null and falsey values.
- `unique` · Both modes return an empty list on unique values.
- `override` · Exercise grouped and flat reports with nonconsecutive, repeated and heterogeneous values.

## TDC37F16 · Python-Markdown · `parseBoolValue`

Recognized extension-option strings and JSON null. Invalid tokens that would raise an error are outside the task.

- **X** (S1, release, `preserve_none=false`) Have parseBoolValue(value) interpret null and the case-insensitive token "none" as false by default. Preserve the other Boolean spellings.
- **Y** (S1, counterfactual default, `preserve_none=true`) Have parseBoolValue(value) preserve null and map the case-insensitive token "none" to null by default. Preserve the other Boolean spellings.

- S1 [3.7 · markdown/util.py](https://github.com/Python-Markdown/markdown/blob/da03cd646d00a77786ae1e0bc79b01a5539852bc/markdown/util.py#L138-L154) · [BSD-3-Clause](https://github.com/Python-Markdown/markdown/blob/da03cd646d00a77786ae1e0bc79b01a5539852bc/LICENSE.md)
- S1 [parser · tests](https://github.com/Python-Markdown/markdown/blob/da03cd646d00a77786ae1e0bc79b01a5539852bc/tests/test_apis.py#L735-L752)
- S1 [configuration · caller](https://github.com/Python-Markdown/markdown/blob/da03cd646d00a77786ae1e0bc79b01a5539852bc/markdown/extensions/__init__.py#L94-L113)
- [Background 1](https://python-markdown.github.io/reference/markdown/util/#markdown.util.parseBoolValue)

- `missing` · Vary letter case in the missing-value spelling, keeping all previously unseen spellings across this and the override group.
- `spelling` · Keep recognized affirmatives and negatives invariant under both defaults.
- `override` · Select missing-value preservation explicitly on recognized strings, including both error-flag settings.
- `null` · Check actual null with each preservation choice and the error flag disabled.

## T699A0B8 · Click · `make_default_short_help`

Short help visible on a command listing. The helper in these releases has the same argument names, arity and defaults. The latter release adds annotations. Test only the default width.

- **X** (S1, release) In make_default_short_help(help), scan all paragraphs to the first period-ending word. Fit whole words within 45 characters before adding any ellipsis.
- **Y** (S2, release) In make_default_short_help(help), use only the first paragraph, drop a leading backspace marker and stop at a period-ending word. Fit whole words plus any ellipsis within 45 characters.

- S1 [7.1.2 · src/click/utils.py](https://github.com/pallets/click/blob/1784558ed7c75c65764d2a434bd9cbb206ca939d/src/click/utils.py#L58-L80) · [BSD-3-Clause](https://github.com/pallets/click/blob/1784558ed7c75c65764d2a434bd9cbb206ca939d/LICENSE.rst)
- S2 [8.0.4 · src/click/utils.py](https://github.com/pallets/click/blob/bf1a6d4956cbbbfd0a6f4dd6310c8110cf89f7fe/src/click/utils.py#L52-L99) · [BSD-3-Clause](https://github.com/pallets/click/blob/bf1a6d4956cbbbfd0a6f4dd6310c8110cf89f7fe/LICENSE.rst)
- S1 [legacy_docs · documentation](https://github.com/pallets/click/blob/1784558ed7c75c65764d2a434bd9cbb206ca939d/docs/documentation.rst#L185-L190)
- S1 [legacy_commands · integration tests](https://github.com/pallets/click/blob/1784558ed7c75c65764d2a434bd9cbb206ca939d/tests/test_commands.py#L43-L72)
- S2 [new_helper · tests](https://github.com/pallets/click/blob/bf1a6d4956cbbbfd0a6f4dd6310c8110cf89f7fe/tests/test_utils.py#L473-L506)
- [Background 1](https://click.palletsprojects.com/en/stable/changes/#version-8-0-0)
- [Background 2](https://github.com/pallets/click/issues/1082)
- [Background 3](https://github.com/pallets/click/issues/1849)

- `sentence` · Collapse whitespace, handle empty input and distinguish a final period from other marks.
- `paragraph` · Extend the first paragraph, retaining old scanning behavior and excluding later paragraphs on the newer release.
- `marker` · Check a standalone leading backspace, with and without other text or paragraphs.
- `budget` · Compare the last whole words at lengths 42 through 45 and when even the first word is too wide.
- `literal_width` · Pass the unchanged width by name on common behavior, including internal periods and a 45-character string.

## T821CADA · TextBlob · `strip_punc`

TextBlob text utility, called with strings. Its module pattern and string.punctuation recognize ASCII punctuation. No Unicode punctuation expansion or repeated whitespace trimming.

- **X** (S1, counterfactual default, `all=true`) After trimming outer whitespace, make strip_punc(s) remove ASCII punctuation everywhere by default. Keep the explicit option.
- **Y** (S1, release, `all=false`) After trimming outer whitespace, make strip_punc(s) remove ASCII punctuation from the ends only by default. Keep the explicit option.

- S1 [0.18.0.post0 · src/textblob/utils.py](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/src/textblob/utils.py#L7-L17) · [MIT](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/LICENSE)
- S1 [edge_and_global · tests](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/tests/test_utils.py#L10-L18)
- S1 [alphabet · module definition](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/src/textblob/utils.py#L1-L17)
- [Background 1](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/src/textblob/utils.py#L1-L17)

- `interior` · Separate interior punctuation from edge punctuation, including every ASCII punctuation character.
- `trim` · Trim outer whitespace once. A later punctuation removal can expose additional whitespace.
- `unicode` · Keep non-ASCII punctuation unchanged in either mode.
- `override` · Explicitly select both treatments of internal punctuation and newly exposed whitespace.

## T559AA98 · Jinja · `do_int`

Jinja integer filter. Use ordinary finite numeric values or strings, including invalid text. Keep the fallback to truncating a float and then the default zero.

- **X** (S1, release, `base=10`) Make do_int(value) read integer strings as decimal by default. Preserve the float fallback, non-string conversion and explicit base.
- **Y** (S1, counterfactual default, `base=16`) Make do_int(value) read integer strings as hexadecimal by default. Preserve the float fallback, non-string conversion and explicit base.

- S1 [3.1.4 · src/jinja2/filters.py](https://github.com/pallets/jinja/blob/dd4a8b5466d8790540c181590b14db4d4d889d57/src/jinja2/filters.py#L972-L991) · [BSD-3-Clause](https://github.com/pallets/jinja/blob/dd4a8b5466d8790540c181590b14db4d4d889d57/LICENSE.txt)
- S1 [conversion · filter tests](https://github.com/pallets/jinja/blob/dd4a8b5466d8790540c181590b14db4d4d889d57/tests/test_filters.py#L192-L215)
- [Background 1](https://jinja.palletsprojects.com/en/stable/templates/#jinja-filters.int)

- `radix` · Exercise leading signs, whitespace, zeros, underscores, long values and prefixes as integer text.
- `fallback` · Use a decimal float fallback only when the whole string is not an integer in the requested radix.
- `number` · Truncate actual numeric inputs independently of string radix.
- `override` · Test the documented bases and independently vary fallback defaults on valid and invalid input.
