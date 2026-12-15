# Source identity, reuse and notices

**64 task pairs represent 29 project roots.** Two groups of tasks share an entire reference program. Six tasks reproduce an earlier technical pilot exactly. Project counts, task counts and counts of distinct programs therefore answer different questions.

This check used reference files, earlier case definitions and public upstream metadata on 15 December 2026. It did not use model submissions or grades. The [task index](report.json) gives both repository-root locators for each task, every known upstream module and license link for the Python excerpts, the duplicate groups and input hashes. Locators start at the repository root and use a JSON pointer after the fragment marker. A migration locator selects the object whose context and body form the program.

| Set | Tasks | Project roots | GitHub owner accounts | Calls compared |
|---|---:|---:|---:|---:|
| C01–C06 · earlier adapters | 6 | 4 | 3 plus SQLite outside GitHub | 30 |
| C07–C34 · JavaScript adapters | 28 | 7 | 7 | 224 |
| C35–C50 · Go and Java adapters | 16 | 4 | 4 | 160 |
| U01–U10 · Python functions | 10 | 10 | 9 | 578 |
| M01–M04 · additional Python release pairs | 4 | 4 | 4 | 148 |
| Total | 64 | 29 | 27 plus SQLite | 1,140 |

## Overlap across projects and studies

The [public metadata extract](public.json) records each [GitHub repository lookup](https://docs.github.com/en/rest/repos/repos#get-a-repository), its date, the original response digest, account type and repository and owner IDs. All 28 GitHub roots resolved under the expected names and distinct repository IDs. None reported a fork, parent or source repository. The 27 distinct GitHub accounts comprise 19 organizations and eight users. Click and Jinja share [Pallets](https://github.com/pallets). The U sample has four organization accounts and five user accounts. The four M roots add three organizations and one user. No C, U or M set shares an owner with another set.

The [Go project's own README](https://github.com/golang/go#readme) identifies its GitHub repository as a mirror of [Go's main repository](https://go.googlesource.com/go). Its API mirror field was empty. [SQLite uses Fossil](https://www.sqlite.org/whynotgit.html). Count each project once. Account ownership and current fork flags cannot resolve past transfers, detached forks, other mirrors, imported code, shared contributors, dependencies or pretraining exposure.

The [earlier registry receipt](history.json) assigns C01–C06 to emit, totals, row, count, middle and ranks in that order. Reconstructing the templates in the prior pilot matched all 12 program byte strings, all six ordered contract pairs and all 30 typed input and answer records, including input key order. C04 tests SQL behavior through a Python wrapper. C07–C50 already had proposals in the registry. The [JavaScript](../cases/js/README.md) and [Go and Java](../cases/go_java/README.md) adapters implement those proposals. Prior proposal status does not establish prior execution.

The [history panel](../PANEL.md) selects C02, C07, C35 and C50. The [JavaScript pilot](../js_transfer/README.md) omits C07 but selects C08 and C09 from the same Papa Parse package. [Reissue](../reissue/README.md) uses prior prompts. These are design links. They establish no additional projects or evidence of completed delivery. The six older cases also share a Python host. Counts should remain clustered by project, with sensitivity to shared owners and development exposure.

## What repeats

| Comparison | Total | Distinct |
|---|---:|---:|
| Unordered program pairs | 64 | 64 |
| Ordered-output tables, allowing row order and a global reversal of sides | 64 | 64 |
| Whole UTF-8 reference programs | 128 | 125 |
| Function definitions | 128 | 125 |
| Function logic after omitting signatures and documentation | 128 | 118 |
| Literal-abstracted function shapes | 128 | 77 |
| Positional and keyword arguments | 1,140 | 1,095 |
| Arguments and paired outputs | 1,140 | 1,131 |

The second program in [C37 and C38](../cases/go_java/cases.json) encodes standard padded Base64. The second in C47, C48 and C49 splits on commas without trimming or dropping tokens. These five program instances collapse to two unique files. Both choices remain distinct within each task. No complete task pair repeats by file bytes, normalized unordered contract text or project plus mechanism. There are 128 distinct study locators and 20 distinct upstream module URLs at pinned commits.

The [comparison](verify.py) reads Python syntax trees and omits the entry signature and docstring. It keeps names and operators. U04–U10 share logic within each pair because a changed default lies outside the body. U03 also changes a recursive call. For the other languages a small lexical scanner retains the balanced body tokens, skipping whitespace and comments. The abstract comparison additionally masks literal values by category. It groups C27–C29 because the yargs-parser option names occur inside string literals. This scanner covers the fixed adapters only. Similar structure cannot establish equivalent behavior.

Semantic overlap extends beyond literal matches. C25 and C26 turn off different null-handling flags, both already false in [qs 6.14.0](https://github.com/ljharb/qs/blob/v6.14.0/lib/stringify.js#L30-L50). C10 and C39 both vary empty CSV records. C01 and C15 vary key ordering across formats. C08 and C29 vary coercion. U09 truncates slugs while M01 constructs them. Neither shared purpose nor identical results on a finite table establish general equivalence.

The fixture screen includes the 130 U study probes, 208 explicit overrides, [240 further U probes](../independent/README.md), 52 M study probes, [96 further M probes](../compat_checks/README.md) and all 414 C examples. It preserves ordered arguments, object insertion order and JSON types. Five groups of exact argument and paired-output repeats account for nine excess rows. Every such repeat is a shared-behavior control. Within-task argument keys are unique. These comparisons describe literal data, including common empty values. They omit additional sensitivity grids and the selected installed test suites.

## Source and license coverage

* **U and M.** [Archive receipts](archives.json) cover the 12 U and eight M source trees. We verified the regular-file manifests, module and function bytes, and each selected license. Across 6,549 Python file visits, 1,118 were empty after stripping whitespace. None of the 3,632 distinct nonblank byte strings crossed project roots. This check would miss a copied fragment in a modified module. The [notice index](../distribution/NOTICES.md) links all 14 retained texts and supplies the U05 module credit. M03 strips one extra terminal newline. M02 selects the BSD option offered in [packaging's release license](https://github.com/pypa/packaging/blob/d563917280d65a6ce2e622bd3d07438e1ee259f3/LICENSE). U03 describes a [Rails inflector port](https://github.com/jpvanhal/inflection/blob/b00d4d348b32ef5823221b20ee4cbd1d2d924462/inflection/__init__.py#L1-L11). The screen checks the immediate project notice and does not resolve deeper provenance.
* **C.** The labels describe the called libraries. The [earlier receipt](history.json) links the original API and license sources. Exact binary hashes are unavailable for C01–C06. See [Python](https://docs.python.org/3.12/license.html), [SQLite](https://sqlite.org/copyright.html), [NumPy core](https://numpy.org/doc/2.3/license.html) and [pandas](https://pandas.pydata.org/pandas-docs/version/2.2.3/getting_started/overview.html). The direct-package check covered seven [locked npm archives](../cases/js/package-lock.json), seven [Maven artifacts](../cases/go_java/jars.lock.json) including dependencies, and the [Go 1.27.5](https://go.dev/dl/) Darwin arm64 archive. It found eight npm and 16 JAR license or notice entries, including supplemental Prettier and Jackson Core material. Commons CSV uses release 1.14.1 in place of the registry's moving snapshot. See the [distribution inventory](../distribution/README.md) for broader dependency coverage.
* **Boundaries.** GitHub's license field returned NOASSERTION for CPython, NumPy, boltons and packaging. We kept the documented source labels. This inventory checks traceability and retained notices. It does not decide redistribution rights, review every bundled component or assign terms to the study's own code or data.

## Reproduce

The first two commands need Python 3.11 or later and the released study files only. The optional third command also verifies the previous pilot and registry from a full checkout.

~~~sh
python3 -B -S -m paper.astra_next.lineage.verify
python3 -B -S -m unittest paper.astra_next.lineage.test_lineage
python3 -B -S -m paper.astra_next.lineage.verify --history paper/astra
~~~

To recheck the archive receipt, point the following switches at existing local files. Each switch works independently. The Python directories use 40-character revision names followed by .tar.gz. The npm path is the cache containing _cacache. Nothing is unpacked to disk or executed.

~~~sh
python3 -B -S -m paper.astra_next.lineage.archives \
  --python "$U_ARCHIVES" "$M_ARCHIVES" --npm-cache "$NPM_CACHE" \
  --jars "$JARS" --go-archive "$GO_TARBALL"
~~~

The separate [public lookup](public.py) prints a fresh projection when explicitly run. It sends 28 read-only requests without an authentication header. Compare identity and fork fields. Response dates, mutable metadata and raw digests may change. The offline verifier checks the frozen projection. It cannot recover the original API responses from their digests.
