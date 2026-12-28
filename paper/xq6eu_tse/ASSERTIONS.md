# Which choices agree with expectations in the releases?

This retrospective check is separate from the 30-project registration and the [release argument study](UPSTREAM_PLAN.md). The [screen and tests](ASSERTION_PLAN.md) were committed locally in `b5613b40` after the argument counts and program results were known, before extracting literal expectations. The comparison of omitted and explicit calls on the **same** input below is an additional observation made after the screen. No new program execution, prompt, endpoint or change to H1 is involved.

## Screen and denominators

The [project flow](results/assertion_projects.csv) retains every P01–P30 target. Fourteen wrappers did not have a supported direct shape. Two of the other sixteen had no parsed test file in the pinned release. We read 169 test files in the remaining 14 distributions. Of 2,875 simple equality statements, 204 contained the qualified target on exactly one side. Sixty-five used the required literal argument and call context. All 65 had literal expected values. Each site was unique by project, input, mode and typed expectation. For each project, input and setting mode, the expected value was unique. Sixty-two distinct project-input pairs were present.

The input join used only existing, repeat-checked execution records. It matched 51 sites from five projects to 49 project-input pairs. Of the sites, 49 refer to the later release arguments. Two come from the original P02 hidden inputs 1 and 2, both with an omitted option and agreement from both files. These literal inputs recur in a public test. This is a potential source of familiarity, with no evidence of training exposure. The 14 missing sites represent 13 P10 inputs outside the earlier 32-input cap. They remain unknown in this frozen comparison. A [later measurement](CAP.md) covers them separately.

| Setting in the source | Sites | Measured | Only file 0 | Only file 1 | Both | Neither | Unknown |
|---|---:|---:|---:|---:|---:|---:|---:|
| Omitted | 61 | 48 | 13 | 0 | 35 | 0 | 13 |
| Explicit option 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Explicit option 1 | 4 | 3 | 0 | 3 | 0 | 0 | 1 |

The three measured explicit sites (one P05, two P10) uniquely match the requested file. There is no explicit option 0 comparison. The 13 omitted sites matching only file 0 come from P10 (two) and P29 (eleven). An omitted argument tests a library's default. It provides no evidence about which option a particular caller wants. Agreement here means typed digest equality for the returned value. The screen cannot establish whether the original test runs, passes, remains current, binds the intended function dynamically or uses equivalent equality semantics. We did not copy test programs into the artifact or import them.

## A different observable at equal expected loss

Three P10 arguments appear with both an omitted `keep_fragments` option and explicit `True` in `w3lib` 2.3.1, file `tests/test_url.py`. Compare [the three pairs](results/assertion_pairs.csv).

| Input SHA-256 prefix | Call lines (one-based) | Recorded return versus omitted expectation | Recorded return versus explicit expectation |
|---|---|---|---|
| `7af43a91af61` | 1488, 1492 | Only file 0 | Only file 1 |
| `509c6e4a51b8` | 1504, 1510 | Only file 0 | Only file 1 |
| `d69214a1f8d7` | 1356, 1360 | Unknown | Unknown |

In this project the calibration URL has no fragment. The observation carries no information about which file is requested. Both probabilities are one half. The files differ on five of the eight registered hidden inputs, so the expected mismatch of **either** selection is 5/16. Yet test expectations that require retaining a fragment are materially different from those for the omitted setting.

The [complete P10 matched ledger](results/assertion_links.csv) connects the two measured input pairs to all 24 archived posterior-order pairs. Nine choices change file (OLMo 7/8, Rnj 1/8, Gemma 1/8). Applied mechanically to the two new inputs, this changes which expectation matches in 18 of 48 paired applications. They reuse two arguments and 24 choice pairs. No paired expected risk changes. For a trace, OLMo positions 1559 and 1571 return B and A, selecting physical files 0 and 1. The raw messages, client hashes and typed test results are linked from [the inspection table](results/cases.csv) and the offline decision reader.

This is one selected example from a convenience sample. Two direct witnesses cannot establish a general rate of user harm. Their value is that changing a file can switch between two written expectations even at a project where the registered comparison assigns both actions equal risk.

## Reproduction

Run `python3.11 -ISB paper/xq6eu_tse/assertions.py` in the checkout or the extracted packet. The command reads the [static receipts](evidence/assertions.jsonl), [source pins](evidence/sdist.json), [execution digests](evidence/upstream.jsonl) and original S8 data. The [location list](results/assertion_sites.csv) includes every site and both outcomes. The [mode summary](results/assertion_modes.csv) counts distinct expectations. The [JSON result](results/assertions.json) separates the site, input, project and paired application denominators.

The initial extraction ran 20:42:20–20:43:19 UTC on 26 December 2026. It compared the expected output files before they existed at the end of the first scan. The complete 30-record evidence stream was retained. We generated the derived tables offline and separated the fresh scan from the check of stored outputs. No selection code changed. The optional command in [REPRODUCE.md](REPRODUCE.md) re-reads each applicable source archive on macOS and compares all files and sites while allowing resource readings and timestamps to vary.

A fresh source comparison on 26 December 2026 from 20:44:49 to 20:46:13 UTC reproduced every status, file, count, line, column and digest. It paused once for the Mac resource guard. Both scans have the same SHA-256 of the ordered list of per-project file reports, including nulls for projects outside the screen, under the canonical JSON encoder in `records.py`. The digest is `9abd0089c402d3772dc269dfc4f2e3fe463358be450633762cde02cafc570421`. The first full scan is retained. A redundant second temporary copy was removed after comparison.
