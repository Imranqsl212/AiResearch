# Independent check of Pydantic `to_snake`

Run `python3 -I -B paper/astra_next/alias_check/check.py` from the repository root.
An optional directory argument overrides `.research-state/followup/alias-releases`.
For each tag `v<V>` of [Pydantic](https://github.com/pydantic/pydantic), the
directory should contain `pydantic/alias_generators.py` saved as `<V>.py`
and `tests/test_utils.py` saved as `tests-<V>.py`.

The verifier pins the eight files by SHA-256. The four implementation hashes
match [the release manifest](../usage_evidence/pins.json). The test hashes
record the supplied copies. The verifier parses the files as data, reads
literal test pairs, and replays the pinned regex patterns with fixed replacements.
It never imports the files or runs their Python code. It checks a separate
character scanner against that replay for the tests, `XMLParser`, and every
representative string of lengths 0 through 5 in both alphabets.

## Why character classes suffice

Write U, L and D for an ASCII uppercase letter, lowercase letter and digit.
Each release lowercases its output and inserts an underscore at LU, DU and LD
boundaries. The three additional operations vary by release.

| Release | Split U D | Split U UL | Convert hyphens to underscores |
| --- | --- | --- | --- |
| [2.5.3](https://github.com/pydantic/pydantic/blob/v2.5.3/pydantic/alias_generators.py#L33-L44) | yes | no | no |
| [2.6.4](https://github.com/pydantic/pydantic/blob/v2.6.4/pydantic/alias_generators.py#L33-L50) | no | yes | no |
| [2.8.0](https://github.com/pydantic/pydantic/blob/v2.8.0/pydantic/alias_generators.py#L43-L61) | yes | yes | yes |
| [2.8.1](https://github.com/pydantic/pydantic/blob/v2.8.1/pydantic/alias_generators.py#L43-L62) | no | yes | yes |

In the multi-pass versions, the greedy uppercase-run pattern splits immediately
before the last uppercase letter in a run of at least two followed by a lowercase
letter. This is exactly the boundary U|UL. Each subsequent two-character
rule has disjoint left and right classes, so two matches of that rule cannot
overlap. Different rules split different gaps. Inserting an underscore cannot
create another alphanumeric adjacency or destroy one needed later. The
single-pass version tests the listed boundaries directly.

All alphanumerics survive in order. Between two adjacent alphanumerics in the
input, a gap either stays empty or acquires one underscore. Existing separators
occupy different gaps and a replaced hyphen remains one character. Therefore
agreement between two outputs for the same input depends only on the classes
and the original separators. Representatives `A`, `a`, `0`, `_` and, when
allowed, `-` preserve the output partition for any length. Literal output text
still depends on the actual input. This argument is limited to the stated
ASCII alphabets.

## Minimum length for one identifying input

On `[A-Za-z0-9_]*`, 2.6.4 and 2.8.1 agree for every input. Separating 2.8.0
from 2.5.3 requires UUL. Separating 2.8.0 from 2.6.4 requires UD. The two
patterns cannot overlap. The only shortest class strings have length five,
`AAaA0` and `A0AAa`.

On `[A-Za-z0-9_-]*`, separating 2.6.4 from 2.8.1 requires a hyphen and
separating 2.8.0 from 2.8.1 requires UD. Both are sufficient. The two shortest
class strings are `A0-` and `-A0`. If edge hyphens are disallowed the minimum
is four, for example `A0-a`. All lengths count input characters.

| Input | 2.5.3 | 2.6.4 | 2.8.0 | 2.8.1 |
| --- | --- | --- | --- | --- |
| `A0AAa` | `a_0_aaa` | `a0_a_aa` | `a_0_a_aa` | `a0_a_aa` |
| `A0-` | `a_0-` | `a0-` | `a_0_` | `a0_` |
| `XMLParser` | `xmlparser` | `xml_parser` | `xml_parser` | `xml_parser` |

## Inferring the requested and executed programs

Let the request be uniform over the distinct behaviors on the domain.
For a fixed input, the executed behavior equals the request with probability
`q = 2/5`, otherwise each other behavior has probability `(1-q)/(n-1)`.
The executed marginal is uniform by symmetry. Observing `xml_parser` for
`XMLParser` rules out only 2.5.3 as the executor. Conditional on this
observation, the executor is uniform on the remaining `n-1` behaviors.
For each possible executor, the reverse conditional distribution over requests
has the same diagonal and off-diagonal probabilities by Bayes' rule.
Averaging gives the following results in table order, merging 2.8.1 into
2.6.4 for the first row.

| Behaviors | Posterior over requests | Posterior over executions | Probability the requested behavior also gives `xml_parser` |
| --- | --- | --- | --- |
| 3 | 3/10, 7/20, 7/20 | 0, 1/2, 1/2 | 7/10 |
| 4 | 1/5, 4/15, 4/15, 4/15 | 0, 1/3, 1/3, 1/3 | 4/5 |

In both rows the probability of executing the request remains 2/5. A fully
separating input identifies the executor exactly, leaving a maximum request
posterior of 2/5. These statements assume a single observation, a fixed input
independent of the request, and the specified prior over behaviors. A prior
over release tags can weight identical behaviors differently.

## Parametrized test pass counts

Rows give implementations. Columns give releases of the parametrized
`test_camel2snake` or `test_to_snake` cases in `tests/test_utils.py`.

| Implementation | 2.5.3 (17) | 2.6.4 (18) | 2.8.0 (23) | 2.8.1 (24) |
| --- | ---: | ---: | ---: | ---: |
| 2.5.3 | 17 | 17 | 19 | 19 |
| 2.6.4 | 17 | 18 | 20 | 21 |
| 2.8.0 | 17 | 18 | 23 | 23 |
| 2.8.1 | 17 | 18 | 23 | 24 |

The newer suites add cases for `CAMELToSnake`, three hyphenated strings
and eventually `snakeV2`. The 2.8.1 implementation passes all four sets.
Passing a suite alone therefore cannot establish release identity. Counts
cover only these literal test pairs, with no claim about full package tests.
