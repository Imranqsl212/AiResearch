# A label checker has its own failure modes

**None of the 646 original input pairs needs a new label.** On 12,953 additional pairs chosen to test boundaries, the original rules gave different values on 130 numeric strings. Another 700 arrays differed only in the representation of zero. The [separate calculator](extended.py) agreed with both reference files on all 13,599 pairs under the exact comparison used by the trial grader.

[Pre-execution note](BOUNDARY.md) · [Generator](boundary_cases.py) · [Checker](boundary.py) · [All differences](boundaries.json) · [Reference returns](boundary.json.gz) · [Separate arithmetic checks](test_boundary.py)

## What was verified

The original independent rules were intended for 240 holdout inputs. We separately checked the 338 earlier calls and 68 additional fault witnesses. Each input has two expected outputs. The original rules made no incorrect prediction on these data. They declined one earlier call, the empty alias. Both releases return the empty string, which the separate calculator now handles explicitly. Keeping the rules unchanged preserves the frozen analysis and its hashes.

| Project | Earlier pairs | New pairs | Different numerical values | Only JSON spelling differs |
|---|---:|---:|---:|---:|
| Pydantic | 42 | 5,460 | 0 | 0 |
| Click | 43 | 792 | 0 | 0 |
| inflection | 69 | 154 | 0 | 0 |
| more-itertools | 73 | 1,089 | 0 | 0 |
| Python-Markdown | 70 | 63 | 0 | 0 |
| Jinja | 69 | 1,707 | 130 | 0 |
| TextBlob | 71 | 779 | 0 | 0 |
| colour | 70 | 765 | 0 | 0 |
| python-slugify | 70 | 780 | 0 | 0 |
| boltons | 69 | 1,364 | 0 | 700 |
| Overall | 646 | 12,953 | 130 | 700 |

The last columns count **input pairs** with any discrepancy on the new grid. The denominator belongs to a constructed test, with deliberate emphasis on boundary values. The results do not estimate a probability of user-visible errors. Neither independent calculator generates the labels used to score model answers.

## Jinja

The quoted examples are the text passed to the integer filter. Each cell shows decimal and hexadecimal modes, respectively.

| Input | Earlier checker | Both pinned files and separate checker |
|---|---|---|
| `"1__2"` | 12, 12 | 0, 0 |
| `"0x_FF"` | 0, 0 | 0, 255 |
| `"+1e_2"` | 100, 482 | 0, 482 |
| `"1\x1c"` | 1, 1 | 0, 0 |

The earlier checker removed a base prefix before checking the following underscore. It accepted other invalid placements through an unrestricted Decimal fallback and stripped a control character at the end as whitespace. On this grid, 25 affected pairs involve a prefix followed by an underscore, 104 involve other placements and one involves the control character. The [new calculation](extended.py) validates the spelling before using decimal arithmetic. It declines non-finite inputs and cases where binary rounding changes the truncated integer. See the [grammar references and exclusions](BOUNDARY.md#test-scope).

## boltons

For `[-0.0, 0.0]` the second occurrence is positive. Under the flat contract the release returns `[0.0]`. The grouped mode returns `[[-0.0, 0.0]]`. The original independent rule kept the first equal representative for every copy. Python compares the resulting arrays equal. The serialized trial grader distinguishes them. The new calculation keeps the original value at every reported index.

Over four possible symbols and length n there are 4ⁿ arrays. Excluding arrays missing either sign of zero and restoring those missing both leaves 4ⁿ − 2 × 3ⁿ + 2ⁿ arrays containing both signs. Summing through length five gives 700. The [test](test_boundary.py) checks equality of the actual sets of arrays. The issue matters only when the contract distinguishes the two encodings.

## Reproduce

~~~sh
python3 -B -S -m paper.astra_next.independent.boundary
python3 -B -S -m unittest -q paper.astra_next.independent.test_boundary
~~~

These commands compare the stored outputs with the two calculators and rederive the two discrepancy sets. They need no installed libraries, models or network. A separate rerun used CPython 3.11.18 on macOS arm64. Each of 234 batches uses a fresh isolated interpreter and a pinned function file with a common loop over at most 120 requests. The two complete runs produced identical archives. To repeat in that environment use a fresh output path and the existing study [execution limits](../sandbox.py).

~~~sh
python3.11 -B -S -m paper.astra_next.independent.boundary --execute "$work/boundary-repeat.json.gz"
~~~

A successful rerun requires identical outcomes and the same Python, platform and harness metadata. The batch order is fixed. For other inputs, state the domain and comparison first, then check a proposed expectation against both versions. Passing this finite grid does not certify either calculator for arbitrary inputs.
