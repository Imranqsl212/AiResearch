# Scope fixed before counting package functions

15 December 2026 UTC. We know the selected U tasks and the mechanical rule. We inspected repository and archive layout, including package directories, to fix coverage. We have not tallied package function definitions or proposals for this check. This specification precedes that tally. It concerns syntactic reach in the already selected projects. It supplies no new evidence about successful repairs, real requests, developers or other packages.

## Frames and files

Use exactly one release per project in the main frame. Take source index 0 from [U provenance](../upstream/provenance.json) throughout. A second frame replaces U01 and U02 with their index 1 releases and keeps the other eight unchanged. Never pool both releases of one project in a frame. The single-file colour distribution contributes only its named module.

| U task | Primary release | Alternative release if available | Included package path |
|---|---|---|---|
| U01 | Pydantic 2.5.3 | 2.6.4 | `pydantic/` |
| U02 | Click 7.1.2 | 8.0.4 | `src/click/` |
| U03 | inflection 0.5.1 | | `inflection/` |
| U04 | more-itertools 10.5.0 | | `more_itertools/` |
| U05 | Python-Markdown 3.7 | | `markdown/` |
| U06 | Jinja 3.1.4 | | `src/jinja2/` |
| U07 | TextBlob 0.18.0.post0 | | `src/textblob/` |
| U08 | colour 0.1.5 | | `colour.py` |
| U09 | python-slugify 8.0.4 | | `slugify/` |
| U10 | boltons 24.0.0 | | `boltons/` |

Require the commit and complete regular-file digest from the [public tree index](../trees/tree_index.json), and the pinned task module and license hashes. Read archive members without extracting or importing them. Include all regular files ending in `.py` under each listed prefix, recursively. Exclude links, stubs with extension `.pyi`, and files outside those paths. The package boundary is mechanical. Include in-package testing utilities, compatibility modules, deprecated subpackages and bundled Python code. In particular, a filename containing “test” alone says little about whether the module ships functionality.

Decode according to Python source encoding rules. Normalize line endings. Parse with the standard library AST using Python 3.11 syntax. A missed task module, failed digest, decoding error or syntax error in a package file blocks the census. Do not silently shrink the denominator.

## Units and denominators

A unit is a direct child of the module AST with type FunctionDef or AsyncFunctionDef. Count occurrences, including redefinitions. Methods, nested functions and definitions under conditional or exception blocks are outside this frame. Count these other function nodes separately. Imports, assignments, lambdas and re-exports supply no additional units.

1. Hold out the project's selected entry name from every module in that project, in every denominator. Require its original location and function hash. Report any extra occurrences of the held name separately.
2. The primary denominator contains remaining definitions with a public-looking name and module path. Exclude in order a package-relative subdirectory or module stem beginning with an underscore (except the file `__init__.py`), a function name beginning with an underscore, then an overload declaration whose decorator's final name is `overload`. Count these exclusions disjointly. Do not infer exports, visibility or binding from dynamic code.
3. Keep async definitions, ordinary decorators and unsupported call signatures in this denominator. The question concerns reach before filtering out structural obstacles.
4. Report two further denominators. The broad one keeps every direct definition after the name holdout. The Boolean subset keeps primary definitions with at least one literal Boolean default, including positional-only and keyword-only positions. Neither sensitivity changes the rule.

## Intervention and reporting

Follow the [mechanical rule](../mechanical/rule.py) with SHA-256 `50eaaa80aaf2f8a506455c1373398018ad991ad3c835e606475c5f4c4142a50e`. Supply exactly the required positional arguments, with no optional positional or keyword arguments. No values or observed outputs are supplied. Treat each definition in isolation. In order, classify async definitions, decorated functions, positional-only, keyword-only, variadic positional and variadic keyword signatures as structurally unsupported. Retain them as zero proposals.

For other definitions consider each unbound default with AST type Constant and value of exact type bool, or exact type int equal to 10 or 16. Flip the Boolean or exchange 10 and 16. Numeric zero and one, signed expressions, names and computed defaults do not qualify. The rule treats 10 and 16 as eligible regardless of meaning. Report Boolean and integer opportunities separately.

Use preservation of direct recursive bindings as the primary version. If a same-name direct call omits the changed argument, insert its old value as a keyword. An unresolved starred recursive binding, delimiter failure or syntax failure after insertion rejects the proposal menu for that function. Count this separately from a function with no eligible literal. Also report menu sizes when recursive preservation is disabled. These checks operate only on syntax. Do not run a package or a proposal.

For each frame and denominator, tabulate zero, exactly one and multiple proposals by project and in aggregate. Report the fraction with any proposal and the fraction with multiple proposals, both with the whole specified denominator. Also report the arithmetic mean of project fractions over nonempty denominators. A zero denominator yields no rate. Multiple means several syntactic choices before observing output. A unique choice does not establish a suitable or correct change.

Save deterministic counts and hashes only, with enough structural metadata to check the partitions, holdout, signatures and proposal counts without redistributing package code. Recompute from the pinned local archives when available. No response, score or model execution enters this check.
