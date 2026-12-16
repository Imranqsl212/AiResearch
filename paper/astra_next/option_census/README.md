# How often can the mechanical rule offer an edit?

Across ten pinned Python releases, **79 of 861 public-looking top-level definitions (9.18%)** have at least one candidate default change after holding out the selected names. Exactly 60 offer one change. Another 19 offer several (2.21% of all 861, or 24.05% of the 79). All 108 proposed changes flip a Boolean. No held-in public definition has a literal 10 or 16 default.

The [scope](SCOPE.md) was fixed before counting, with the U tasks and [rule](../mechanical/rule.py) already known. Its SHA-256 is `88986a7289c693d351cd591ece201cf9c7b5faddcc9ad59d20d48b71df3b94ed`. This records an internal ordering of work without external timestamp certification.

## Primary frame

Each definition is considered in isolation with only its required positional arguments supplied. We count syntactic choices before any input values, outputs, requests or tests. One choice may still be wrong or unobservable. Several choices indicate ambiguity at this stage.

| Release | Included definitions | Zero | One | Several | Any |
|---|---:|---:|---:|---:|---:|
| Pydantic 2.5.3 | 273 | 267 | 5 | 1 | 2.20% |
| Click 7.1.2 | 53 | 38 | 8 | 7 | 28.30% |
| inflection 0.5.1 | 11 | 11 | 0 | 0 | 0.00% |
| more-itertools 10.5.0 | 140 | 131 | 8 | 1 | 6.43% |
| Python-Markdown 3.7 | 50 | 49 | 1 | 0 | 2.00% |
| Jinja 3.1.4 | 145 | 134 | 7 | 4 | 7.59% |
| TextBlob 0.18.0.post0 | 26 | 23 | 3 | 0 | 11.54% |
| colour 0.1.5 | 9 | 8 | 1 | 0 | 11.11% |
| python-slugify 8.0.4 | 2 | 1 | 0 | 1 | 50.00% |
| boltons 24.0.0 | 152 | 120 | 27 | 5 | 21.05% |
| **All** | **861** | **782** | **60** | **19** | **9.18%** |

The unweighted mean across projects is 14.02%. That mean gives python-slugify's two definitions as much weight as Pydantic's 273.

- The 234 included package files contain 1,271 direct definitions. Another 343 Python files fall outside the package paths. We separately count 3,475 methods, nested functions and other definitions outside the module's direct body.
- In order we exclude ten held-out entries, 246 definitions under private-looking module paths, 121 private-looking function names and 33 overload declarations. No other direct definition shares its project's held-out name.
- Of the 782 with no proposal, 197 have unsupported structure. The first applicable reasons are async (15), decorated (40), positional-only (0), keyword-only (64), variadic positional (31) and variadic keyword (47). The other 585 lack an eligible literal.
- The counts agree with and without recursive binding preservation. No held-in proposal required a recursive insertion or triggered a rejection.

## Sensitivity to the denominator and release

Including private definitions and overloads gives 89/1,261 (7.06%). Restricting the public-looking set to definitions with a literal Boolean default gives 79/125 (63.20%). The remaining 46 in that subset have unsupported structure, including 27 classified as keyword-only.

Replacing only Pydantic and Click with the second pinned releases gives 79/863 (9.15%). The two frames share eight projects. The [full tables](summary.json) include separate release counts, exclusions and file hashes for both frames and all three denominators.

Public visibility here is a path, name and decorator heuristic. A shipped package can re-export private names or include testing and compatibility helpers. Methods and dynamically introduced bindings are outside the census. Projects were chosen for the existing U tasks. The fractions describe static reach in this frame only. They give no rate of actual default changes, bugs, successful repairs, or human preferences.

## Reproduce offline

Run with Python 3.11 or newer from the repository root. The first two commands check the recorded data using the standard library alone.

```sh
python3 -I -B -S paper/astra_next/option_census/census.py
python3 -I -B -S paper/astra_next/option_census/test_census.py -q
```

[Bindings](bindings.json) cover the scope, counting code, [release metadata](../upstream/provenance.json), [entry names](../upstream/cases.json), [tree digests](../trees/tree_index.json), rule, [structural records](structure.json.gz) and summary. The records contain relative paths, hashes, locations, counts and structural flags. Data-only replay checks the partitions and rebuilds the summary. Rechecking source selection, AST extraction and proposal syntax requires the already pinned local archives.

With all twelve `<revision>.tar.gz` files in one directory, run the following commands in order. Set `cache` to that directory.

```sh
cache=.research-state/followup/archives
python3.11 -I -B -S paper/astra_next/option_census/census.py --cache "$cache"
python3.11 -I -B -S paper/astra_next/option_census/crosscheck.py --cache "$cache"
```

The first command verifies all regular-file digests, pinned modules, functions and licenses. It reparses package members using Python 3.11 syntax, checks the proposed edits by parsing them and compares every structural record. The second independently counts definitions and rendered default values from source and compares package digests and each release table. It fails if a recursive binding would need insertion. This shortcut applies to these held-in definitions only. Neither command downloads, extracts to disk, imports or runs package code.
