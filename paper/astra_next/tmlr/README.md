# Alternative typesetting for TMLR

[Local proof](draft.pdf) · [Measured layout](checks.json) · [Journal choice](../venues/README.md) · [Editorial checklist](../venues/SOURCES.md#tmlr)

This is an alternative layout of the [anonymous paper](../article/blind.md). No submission has been made. The saved PDF uses the template's preprint option with a generic byline and a local proof notice. The default review template adds a submission header. We compile it in scratch space only to test the layout. Neither version is part of the primary review ZIPs.

The builder reads the same two manuscript fragments, captions, table records and references. It checks the canonical LaTeX first, changes the layout and citation commands, and lets the journal's own BibTeX style set author names and disambiguate years. The AI disclosure has its own heading. There are no acknowledgments or funding claims. The four vector plots use the same data and labels. Wide plots need slightly larger source type to keep the final labels at least 8 bp at the narrower width.

## Reproduce from the author checkout

Use the [render environment](../article/README.md#typesetting) and Tectonic 0.16.9. The [author guide](https://www.jmlr.org/tmlr/author-guide.html) links to the [official template](https://github.com/JmlrOrg/tmlr-style-file/tree/7bf90efe3a0debbba703c05c43f3ff7e4d4a2992) checked on 16 December 2026. Obtain the unmodified `tmlr.sty` and `tmlr.bst` from that revision separately. Set `STYLE` to their directory. [compose.py](compose.py) verifies both SHA-256 digests before typesetting. No template files or TeX resource caches are distributed here.

Set `RESOURCE_DIR` to the local cache for the exact [primary resources](../article/TEX-FILES.sha256) plus [63 additional resources](EXTRA.sha256). Set `WORK` to a local directory outside the release. The following commands use no network. Use a fresh path for the ZIP and a fresh directory for the generated sources. To check without keeping the review-mode PDF, omit `--work`.

~~~sh
python -B -S -m paper.astra_next.tmlr.bundle "$RESOURCE_DIR" "$WORK/local-resources.zip"
python -B -m paper.astra_next.tmlr.build "$STYLE" --bundle "$WORK/local-resources.zip" --work "$WORK/proof"
python -B -m paper.astra_next.tmlr.build "$STYLE" --bundle "$WORK/local-resources.zip"
~~~

To warm a missing cache online, replace `--bundle "$WORK/local-resources.zip"` with `--fetch`. Tectonic may download public dependencies. After a manuscript revision, use `--write` once, then rerun without it. Both fresh builds must reproduce the saved proof and the hashes of both modes. Every output must carry all table cells in order on their respective pages, the captioned original figure labels, embedded fonts, the disclosure and the same destination per reference as the primary paper.

## Before considering this venue

Obtain author clearance, verify the current template, assess overlap with archival work, check rights and review the implications of public review. A searchable earlier study can still identify the team. Inspect the final supplemental archive against the journal's size limit and recheck every link and embedded file. This proof addresses formatting only.
