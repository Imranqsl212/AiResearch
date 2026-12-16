# Independent checks for ten Python edits

**Human review is pending.** The [holdout](holdout.json) contains 24 new calls per task. The inputs and paired answers were written without consulting model outputs, then checked against [independent rules](properties.py) and the original functions at the [pinned revisions](../upstream/provenance.json). No model calls, candidate executions or upstream test runs were involved.

**Before reusing a rule**, see the [extended label audit](EDGE-RESULTS.md). Every existing label was reproduced. New cases expose limitations involving numeric text and the representation of repeated zeros. Use the [separate calculator](extended.py) on the documented grid and check new inputs against the references.

These are new fixtures for the same ten functions. They measure additional behavior within those tasks. They do not add independent projects or establish repository-wide correctness. Keep inputs, labels, origins and verification files outside all model prompts and working copies used for generation.

## Reading the data

For a row in task `Uxx`, call the entry in [cases.json](../upstream/cases.json) with `entry(*row["args"], **row["kwargs"])`. Compare the result with the element of `outputs` indexed by the requested contract. Preserve list order and JSON types, including the distinction between false, zero and null. U09 always takes two positional arguments. Every other task takes one.

The pair of positional arguments and keyword arguments is unique within each task and disjoint from the original example calls, including the original single-option checks. U05 uses the same null input twice with different keyword arguments. The `origin` of each probe names a family under that task's `origins` in [sources.json](sources.json). Each task also lists the exact source links, source indices, file hashes and one-based inclusive line spans used in designing those families.

| Task and selected primary evidence | Defaults differ | Defaults agree | Named options agree |
| --- | ---: | ---: | ---: |
| U01 · Pydantic [old](https://github.com/pydantic/pydantic/blob/9f58e785a5f1f2c34437f6e9b6adcd5b969e0df4/tests/test_utils.py#L519-L542) and [new](https://github.com/pydantic/pydantic/blob/6214a4bc472bfc4cd72232ab5d407dc640dc64aa/tests/test_utils.py#L519-L543) alias tests | 16 | 8 | 0 |
| U02 · Click [command tests](https://github.com/pallets/click/blob/1784558ed7c75c65764d2a434bd9cbb206ca939d/tests/test_commands.py#L43-L72) and [helper tests](https://github.com/pallets/click/blob/bf1a6d4956cbbbfd0a6f4dd6310c8110cf89f7fe/tests/test_utils.py#L473-L506) | 13 | 7 | 4 |
| U03 · inflection [case tests](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/test_inflection.py#L342-L352) | 13 | 3 | 8 |
| U04 · more-itertools [ordering checks](https://github.com/more-itertools/more-itertools/blob/4998a257373f36e91edef7324572ed8df10f39d1/tests/test_more.py#L4325-L4395) | 8 | 8 | 8 |
| U05 · Python-Markdown [configuration tests](https://github.com/Python-Markdown/markdown/blob/da03cd646d00a77786ae1e0bc79b01a5539852bc/tests/test_apis.py#L735-L752) | 8 | 8 | 8 |
| U06 · Jinja [filter tests](https://github.com/pallets/jinja/blob/dd4a8b5466d8790540c181590b14db4d4d889d57/tests/test_filters.py#L192-L215) | 9 | 7 | 8 |
| U07 · TextBlob [punctuation tests](https://github.com/sloria/TextBlob/blob/146eed9dd59f948392770bd573ef705e5141114c/tests/test_utils.py#L10-L18) | 11 | 5 | 8 |
| U08 · colour [notation guide](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/README.rst#L148-L153) and [inverse conversion](https://github.com/vaab/colour/blob/11f138eb7841d2045160b378a2eec0c2321144c0/colour.py#L495-L570) | 8 | 8 | 8 |
| U09 · python-slugify [helper tests](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/test.py#L531-L541) and [wrapper tests](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/test.py#L76-L118) | 10 | 6 | 8 |
| U10 · boltons [API index](https://github.com/mahmoud/boltons/blob/992a58c1036fcf4d52cbf3313b6217b7c07b11d9/docs/iterutils.rst#L19-L28) and [documented examples](https://github.com/mahmoud/boltons/blob/992a58c1036fcf4d52cbf3313b6217b7c07b11d9/boltons/iterutils.py#L826-L859) | 12 | 4 | 8 |
| **Total** | **108** | **64** | **68** |

Report the three columns separately. A default disagreement distinguishes the contracts. Agreement checks behavior that should survive an edit. A named option checks a caller's explicit choice. For U02 this means naming the fixed width on four shared cases. For U03–U10 every named probe supplies the switched option and each task checks both original choices. Extra supported options appear only in this diagnostic group.

## Scope and exclusions

- **U01** uses ASCII letters, digits and underscores. A neighboring-character rule predicts all insertions, including repeated acronym runs, digit transitions and preserved padding. Unicode casing and hyphen conversion are outside these two releases' task scope. There is no optional argument.
- **U02** uses plain ASCII help and width 45 throughout. Both releases stop after a word ending in a period. The old release can append three dots after using all 45 characters. The newer release reserves three characters when truncating, uses the first paragraph and drops a standalone initial backspace marker. The newer helper tests motivate the boundaries. Their smaller widths are excluded, as are terminal display widths and escape formatting.
- **U03** changes only the first character of each nonempty alphanumeric component. The initial component obeys the requested casing. Preserve the rest of each acronym. Empty strings, non-ASCII names, edge underscores and consecutive underscores are excluded.
- **U04** compares homogeneous integer or string lists with their sorted order. Strict order also requires distinct values. Long lists include a late tie or inversion. Omit reverse order, key functions, iterators, NaN and mixed-type comparisons.
- **U05** uses recognized strings and null only. Twelve remaining capitalizations of the missing-value token appear across default and named calls. These are spelling variants of one concept. The original calls already cover bare null, so both new null calls combine the preservation flag with disabled error reporting. Exclude unrecognized strings and implicit conversion of numbers or containers.
- **U06** reads integer text by digit position, then uses decimal truncation on simple finite fallback inputs. The tests include a string that is both exponent notation and hexadecimal digits. Named checks cover bases 2, 8, 10 and 16, including custom integer fallbacks. Exclude invalid bases, non-finite or overflow conversions, user-defined objects and values whose truncation depends on floating point precision.
- **U07** trims whitespace once, then removes ASCII punctuation from the edges or everywhere. One input contains all 32 ASCII punctuation marks. Interior whitespace, exposed spaces and non-ASCII punctuation retain their original characters. No normalization or second whitespace trim is assumed.
- **U08** takes exactly three normalized components. A decimal calculation checks the original rounding allowance at half-byte steps. Three digits suffice exactly when each rounded byte is divisible by 17. Exclude values at the numerically unstable edge of the allowance, additional channels and out-of-range values.
- **U09** checks the standalone helper with nonnegative character limits. Whole words fit greedily, with a prefix fallback if none fit. Named probes add single-character separators and explicit order preservation. The [wrapper call site](https://github.com/un33k/python-slugify/blob/f85f9488520148d5f6899b5639199882b605e30a/slugify/slugify.py#L190-L195) also replaces separators after truncation. Wrapper formatting, transliteration, repeated separators during truncation and multi-character separators are excluded.
- **U10** orders repeated scalar values by their second index. Counts determine group sizes, including the first occurrence. The pinned reference is the documented API with its own examples. No separate direct upstream test is claimed for this case. Exclude custom keys, unhashable values and cross-type equality collisions such as true and 1.

## Verification and discrepancy log

The independent calculations agreed with the hand labels on all **480 outputs** before reference replay. Both release files were checked for U01 and U02. For U03–U10 the unmodified function supplies both behaviors by taking its own default or receiving the other mode explicitly. A caller-supplied value always wins. The 64 named probes in these eight tasks each require a single source call for both labels. This gives **416 source calls** overall. No output discrepancies required relabeling.

The [verifier](verify.py) checks parameter names and defaults on both sides, then executes only the 12 byte-pinned original function files with their isolation context. The eight edited files are parsed only. The [receipt](verification.json) records counts and hashes. The external checks covered 12 original modules and 22 evidence spans across 18 files, four of them also original modules. External tests and documentation are read as bytes only. The direct evidence for U08 and U10 comes from documentation and examples. U09 also has indirect evidence through its caller.

From this directory, run the following with Python 3.10 or later and the standard library. The first command uses only the labels and independent rules. The second replays the original excerpts and checks the receipt offline.

```sh
python3 -I -B properties.py
python3 -I -B verify.py --check
```

For a full byte audit, the first command below downloads 26 distinct files from the pinned public commits into a fresh cache. The next command rechecks that cache offline. The downloader accepts only the recorded SHA-256 hashes. It does not install packages or import upstream test code.

```sh
cache="$(mktemp -d)"
python3 -I -B verify.py --check --modules "$cache" --evidence "$cache" --download
python3 -I -B verify.py --check --modules "$cache" --evidence "$cache"
```

The offline and full cached checks passed on CPython 3.10.18, 3.11.18, 3.12.2 and 3.14.7. Human reviewers should still judge the scope choices, semantic overlap between probes and whether to report option diagnostics alongside the original default checks.
