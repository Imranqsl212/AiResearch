# Author review · decision record

**READY FOR AUTHOR REVIEW · 27 December 2026.** The scope is the implemented XQ6EU configuration and its documented uncertainty. No external submission, registration, recruitment, funding request or new inference is part of this handoff. The human authors have yet to assess the draft. The [TSE cover letter](COVER_LETTER_TSE.md) is unapproved and unsent. All proposed follow-up materials here were prepared with OpenAI Codex (GPT-6).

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

1. **Maintenance evidence first.** The [accelerated protocol](github/accelerated/README.md) evaluates archived changes under [separate selection rules](github/accelerated/REGISTRATION.txt) and a [second linked commitment](github/accelerated/COMMITMENT_B.md). Its analysis window would open on 12 April 2027, subject to approval and staffing. Choose one version before any issue search. The earlier proposal for future events retains its [local GitHub registration kit](github/registration/README.md), [29 answers](github/registration/REGISTRATION.txt), [design sketch](github/FUTURE_STUDY.md) and [unsent independent-review materials](experts/README.md). No issue sample, new independent test or human judgment has been collected under that proposal. A separate registration for GitHub, ethics and recruitment decisions and a sealed test plan are needed. Rnj registration does not authorize this work.
2. **Rnj as a distinct study.** Review the [registration text](rnj/REGISTRATION.txt), [form values](rnj/osf_answers.json), [manifest](rnj/manifest.json) and [filing prerequisites](rnj/README.md). The original loader failed before the first study prompt. A future startup failure would end the proposed study at feasibility. Even complete future runs could not reconstruct the original counterfactual. No probes or jobs have been scheduled.
3. **Stay separate.** Preserve XQ6EU, its retrospective checks, earlier samples, proposed GitHub work and the possible Rnj experiment as distinct sources. A signing author must decide which claims and supporting evidence are appropriate. The internal review is AI-generated.

### Alternative A without expert ratings

Use [the Russian checklist](github/no_experts/README.md) and [the study definition](github/no_experts/STUDY.md) for a separate proposed comparison of issue visibility on project tests. The unchanged test, where present, helps identify changes that an older passing check misses. This version gives up human judgments about correctness and practical significance. It proposes analysis from 15 March 2027 and permits a zero-yield feasibility report. Choose one protocol before case acquisition. Preserve all other drafts separately. No registration or data collection has been performed under this option.

### Filing A for the archival proposal

Start with the [author instructions](github/filing_a/README.md), [19 prerequisites](github/filing_a/EVIDENCE_RU.md) and [blank private forms](github/filing_a/PRIVATE_FORMS_RU.md). The earlier accelerated draft is preserved. Its empty attachment slots are superseded for preparation by the generated local transcription and the six files in `output/review/OSF-A/UPLOAD_ONLY`. The outer author archive must stay out of the registration. No application was submitted. An actual host, rights, institutional determinations, contributor approval and independent verification remain external.

## Offline checks from the repository root

```sh
python3.11 -ISB author_review/github/check_evidence.py
python3.11 -ISB author_review/github/test_design.py
python3.11 -ISB author_review/github/no_experts/test_public.py -q
python3.11 -ISB author_review/github/no_experts/test_packet.py -q
python3.11 -ISB author_review/github/no_experts/build.py
python3.11 -ISB author_review/github/filing_a/test_public.py -q
python3.11 -ISB author_review/github/filing_a/test_packet.py -q
python3.11 -ISB author_review/github/filing_a/build.py
python3.11 -ISB output/review/OSF-A/approval.py
python3.11 -ISB author_review/github/accelerated/verify.py
python3.11 -ISB author_review/github/accelerated/test_accelerated.py -q
python3.11 -ISB author_review/github/registration/verify.py
python3.11 -ISB -m unittest discover -s author_review/github/registration -p "test_*.py" -q
python3.11 -ISB author_review/github/registration/verify.py --text | cmp - author_review/github/registration/REGISTRATION.txt
python3.11 -ISB author_review/rnj/verify.py
python3.11 -ISB author_review/rnj/test_verify.py
python3.11 -ISB author_review/rnj/verify.py --text | cmp - author_review/rnj/REGISTRATION.txt
(cd author_review && env LC_ALL=C LANG=C LC_CTYPE=C shasum -a 256 -c SHA256SUMS)
```

The checks read archived inputs and use synthetic test cases. Successful technical checks leave the studies unfiled and blocked for collection. The [scientific reproduction instructions](../paper/xq6eu_tse/REPRODUCE.md) cover the separate article archive. Keep completed private forms, identities, secrets and any future observations outside this directory.

## How to challenge the weighting assumption

[The weight analysis](../paper/xq6eu_tse/H1_MECHANISM_ANALYSIS.md) keeps all 90 project–profile combinations. Up to a twofold ratio between project weights alone or between profile weights alone preserves the negative sign. Allowing both changes together admits an upper endpoint of +0.0288 percentage points. Compare this outcome-selected mixture with the registered estimate. No deployment mixture was measured. Keep the counterexample outside H1.

## Choosing a venue

**Policy review on 27 December 2026.** The paper is an author-review draft in IEEE Computer Society style. Neither journal has received this version. Choose one route, disclose previous versions and confirm the current instructions for the selected category. A completed preregistered experiment cannot retrospectively become a stage-one Registered Report.

* **IEEE TSE.** The [journal call](https://www.computer.org/digital-library/journals/ts/cfp-ieee-transactions-on-software-engineering) is relevant to experimental work on software maintenance and testing. The [Computer Society author guide](https://www.computer.org/publications/author-resources) describes a regular Transactions overlength threshold of 12 formatted pages including references and biographies. That is a final-layout threshold. Check the live initial submission rules, author information and potential charges before deciding. The current 12 pages omit biographies. The separate 15-page supplement will also need a venue check. The [IEEE policy](https://journals.ieeeauthorcenter.ieee.org/become-an-ieee-journal-author/publishing-ethics/guidelines-and-policies/submission-and-peer-review-policies/) calls for disclosing generated material in the acknowledgment, including the tool, sections and role. The current draft does this. Retain supporting detail in Methods.
* **ACM TOSEM.** [The editor’s 2025 scope discussion](https://abhikrc.com/pdf/TOSEMeditorial2025.pdf#page=2) distinguishes empirical studies and software maintenance from the Registered Reports route. [ACM submission guidance](https://prod-www.acm.bloomreach.cloud/publications/authors/submissions) calls for a single-column review manuscript. If pursuing TOSEM, move the verified source into the then-current ACM review template, rebuild all table, figure, page and claim checks, and confirm local journal instructions. The [ACM authorship policy updated 14 May 2026](https://www.acm.org/publications/policies/new-acm-policy-on-authorship), also available via [ACM’s indexed policy text](https://prod-www.acm.bloomreach.cloud/publications/policies/new-acm-policy-on-authorship), puts consequential AI use in Methods. See section 3.1 and the acknowledgment. The models under evaluation and the assistant used to implement and analyze the study have different roles.
* **Still open.** The [TOSEM instructions](https://dl.acm.org/journal/tosem/author-guidelines) did not return readable journal-specific instructions to this audit. Confirm initial page limits, anonymization, supplementary files and artifact policy at the point of submission for either route. Do not assume the current ZIP is blind. OSF, repository and historical references can identify authors. If masking is required, prepare and check an independent export under the selected rules, retaining provenance privately. The local TSE letter is unsuitable for direct reuse at another venue.
