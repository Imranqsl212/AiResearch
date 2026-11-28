# When Should a Model Put the Bug Back?

The [alternative article](alternative_manuscript.md) ([PDF](alternative_manuscript.pdf)) develops the pilot-first argument from the PaperOrchestra writing brief and predates the benchmark reversal and the additional controls.

The [manuscript](manuscript.md) is the primary C5 research draft. Read the [identified PDF](checker_feedback.pdf) or [anonymous PDF](checker_feedback_anonymous.pdf). Its historical graph shows failing-candidate counts of **4/1, 8/6 and 5/7** after decisions one, two and three (truthful PASS / false FAIL; 14 branches per arm). All historical branches knew a three-decision limit; the graph does not identify the effect of announcing a shorter budget. See the [prefix audit](../../analysis/c5_budget_prefix_audit_20261124/audit.json).

The [new factorial protocol](../../docs/C5_BUDGET_STATISTICAL_PROTOCOL_20261124.md) and [runner](../../experiments/c5_budget_README.md) generate four fresh continuations from a common verified repair. The announced and enforced horizon changes together. The [synthetic runner receipt](../../experiments/c5_budget_calibration_receipt.json), [matched correct/defective challenge](../../docs/C5_EVIDENCE_CHALLENGE.md) and [four upstream test-correction cases](../../external_checker_audit_20261124/README.md) have separate provenance and limitations. Scripted policies are not model findings; independent human review and unrestricted repository runs remain pending. The [preliminary dateutil and CPython pilot](../../analysis/checker_timing_20261126/comparison.md) reports 64 decisions on bounded code edits. Table 5 shows how both timing conditions finished with 15/16 correct. Table 6 reports [the one-decision CPython follow-up](../../analysis/pprint_postedit_20261127/comparison.md). Both probes yielded 4/4 repairs and 12/12 preserved working states, although only keys 2 and 10 exposed the sorting error.

The prospective analysis weights families equally, retains missingness bounds and corrects four model-specific tests. The proposed nineteen-family design is not generally powered for small interactions. No confirmatory episodes have been collected. The [separate CLI pilot](../../docs/C5_CLI_PILOT_20261124.md) collected 16 of 40 planned episodes across two configurations on one benign numerical task. The [public decision table](../../analysis/c5_cli_pilot_20261124.json) records the outcome and action sequence for each scheduled episode. The earlier stopping-attribution manuscript and [November 23 stopping-focused plan](../../docs/C5_PROSPECTIVE_STATISTICAL_PLAN_20261123.md) retain their original paths and questions.

## Review the matched decisions

Table 8 compares the two collection windows on the same tasks and starting code. Of 136 usable second-series responses, 106 have an observed counterpart in the first window. The new explained-caption condition changed tracking from 8/8 to 0/8, with 16/16 choices keeping the original program. See the [paired report](../../analysis/week2_replication_20261129/comparison.md) and [pre-collection protocol](../../docs/FEEDBACK_REPLICATION_20261129.md). To check this table alone, run `python3 -B -S -m analysis.week2_report --check` from the repository root.

On a real Matplotlib axis, the generated regression passed the maintainer's original test and failed 34 of 96 other intervals. The historical defect failed that test and the maintainer's fix passed all 96 intervals. The [integration replay](../../analysis/matplotlib_axis_integration_20261128/comparison.md) includes the observed axis limits for all three programs.

The [reviewer packet](feedback_evidence.zip) and [blinded reviewer packet](feedback_evidence_anonymous.zip) include the corresponding manuscript, frozen assignment rosters, public decision records, independent graders, upstream cases and resource counters. Extract it and run `python3 -B -m paper.c5.verify_feedback` in the extracted directory. This uses the Python standard library and the included files. Figure 1 gives the two required outputs and observed responses for the four QuixBugs tasks. Figure 2 shows the Matplotlib test that passed a new regression. The [expanded-domain analysis](../../analysis/quix_expanded_domain_20261128/comparison.md) and [test-suite replay](../../analysis/quix_upstream_tests_20261128/comparison.md) distinguish two sources of independent grading. Tables 5 and 6 retain their original cohorts and numbering.

## Explicit Codex reasoning effort

The [six-task panel](../../analysis/c5_effort_panel_20261124.md) measures functional correctness and token use at every catalogue-supported effort. Its [figure](figures/effort_panel.png) marks incomplete responses. The [sequential report](../../analysis/c5_codex_effort_20261124/comparison.md) follows the earlier doubling task at explicitly requested low and high effort. All 88 defective starts were repaired before an additional check. At high effort the agents resubmitted an unchanged table seven times, compared with 27 at low effort. Both comparisons describe the observed runs. The fixed [selection rule and resource definitions](../../docs/C5_CODEX_EFFORT_DESIGN_20261124.md) precede collection.

## Rebuild

The following commands run from the repository root. The PDF builder uses ReportLab, pypdf, Pillow and python-docx from the existing manuscript runtime. Change the Python path to use a matching local environment.

```sh
paper_python="${PAPER_PYTHON:-$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3}"
"$paper_python" -B -m paper.c5.render
python3 -B -m paper.c5.verify_feedback
python3 -B -m paper.c5.evidence_packet --output paper/c5/feedback_evidence.zip
"$paper_python" -B -m paper.c5.evidence_packet --anonymous --output paper/c5/feedback_evidence_anonymous.zip
"$paper_python" -B -m paper.c5.release --output .local_private/c5-release-20261123
python3 -B -m analysis.c5_public_trajectories
python3 -B data/c5/check_release.py
```

Run `python3 -I check_effort.py` in either historical data ZIP to recount the six-task panel and matched low/high trajectories using only the included public data.

The identified data ZIP contains the JSONL, schema, provenance, external observation controls, dataset card, citation file, standalone checker and checksums. The anonymous ZIP contains its own README, a standalone checker, the anonymous PDF, bounded event fields and digests. A closed allowlist omits private decision forms, earlier author-review archives, raw model text and Git history. The PDF and archive text are screened for direct identities and host-specific markers. Previously published counts and searchable paper text can still identify the research. The local anonymous copy supports review; distribution depends on the venue’s policy. The repository itself is publicly identified.

To create a local anonymous Git mirror, pass `--mirror /path/to/new-review-repository` to the same release command. It creates a single anonymous commit from the verified archive and configures no remote. Use a fresh directory.

The new local OSF preparation command exports the verdict × budget protocol, four candidate schedules, source bindings, analysis files and immutable-response hash lines. Compare its output with the [budget packet receipt](../../docs/c5_budget_registration_receipt_20261124.json). It makes no model calls and does not register the study. Independent admission, author approval and a verifiable registry timestamp must precede eligible collection.

```sh
python3 -B -m paper.c5.prepare_budget_registration --output .local_private/c5-release-20261124/budget-registration-draft.zip
```

The earlier stopping-focused packet and its [original draft receipt](../../docs/c5_registration_draft_receipt.json) remain reproducible with the unchanged builder:

```sh
python3 -B -m paper.c5.prepare_registration --roster broad19 --output .local_private/c5-release-20261123/registration-draft.zip
```

[Individual task histories and field definitions](../../data/c5/README.md) · [New factorial design and power](../../docs/C5_BUDGET_STATISTICAL_PROTOCOL_20261124.md) · [Earlier statistical plan](../../docs/C5_PROSPECTIVE_STATISTICAL_PLAN_20261123.md) · [Scope and publication decisions](../../docs/C5_STUDY_STATUS.md)
