# XQ6EU review artifact

**Local release candidate.** The [release notes](RELEASE.md) double as the instructions for a researcher receiving the files. The [three asset digests](SHA256SUMS) identify the author-review edition at [03adc1b7](https://github.com/Imranqsl212/AiResearch/commit/03adc1b70e659af8d021fbc867b15e65f39dd5f8). The packaging helper here was added later. There is no new dataset or registration.

## Rebuild locally

Run this from the repository root with CPython 3.11, Git, the pinned commit available locally and 2 GiB free.

```sh
python3.11 -ISB reproduction/artifact/stage.py --rebuild
```

This exports the recorded [checksum inventory](../../paper/xq6eu_tse/SHA256SUMS) and its 465 inputs from Git. It regenerates the ZIP in a temporary directory, compares both PDFs with the archived copies and verifies the exact asset hashes. The four files in `reproduction/artifact/dist/` stay outside Git. Repeating the command checks an existing folder without replacing it. An unexpected file or change stops the check. Omitting `--rebuild` allows reuse of a matching local reviewer ZIP. No command in this step contacts a model or uploads data.

## Independent check

Give the researcher the four assets and [instructions](RELEASE.md). Invite them to run the commands on a separate machine and record the following in their own words.

- Date, operating system, CPython version, asset digest and any local edits.
- Exact commands, exit status, first discrepancy if any, and the full primary JSON.
- One manually traced inference answer from original prompt through file choice to eight comparisons. State the project, profile, sequence and condition, and explain how you distinguished the inference task from a direct control.
- Which findings were reproduced, which were disputed, and which remain untested.

Automated checks here establish local reproducibility only. A human report requires a real independent run. A new experiment would be a different undertaking.

## Maintainer only

**Do not upload without explicit approval.** First resolve [authorship, redistribution rights, attribution and privacy](../../paper/xq6eu_tse/AUTHOR_REVIEW.md), review the release notes, verify that the proposed tag is unused, and confirm the target commit. The following optional step writes a draft on GitHub. Publication requires a separate decision.

```sh
python3.11 -ISB reproduction/artifact/stage.py --rebuild &&
gh release create xq6eu-review-v1 --repo Imranqsl212/AiResearch \
  --target 03adc1b70e659af8d021fbc867b15e65f39dd5f8 --draft --prerelease \
  --title "XQ6EU | Author-review artifact v1" \
  --notes-file reproduction/artifact/RELEASE.md \
  reproduction/artifact/dist/manuscript.pdf reproduction/artifact/dist/appendix.pdf \
  reproduction/artifact/dist/XQ6EU-review.zip reproduction/artifact/dist/SHA256SUMS
```
