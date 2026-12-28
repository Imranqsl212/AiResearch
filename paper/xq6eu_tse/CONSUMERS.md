# What changes after a second program reads a result?

**The same choice can change a coordinate, leave a patched dictionary intact, or break a nested lookup.** This post-study audit joins recorded decisions to actual downstream operations in three packages. The [local plan](CONSUMER_PLAN.md) preceded these readbacks. We had already seen the original outcomes, model choices and selected release-test arguments. These are purposive cases. They do not estimate field behavior, and they contribute no observations to H1.

## One visible change, three consequences

In each example the two stored OLMo messages differ only in the order of two posterior rows. The table orders messages by the identity of the first displayed file, so their sequence numbers need not increase. Each pair selected different files. The recorded check accepts both files for all three projects. The example in each row is the first withheld input on which the producers differ. All observations enter the results below.

| Library and setting | OLMo records and chosen files | What reaches a consumer |
|---|---|---|
| [polyline 2.0.3](https://github.com/frederickjansen/polyline), coordinate order | 320 B→0 and 326 A→1 | An input pair (1, 0) produces `_ibE?` or `?_ibE`. A decoder with `geojson=False` reads (1, 0) or (0, 1). With the opposite decoder, the order of these answers reverses. |
| [dictdiffer 0.9.0](https://dictdiffer.readthedocs.io/en/latest/), expand additions | 222 B→0 and 231 A→1 | A single addition with two entries or two additions with one entry each. Applying either list to an empty dictionary yields `{"x":3,"y":0}`. A caller that counts events would still observe a difference. |
| [flatten-dict 0.4.2](https://pypi.org/project/flatten-dict/0.4.2/), separator | 957 A→0 and 940 B→1 | A fixed dot splitter maps `{"x.y":2}` to `{"x":{"y":2}}`. It leaves `{"x_y":2}` with a single top-level key. A lookup under `x` now has a different result. |

[Trace, request digest and client identities](results/consumers.json) · [all recorded example pairs](results/cases.csv) · [standalone decision reader instructions](REPRODUCE.md)

Let $f_a$ be the candidate file, $g_t$ the explicit call for the requested setting, and $h_t$ the requested reader. Compare the stored producer results, then $h_t(f_a(x))$ with $h_t(g_t(x))$. This **fixed** consumer keeps the convention chosen by the simulated request. A **coordinated** system instead reads $h_a(f_a(x))$ and compares it with the same reference. Synchronizing both ends requires another intervention. The model only selected the producer file.

The reader uses the pinned decoder at precision five, the patch operation with a fresh empty target or the named splitter, respectively. The patch consumer takes no setting. For dictionaries the comparison preserves types, structure and sequence order while ignoring key insertion order. For coordinates it compares ordered pairs of exact numeric values. These are specified compatibility tests, with no human judgment of severity.

## Counts

| Input source and library | Cases | Different producer values | Different at fixed 0 | Different at fixed 1 | Different when coordinated | Same coordinated result but both miss input |
|---|---:|---:|---:|---:|---:|---:|
| Withheld P11 | 8 | 6 | 6 | 6 | 0 | 0 |
| Withheld P19 | 8 | 4 | 0 | 0 | 0 | 0 |
| Withheld P21 | 8 | 5 | 5 | 5 | 0 | 0 |
| Release P11 | 10 | 10 | 10 | 10 | 0 | 6 |
| Release P19 | 2 | 1 | 0 | 0 | 0 | 0 |

P21 supplied no additional eligible release argument. The 12 release examples retain all projected arguments from the corresponding [earlier screen](UPSTREAM_PLAN.md). No additional test code ran. The same simulated choices are applied to both datasets. The comparison did not encounter a producer or readback exception.

Across the three projects, 23/144 paired posterior presentations changed files (9, 8 and 6). Applying each pair to each of eight original inputs gives 116/1,152 changes at the producer and 84/1,152 after either fixed convention. The difference is exactly 8 × 4 for P19. Neither choice can change the coordinated result on these inputs. With the 12 release arguments the two contributing projects have 17/96 file switches. Of 576 paired applications, 98 change the producer result, 90 change the fixed readback and none change the coordinated readback. The applications reuse choices and are dependent.

### Expected mismatch relative to the requested output

| Inputs | Endpoint | Hidden | Stated | Posterior |
|---|---|---:|---:|---:|
| 3 projects, 24 withheld | Producer | 31.25% | 32.01% | 28.68% |
| Same | Fixed readback | 22.92% | 23.40% | 20.90% |
| Same | Coordinated readback | 0% | 0% | 0% |
| 2 projects, 12 release arguments | Producer | 37.50% | 39.58% | 35.42% |
| Same | Fixed readback | 25.00% | 26.67% | 23.75% |
| Same | Coordinated readback | 0% | 0% | 0% |

Within a source, average over all arguments per project, layouts and the original request law, then equally over profiles and projects. For example, an uncoordinated decoder can read every extra P11 example differently and both patches on P19 can give the same result. Using the 10:2 raw input split as weights would answer another question. The two supports differ in both arguments and membership. No direct estimate of transfer follows from subtracting the panels.

### A shared failure can hide behind agreement

We separately compare a readback with its original input. Both coordinated P11 outcomes agree on all ten additional paths. Only four paths return the exact input. When averaged equally with P19, the coordinated input-recovery failure rate is consequently 30% in all three arms, even though the mismatch with the explicit readback is zero. This illustrates a limitation of an oracle that shares the implementation and precision of a candidate.

A [numerical follow-up planned after this finding](COORDINATE_PLAN.md) checked whether quantization on the [encoded polyline grid](https://developers.google.com/maps/documentation/utilities/polylinealgorithm) reproduces the observed changes. Each of two projections reproduced both typed and numerical digests on all 18 paths. They use the nearest integer after multiplication by 100,000, resolving ties away from zero. One performs the scaling in rational arithmetic on the input binary64 value, the other in floating-point. Both divide back to binary64. Only the latter encounters a tie, once. The digests cannot identify which arithmetic the producer used.

All 24 scalars across 12 original points were unchanged. **14/78** scalar values across the 39 release points changed, with largest absolute difference `4.999999994481641e-6` in input units. Exact membership of the binary64 input in the ideal grid is a separate diagnostic. A decimal value can round back to the original float without being exactly representable as an integer multiple of 1/100,000. We did not add a numerical tolerance or infer real geographic locations.

## Evidence and verification

The [first capture](evidence/consumers.jsonl) and [independent process repeat](evidence/consumers_repeat.jsonl) used the same collector and Mac. Each used four verified wheels, two source scans and six fresh execution children. Each campaign includes 36 arguments × four producers (two candidates and two explicit settings) × two orders = 288 calls and two consumers per result = 576 reads. Per campaign the same calls in reverse input and setting order yield the same tags. The two campaigns agree on all input and result rows. The repeated processes supply no extra model responses or independent projects.

The first scheduler waited four times before launch under memory pressure. The repeats had zero holds. Maximum reported child RSS was 28,848 and 31,488 KiB, respectively. The recorded disk minima exceeded 21 GiB. The offline checker independently decodes the original polyline strings, applies the observed additions and splits the observed keys. It checks every constructed result against the isolated package result. For the additional inputs it checks the stored digests and projections. Re-extraction of the original releases is required to independently supply the additional literals. A separate JSON display check converts coordinate tuples to arrays. The program-result checks retain all typed digests.

```sh
python3.11 -ISB paper/xq6eu_tse/consumers.py
python3.11 -ISB paper/xq6eu_tse/coordinate_audit.py
python3.11 -ISB paper/xq6eu_tse/test_consumers.py
```

For a fresh optional **macOS** replay from a full checkout, choose a new scratch directory. The only network requests retrieve public files with fixed digests. Supply `--package-dir` to the first command and `--archive` to the third for local inputs. No package is installed.

```sh
work=$(mktemp -d)
python3.11 -ISB paper/xq6eu_tse/consumer_run.py --measure "$work/replay.jsonl"
python3.11 -ISB paper/xq6eu_tse/consumers.py --receipt "$work/replay.jsonl"
python3.11 -ISB paper/xq6eu_tse/coordinate_audit.py --measure "$work/coordinate.json"
python3.11 -ISB paper/xq6eu_tse/coordinate_audit.py --receipt "$work/coordinate.json"
```

[Individual inputs and recovery indicators](results/consumer_inputs.csv) · [counts](results/consumer_totals.csv) · [paired row changes](results/consumer_orders.csv) · [per-profile risks](results/consumer_profiles.csv) · [panel risks](results/consumer_risks.csv) · [coordinate arithmetic](results/coordinate_inputs.csv) · [totals](results/coordinate_totals.csv) · [precision audit record](evidence/coordinates.json)
