# When Should a Model Put the Bug Back?

**[Read the submission manuscript (PDF)](../../submission/when-should-a-model-put-the-bug-back.pdf)**

Edit the [manuscript source](manuscript.md) and run the build from the repository root. The [technical supplement](supplement.md) holds the detailed tables, additional analyses and archived experiments.

## Reviewer materials

The [reviewer packet](feedback_evidence.zip) contains the article, supplement, frozen assignments, recorded decisions and offline verification code. For double-blind review, use the [blinded copy of the article](checker_feedback_anonymous.pdf) and the [blinded reviewer packet](feedback_evidence_anonymous.zip).

Run the following from the repository root or either extracted packet to recalculate the main and supplementary tables.

```sh
python3 -B -S -m paper.c5.verify_feedback
```

## Build

The PDF build uses ReportLab, pypdf, pypdfium2, Pillow and python-docx. From the repository root, run these commands in the rendering environment.

```sh
python3 -B -m paper.c5.render
python3 -B -m paper.c5.evidence_packet --output paper/c5/feedback_evidence.zip
python3 -B -m paper.c5.evidence_packet --anonymous --output paper/c5/feedback_evidence_anonymous.zip
```
