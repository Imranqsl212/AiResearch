# Coverage of a fixed default editor across released Python distributions

**The editor reproduced 0 of 21 changed functions in the older-to-newer direction.** Even with an oracle selecting its best single proposal, it could not reproduce all target defaults in any case. The reverse comparison gave the same result.

The 21 functions contained 30 changed scalar defaults. None was a Boolean flip or an integer swap between 10 and 16, the only edits this rule proposes. This rules out universal coverage of the observed changes. With no qualifying Boolean flips, the Boolean-only coverage rate is undefined. Selection accuracy when the required edit is available remains unmeasured.

## Denominators

| Stage | Function comparisons | Contributing packages |
| --- | ---: | ---: |
| Same normalized module path and public function name | 7,634 | 75 |
| Same parameter names, order, kinds and optionality | 7,157 | 75 |
| At least one aligned pair of simple scalar defaults | 2,438 | 63 |
| At least one such pair changed | 21 | 10 |
| Includes a Boolean-to-Boolean change | 0 | 0 |

The 21 observations came from ten packages. The largest contributors were docutils (6) and networkx (4). Mistune, PyYAML and xarray contributed two each. Altair, attrs, charset-normalizer, NLTK and seaborn contributed one each. No package supplied a successful match.

| Result on the 21 changed functions | Older to newer | Newer to older |
| --- | ---: | ---: |
| Functions with a proposal | 12 | 12 |
| Packages with a proposal | 6 | 6 |
| Individual proposals | 18 | 16 |
| Functions with all target default expressions | 0 | 0 |
| Functions matching executable syntax | 0 | 0 |
| Functions matching the full tree | 0 | 0 |
| Generation errors | 0 | 0 |

A proposal could change an unrelated option. The nine functions without a proposal in each direction remain in the denominator. No proposal required inserting a binding at a recursive call.

Of 288 package and cutoff combinations, six had no eligible release and 33 had archives above 4 MiB. The 249 remaining snapshots represented 234 distinct archives, all verified by size and SHA-256. Of 192 adjacent intervals, six involved missing snapshots, 24 involved oversized archives and 15 had identical archives. This left **147 comparisons across 79 packages** with no duplicate pairs or unresolved downloads.

Across the 234 distinct archives, 8,471 Python files passed path filtering. The scanner parsed 8,432, excluded 39 unreadable modules and found zero duplicate normalized paths. It excluded 216 repeated public names within modules and retained 14,998 unique public function definitions.

## What the counts mean

The [design](DESIGN.md) fixed a convenience sample of [96 Python distributions](frame.tsv) and cutoffs at 1 January in 2020, 2023 and 2026 UTC. Each observation identifies a package, adjacent cutoff pair, normalized module path and top-level synchronous function. We call a function public if its name does not start with an underscore. This spelling convention does not establish that the function is a supported API. The same function can contribute twice. Comparing endpoints cannot identify the release that introduced a change.

A function enters the denominator when the parameter names, kinds, order and optionality match, and at least one corresponding simple scalar default differs in type or value. A change to a named expression alone does not count. Decorators and parameter lists the proposer cannot edit remain in the denominator. See [path exclusions](paths.py) and the [primary scanner](scan.py).

The [unchanged proposer](../mechanical/rule.py) sees every unbound default. It can flip one Boolean literal or swap integer literals 10 and 16. It preserves omitted values at direct recursive calls. Each direction gets the best single proposal, with no requirement to infer which option changed. Default matching compares every default expression. Executable matching removes the outer function's leading docstring and return annotation, and argument annotations throughout its tree. Full matching keeps them. Formatting, comments, type comments and source locations do not affect these comparisons.

A full match certifies syntax only. Behavior can depend on surrounding code or dependencies, and a different syntax tree can implement the same behavior. These figures describe one fixed editor on the observed comparisons. They cannot establish model accuracy, a population frequency or the effectiveness of other editors. No release was installed, imported or executed.

## Reproduce the results

Use CPython 3.11 and its standard library. Run these commands at the repository root. The offline check needs no source archives. It verifies the pinned selection and rule hashes, recounts the saved observations, and compares the result and uncompressed receipt hash with [counts.json](counts.json).

```sh
python3.11 -I -B paper/astra_next/release_defaults/report.py
python3.11 -B -m unittest paper.astra_next.release_defaults.test_index paper.astra_next.release_defaults.test_scan
```

The [selection](selection.json.gz) contains the chosen filenames, URLs, sizes, UTC upload times and SHA-256 values. The [receipts](receipts.json.gz) hold archive and interval counts, changed records, and hashes of source excerpts and syntax trees. They contain no upstream source excerpts. Text and byte default values appear as hashes.

### Replay from the pinned archives

The first archive command downloads only the pinned sources within the size limit. For an offline replay, use an existing directory of verified `<sha256>.tar.gz` files as `cache` and run the last two commands. The scanner compares a fresh computation with the saved receipts. The `--write` flag is for the first recording only.

```sh
cache="$(mktemp -d)"
python3.11 -B -m paper.astra_next.release_defaults.archive "$cache" --download
python3.11 -B -m paper.astra_next.release_defaults.archive "$cache"
python3.11 -B -m paper.astra_next.release_defaults.scan "$cache"
```

The pins define the source replay. To check the original selection against preserved project-index JSON files, use `python3.11 -B -m paper.astra_next.release_defaults.archive "$cache" --index` with the index cache. A new index query can give different results if files have been withdrawn or metadata has changed.

### Optional independent recount

```sh
out="$(mktemp -d)"
python3.11 -B -m paper.astra_next.release_defaults.recount "$cache" "$out" --check --check-aligned
```

The [second reader](recount.py) uses its own path, signature, literal and proposal logic. It writes `aligned.jsonl`, `changed.jsonl` and `summary.json` in a new or empty directory before reading the primary receipts. The check compares archive defects, interval counts, every changed function and parameter type pair, proposal names, preserved call counts, errors and all three directional outcomes. The receipts retain aggregates for unchanged functions. After the independent computation, `--check-aligned` imports the primary inventory code and verifies each aligned identity, scalar pair count and change indicator. Both checks agreed across all 7,157 aligned observations and all 21 changed observations in both directions.

Both readers rely on CPython's parser and the same selection. The second edits trees directly, so it can miss an error that arises only when editing and reparsing source text. It also strips documentation and return annotations inside nested functions for the executable comparison. The primary scanner defines the reported result.
