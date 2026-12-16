# Journal materials for author review

[When Should a Model Put the Bug Back? Choosing and Editing Code from Execution Logs](../output/pdf/study.pdf)

This revision targets **IEEE Transactions on Software Engineering**. It reports an exploratory study. Neither editor passed the explicit repair control in the main Python pilot. The study can bound what a downstream implementer could recover from an observed reply. It cannot establish that reading the log caused the failure to repair.

The [release study](../binding/README.md) has four complete series, one truncated series and one unstarted series. The 2,670 responses from release tasks are separate from 240 development responses. [Two independent forms](../human_extension/README.md) are available for future assessment. No ratings were collected. The dated TMLR formatting proof covers the earlier article.

## Files by purpose

| Purpose | Files | What to check |
| --- | --- | --- |
| Named manuscript | [12-page PDF](../output/pdf/study.pdf), [Markdown](../article/study.md), [LaTeX](../article/study.tex), [bibliography](../article/article.bib) | Check the title, abstract, byline and AI disclosure against the author record. The [editable source](../article/README.md) generates both editions. |
| Technical supplement | [129-page PDF](../output/pdf/supplement.pdf), [linked text](../supplement/notes.md) | Keep separate from the paper. S82 through S86 cover the new comparison and its limits. S103 covers the earlier incomplete comparison. S124 records the earlier stop. S125 and S126 give the retrospective checks. |
| Editorial material | [Draft letter](../letters/cover-letter.md), [200-word statement](novelty.md), [route decision](track.md), [closest papers](../related/README.md) | Confirm journal-first eligibility or document the correct route. Resolve overlap with earlier work before signing. |
| Replication | [Named archive](../output/bundles/authors.zip), [reader note](../release/DATASET.txt), [compact Table 6 check](../output/replication/table.zip) | Verify the exact [digests](../output/bundles/SHA256SUMS) and third-party [notices](../distribution/README.md). The reader note is for the authors. |
| Internal review | [Issues and responses](../review/README.md), [checks](../referee_checks/README.md), [human review forms](../human/README.md) | AI reviews are internal. Independent human requirement review remains outstanding. |
| Byline-free material | [PDF](../output/pdf/blind.pdf), [archive](../output/bundles/anonymous.zip), [TMLR formatting proof](../tmlr/README.md) | Separate alternatives. Public code and results can reveal authorship. Confirm the selected journal's current rules. |
| Presentation | [45-second example](../pitch/README.md), [slides and script](../talk/README.md), [questions](../press/questions.md) | Confirm accuracy and obtain specific approval before sending any visual material. |

## Decisions that remain with the authors

1. Confirm authorship, contributions, affiliations, correspondence, AI disclosure, funding, interests, prior versions, rights and consent to submit this exact revision. Do not infer missing details from the repository account.
2. Check the [dated policy sources](../venues/SOURCES.md) and any changes at the venue. Confirm scope, submission track, possible charges, anonymity and permitted supplementary files.
3. Resolve the [internal review](../review/README.md) with the human authors. Keep the claims limited to the observed pilots. A broader efficacy claim needs evidence from a capable editor on independent projects with a successful explicit control.
4. Verify the chosen materials and remove internal checklists from correspondence. Journal submission, DOI deposit and prospective registration have not been performed. The [independent planning rehearsal](registration-draft.zip) is separate from the reported data.

## Offline checks

From the repository root, use Python 3.11 or newer. The first command checks 66 numerical cells from all 4,320 assignments. The second checks the release metadata and archived hashes. The third runs the complete local replay, including the tests and saved historical results. These commands make no model requests.

~~~sh
python3 -I -B -S paper/astra_next/table_check/verify.py
python3 -I -B -S paper/astra_next/release/metadata.py --bundles
python3 -B -S -m paper.astra_next.replay --full
~~~
