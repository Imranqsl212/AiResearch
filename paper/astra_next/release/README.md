# Author files for a local research release

This folder stays outside both review ZIPs. The named copy alone includes the [citation file](../../../CITATION.cff). The [metadata draft](deposit-draft.json) is a worksheet for the authors. There is no persistent identifier, rights declaration, public release date or automatic upload. The repository URL can point to an older revision.

For the fallback venue the [TMLR formatting proof](../tmlr/README.md) uses a separate local build from the same source. Both review ZIPs omit this directory.

## Is the paper ready to archive?

1. Have each author review the manuscript, byline, AI disclosure, contribution statement, conflicts and funding. Recheck [venue requirements](../venues/SOURCES.md), manuscript history and [track](../submission/track.md). Confirm the corresponding address in a private author record. Complete the contact section in the separate reader note at the time of submission.
2. Inspect the [rights inventory](../distribution/README.md) against the exact materials. Resolve study licensing, upstream notices, rights to measured outputs and privacy of supporting records. Where public sharing is unavailable, provide retrieval instructions and explicitly list which results cannot be checked. A rights-cleared derivative needs a new manifest.
3. Choose the author-approved revision, deposition service and access terms. Verify the named package, citation and exact file checksums. Link the paper and software using their actual, separately assigned identifiers if available. Obtain a final approval for the files, venue and distribution mode.
4. Keep the earlier revision available. The task, code fragments, data and results may identify an author even after bylines and paths are removed. If a venue solicits a blinded copy, recheck its public preprint and disclosure policies at that time.

## Build the two alternatives

From a complete, clean checkout, finish the [document build](../article/README.md) and confirm all intended research files are tracked. The next commands use the same rendering environment with Pillow and pypdf. Set `RENDER` accordingly.

~~~sh
make -f paper/astra_next/Makefile packets
make -f paper/astra_next/Makefile check-packets
python3 -I -B -S paper/astra_next/release/metadata.py --bundles
python3 -B -S -m paper.astra_next.release.check_links
~~~

`packets` regenerates `CITATION.cff` and the metadata draft, then assembles the archives and their separate reader note. Use this target only while editing the study. `check-packets` checks the derived files, compares archive bytes, extracts both to fresh temporary directories and runs independent offline checks in each. The metadata program checks byline, title, abstract, attribution, manifests, selected documents, file counts and sizes. The last command also checks local destinations across the checkout, both generated covers and the registration kit. None of these commands publishes anything. The standalone [table ZIP](../central/README.md) checks arithmetic separately.

The archives are alternatives. Each contains the software and the earlier selection materials needed for its own replay. The editorial correspondence, talk, review memos, version control metadata and third-party software installations stay outside both. The main text and online supplement can also be examined separately in `output/pdf/`. Review priorities and authors' responses belong in a separate record.

## Preserving the original bytes

A comparison with the last merged selection study reports a blank line at the end of `paper/astra_next/test_panel.py`. Its SHA-256 digest is `b7b57407a57d5d3e84a04dafeb20cb8b2701ff9b56a5bc8d22c097ed6b05117c` in the three history-panel, three repeated-history and two crossover freezes. Keep that newline when applying a patch. Automatic whitespace repair would invalidate all eight commitments.

## Working copies before the last series closes

Use a separate private output directory for an interim check. A preview includes every tracked pair of sealed trial receipts and its matching schedule. It excludes live journals. A missing partner, a changed digest or a broken local reference stops assembly. Preview verification checks designs, controls, table sources and the historical study. The complete release additionally requires a final disposition of every conditional roster and the full offline measurement replay.

~~~sh
python -B -m unittest -q paper.astra_next.release.test_pack
python -B -m paper.astra_next.release.pack --preview "$work/interim"
python -B -m paper.astra_next.release.pack --preview "$work/interim" --verify
~~~

Use the document environment. These outputs remain outside both release directories. A passing preview does not establish completeness of the final packages.

## Reader walkthrough

A fresh-context internal reader worked from an interim anonymous archive. A separate sum from the transfer ledger matched 66 cells of Table 6. We then distinguished that arithmetic from rebuilding grades and clarified the difference between the 25 required schedules and the 27 including modules.

We exercised the [Python lab instructions](../lab_edit/README.md) with an always-keep rule on 96 and 2,160 requests. A fresh 96-request control changed the two Jinja functions to assign the intermediate float to a variable named `f`. Reference-only scoring stopped as intended. The protection against collecting inside the evaluation environment also stopped a nested test. With independent directories the evaluator ran 126 new file and input pairs and two project checks. CPython 3.11.18 reproduced the resulting scores from the saved CPython 3.14.7 evaluation. This test used no model.
