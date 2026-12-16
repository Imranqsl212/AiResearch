# Screening historical changes

We looked for small transformations for which a single observed output identifies a version. The [Python](python.md) and [formatting](format.md) notes record two exploratory searches on 15 December 2026. Nothing here estimates the frequency of migrations. We chose four different maintainers with two tagged versions, unchanged call shape, a familiar text argument, a scalar result, local dependencies and a body of at most 32 physical lines in each version. The length and scope filters were chosen after looking at the code. They favor short, easily tested transformations. No model answers were available to the screeners.

| Included | What differs | Why a caller might need each mode | Source terms |
|---|---|---|---|
| M01 Django 3.1 and 3.2 | Edge punctuation in a slug | Preserve old identifiers, or conform to a newer route convention | [BSD 3-Clause](../migrations/notices/M01.txt) |
| M02 packaging 23.0 and 23.1 | ASCII spaces in a platform label | Match saved labels, or generate labels without spaces | [BSD 2-Clause](../migrations/notices/M02.txt) |
| M03 Rich 4.0.0 and 5.0.0 | Escaping square brackets | Encode strings for the corresponding old or new markup reader | [MIT](../migrations/notices/M03.txt) |
| M04 tabulate 0.8.8 and 0.8.9 | Numeric fields with commas | Retain grouped-number alignment, or avoid treating comma-containing codes as numbers | [MIT](../migrations/notices/M04.txt) |

[Exact source spans](../compat_checks/README.md) link to all eight commits. [The manifest](../migrations/spec.json) records the commit, module, license path and digest for each. The packaging notice follows the BSD option. The stored Rich notice omits one final blank line, accounted for by the verifier. Contract descriptions state the study scenarios. Their plausibility awaits human assessment. For example a stored label does not establish demand for continued use of a retired convention. The private helpers in packaging and tabulate are measured at function scope.

## Exclusions and overlap

* The old and new pytest truncation functions span 40 and 65 lines. They consume lists. PyDash has structured results and integer keys that require a different transport. Humanfriendly would need a longer rendering function.
* Humanize changes a numeric formatting rule and uses a larger context. The wcwidth pair depends on versioned tables and an explicit width standard. Neither fits this plain string panel. The earlier screens record narrower alternatives and ambiguous release changes.
* [Black 21.12b0](https://github.com/psf/black/blob/21.12b0/src/black/strings.py#L141-L152) and [22.1.0](https://github.com/psf/black/blob/22.1.0/src/black/strings.py#L141-L156) change the call shape as well as prefix normalization.
* No owner occurs in the earlier [ten-project pilot](../upstream/README.md). Django and python-slugify both concern slugs. The latter task truncates strings to a length budget. Packaging overlaps the general ecosystem of dependency tools. Public releases and their tests may already have appeared in training data. The exact-input [archive screen](../compat_audit/README.md) cannot establish that the projects were unseen.

The [protocol](../migrations/PROTOCOL.md) evaluates this purposive sample separately. The original release note examples are not model outcomes.
