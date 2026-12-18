# Publication files and rendering

[Journal edition](../README.md) · [Release changes](../../../CHANGELOG.md) · [Author decisions](../author/DECISION.md) · [Rights inventory](RIGHTS.md)

This is a local draft for technical and editorial review. No deposit, release tag or DOI has been made for it. The earlier public commit identifies the reused collection. Its source tree cannot reproduce subsequent changes without this edition.

## Choose the file for the job

| Need | Named | Byline omitted |
| --- | --- | --- |
| Read the paper | [Article](../output/article.pdf) | [Review article](../output/review.pdf) |
| Inspect the additional analyses | [Supplement](../output/supplement.pdf) | [Review supplement](../output/supplement-review.pdf) |
| Edit or typeset only the article | [TeX and figures](sources.zip) | [Review TeX and figures](sources-review.zip) |
| Recalculate the results without the repository | [Research archive](../output/study.zip) | [Review archive](../output/study-review.zip) |

Each source ZIP contains one TeX file in the root, three vector figures in `figures/`, the [font notice](../artwork/VERA-NOTICE.txt) and a checksum file. The reference list is inline. Neither BibTeX nor a checkout is required to typeset an extracted source. Use a working IEEEtran installation. The [bibliographic database](../text/article.bib) is also available separately. For revisions in this repository edit the section templates and regenerate the TeX and Markdown together.

Each research archive has its own README and manifest. It contains the corresponding paper, supplement, editable sources, study evidence and verification code. Both archives omit author correspondence, human review materials, future study plans, internal reviewer reports and Git history. The byline-free copies remove the authors and project link. They retain design details, version identifiers and public records that can make the work identifiable. Use the [journal guidance](../author/JOURNALS.md) to select a version.

The [local verification record](../review/verification/README.md) lists the checks run separately on each extracted copy, with a comparison to the preceding review archive. Its additional [exact interval check](../review/verification/quantiles.cjs) can be run from this checkout.

## Verify saved files

Run from the checkout root. The following commands read the local files and use the standard library of CPython 3.11. In a shell with `shasum`, the first two checks work even without Python. For an independent comparison, obtain a trusted copy of each checksum list separately.

~~~sh
(cd paper/astra_tse/output && env LC_ALL=C LANG=C shasum -a 256 -c SHA256SUMS)
(cd paper/astra_tse/release && env LC_ALL=C LANG=C shasum -a 256 -c SOURCES.sha256)
make -f paper/astra_tse/Makefile check-packets check-metadata project-checks
~~~

The [output hashes](../output/SHA256SUMS) cover both articles, both supplements, the two study packages and the letter reader. The [source hashes](SOURCES.sha256) cover both typesetting packages. Each ZIP lists the digest of every other member in its own SHA256SUMS. The [instrument](../future/README.md) has its own integrity check. These checks detect changes relative to the supplied files. They do not establish who collected a transcript.

## Optional rendering environment

Checking the scientific results does not require TeX or a virtual environment. To inspect or regenerate the PDFs use a separate installation. The reference system used CPython 3.12.14 on macOS arm64, the [pinned libraries](../requirements-render.txt), Tectonic 0.16.9 and IEEEtran 1.8b in Computer Society journal mode. The commands below assume existing installations and an absolute path in `RENDER` to the rendering interpreter. Installing the libraries or obtaining TeX dependencies may require a network. The checks themselves use local resources.

~~~sh
make -f paper/astra_tse/Makefile check-pdf RENDER="$RENDER"
~~~

This reads the page text, tables, metadata, links, bookmarks, figures and fonts. Inspect the rendered pages at final print size as well. A different toolchain can alter font metrics or pagination. The render code fixes UTC dates and requests cached resources with Tectonic's untrusted mode. The optional `--fetch` switch on the article builder permits a dependency fetch. It is absent from the verification commands.

### Compare against the exact build

The private build bundle adds [one font metric resource](TEX-EXTRA.sha256) to the [earlier 402 files](../../astra_next/article/TEX-FILES.sha256). Obtain the matching resources under their own terms. Point `RESOURCE_DIR` at a flat directory containing all 403 files and `WORK` at a new private working directory, both outside this project. A prior bundle for the broader study alone is insufficient. The first command assembles a ZIP and checks all entries. If an existing bundle is available, omit the first command. The last step rebuilds figures, both pairs of PDFs, then both TeX archives in fresh input directories and requires the saved article bytes again.

~~~sh
python3.11 -B -S -m paper.astra_tse.release.tex "$WORK/deps.zip" --resources "$RESOURCE_DIR"
python3.11 -B -S -m paper.astra_tse.release.tex "$WORK/deps.zip"
make -f paper/astra_tse/Makefile compare-pdf RENDER="$RENDER" TEXFLAGS="--bundle $WORK/deps.zip"
~~~

Choose a working path without spaces for the Make variable or pass the quoted path directly to the individual modules. The SHA-256 of the concatenated resource manifests is `4587ccc091e3e62fe37d6c0ab9c792816ca747394c0b50b16c170f1d40cdfc51`. This identifier names the resource list. ZIP container bytes can vary.

### Prepare a new revision in a separate checkout

Run `make -f paper/astra_tse/Makefile rebuild RENDER="$RENDER" TEXFLAGS="--bundle $WORK/deps.zip"` only in a writable revision intended for editing. It replaces derived records, figure files, Markdown, TeX, the PDFs, the archives and draft metadata. Keep the original transcripts unchanged. Review the patch, check that the [public-facing drafts](../author/COVER-LETTER.md) still describe the results, then repeat both clean extractions in the [reader guide](../README.md). A regenerated checksum is not an independent audit.

## Before sharing

The [dataset reader](DATASET.txt) identifies the named archive and explains its components. The [citation](../CITATION.cff) refers to the research software. The [metadata proposal](deposit-draft.json) reuses the article abstract, byline order and the named archive hash. It has no registered identifier. Complete the [author sheet](../author/CONFIRMATIONS.md) privately, verify [redistribution rights](RIGHTS.md) and recheck the portal. If a recipient requires a different package, issue a distinct manifest with explicit exclusions and repeat verification. Never upload this whole development checkout as an anonymous supplement.
