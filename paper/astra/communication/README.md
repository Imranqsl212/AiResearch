# Local release draft · 13 December 2026

[One-page developer note](developer.pdf) · [Announcement and three-minute talk](talk.md) · [Ten questions](questions.md) · [TSE cover letter](cover-letter.md) · [Dependency and license map](dependencies.md) · [Draft deposit metadata](deposit-draft.json)

These are working materials for the authors. No message, upload, journal submission, registration, repository release or DOI request has been made here.

## Proposed release notes

**When Should a Model Put the Bug Back? How execution history shapes code selection**

This revision separates what a program printed, why someone ran it and what the caller requested. It shows how a change in the displayed output can change the apparent response to a runner's history. In a retrospective comparison with unchanged start and display, three of four selected configurations responded strongly to the current runner's record. The fourth showed little net movement. The observations cover one Python project. There is no estimate of safer editing in new projects.

### Changes from the historical edition

- Recounted the saved screen and four-configuration follow-up. Compared three pairing rules, reported retained histories and calculated conditional intervals by resampling histories jointly across configurations.
- Added separate repair and preservation counts, a comparison against simple policies and repeat behavior on identical prompts. [Manuscript](../manuscript.pdf) and [supplement](../supplement.pdf) distinguish the historical series from retrospective analyses.
- Retained the original [replay evidence](../history/README.md), including baseline test failures. Corrected source selection and a simulated retry fixture without rewriting the historical records.
- Added six executable development adapters, synthetic decision controls, a local [demonstration](../demo/index.html) and an [exploratory pilot](../lab/pilot.md). Only 5/48 final responses were valid under the strict pilot rule. No complete current-runner comparison survived. The prospective [project-level study](../design/PREREGISTRATION.md) has no confirmatory outcomes.

### Verify before sharing

From the repository root, use `python3 -B -S -m paper.astra.replay` for saved evidence. Build the developer PDF separately with `python3 -B paper/astra/communication/note.py` in the rendering environment. The [source](note.py) reads the independent recount and checks the cited endpoint counts. The note and Figure 1 show the alternative producing the output. The demo shows the installed program producing it.

The draft metadata is a local record, outside any registry schema. The historical commit identifies the input only. Record the final revision, approved authorship and terms, publication date, repository, file-level checksums and persistent identifier after the appropriate decisions. Check [CITATION.cff](../../../CITATION.cff) and the article against that record. Exclude this author-facing directory from anonymous review. The Bitstream [notice](VERA-NOTICE.txt) can accompany the rendered paper separately.

Do not publicly redistribute a review bundle until the [rights and provenance checklist](dependencies.md) is resolved. Remove any restricted material, provide retrieval steps, stage a clean copy and rerun the verification. Obtain explicit approval before release.

## Prospective review

The [registration draft](registration-draft.zip) includes the design, screening list and offline checks without pilot answers. Rebuild it with `python3 -B -S paper/astra/communication/registration.py` from the checkout root. Follow the README inside to verify in an empty directory. This draft has no registration receipt and lists the outstanding prerequisites.
