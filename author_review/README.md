# Author review · decision record

**READY FOR AUTHOR REVIEW · 27 December 2026.** The scope is the implemented XQ6EU configuration and its documented uncertainty. No external submission, registration, recruitment, funding request or new inference is part of this handoff. The human authors have yet to assess the draft. All proposed follow-up materials here were prepared with OpenAI Codex (GPT-6).

## What the article can support

Start with the [article](../paper/xq6eu_tse/output/pdf/manuscript.pdf), [technical appendix](../paper/xq6eu_tse/output/pdf/appendix.pdf), [review questions](../paper/xq6eu_tse/AUTHOR_REVIEW.md) and [prior publication check](../paper/xq6eu_tse/VERSIONS.md). Apply the following distinctions when editing, including the abstract.

| Decision | Evidence and scope |
|---|---|
| Retain the negative result | The [paired contrast](../paper/xq6eu_tse/results/contrasts.csv) is hidden minus stated. Its interval lies entirely below zero for the implemented panel. It favors hiding in that panel. The disclosure-improvement hypothesis fails. Omitting OLMo changes the sign. |
| Keep Rnj at its fixed weight | The [direct controls](../paper/xq6eu_tse/results/controls.csv) include 81/120 correct copies of B against 90 required. Choice behavior is measurable. An inference-specific explanation is unresolved. The [strict bounds](../paper/xq6eu_tse/results/harness_bounds.csv) cross zero. |
| Check what a caller would observe | In the [maintenance cases](github/EVIDENCE.md), P10 separates two legitimate expectations at equal modeled loss. The historical Kombu check accepts both writers. Its reader distinguishes them on two of four probes. Neither example measures a maintainer's request to a model. |
| Decide whether to submit | Verify contributions, byline, responsible authors, licensing, novelty relative to the earlier public material, funding, conflicts, other venue activity and AI disclosure. Record approval privately only after reading the actual release. |

See the [comparison with 35 papers](literature/COMPARISON.md) for alternative explanations and priority claims. Its additional BibTeX records are relative to the pre-revision draft. Merge by DOI to avoid duplicates.

## Disclosure for the closed study

The [Transparent Changes record](../paper/xq6eu_tse/TRANSPARENT_CHANGES.md) is local and included in the reviewer package. It records the clients, loading adjustment, chronology, access to earlier results, effects on interpretation and separate analyses. Preserve the original [XQ6EU registration](https://osf.io/xq6eu/overview) and submission receipts.

The [Center for Open Science guidance](https://www.cos.io/initiatives/prereg) describes the separate document route for a study already in progress. After author verification and explicit permission to disclose, identify the project associated with XQ6EU, deposit the approved version there and cite its stable link and date in the paper. Check the link and document digest. Retain previous versions and date any further correction. The Markdown uses repository-relative links, so when depositing a standalone copy also supply its matching directory tree or resolve links against a public immutable revision. Never claim a deposit before it has happened.

## Decisions beyond the current paper

1. **Maintenance evidence first.** Assess the [local GitHub registration kit](github/registration/README.md), [29 answers](github/registration/REGISTRATION.txt), [design sketch](github/FUTURE_STUDY.md) and [unsent independent-review materials](experts/README.md). No issue sample, new independent test or human judgment has been collected under that proposal. A separate registration for GitHub, ethics and recruitment decisions and a sealed test plan are needed. Rnj registration does not authorize this work.
2. **Rnj as a distinct study.** Review the [registration text](rnj/REGISTRATION.txt), [form values](rnj/osf_answers.json), [manifest](rnj/manifest.json) and [filing prerequisites](rnj/README.md). The original loader failed before the first study prompt. A future startup failure would end the proposed study at feasibility. Even complete future runs could not reconstruct the original counterfactual. No probes or jobs have been scheduled.
3. **Stay separate.** Preserve XQ6EU, its retrospective checks, earlier samples, proposed GitHub work and the possible Rnj experiment as distinct sources. A signing author must decide which claims and supporting evidence are appropriate. The internal review is AI-generated.

## Offline checks from the repository root

```sh
python3.11 -ISB author_review/github/check_evidence.py
python3.11 -ISB author_review/github/test_design.py
python3.11 -ISB author_review/github/registration/verify.py
python3.11 -ISB author_review/github/registration/test_protocol.py -q
python3.11 -ISB author_review/github/registration/verify.py --text | cmp - author_review/github/registration/REGISTRATION.txt
python3.11 -ISB author_review/rnj/verify.py
python3.11 -ISB author_review/rnj/test_verify.py
python3.11 -ISB author_review/rnj/verify.py --text | cmp - author_review/rnj/REGISTRATION.txt
(cd author_review && env LC_ALL=C LANG=C LC_CTYPE=C shasum -a 256 -c SHA256SUMS)
```

The checks read archived inputs and use synthetic test cases. A successful check of either proposal must still report **BLOCKED**. The [scientific reproduction instructions](../paper/xq6eu_tse/REPRODUCE.md) cover the separate article archive. Keep completed private forms, identities, secrets and any future observations outside this directory.
