# From a shared content hash to its pinned test files

**All 325 eligible file locations have a direct byte check.** They contain 249 different SHA-256 values. This is the set of S9 test files contributing at least one payload-eligible JSON expectation to the earlier HTTP client exercise, across its sampled frames. It excludes other tests, non-test modules and unscanned or ineligible repositories. It is separate from the experiment on Python defaults.

## Why another check was useful

When several repositories shared a test file, the two earlier procedures took the first available location for each digest. Both [recorded retrievals](evidence/public_replay.json) and the S8 source list agree on location index zero, ordered by repository, commit and path. They verified all 249 distinct contents. They provide direct evidence for 342 of the 477 matched path–expectation pairs in the [file comparison](FILE_EFFECTS.md). The 22 repeated contents have a further 76 locations. Exactly 107 of the 144 matched cases in the largest group were among the remaining paths.

The [plan](LOCATIONS_PLAN.md) preceded checking these 76. On 26 December all 76 reads from the GitHub connector returned bytes at the recorded repository, revision and path. Decoded lengths totaled 2,303,604 bytes. Each SHA-256 matched the earlier record, and a local Git blob computation on the bytes matched the supplied object ID. No branch tip, fallback transport or changed file was used. The [new receipts](evidence/locations.jsonl) omit the contents. Their keys bind the public request parameters. The [index](results/locations.csv) locates the matching positions by roster slot, commit, path digest and content digest.

## What these paths contribute

| Scope | Matched pairs | Previously read location | Further location | Additional file-holdout errors on the further locations |
|---|---:|---:|---:|---:|
| All 56 paired E repositories | 477 | 342 | 135 | 48 |
| Largest group of 11 linked by test files | 144 | 37 | 107 | 48 |
| Other repositories | 333 | 305 | 28 | 0 |

The added errors compare the same targets under file versus payload exclusion. On the first locations the counts were 28 new errors and one correction. On the 76 additional *locations*, 48 new errors and no corrections. The sum, 76 new *errors*, happens to equal the number of additional locations. One path can contain several targets. The partition follows alphabetic retrieval priority and has no intervention interpretation.

For the separate 504 eligible expected strings, identified by repository and digest, compare the two earlier serializer outputs with the expectation. Compact alone matches 249, legacy alone 200, both 37 and neither 18. The first count happens to equal the number of distinct test contents. The units differ. The [summary](results/locations.json) and [verifier](locations.py) check all 504 against the stored source hashes, file counts and the S9 labels. A location match cannot establish independent authorship, intended behavior of a live service or a harmful mismatch. The file sensitivity analysis retains the original dependency groups.

## Reproduce

```sh
python3.11 -ISB paper/xq6eu_tse/locations.py
python3.11 -ISB paper/xq6eu_tse/test_locations.py
```

For each row in `locations.py --requests`, the connector read the indicated pinned file in base64. The audit decoded it, checked the SHA-256 of the decoded bytes and checked the SHA-1 of the Git framing (the word blob, a space, the decimal byte length, a zero byte and the file). No source text was interpreted, executed or retained in this step. The public receipts identify the measured digest and the Git ID returned by the provider. Offline verification checks these projections against the pinned data. An optional independent HTTPS read of the additional locations can check the bytes again using only public URLs. Use a fresh path.

```sh
python3.11 -ISB paper/xq6eu_tse/locations.py --measure /tmp/new-xq6eu-locations.jsonl
python3.11 -ISB paper/xq6eu_tse/locations.py --compare /tmp/new-xq6eu-locations.jsonl
```

The verifier labels the optional route separately. Missing locations stay missing and changed bytes fail verification. No fresh network check can establish the historical availability of every other path in a repository.
