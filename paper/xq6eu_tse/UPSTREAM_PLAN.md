# Release-test inputs for a separate technical check

Local note, 26 December 2026 UTC, written after inspecting the XQ6EU estimates, client code, historical results and release metadata. The metadata for the 30 fixed versions list 30 source archives totaling 9,041,208 bytes. The extraction and results for this check have yet to be run. This is a retrospective validation exercise. Its choices were informed by the original outputs. It cannot extend, amend or supply missing observations to [XQ6EU](https://osf.io/xq6eu/overview). No inference, paid service or change to the registered tests is part of this check.

## Motivation

A deliberate choice of hidden inputs could make different default options appear more consequential than they are on other inputs. Can the original pairs also produce different outcomes on literal arguments appearing in tests distributed with their pinned releases? Can an already recorded change of file under a swap of posterior rows reach those outcomes? The second question applies an existing choice mechanically. It does not predict how a model would answer a different question.

A source argument is an external example for a wrapper, with no imported assertion or ground truth about a request. Neither the source function's complete call context nor its test assertion is preserved. Pinned clients and their two explicit reference calls still define the comparison. No claim of independence from knowledge of library sources, a new random sample, or a human assessment follows. Some packages omit tests from their source distributions.

## Source frame and static screen

Keep all P01 through P30 in order, including failures and zero yields. Use the non-yanked source distribution at exactly the version of the frozen wheel from the original PyPI response. Require exactly one matching source release and verify its length and SHA-256. No repository fallback. Treat archives as data. Never run setup scripts, test modules or repository programs.

* Bound a download by its size and 8 MiB. Limit regular archive payloads to 64 MiB, the number of members to 10,000 and the cumulative Python test source to 16 MiB. Skip individual test files larger than 512 KiB and record them. Stop a project on a breached archive-wide limit. Parse with isolated CPython 3.11 and keep parse failures in the inventory.
* Consider regular Python files in directories named test or tests and files named test.py, tests.py, conftest.py, test_*.py or *_test.py, case insensitive. Ignore the release directory. Count literal calls by terminal function spelling in the table below, including simple aliases resolved from file-level imports of the target package. Retain a conservative secondary subset requiring a matching package import and symbol. Mark unresolved calls as lexical matches. Dynamic dispatch, scope, rebinding, intent and execution are unverified even with a matching import.
* Read positional arguments only except for P16. Reject starred/unpacked expressions, executable expressions, duplicate mapping keys, non-string keys, non-finite numbers, integers outside a signed 32-bit range, floats above 100 million in magnitude and strings above 512 UTF-8 bytes or with a NUL. Allow JSON scalar values within containers, signed numeric literals, lists, tuples converted to lists and dictionaries in source order. At most four nested containers, 16 items per container and 2,048 bytes per projected input as compact, ASCII-escaped JSON. No names are evaluated.
* Exclude the project's own ten inputs by exact ordered JSON representation. Collapse identical projected literals within project, recording source locations, file digests and occurrence counts. Keep at most 32 new distinct inputs per project, in ascending SHA-256 order over the compact ordered representation, with no replacement based on outputs. This is deterministic capping, without probabilistic sample claims. Never retain third-party source, literals or their raw outputs in the report.

## Input mapping

Arguments are counted from one. Text means a Python string. A scalar number excludes Boolean. All other arguments and keyword settings are discarded. The original client supplies its own context. Module roots are taken from the imports in the fixed client. These rules privilege literal, direct calls and may yield little coverage.

| ID | Name at call | Input for the client |
|---|---|---|
| P01 | natsorted | First, a list of strings or a list of numbers |
| P02 | format_size | First, a number |
| P03 | dumps | Every top-level text value in a first-argument dictionary, each wrapped under the original s key |
| P04 | dumps | First, a dictionary |
| P05 | dumps | First, a dictionary |
| P06 | parse_stylesheet | First, text |
| P07 | parse | First, text |
| P08 | markdownify | First, text |
| P09 | uts46_remap | First, text |
| P10 | canonicalize_url | First, text |
| P11 | encode | First, a nonempty list of numeric pairs in the interval from -180 to 180 |
| P12 | haversine | Second, a latitude and longitude within 90 and 180 degrees of zero |
| P13 | sanitize_filename | First, text |
| P14 | name_to_hex | First, text |
| P15 | figlet_format | First, text |
| P16 | dotenv_values | Text passed directly to StringIO in the stream keyword |
| P17 | parse | Second, text, with the wrapper's fixed pattern |
| P18 | parse | First, text, via the wrapper's Version API |
| P19 | diff | Second, a dictionary |
| P20 | dumps | First, a dictionary |
| P21 | flatten | First, a dictionary |
| P22 | dicttoxml | First, a dictionary |
| P23 | lazy_pinyin | First, text |
| P24 | get_display | First, text |
| P25 | add_row or add_rows | One numeric cell in each row, as a list of scores |
| P26 | add_row | The only numeric cell of a one-cell row |
| P27 | parse_date | First, text |
| P28 | url_normalize | First, text |
| P29 | transpile | First, text |
| P30 | fromRoman | First, text |

## Execution and reporting

Use the same verified wheels, generated functions, platform accommodations and read-only macOS isolation. New inputs are inert data. For each selected input call both files and both explicit arguments, then repeat in a second process with the input and file orders reversed. Each child is limited to six CPU seconds, no networking or file writes, and a short wall-clock timeout. Schedule serially under the Mac resource guard. Report child or transport failures and preserve unobserved inputs as unknown. No silent selection by outcome.

Compare the exact typed representation or exception class. Log exceptions outside the original allowlist separately. Keep all reproducible, reference-matching pairs in a descriptive accounting, distinguish joint rejections, return-versus-exception and two different results, and show a restricted tally allowing only returns or prespecified exceptions. Any reference or repeat discrepancy is a technical failure. Count such failures separately. Preserve both passes by digest and all source identifiers needed to regenerate the measurements.

Report how many fixed projects, test files and unique inputs contributed at each stage. Report differences by project and both the pooled and equal-project averages among projects with supported measurements, with denominators. Also give the stricter import-supported counts. For the archived posterior row-order pairs, count different outcomes after applying the two selected files to these inputs. Compare the same projects' original eight calls separately, keeping choices fixed and giving equal project weight within each comparison. No new H1, test of significance, replacement check, forecast of field frequency or assumption about actual client intent is defined here.
