# Making and checking the paper

[Article](study.md) · [Editable LaTeX](study.tex) · [Blind text](blind.md) · [Blind LaTeX](blind.tex) · [Bibliography](article.bib) · [Semantic table and figure map](index.json) · [Claim register](../claims/README.md)

The two Markdown and two LaTeX exports share [opening paragraphs](opening.md.in), [remaining sections](source.md.in), [typed table cells and captions](values.py) and five bibliographies. Use these inputs to make revisions. The byline uses the order and spellings in the project's citation record. A blinded package omits the named exports and byline. Use `--blind-only` with compose and build there.

The reference list draws on the [earlier study](../../astra/related/sources.bib), [current comparison](../related/sources.bib), [test generation literature](../test_sources/README.md), [release evidence](../usage_evidence/README.md) and [released defaults](../release_calls/SOURCES.md).

### Reproduce table cells without TeX

From the checkout or private review root with Python 3.11 or later, verify the delivery table directly from responses and saved execution receipts. Then check the anonymous exports. Both commands leave the archive intact.

~~~sh
python3 -I -B -S paper/astra_next/table_check/verify.py
python3 -B -S -m paper.astra_next.article.compose --blind-only
~~~

The second command uses saved numerical products. Omit `--blind-only` in the named edition to check both versions. In a working checkout add `--write` to the second command to regenerate text outputs. Their separate receipt replays validate those products. The composition check fails if a reference is missing or unused, or a generated Markdown, LaTeX, bibliography or table record differs.

### Typesetting

The reference render used Python 3.12, the pinned packages in the earlier [requirements](../../astra/requirements.txt), ReportLab for vector figures, Tectonic 0.16.9, IEEEtran 1.8b in Computer Society journal mode and a fixed creation epoch. This is a working draft. Check the publisher's current template and rules before submission. Distribution of the embedded chart font is subject to the [Vera notice](VERA-NOTICE.txt).

~~~sh
python -B -m paper.astra_next.article.figures --check
python -B -m paper.astra_next.article.build --blind-only
~~~

The second command validates the blind PDF without invoking TeX. Omit `--blind-only` in the named edition to check both PDFs. It checks the PDF byline, embedded fonts, external reference links and the actual table cells extracted from each page. The [chart check](vector.py) compares each displayed vector program byte for byte with the corresponding artwork and requires it to appear once, unclipped at the expected width, on its caption page. Figure type must be at least eight points at the rendered scale. Run figures with --check to regenerate the PDFs and PNGs privately and compare their bytes. This check requires the reference rendering environment. It does not replace visual inspection. Add `--write` to rebuild in the [output folder](../output/pdf/). Add `--compare` instead for an exact-byte rebuild check in a matching environment. Builds request cached resources only. Initial acquisition, when needed, separately opts into Tectonic's public resources with `--fetch --write`. A different TeX distribution can change pagination.

An offline option uses the exact [402 cached resources](TEX-FILES.sha256). The named bundle ID was 6ffe055852f8faf66c0acbe1a7fb27f87b869a90bad1204f3bf4d9683f597c7c. Obtain the files separately. Set RESOURCE_DIR to the populated flat directory within the Tectonic data cache and WORK to a new private working directory. No fonts or TeX distribution are supplied as a cache.

~~~sh
python -B -S -m paper.astra_next.article.bundle "$RESOURCE_DIR" "$WORK/deps.zip"
python -B -m paper.astra_next.article.build --bundle "$WORK/deps.zip" --compare --blind-only
~~~

For visual inspection, rasterize with Poppler. Check the actual size, equation spacing, page breaks, captions and figure contrast. The data audit cannot detect every visual issue.

~~~sh
pdftoppm -scale-to 1460 -png paper/astra_next/output/pdf/blind.pdf "$WORK/page"
pdftoppm -scale-to 900 -gray -png paper/astra_next/output/pdf/blind.pdf "$WORK/small"
~~~
