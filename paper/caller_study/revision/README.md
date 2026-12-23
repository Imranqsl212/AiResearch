# Combined author review

The current [English text](article.md) integrates the initial study, 21 follow-up batches and the executable tests. The earlier manuscript and specifications remain separate for comparison. This directory contains review materials for two alternative journals. Choose one journal at a time.

## Read the paper

- [Краткий разбор результатов на русском](RESULTS.ru.md)
- [Illustrated PDF](../output/Combined/Study.pdf)
- [PLOS ONE manuscript](../output/Combined/PLOS_ONE/Manuscript.docx) and [draft cover letter](../output/Combined/PLOS_ONE/Cover_letter.md)
- [Vector manuscript](../output/Combined/Vector/Manuscript_Vector.docx), [graphical entry](../output/Combined/Vector/Graphical_entry.docx), [graphical abstract](../output/Combined/Vector/Graphical_abstract.tif) and [draft cover letter](../output/Combined/Vector/Cover_letter.md)
- [Separate figures](../output/Combined/figures) for both journals. Captions appear near first use for PLOS ONE and together for Vector.
- [Порядок подачи и проверка оплаты](SUBMISSION.ru.md) and [author profile and enquiry templates](PROFILE_AND_FEES.md)

## Audit the evidence

The clean offline replay checked 148, 67 and 94 files in S1, S2 and S3. The 28 original checks and 23 additional unit tests passed. The verified JSON matched byte for byte. An initial CSV export from the serialized JSON used a different column and record order. Matching records by named fields, including multiplicities, gave identical values in all 22 tables. S4 uses the clean replay's exact bytes. The [review checksums](../output/Combined/REVIEW_SHA256SUMS) are relative to paper/caller_study. These checks establish computational consistency and still require independent scientific review.

[Table guide](TABLES.md) · [Statistics folder](../output/Combined/Statistics) · [Offline verification instructions](REPLAY.md)

The primary follow-up comparison is in [aid.csv](../output/Combined/Statistics/aid.csv). Compare [hit transitions](../output/Combined/Statistics/hit_transitions.csv), [standard-library consequences](../output/Combined/Statistics/transfer.csv) and [matched format comparisons](../output/Combined/Statistics/format_matched.csv). The four-choice score is demanding. Always read it alongside the item scores and the two control margins.

The files for a local clean replay are [S1](../output/S1_File.zip) in the original output directory, plus S2_File.zip and S3_File.zip in output/Combined. These last two archives contain generated free text and are excluded from Git while permissions and public release are pending. [S4](../output/Combined/S4_File.zip) contains the derived tables and dictionary for comparison. The supplementary archives contain no model weights. Do not upload the raw working directory.

For maintainers with the original local receipts, run the following from the project root. Use CPython 3.11 for the statistical steps. Building the editorial files additionally requires the typesetting tools listed in publish.py.

~~~sh
python3.11 -B -S -m paper.caller_study.verify
python3.11 -B -S -m paper.caller_study.revision.analysis .research-state/kaggle-followup paper/caller_study/output/Combined/Statistics
python3.11 -B -S -m paper.caller_study.revision.package --write
python3 -B -m paper.caller_study.revision.publish
~~~

The last step creates a temporary illustrated Study.docx under .research-state/kaggle-followup/review. Export that document to output/Combined/Study.pdf with LibreOffice and review the pagination. Regenerate the journal files after editing article.md. The source for S1 remains the original study.

## Before submission

Authors need to verify the analysis, the references and the disclosures, resolve credit for the earlier draft, sign off on the byline and corresponding author, confirm rights and data access, and obtain written confirmation of a zero cost route. Preserve the distinction between observed results and planned work when updating the disclosures. A human technical review is still pending. No simultaneous submission.
