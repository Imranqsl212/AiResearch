# Rebuild the technical supplement

[PDF](../output/pdf/supplement.pdf) · [Text edition and source links](notes.md) · [Machine-readable tables](pages.json) · [Companion paper](../article/blind.md)

Each page has a stable identifier. Its title, prose, identities, source references and table cells come from the same record in the Markdown and PDF editions. The contents links and running footers provide navigation. Page numbers can change when a new section is added. Most table data come from the separate analytical products. Expository worked examples are identified in the text.

Run these commands from the checkout or review root. The first two use only the Python standard library.

~~~sh
python3 -B -S -m paper.astra_next.supplement.compose
python3 -B -S -m unittest paper.astra_next.supplement.test_supplement paper.astra_next.supplement.test_diagnostics paper.astra_next.supplement.test_adapters
python -B -m paper.astra_next.supplement.render --details
~~~

The last command uses the same [rendering environment](../article/README.md) as the figures. It recomposes all pages in memory and compares the PDF bytes. The rendering check verifies character coverage, bounds, the text of each page, navigation destinations, embedded fonts and absence of an author or attachments. The Vera font [notice](../article/VERA-NOTICE.txt) applies. Visual inspection is still needed. Add --write separately to compose and render when intentionally updating both exports. Rebuilding PDFs at the study Makefile also rebuilds these pages.

A full replay must verify the source analyses separately. For the historical stopping section the short coded trace is included. The additional comparison against original archival metadata needs the full historical checkout. No live model or compiled code is executed by the supplement generator.
