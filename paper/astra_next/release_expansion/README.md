# Which released defaults can test opposite requests?

We found a pair of different declared argument defaults in **61 distinct Python distributions**. [Cases](cases.json) R001–R060 form the [model panel](../binding/protocol.md). Its 60-project cap leaves R061, XGBoost, outside the panel. We assigned IDs by normalized distribution name after screening, before collecting responses to the release prompts. The case file has SHA-256 `23d3964b1bbc2fe5e392baffe7bb5efb60f568a92c33b212c46a087e5d3e8b2e`.

Each endpoint is a published source archive. A case records the two release numbers, URLs, SHA-256 digests of the archives and complete source files, exact archive members, one-based definition and default lines, target parameter and normalized signatures. We measure what the declared parameter binds when omitted. The two client contracts and the choice to carry just one default across versions are study constructions. We have no evidence that each change was requested by users, intentional, documented or observable after running the entire library.

## How the frame was constructed

The first group reuses the [96-project frame](../release_defaults/frame.tsv) and its [index pins](../release_defaults/selection.json.gz). The [additional 144 distributions](additional.tsv) cover web applications, clients, testing, tools, data and analysis. Both lists are convenience samples. The [extra pins](extra.json.gz) use the same numeric-version selection rule as the [earlier screen](../release_defaults/DESIGN.md). At 1 January 2020, 2023 and 2026 UTC take the greatest dotted numeric version tuple uploaded strictly before that cutoff as a non-yanked, matching `.tar.gz` source distribution. Prioritize the latest timestamp and then file name on ties. Keep archives at most 4 MiB. No alternate version is substituted for a missing or oversized snapshot.

For this extension we compared each project's **first and last available snapshots** across the cutoffs. This can bridge a gap. We admit direct methods, constructors and asynchronous definitions, and match a named parameter even when other arguments changed. These changes in sampling and eligibility prevent pooling this screen with the earlier adjacent-window analysis.

| Frame | Distributions | Distinct pairs | Changed parameters after exclusions | Retained distributions |
|---|---:|---:|---:|---:|
| Earlier | 96 | 79 | 94 | 13 |
| Additional | 144 | 123 | 203 | 48 |
| Total | 240 | 202 | 297 | 61 |

Of 720 candidate snapshots, 16 were absent and 88 exceeded the size limit. Among the 38 distributions without a pair, 22 had no eligible archive and 16 had a single distinct one. All 404 selected archives passed size and SHA-256 checks (186,489,088 bytes in total). We read regular files directly from the compressed streams. No packages were installed, imported or run. The [screen receipts](screen.json.gz) include per-archive file counts and hashes of the ranked candidates and exclusions.

* [Path rules](../release_defaults/paths.py) strip the archive prefix and an initial `src` or `lib` directory, then exclude common test, documentation, generated, example and vendor paths by spelling. Of 20,294 candidate Python files, CPython 3.11 parsed 20,243. Parsing failed on 51. No duplicate normalized path or module over the 2 MiB parse cap occurred.
* Match the same module path, unique public-spelled top-level function or direct method of a unique public-spelled class, and parameter name. We also accept `__init__`. Names must be ASCII. The target must accept a keyword argument in both versions. Skip private-spelled parameters, `self` and `cls`. Require unequal values under Python equality. Each must be a literal Boolean, integer, finite float, string or `None` with an ASCII representation at most 60 characters long. Unary signs on numbers are allowed. Thus changing only the type from 1 to 1.0 would not qualify.
* Initially 300 parameters in 63 projects passed. After seeing the source candidates and **before any release model trial**, we excluded two `safe` parameters from jsonpickle and one `hashalg` parameter from Pyramid to keep security policy choices outside the exercise. The exclusion removed both distributions. This was an exploratory design decision. We used no model outcomes to choose cases.
* For each remaining package choose the first candidate under the [ranking](scan.py). In priority order prefer identical names, order, kinds and optionality across signatures, neither value `None`, identical literal types, neither function decorated, no ellipsis substring in either rendering, and the shortest combined signature. Break ties by module, qualified function name and parameter. Render every parameter, dropping annotations and replacing defaults outside the scalar rules with `...`. This is a normalized representation. Exact module bytes are identifiable by hash.

## What the 60 prompts measure

Of the 60 selected cases, 43 are methods, including 24 constructors. Five pairs have a decorator on at least one endpoint, eight use ellipsis placeholders, and 37 have unchanged parameter shape. Ten compare two Boolean defaults and 36 have a `None` endpoint. A declared binding can be a sentinel for another value. One released function is a Celery integration fixture (R008, `t/integration/tasks.py`), which passes the spelling filters. Other entries include private modules such as pip's internal adapter (R034). Public spelling cannot certify a supported production API.

The [offline binding check](verify.py) reconstructs both normalized signatures using Python's `inspect.Signature`. It supplies inert required arguments and checks the target when omitted and when explicitly given either released value. It repeats the three checks after exchanging just the target default. Both directions across 61 pairs yield **732 passing binding checks**, 720 in the 60-project panel. These are deterministic checks of the task representation. A [separate source replay](../source_patch/README.md) edits the selected source files in memory.

### How close is the isolated change to a release migration?

The [source context audit](context.py) is a post-selection description. It does not affect panel membership or scoring. We compare syntax trees after removing the outer function's docstring and argument and return annotations, masking only the target default. We keep decorators, all other defaults and the rest of the body. [The recorded digests](context.json) match across releases for **7 of 60** functions (R005, R011, R018, R030, R032, R049 and R058). In the other 53 even the body trees differ. Syntax equality does not account for imported functions or dependencies. Syntax differences need not imply a different result.

In R011, Dataset.shard in datasets 2.8.0 versus 4.4.2, the `contiguous` default switches from false to true. Reading the index formulas in the matching bodies gives a concrete difference. For the first of two shards of four rows, the older default selects indices 0 and 2, and the newer one selects 0 and 1. This is an illustration by source inspection.

Conversely, three of 120 bodies contain no direct read of the parameter name (R008 older, R034 both). At 17 of the 36 endpoints with a `None` default, the body explicitly compares that name with `None` using an equality or identity operator. The [scanner](context.py) counts simple, single comparisons and syntactic name loads, including nested scopes. It cannot resolve shadowing, indirect access, branch reachability or actual runtime effects. No observed binding change alone establishes a user-visible behavioral difference.

## Overlap and clustering

The [ten-project pilot](../upstream/README.md) shares Click (R009), Jinja (R022) and Pydantic (R036). The [four-project migration panel](../migration_scout/README.md) shares Rich (R043). Here the targets are HelpFormatter.write_usage, new_context, conint and LogRender.__init__, respectively. All four differ from the earlier targets. The original 96-project archive screen overlaps by design. We do not assume these projects were unseen during training.

The [namespace table](owner_groups.json) provides a sensitivity grouping. [Extraction](owners.py) reads the Home-page, Project-URL and Download-URL headers of each archive's top-level PKG-INFO. It recognizes GitHub, GitLab and Bitbucket repository links, drops sponsor paths, normalizes case and strips a terminal .git. Use the unique repository namespace of the newer release, falling back to the older release for cmd2 and openpyxl. Ten pairs have different repository paths on the two sides. These metadata fields identify **54 proxies across 60 distributions** and 55 across 61. Pallets groups Click, Flask, Jinja, Quart and Werkzeug. PyPA groups pip and setuptools. Textualize groups Rich and Textual. These labels do not establish independent teams or historical ownership. No human contacts are collected.

## Reproduction

From the repository root, the following steps need only the standard library and saved records. They check data hashes, candidate order for the selected cases, binding behavior, namespace grouping and the saved source comparisons. They do not re-fetch sources.

~~~sh
python3.11 -B -S -m paper.astra_next.release_expansion.verify
python3.11 -B -S -m paper.astra_next.release_expansion.owners
python3.11 -B -S -m paper.astra_next.release_expansion.context
python3.11 -B -S -m unittest -q paper.astra_next.release_expansion.test_release_expansion
~~~

To reconstruct the complete screen, use CPython 3.11 and a disposable local cache. Only the first command after setting the cache requests network access. It reads the pinned PyPI files. Rerun the same command after an interrupted transfer. Omit `--download` to check an existing cache offline.

~~~sh
cache="$(mktemp -d)"
python3.11 -B -S -m paper.astra_next.release_expansion.acquire "$cache" --download
python3.11 -B -S -m paper.astra_next.release_expansion.scan "$cache"
python3.11 -B -S -m paper.astra_next.release_expansion.owners "$cache"
python3.11 -B -S -m paper.astra_next.release_expansion.context "$cache"
~~~

All four commands also accept `--existing PATH` for a read-only second archive cache. Rebuilding validates each archive before analysis and compares the result with the saved records. The optional acquisition flag `--pin` checks the original index selection for the additional 144 distributions using cached index responses or, with `--download`, the live index. Indexes can change. The pinned archive replay is independent of that optional refresh.
