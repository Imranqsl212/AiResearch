# Which default values appear in distributed tests?

The [screen](plan.md) and its [implementation](scan.py) were fixed at local revision `d3404796` before we ran this count. The source archives and the model results were already known. This analysis was added after internal review. It asks whether both candidate values are visible in examples that the study team did not write. Absence from this screen says little about actual use.

## From archive bytes to packages

We read two Python source distributions per selected package without importing their code. The [ledger](locations.jsonl) includes the archive SHA-256, path and SHA-256 for each file with a match or a parsing failure, and coordinates for each recorded call. Locations use one-based lines and zero-based UTF-8 byte offsets with exclusive ends. The screen recognizes the final callee name, keyword name and type-strict scalar literal. A constructor uses the class name. Only ordinary files of at most 2 MiB in the selected paths qualify.

| Count | Older releases | Newer releases | Either release together |
|---|---:|---:|---:|
| Archives | 60 | 60 | 120 |
| Archives with a test path | 48 | 51 | 99 |
| Candidate Python files | 2,193 | 3,894 | 6,087 |
| Files successfully parsed after the byte filter | 264 | 437 | 701 |
| Calls with matching names | 36 | 88 | 124 |
| Calls spelling out the older literal | 4 | 12 | 16 |
| Calls spelling out the newer literal | 6 | 5 | 11 |
| Packages spelling out at least one | 6 | 8 | 10 |
| Packages spelling out both | 0 | 1 | 1 |

Fifty-five packages had a candidate test file in some release and 44 in both. The byte filter removed 5,383 files without the ASCII keyword. CPython 3.11 could not parse three remaining files, all in PyYAML 5.2. A total of 46 files across 19 packages contained a call with both matching names. The other 97 calls used another literal or an expression. A package can occur in both columns. The [per-package table](../results/test_usage.csv) includes every zero. The [summary](../results/test_usage.json) reports model outcomes separately for each subset.

Matching names do not establish the receiver's class. A function with the same name can be defined elsewhere. Three matches in the Datasets iterable tests, for example, cannot establish that the selected class was called. Conversely, a constructor reached through a wrapper with a different name, a positional value, an alias, a parameterized argument, a name normalized by Python or a test missing from the source distribution can all escape the screen. The ten packages are a sensitivity subset. We make no prevalence estimate.

On those ten, each Qwen3 interface passed all four explicit orders at eight sites. Neither achieved all four optimal inferences anywhere. The remaining fifty sites supplied the entire aggregate advantage of 22 explicit successes for letters over literals. Only Datasets showed both literals. On that installation the letter interface missed an explicit order and the literal interface passed all four. Both repeated their response in each of the two opposing inference pairs. These contrasts were selected after reading the broader outcomes.

## A row-level example after the screen

We inspected the single case with both literal values. In Datasets 4.4.2, `tests/test_arrow_dataset.py`, the method `test_shard` uses the two settings in the same test. The test source digest is `f420be885c5c886ea62409082cc5a0eb2dbddcb58a62adc3db16258983c83935`. Lines 2789–2790 establish ten input rows. Lines 2794–2798 and 2804–2807 check their identities. Lines 2811–2817 check part sizes. Both calls below set the keyword explicitly, so changing just the default leaves those calls unchanged. The last two columns calculate row indices if the keyword were omitted and the respective value were installed.

| Parts | Requested part, zero based | Setting in the test | Asserted row IDs | Omit with False | Omit with True |
|---:|---:|---|---|---|---|
| 8 | 1 | False | 1, 9 | 1, 9 | 2, 3 |
| 3 | 0 | True | 0, 1, 2, 3 | 0, 3, 6, 9 | 0, 1, 2, 3 |

In 2.8.0 and 4.4.2 the two executable method bodies have identical parsed statements after removing the docstring. Their defaults for `contiguous` differ. The [index calculation](shard.py) projects the order of row positions passed to selection, assuming integer arithmetic, well-defined dimensions and ordinary row order. It does not import Datasets or test the returned Arrow data, caches or formatting. The [results](../results/shard.json) include both concrete examples and 32 unmasked selections mapped to the corresponding setting, with the opposite default as a negative control. For inference the projection checks the more likely action. No latent client was drawn.

### Why a size check cannot separate these two rules

Let n be the row count and s a positive part count. Write n = qs + r with 0 ≤ r < s. For a valid zero-based part i, taking every s-th row starting at i gives q + 1 rows when i < r and q otherwise. Consecutive blocks give exactly the same lengths. The first position of a consecutive block is iq + min(i, r). Hence a size-only test cannot distinguish the rules for any such dimensions.

With distinct row indices the full lists coincide for s = 1 or n ≤ s. Otherwise q ≥ 1 and s > 1. If the part has at least two entries, the step is one under the consecutive rule and s under the strided rule. A singleton in this regime requires q = 1 and i ≥ r > 0. Its two starting positions are i + r and i. Thus all remaining lists differ. Equal projected data values could still obscure a difference in row identity.

A second implementation places each row into its remainder bucket and obtains consecutive intervals by prefix sums. Across 8,840 valid triples for 0 through 64 rows and 1 through 16 parts it confirms this boundary. These are checks of a formula, with no additional package or model observations.

## Verification

From the checkout or unzipped study root, the following commands require only the included files.

```sh
python3.11 -B -S -m paper.astra_tse.test_usage.summarize
python3.11 -B -S -m paper.astra_tse.test_usage.shard
python3.11 -B -S -m unittest paper.astra_tse.checks.test_usage_records paper.astra_tse.checks.test_source_usage
```

For an optional source comparison, acquire exactly the [pinned archives](../distribution/SOURCES.md) into a local directory referred to here as `cache`. The first command checks the entire screen including absent matches. The second checks each recorded location using an independent token walk on the 46 positive files. It does not check that every eligible file was searched. The third compares the two method bodies and the upstream assertions used in the example.

```sh
python3.11 -B -S -m paper.astra_tse.test_usage.scan "$cache"
python3.11 -B -S -m paper.astra_tse.test_usage.audit_tokens "$cache"
python3.11 -B -S -m paper.astra_tse.test_usage.shard --cache "$cache"
```

The independent [subset check](../checks/test_usage_records.py) reads the original archived replies using the second parser. It checks the counts, trial identifiers, optimal bindings and projected results without using the study's project summary to set the targets.
