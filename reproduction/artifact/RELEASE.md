# Choosing Python Defaults from Noisy Examples with Language Models

**Author-review edition.** The registered prediction was unsupported. Across 30 Python libraries and three equally weighted configurations, expected disagreement with explicit calls rose from 34.17% with reliability hidden to 34.92% with it stated. The registered hidden-minus-stated difference was **−0.75 percentage points** (paired project bootstrap 95% interval −1.3125 to −0.1944). Disclosure helped on 7 projects, hurt on 14 and tied on 9.

Rnj retained one third of the weight after a loader adjustment. It scored 81/120 on a direct control requiring 90/120. The original-loader effect remains unresolved. Presentation-order analyses are exploratory. The [registration DOI](https://doi.org/10.17605/OSF.IO/XQ6EU) identifies the protocol. The [source commit](https://github.com/Imranqsl212/AiResearch/tree/03adc1b70e659af8d021fbc867b15e65f39dd5f8) identifies this edition.

## Reproduce the result

Download `manuscript.pdf`, `appendix.pdf`, `XQ6EU-review.zip` and `SHA256SUMS` together into a fresh directory. The review ZIP contains the two PDFs, saved responses, analysis code and offline viewer. Use the named ZIP for the portable checks. The automatically generated GitHub source archives omit the built viewer and portable checksum inventory.

Compare the expected ZIP SHA-256 with a trusted copy before running code. The expected digest is `5f9f5915ffa0d771c11ff71c4332cf018db9bd4938e0d1fd1821972649b44c31`. Use CPython 3.11 with at least 1 GiB of available temporary space. No model, network connection or third-party Python package is required after download.

```sh
set -e
LC_ALL=C shasum -a 256 -c SHA256SUMS
unzip -q XQ6EU-review.zip
cd XQ6EU-review
LC_ALL=C shasum -a 256 -c SHA256SUMS
python3.11 -ISB paper/xq6eu_tse/recount.py --primary-only
```

On GNU systems, `sha256sum -c SHA256SUMS` also works. Expect 468 internal checks and `primary.exact_delta` of `-3/400`. To rebuild all derived tables, rerun the study software on saved records and verify the decision ledger, continue in the extracted directory.

```sh
python3.11 -ISB paper/xq6eu_tse/verify.py --portable --rebuild --original --ledger
```

Open `START_HERE.md` for the evidence map. In `paper/xq6eu_tse/output/review/Decisions.html`, inspect OLMo sequences 1686 and 1689 to trace a display change to the selected client and its outputs.
