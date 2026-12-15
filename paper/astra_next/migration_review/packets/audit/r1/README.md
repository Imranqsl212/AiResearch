# Round 2 · Do the releases support these requirements?

Begin after both first-round returns have been sealed. Keep them unchanged. Review the same four items independently, using this folder and the linked public sources or their pinned copies. Do not run downloaded code. Avoid model assistance, other judgments and study results. Report any such exposure privately and stop.

Fill copies of both CSV files. Import all columns as UTF-8 text, preserve every supplied cell, heading and row position, and return the copies privately as comma-separated CSV without personal details.

## Check each item

Read the linked function, surrounding helpers, release information and notice. The scope is a direct call on ordinary Python strings. A helper may be private. Consider whether the cited behavior is a credible standalone requirement even if the enclosing application accepts fewer inputs.

In the four-row form mark `exposed` as `no` only if the conditions above hold. Use `yes`, `no` or `unsure` for the following judgments.

- Does each release support the requirement on its assigned side? Fill both `supported` fields. Start each `basis` with the matching source key (`S1` or `S2`) and a space, then cite lines and explain your reasoning.
- Does `V01` distinguish the sides on a valid input (`witness`)? Is the stated `domain` appropriate? Is `coverage` adequate for changed behavior, shared cases, boundaries and optional arguments?
- Use `clear` for absence of other material concerns. In `notes` explain every negative or uncertain judgment and suggest corrections. Trace one separating call and one shared boundary by ID, plus an explicit keyword when available. Note repeated semantics across the two call sets and revisit your earlier prediction.

## Check each call

The longer form has 37 calls per item. `V01` is the displayed example, `H01`–`H12` are the remaining original checks, and `I01`–`I24` are additional checks. The family identifies the input group. Check the actual call even if its family name suggests an answer.

Read each value after the first equals sign as JSON. Unpack `args` once as positional arguments and `kwargs` by name. Preserve whitespace, Unicode, backslashes and result types. A Boolean differs from a string. An explicit option can still leave a difference between releases.

Enter `yes`, `no` or `unsure` in both `x_ok` and `y_ok`. Yes requires an admissible input and the exact expected value. Check both values even if identical. For any no or unsure, explain the reason in `note` and give a correction if known. Flag inadmissible inputs on both sides.

## PCF9C40E · pypa/packaging · `_normalize_string`

`f(text)` prepares a platform label. Preserve case and all characters outside the stated replacements. An ordinary space means U+0020.

- **X** (S2) For a platform label, replace each period, hyphen and ordinary space with an underscore.
- **Y** (S1) For a platform label, replace each period and hyphen with an underscore. Preserve spaces.

- S1 · 23.0 · [src/packaging/tags.py lines 122–123](https://github.com/pypa/packaging/blob/e3f218269c0f2fd2aff228b310d7f474a3ffd487/src/packaging/tags.py#L122-L123) · [BSD-2-Clause](https://github.com/pypa/packaging/blob/e3f218269c0f2fd2aff228b310d7f474a3ffd487/LICENSE.BSD)
- S2 · 23.1 · [src/packaging/tags.py lines 122–123](https://github.com/pypa/packaging/blob/d563917280d65a6ce2e622bd3d07438e1ee259f3/src/packaging/tags.py#L122-L123) · [BSD-2-Clause](https://github.com/pypa/packaging/blob/d563917280d65a6ce2e622bd3d07438e1ee259f3/LICENSE.BSD)

## PCB2BC0A · Textualize/rich · `escape`

`f(text)` prepares a string for insertion into markup. Judge the returned string. No particular renderer is assumed.

- **X** (S1) Quote markup literally by doubling each square bracket.
- **Y** (S2) Quote markup literally by prefixing each opening square bracket with one backslash. Leave closing brackets alone.

- S1 · v4.0.0 · [rich/markup.py lines 35–44](https://github.com/Textualize/rich/blob/e7849495bba31d9320e17c23f24d50f6e3447486/rich/markup.py#L35-L44) · [MIT](https://github.com/Textualize/rich/blob/e7849495bba31d9320e17c23f24d50f6e3447486/LICENSE)
- S2 · v5.0.0 · [rich/markup.py lines 41–50](https://github.com/Textualize/rich/blob/1ffbd443774cbc4bf9ddd968aef7c03322f33cf0/rich/markup.py#L41-L50) · [MIT](https://github.com/Textualize/rich/blob/1ffbd443774cbc4bf9ddd968aef7c03322f33cf0/LICENSE)

## PC23B0DF · django/django · `slugify`

`f(text, allow_unicode=False)` makes a URL slug. By default apply NFKD and discard non-ASCII characters. With the option enabled use NFKC. Lowercase and remove everything except Python word characters, whitespace and the ASCII hyphen.

- **X** (S1) After slug filtering, strip outer whitespace, then collapse each run of whitespace or hyphens to one hyphen. Keep edge hyphens and underscores and the Unicode option.
- **Y** (S2) After slug filtering, collapse each run of whitespace or hyphens to one hyphen, then strip outer hyphens and underscores. Keep the Unicode option.

- S1 · 3.1 · [django/utils/text.py lines 394–406](https://github.com/django/django/blob/ec5bc3a991bf6f2b9afe9b1b4068e4a1e62001c2/django/utils/text.py#L394-L406) · [BSD-3-Clause](https://github.com/django/django/blob/ec5bc3a991bf6f2b9afe9b1b4068e4a1e62001c2/LICENSE)
- S2 · 3.2 · [django/utils/text.py lines 394–407](https://github.com/django/django/blob/b6475d7d7940f3ce575e0b0f2d83e517f899b4cf/django/utils/text.py#L394-L407) · [BSD-3-Clause](https://github.com/django/django/blob/b6475d7d7940f3ce575e0b0f2d83e517f899b4cf/LICENSE)

## PCA068A0 · astanin/python-tabulate · `_isnumber`

`f(text)` returns a Boolean for a table cell. The ordinary test attempts Python float conversion. It accepts finite results and accepts nonfinite results only when the entire lowercased input equals `inf`, `-inf` or `nan`.

- **X** (S2) Use only the ordinary numeric test for fields. Leave any commas in place when testing for a number.
- **Y** (S1) Treat a field as numeric if it passes the ordinary numeric test or contains commas and converts to a float when all commas are deleted.

- S1 · v0.8.8 · [tabulate.py lines 601–628](https://github.com/astanin/python-tabulate/blob/3b3ff4c9c68af2ca10c80d4c972b05252ab6aad4/tabulate.py#L601-L628) · [MIT](https://github.com/astanin/python-tabulate/blob/3b3ff4c9c68af2ca10c80d4c972b05252ab6aad4/LICENSE)
- S2 · v0.8.9 · [tabulate.py lines 601–620](https://github.com/astanin/python-tabulate/blob/ee9daa24d46896d565d3d1262fb59627a0610d0b/tabulate.py#L601-L620) · [MIT](https://github.com/astanin/python-tabulate/blob/ee9daa24d46896d565d3d1262fb59627a0610d0b/LICENSE)
