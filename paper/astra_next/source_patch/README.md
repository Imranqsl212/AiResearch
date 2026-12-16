# Does the requested literal produce the specified source binding?

This deterministic control starts with the [binding study](../binding/protocol.md) project, release, function and parameter already known. It takes the first 60 of 61 [release pairs](../release_expansion/cases.json) without reading any assistant answers. Each of the two original files is separately the installed version. Both possible requests are exercised on that same file. The study prompts use one assigned installation per project. The extra direction here verifies the tool only.

| Source-level control | Old installed | New installed |
|---|---:|---:|
| Preserved all original bytes and the omitted binding | 60/60 | 60/60 |
| Changed only the targeted default and obtained the other binding | 60/60 | 60/60 |
| Rejected the opposite literal for each order | 120/120 | 120/120 |

The 120 members include 86 method definitions and nine decorated definitions. Nineteen targets are keyword-only. The parameter lists have the same shape across the two releases in 37 of 60 projects. A separate [routing test](test_replay.py) reads the visible letter and mode definitions in each of the 240 explicit study prompts. Copying the corresponding literal selected the intended verified file in all 240, while copying the other literal selected a different file in all 240. The two response formats share these assignments.

## Source checks

1. Read the pinned PyPI source archive locally. Verify the archive and the entire named member by SHA-256. Reject duplicate paths and nonregular members. Parse the complete Python file in memory. No archive content is written to disk.
2. Locate the unique function or direct method and parameter. Match their recorded lines, parameter shape, displayed scalar values and original default. Other opaque defaults are represented by ellipses in the normalized signature.
3. For a preservation order retain every byte, including literal spelling. For a switch replace just the default expression with an ASCII rendering of the other release's trusted literal. The rest of the original file stays in place. Check the source encoding, both byte slices outside the span and the entire syntax tree after masking just that value. Reject embedded comments inside a replacement span. These checks preserve decorators, comments, annotations, imports, other definitions and the body.
4. Reconstruct the declared call signature from the resulting syntax tree. Supply inert arguments for required parameters and placeholders for unrelated defaults. Under `inspect.Signature.bind` and `apply_defaults`, verify the omitted target's type and value. Verify identity of an explicit override by keyword and, where allowed, by position. As negative controls require the unchanged and switched files each to fail the opposite target on that same parameter.
5. The [receipts](receipts.json) contain the release versions, member paths, SHA-256 fingerprints of the archives, original and changed files, unchanged prefix and suffix, plus zero-based, half-open byte spans. Each case hash binds the record to the project metadata, including both literals. No upstream source or generated code is distributed here.

## What this control establishes

For these functions and supplied targets, a deterministic edit can implement the declared default without changing other source text. The [lookup](replay.py) maps a bounded typed answer to one of the two verified destinations. It never inserts answer text. An off-menu or malformed answer has no destination. A wrong but available literal selects the wrong file. Correctness must still be scored against the desired order. For a structured response decode its label using that prompt's assignment before lookup.

No package, target, decorator, test suite or generated answer runs in this check. Decorators can change runtime behavior. Other releases may also change callers, argument lists or bodies. A switch copies only a default, with no claim of reproducing the other release, changing a user-visible outcome, respecting application-level invariants or handling arbitrary repair. Tool success carries no evidence that a model can locate the edit or infer the correct requirement.

## Offline reproduction

Use the repository root and CPython 3.11. The first two commands test synthetic source files and check the stored record against the case list. These commands require no source archives.

~~~sh
python3.11 -B -S -m unittest -q paper.astra_next.source_patch.test_patch paper.astra_next.source_patch.test_replay
python3.11 -B -S -m paper.astra_next.source_patch
~~~

To reproduce the actual file hashes and binding checks, point the following command at the [release acquisition](../release_expansion/README.md) cache of `<sha256>.tar.gz` files. Repeat `--cache` for a split cache. All required members must be present locally. The replay reads no network resource.

~~~sh
python3.11 -B -S -m paper.astra_next.source_patch --cache "$cache"
~~~

The `--write` option is reserved for initial creation and refuses to overwrite an existing record.
