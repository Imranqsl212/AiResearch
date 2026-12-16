# Python function edits from ten upstream projects

Each case changes one function that produces a user-visible result. The ten repositories do not appear in the [earlier candidate registry](../../astra/corpus/registry.csv). Click and Jinja share the Pallets organization. Treat the 120 hidden inputs as repeated checks within ten tasks.

The first two cases compare actual releases. Either direction can represent a compatibility requirement, even when a maintainer classified the newer behavior as a bug fix. The other eight cases ask what would happen if an existing option had a different default. Each of those starts with an exact upstream function on side 0 and a **counterfactual default** on side 1. Neither the optional modes nor their behavior were invented for the study.

| ID | Project and function | Difference between the two sides | Evidence |
| --- | --- | --- | --- |
| U01 | Pydantic `to_snake` | 2.5.3 and 2.6.4 split acronyms and digits differently | [Maintainer change](https://github.com/pydantic/pydantic/pull/8316) |
| U02 | Click `make_default_short_help` | 7.1.2 and 8.0.4 differ on paragraph boundaries, the formatting marker and the space reserved for an ellipsis | [Paragraphs](https://github.com/pallets/click/issues/1082) and [width](https://github.com/pallets/click/issues/1849) |
| U03 | inflection 0.5.1 `camelize` | Capitalize or lowercase the first letter | [Casing option](https://inflection.readthedocs.io/en/latest/#inflection.camelize) |
| U04 | more-itertools 10.5.0 `is_sorted` | Allow or reject adjacent ties | [Strict sorting](https://more-itertools.readthedocs.io/en/v10.5.0/api.html#more_itertools.is_sorted) |
| U05 | Python-Markdown 3.7 `parseBoolValue` | Interpret a missing value as false or preserve it | [Boolean parsing](https://python-markdown.github.io/reference/markdown/util/#markdown.util.parseBoolValue) |
| U06 | Jinja 3.1.4 `do_int` | Read decimal or hexadecimal integer strings | [Integer filter](https://jinja.palletsprojects.com/en/stable/templates/#jinja-filters.int) |
| U07 | TextBlob 0.18.0.post0 `strip_punc` | Remove punctuation at the edges or everywhere | [Pinned docstring](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/src/textblob/utils.py#L1-L17) |
| U08 | colour 0.1.5 `rgb2hex` | Use short hex when possible or require six digits | [Pinned examples](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/colour.py#L495-L530) |
| U09 | python-slugify 8.0.4 `smart_truncate` | Clip a prefix or fit whole words, skipping words that exceed the remaining limit | [Truncation options](https://pypi.org/project/python-slugify/8.0.4/#options) |
| U10 | boltons 24.0.0 `redundant` | Return each duplicate once or group all its occurrences | [Duplicate reporting](https://boltons.readthedocs.io/en/latest/iterutils.html#boltons.iterutils.redundant) |

## Files and scoring

[Cases](cases.json) stores two requirements, two standalone Python files and 13 hand-labeled examples per task. Indices 0 and 1 join each requirement to its starting function and expected output. The first example distinguishes the requirements and may be shown. Hold out the other 12 examples, including both disagreements and shared behavior. Keep the alternate program, metadata and held-out data out of the task prompt. Across cases 63 hidden inputs distinguish the contracts and 57 check shared behavior.

Call the named entry with one positional JSON value. U09 alone has `unpack: true` because a nonzero length is needed to expose truncation. Pass its input pair as `smart_truncate(string, max_length)`. Compare JSON including types, so false, zero and null are distinct. The expected values were written independently of execution and checked against the reference files. A pass concerns only the given input domain. In particular, the task examples exercise defaults. They cannot establish that an arbitrary edit retained every explicit option.

[Provenance](provenance.json) records each original repository, release tag, commit, repository-relative module and license paths, one-based inclusive line range, documentation, task scope and variant mapping. SHA-256 digests cover the full module, exact function including its terminal newline, unmodified license, and each standalone file. Tagged and commit-pinned downloads were byte-identical for all 12 module and notice pairs. Retain the [upstream notices](notices/) with redistributions of the excerpts.

An exact function retains its upstream docstring and body. The isolated file may also carry the necessary imports or constants found in that module. For example, U04 selects three names from longer import lists. The two Click revisions share parameter names, order and defaults, while the later version adds type annotations. Counterfactuals adjust one default and update docstring examples where needed. U03 also selects the uppercase branch in a recursive call to avoid recursing indefinitely under the changed default.

## Offline reference replay

Use Python 3.10 or later from this directory. No upstream package or installer is needed.

```sh
python3 -I -B verify.py --check
```

The verifier pins the reviewed JSON bytes before it runs the small reference functions. It reads no candidate code or network data. [The reference receipt](verification.json) covers 260 default calls and 416 additional calls with explicit options. For each counterfactual task, both reference files are also tested with both option values against the independent output table. This is a check on the references. It does not add those calls to the hidden task score.

## Reconstruct and check the original source layout

```sh
cache="$(mktemp -d)"
python3 -I -B splice.py audit "$cache" --download --check
python3 -I -B splice.py audit "$cache" --check
```

The optional download reads only pinned source modules and notices into `CACHE/OWNER/REPOSITORY/COMMIT/`, retaining paths such as `src/click/utils.py`. The second command replays offline. Both verify all file hashes, exact function bytes, imports and constants. They insert each of the two variants into every applicable source snapshot in memory, parse the resulting source, and compare the 24 module hashes with [the source audit](source-audit.json). The exact self-splices must reproduce the full starting module byte for byte.

## Splice a single edit

For a downloaded source tree, make a disposable copy before writing. A clean local checkout at the listed commit works as well. The following example starts from Pydantic 2.5.3.

```sh
tree="$(mktemp -d)"
cp -R "$cache/pydantic/pydantic/9f58e785a5f1f2c34437f6e9b6adcd5b969e0df4/." "$tree/"
python3 -I -B splice.py splice U01 "$tree" --variant 1
python3 -I -B splice.py splice U01 "$tree" --variant 1 --write
```

By default the command prints a diff. The second invocation replaces only the selected function. To use an edited file, supply `--file edited.py` in place of `--variant 1`. It may contain just the function or the unchanged import and constant context followed by the function. The tool requires the original parameter names, order and number of optional arguments. For the newer clean checkout of U01 or U02, select `--source-index 1`. Counterfactual cases have one upstream checkout, indexed by 0.

The splice tool checks the original module and license bytes, parses the supplied text, and never imports or executes the patched file. This corpus measures isolated function behavior and whether a replacement can be inserted into its source module. Upstream builds, other call sites, repository-wide test suites and end-to-end repairs were outside the evaluation.
