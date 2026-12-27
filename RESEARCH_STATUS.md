# AiResearch | XQ6EU research status

Audit opened 26 December 2026 at revision `48eb3ccb3b54fa21c7ca86402fc55c5bf54f8b90` on `main`. The checkout was clean. New work is on the local branch `codex/xq6eu-tse-review`. The remote tracking reference was `origin/main` at the same revision. No inference service, paid API, submission system or repository publication is part of this audit.

## Lifecycle

| Status | Scope | Evidence |
|---|---|---|
| Registered · зарегистрировано | [XQ6EU](https://osf.io/xq6eu/overview), [DOI](https://doi.org/10.17605/OSF.IO/XQ6EU), recorded 22 Dec 2026 14:24:45.901938 UTC. Registration covers the plan. | The [API projection](paper/xq6eu_tse/evidence/registration.json) binds the 29 response fields, 23 nonempty, to the saved form. The separate identifiers endpoint links the DOI. |
| Prepared · подготовлено | 30 ordered releases, six additional pinned dependencies, two files per project, one explicit reference, a 1 + 1 + 8 split and three fixed primary profiles. | All five committed files match OSF in the checkout and S8. The [source manifest](paper/caller_study/revision/intent/packages.json) includes wheel pins. |
| Launched · запущено | The first retained call process started after registration. All retained client checks ended before main notebook creation. First primary model launch at 15:20:12.343 UTC. | Individual UTC launch and terminal records, machine fingerprints and compressed raw replies under `Inputs/Runs/` in [S8](paper/caller_study/output/Intent/S8_File.zip). |
| Completed · завершено | 6,228 main requests with valid responses, including 1,440 controls. Supplementary 8,306 terminals. Last main terminal at 16:43:08.897 UTC, last supplementary at 20:48:02.107 UTC. | 27 × 72 + 3 × 44 = 2,076 per profile. P05, P10 and P25 have one observation. The three-profile result uses an adjusted Rnj loader. |
| Verified · проверено | Author-side comparison of 120 generated files, 60 retained executions, three failed attempts, release and model metadata and job files. Offline independent reconstruction of prompts, requests, terminal chains and decisions, including all 14,534 ledger rows. On 26 December all 2,400 client and reference calls matched in 60 fresh isolated processes. On 26–27 December the [direct replay](paper/xq6eu_tse/DISPATCH.md) reproduced all 43,092 selected-file calls and 2,340 keyword overrides. | [Capture summary](paper/xq6eu_tse/evidence/collection.json), [reader](paper/xq6eu_tse/streams.py), [client checks](paper/xq6eu_tse/design.py), [new execution record](paper/xq6eu_tse/evidence/reexecution.json). |
| Interrupted · прервано | Three initial client attempts failed. Rnj did not start in two jobs before a dedicated load. One later supplementary submission was rejected at the session limit. No interrupted or missing main launch was retried. | [Recorded compatibility decisions](paper/caller_study/revision/intent/LOADER.md) and the [deviation log](paper/xq6eu_tse/DEVIATIONS.md). Two earlier equipment request markers have unknown acceptance and zero study inputs. |
| Needs additional data · требует дополнительных данных | The original Rnj loader produced no study replies. All recorded prompt lengths match a source-based reconstruction. Exact token identity, loader equivalence, training exposure, historic quota balance and real maintainer demand remain unverified. | No default-loader-only three-profile conclusion. An independent replication needs a new time-bounded registration and prior resource authorization. The original cutoff has passed. |

Times of collection in the table refer to 22 December 2026 UTC. Reproduction dates are separate. The stopping rule used the earliest of completion, the free resource limit with one accelerator hour reserved, or 21:30 UTC. This revision adds offline analysis and a separate client reproducibility check. It does not reopen the schedule, change the hypotheses or amend OSF.

## Journal revision from the same observations

The [current review](FINAL_TSE_REVIEW.md) distinguishes the initial 11-page manuscript and 13-page supplement at `53defa9b` from subsequent revisions. The 12-page paper and 17-page appendix at `955c2614` contain 2,094 checked insertions, retaining all 2,048 from `c06691f7` and 1,970 from `6ca4c697`. The [mechanism](paper/xq6eu_tse/H1_MECHANISM_ANALYSIS.md), [display order](paper/xq6eu_tse/DISPLAY_ORDER.md), [conditional balance](paper/xq6eu_tse/CONVENTIONS.md), [downstream contracts](paper/xq6eu_tse/OBSERVERS.md), [matched referral](paper/xq6eu_tse/REVIEW_BUDGET.md) and separate [historical JSON evidence](paper/xq6eu_tse/BODY_CONTRACTS.md) are retrospective. No new inference or confirmatory test was added. A clean export at `955c2614` rebuilt the 455-file reviewer archive offline. The [project report](FINAL_RESEARCH_REPORT.md) preserves the earlier checkpoint.

## Interpretation and verification

**READY FOR AUTHOR REVIEW · implemented panel only.** The [journal draft](paper/xq6eu_tse/output/pdf/manuscript.pdf) and [technical appendix](paper/xq6eu_tse/output/pdf/appendix.pdf) report the implemented study. An original-loader comparison remains unidentified. The registered interval is negative for the implemented profiles. The posterior comparison, fixed rules and historical studies cannot replace it. Authorship, overlap with prior work and human validation are unresolved.

| Check | Observed evidence |
|---|---|
| Registry and time | [All 29 fields](paper/xq6eu_tse/results/protocol_fields.csv), [84 timeline entries](paper/xq6eu_tse/results/timeline.csv), [13 lanes](paper/xq6eu_tse/results/protocol_clock.csv), [deviations](paper/xq6eu_tse/DEVIATIONS.md) |
| Primary loss | Hidden 34.17%, stated 34.92%, contrast −0.75 pp. Paired project interval −1.3125 to −0.1944 pp. [Project results](paper/xq6eu_tse/results/projects.csv) and [agreement](paper/xq6eu_tse/results/agreement.csv) |
| Software behavior | [Pinned calls](paper/xq6eu_tse/results/roster.csv), [inspection pairs](paper/xq6eu_tse/results/cases.csv), [additional readbacks](paper/xq6eu_tse/CONSUMERS.md), [release arguments](paper/xq6eu_tse/ASSERTIONS.md), [uncapped sensitivity](paper/xq6eu_tse/CAP.md) and [input frequency sensitivity](paper/xq6eu_tse/INPUT_MIX.md) |
| Applicability | [Control margins](paper/xq6eu_tse/results/controls.csv), [model fingerprints](paper/xq6eu_tse/MODEL_AUDIT.md), [exposure screen](paper/xq6eu_tse/EXPOSURE.md), [conditional bounds](paper/xq6eu_tse/PROTOCOL_MATRIX.md) |
| Separate historical evidence | [Earlier trials](paper/xq6eu_tse/results/history.json), [repository selection](paper/xq6eu_tse/SELECTION.md), [file holdout](paper/xq6eu_tse/FILE_EFFECTS.md) and [source locations](paper/xq6eu_tse/LOCATIONS.md) |
| Review | [Guide](paper/xq6eu_tse/REPRODUCE.md), [AI-generated critiques](paper/xq6eu_tse/INTERNAL_REVIEW.md), [author decisions](paper/xq6eu_tse/AUTHOR_REVIEW.md). No human review result is claimed. |

## Decisions on 27 December 2026

The [handoff](author_review/README.md) limits the paper to the completed configuration. The reviewer archive includes the [Transparent Changes record](paper/xq6eu_tse/TRANSPARENT_CHANGES.md) and the specific client and loader uncertainty bounds. The record has not been uploaded to OSF. The authors have yet to verify the disclosure and approve the article.

| Separate work | Status |
|---|---|
| [GitHub and release evidence](author_review/github/EVIDENCE.md) | Verified from existing archives. A written check can constrain expected behavior. Whether it captures a maintainer's goal for the model decision is unknown. |
| [Selected maintenance study A-KG](research_review/kg/READINESS_RU.md) | Unfiled draft. The author selected the variant without expert ratings. A check of the saved Review recorded 29 form fields and six attachment inventories. The [filing and access conditions](research_review/kg/CONDITIONS.md) are separate. No case search, measurement or registration was performed during this analysis. |
| [Earlier maintenance proposal](author_review/github/registration/README.md) and [expert materials](author_review/experts/README.md) | Retained for provenance. This is an earlier alternative, unavailable as a fallback if the selected design stops. |
| [Rnj comparison](author_review/rnj/README.md) | 29 form fields prepared locally. No registration, host commitment, probe, scheduled job or study launch. Failure of the unmodified loader would end the proposed study before inference on study items. |

## Locations and history

- The saved [panel](paper/caller_study/output/Intent/Statistics/Panel/panel.json) lives with the statistics. The other four committed files [panel.py](paper/caller_study/revision/intent/panel.py), [schedule.py](paper/caller_study/revision/intent/schedule.py), [packages.json](paper/caller_study/revision/intent/packages.json) and [models.json](paper/caller_study/revision/intent/models.json) live in `paper/caller_study/revision/intent/` with [the form](paper/caller_study/revision/intent/osf_answers.json) and [the earlier manuscript](paper/caller_study/revision/intent/article.md).
- The last pre-audit commits include `e70481f0` (public study and archives), `fe4ace66` (main integration), `de571d2f` (disk guard tests) and merge `48eb3ccb`. Git publication postdates collection. File modification times provide supporting local observations only.
- [astra_tse](paper/astra_tse/README.md) holds the 60-package study and compact headline replay. [astra_next](paper/astra_next/README.md) holds later calibration, setting, diagnostic and replay work. [caller_study](paper/caller_study/README.md) and its [revision](paper/caller_study/revision/README.md) retain prior response series and frozen editions. The [JSON extension](paper/caller_study/revision/extension/README.md) and [GitHub sample](paper/caller_study/revision/github_sample/README.md) have distinct frames and dates. The interim GitHub sample is a prefix of the larger study in [S9](paper/caller_study/output/Intent/S9_File.zip).
- The existing article and original published tables stay frozen. The TSE revision and diagnostics live in [paper/xq6eu_tse](paper/xq6eu_tse/). Historical observations never enter H1.
