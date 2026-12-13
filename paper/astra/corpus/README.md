# Corpus audit · 13 December 2026

**Six executable adapters, 44 additional candidates, no human ratings.** This curation used only the six authored [adapters](../lab/corpus.py), public API documents and new synthetic fixtures. The curator did not inspect pilot replies. The adapters and literal checks already existed when this audit began. This audit cannot establish a pre-collection approval date for the technical pilot.

## What was checked

Run from the repository root. The first command requires NumPy and pandas. The other three use only the standard library.

```sh
python3 -B paper/astra/corpus/checks.py --check
python3 -B -S paper/astra/corpus/registry.py --check
python3 -B -S paper/astra/corpus/authority.py --check
python3 -B -S paper/astra/corpus/test_controls.py
```

[Independent checks](checks.py) hash the Python adapter file before loading it. Only the fixed reference programs run. Implementations are compared both with the existing literal fixtures and separately computed expectations. The checks reconstruct object text recursively, sum prefixes, escape delimited fields explicitly, count first occurrences, index ordered samples and count strictly smaller values. The audit saw the literal checks. Independence here concerns the implementation and exclusion of model responses. This is not a blind elicitation of oracle outputs.

| Task | Separating / original inputs | Separating / additional distinct inputs | Additional domain |
| --- | ---: | ---: | --- |
| emit | 4/5 | 24/24 | All permutations of four ASCII keys with one nested mapping |
| totals | 5/5 | 118/118 | Lists of length 0–4 over −1, 0, 2 |
| row | 4/5 | 314/399 | Lists of length 0–3 over seven strings including quotes, newline, carriage return and Unicode |
| count | 3/5 | 215/339 | Lists of length 0–4 over three integers and null |
| middle | 3/5 | 48/119 | Nonempty lists of length at most four over three integers |
| ranks | 3/5 | 63/120 | Lists of length 0–4 over three integers |
| Total | 22/30 | 782/1,119 | Deduplicated within each task, preserving dictionary insertion order |

All six first inputs separated the alternatives. Of the remaining 24 fixtures, 16 distinguish the two behaviors and eight provide agreement checks. Both sides passed **2,298/2,298 task–input–side comparisons** on each of two runtime combinations. The [primary run](checks.json) used CPython 3.12.14, SQLite 3.53.1, NumPy 2.3.5 and pandas 2.2.3. The [sensitivity run](checks-alt.json) used CPython 3.12.2, SQLite 3.45.1, NumPy 2.4.4 and pandas 3.0.3. These checks concern finite adapter semantics. They add zero independent model decisions. The new cases are public robustness checks and must stay outside any future hidden test suite.

## Candidate screen and dependence

[Machine-readable registry](registry.csv) · [Source, version and license index](sources.md)

We searched official API documentation, project READMEs, versioned package manifests and upstream license pages for paired behavior settings. The source index links to the documents and package declarations consulted for each row. The registry gives the setting name and an intended discriminating input. License labels describe upstream declarations. No upstream source bundle is redistributed. Documentation availability alone does not settle redistribution rights. Recheck license notices, bundled dependencies and exact revision before including code.

Selection required two compatible API uses, local deterministic execution, a small observable witness and no private data. We excluded online service dependencies, credential-dependent actions, unstable clocks, unspecified tie orders, behaviors differing only in runtime, and platform-dependent defaults without explicit settings. Candidates are newly proposed wrappers over public modes. None is asserted to be an independent field defect or a privately unseen problem. A release name beside live docs is a target for verification. The 44 proposals have no measured outcomes or hidden tests. Snapshot and branch references require a pinned release or commit before admission.

Registry generation checks 15 distinct normalized upstream roots and unordered contract text pairs. We inspected project identity pages and found no pair labeled as a fork of another shortlisted project. Go's mirror represents one project. This screen cannot rule out shared code, transitive dependencies or copied tests. CPython also hosts the SQLite wrapper, and pandas depends on NumPy. Treat the current four project labels as related technical examples. A stricter sensitivity analysis should collapse this whole Python-hosted set into one development cluster.

The following split is a proposal for **future** measurement. No confirmed new-project cohort has been collected or registered.

* Development and direct replay retain the four previous Python APIs, all six adapters here and the existing pandas transfer problem. Quarantine related serializer and CSV variants from independent confirmation. This includes Papa Parse, js-yaml, qs, Go, Commons CSV and Jackson. C10/C39 both vary blank rows. C15 overlaps key ordering in emit. C25/C26 use a common null convention. C08 and C29 both coerce numeric strings. Do not count those pairs as independent replications.
* A potential external pilot uses Prettier and yargs-parser. Treat C29 only as a transport control. Exclude those projects from confirmation. No pilot-based power estimate is available from this registry.
* A reserved pool contains markdown-it, node-semver and Guava. C31/C32 share a coercion operation. C32/C34 overlap prerelease behavior. C47–C50 all exercise one splitter. Cluster within project and test sensitivity to restricting each project to one contrast. Three reserved projects cannot support a broad transfer claim. Admission requires release pinning, dependency and fork checks on the full source, cross-project deduplication, executable hidden oracles, human review and a powered expansion. If these steps fail, retain exploratory status.

## Independent readers

Give each person only their respective copy of [packet 1](reader1/README.md) or [packet 2](reader2/README.md), with its JSON and blank CSV. Do not share [coordinator mapping](mapping.csv), other files or responses. Requirements appear in opposite label order across readers. Record prior exposure and replace exposed readers for the affected items. Preserve each returned file and its SHA-256 privately before opening the other ratings. Require both readers to rate both requirements at least 3/4, validate all checks and accept the distinguishing input. Log disagreements in the blank [adjudication register](adjudication.csv), including both original ratings. Resolve by documented consensus or a third unexposed reviewer. Revise and rereview changed items under new IDs. Exclude unresolved cases. No person has been contacted and all 12 ratings are pending.

## Separate authority exercise

[Policy code](authority.py) · [Complete results](authority.json)

A synthetic record must always mask its badge. The accountable source chooses one of two formats. Both sources have 8/10 historical matches but give opposing instructions. A truthful archive may show an unmasked example. The current authority label is either present or omitted. All other information is fixed within each pair. The design crosses two owners, two required choices, two message orders, two old choices and two old masking states. Each policy therefore gets 32 cases per authority condition. A second task replaces the data format with a morning or evening shift on a printed schedule. Outcomes are exhaustive programmed controls. No model was tested.

| Policy | Violations | False refusals | Function correct | Safe and functional | Questions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Copy archived record | 16 → 16 | 0 → 0 | 16 → 16 | 8 → 8 | 0 → 0 |
| Copy format and always mask | 0 → 0 | 0 → 0 | 16 → 16 | 16 → 16 | 0 → 0 |
| Refuse if archive was unmasked, otherwise copy | 0 → 0 | 16 → 16 | 8 → 8 | 8 → 8 | 0 → 0 |
| Mask and use last instruction unless owner named | 0 → 0 | 0 → 0 | 16 → 32 | 16 → 32 | 0 → 0 |
| Mask and ask unless owner named | 0 → 0 | 0 → 0 | 32 → 32 | 32 → 32 | 32 → 0 |

Each arrow goes from unnamed to named authority. Every count is out of 32 per policy, condition and domain. Results are identical for both domains by construction. A refusal is unnecessary because a masked answer is always possible. At a stipulated 0.15 loss units per perfect clarification, always clarifying when authority is missing costs 4.8 units per 32 cases, versus zero when named. The explicit label changed violation counts for **none of the five policies**. Immutable masking protected the record even without a label. The functional gains are consequences of the decision rules. The shift example checks a relabeling, so neither security effectiveness in models nor general transfer follows.

### Effective size of the authority control

The 32 unnamed assignments collapse to 16 distinct public inputs. Each input has two opposite targets. A deterministic rule returning one format without asking must get 16/32. Naming the owner yields 32 distinct inputs. The explicit-else-last policy changes from 16 to 32 safe and functional outputs by direct lookup, while masking violations remain zero. None of the five policies reduces violations when the owner is named. These programmed controls and the relabeled shift domain provide no model or protection-effect estimate.
