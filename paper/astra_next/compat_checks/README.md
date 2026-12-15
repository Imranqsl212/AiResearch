# Independent checks for four compatibility changes

15 December 2026. The [holdout](holdout.json) contains 96 new string inputs and 192 typed predictions. Each input goes to the same named function in two releases. An independent AI assistant inspected the pinned source and test files, drafted paired values by hand and implemented [a second labeling procedure](rules.py) without inspecting the primary test grid or model answers. The proposed examples from the preliminary project screen were known and excluded. This is a technical check. Two-person human review remains pending.

| Task and paired source | Function | Different answers | Same answer | Files scanned across revisions |
|---|---|---:|---:|---:|
| M01 · Django [3.1](https://github.com/django/django/blob/ec5bc3a991bf6f2b9afe9b1b4068e4a1e62001c2/django/utils/text.py#L394-L406) and [3.2](https://github.com/django/django/blob/b6475d7d7940f3ce575e0b0f2d83e517f899b4cf/django/utils/text.py#L394-L407) | `slugify` | 14 | 10 | 1,782 + 1,833 |
| M02 · packaging [23.0](https://github.com/pypa/packaging/blob/e3f218269c0f2fd2aff228b310d7f474a3ffd487/src/packaging/tags.py#L122-L123) and [23.1](https://github.com/pypa/packaging/blob/d563917280d65a6ce2e622bd3d07438e1ee259f3/src/packaging/tags.py#L122-L123) | `_normalize_string` | 16 | 8 | 12 + 13 |
| M03 · Rich [4.0.0](https://github.com/Textualize/rich/blob/e7849495bba31d9320e17c23f24d50f6e3447486/rich/markup.py#L35-L44) and [5.0.0](https://github.com/Textualize/rich/blob/1ffbd443774cbc4bf9ddd968aef7c03322f33cf0/rich/markup.py#L41-L50) | `escape` | 18 | 6 | 46 + 45 |
| M04 · Tabulate [0.8.8](https://github.com/astanin/python-tabulate/blob/3b3ff4c9c68af2ca10c80d4c972b05252ab6aad4/tabulate.py#L593-L628) and [0.8.9](https://github.com/astanin/python-tabulate/blob/ee9daa24d46896d565d3d1262fb59627a0610d0b/tabulate.py#L593-L620) | `_isnumber` | 12 | 12 | 8 + 8 |
| Total | 4 tasks | 60 | 36 | 3,747 |

Each task has 24 calls, with one ordinary Python string in **args**, named options in **kwargs**, the older and newer values in **outputs**, and the design family in **origin**. Only M04 returns booleans. Integer 0 and 1 cannot replace them. Every input string is unique even after ignoring task names and options.

## Where the cases come from

* **M01.** Edges places hyphen runs, whitespace, punctuation and underscores near the ends or inside a name. Ascii checks decomposition and dropped symbols. Unicode checks compatibility forms, mixed scripts and a decomposed accent. The [maintainer tests](https://github.com/django/django/blob/b6475d7d7940f3ce575e0b0f2d83e517f899b4cf/tests/utils_tests/test_text.py#L191-L214) motivate preserving explicit Unicode behavior. Twelve calls omit the option. Six set it to false and six to true. The independent rule uses a hand-transcribed map for these inputs and takes the internal interval from first to last alphanumeric for 3.2. A unit test compares the map with Python's normalization. The cross-check caught one dropped Greek delta in an initial pair of hand labels. Both forms retain the lowercased delta when Unicode is enabled.
* **M02.** Space varies ASCII spaces singly, in runs and adjacent to existing marks. Spacing introduces other whitespace and similar-looking characters. Stable exercises unaffected keys. The rule scans characters against two allowed replacement alphabets. The [platform test](https://github.com/pypa/packaging/blob/d563917280d65a6ce2e622bd3d07438e1ee259f3/tests/test_tags.py#L602-L606) motivates keeping the distinction between ASCII space and other spacing. This is a string helper check only.
* **M03.** Unpaired and pairs exercise unmatched, nested, adjacent and numeric brackets. Backslash tests pre-existing slashes. Stable covers other delimiters. A character translation table predicts the exact returned strings. The [old example](https://github.com/Textualize/rich/blob/e7849495bba31d9320e17c23f24d50f6e3447486/tests/test_markup.py#L7-L8) and [new example](https://github.com/Textualize/rich/blob/1ffbd443774cbc4bf9ddd968aef7c03322f33cf0/tests/test_markup.py#L25-L26) use a single bracket pair. The fixture covers the helper's return only.
* **M04.** Group and loose examine [comma handling](https://github.com/astanin/python-tabulate/blob/3b3ff4c9c68af2ca10c80d4c972b05252ab6aad4/tabulate.py#L601-L628) in ordinary groupings, irregular placements, special values and exponents. Reject and accept supply shared controls. The second rule uses a grammar and decimal magnitudes without floating-point conversion. It deliberately leaves a band around overflow outside its domain. Removing commas can make even a very large exponent acceptable in 0.8.8 because that branch returns before the finite-value check.

## Disjointness and reproduction

Run from the repository root with Python 3.11 or later. No model, upstream package, installation step or external service is needed.

~~~sh
python3 -B -S -m paper.astra_next.compat_checks.verify
python3 -B -S -m unittest paper.astra_next.compat_checks.test_checks
~~~

The first command checks the fixture digest, types, label agreement, uniqueness, example exclusions, group coverage and saved source counts. The second includes negative controls for changed labels, duplicate strings, boolean coercion and a synthetic archive with exposed examples.

The [source receipt](sources.json) binds the input corpus, eight revisions, target functions, a named test file per revision and the aggregate file hashes. The static screen parsed each target module and all Python files in the corresponding top-level test or tests directory. It also parsed twelve doctest expressions in the target function docstrings. None of the task's 24 arguments appeared as an exact string literal in those files or expressions, in either revision. This check does not cover constructed arguments, other file types, alternate repositories, versions outside the pairs or pretraining exposure. It counts file visits across releases, so unchanged files can appear twice.

To recompute that optional screen, put each GitHub source archive under its 40-character revision followed by .tar.gz in a local folder. Supply the folder with the following command.

~~~sh
python3 -I -B -S paper/astra_next/compat_checks/verify.py --archives /path/to/archives
~~~

Both paths read data only. Neither executes a release implementation or a model submission. Measured execution against those versions belongs to the separate isolation procedure. The labels do not establish which version a client wants or whether a replacement works elsewhere in the library.
