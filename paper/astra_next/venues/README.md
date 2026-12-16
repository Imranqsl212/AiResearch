# Journal choice for the study of code selection and editing

16 December 2026 · [Policy checks and sources](SOURCES.md)

**Primary — IEEE Transactions on Software Engineering (TSE).** When does the process that selected a truthful execution result justify changing working code? TSE readers can use the comparison between choosing an implementation and editing a function to assess what a coding benchmark measures. Report fixes and regressions separately. Limit inference to the ten Python functions, verified revisions, locally run open-weight models and histories studied. Repeated histories add observations within a function.

**Fallback — Transactions on Machine Learning Research (TMLR).** This replaces the earlier recommendation of TOSEM. TOSEM covers empirical software studies and encourages artifacts. Coverage for the authors under its open access plan is unknown. TMLR welcomes empirical studies of model behavior and evaluation methods, charges authors no fees and publishes its review rules. If TSE review ends without acceptance or the authors decide against submitting there, first check [originality, public review and licensing](SOURCES.md#tmlr). Never submit concurrently.

## Seven venues

The comparison uses the study design only. The last column gives editorial judgments based on selected published papers.

| Venue | Submission implications | Related work and fit |
|---|---|---|
| [IEEE TSE](SOURCES.md#ieee-tse-and-tdsc) | Named manuscript, separate supplements. No fixed regular-paper cap. Aim for at most 12 final pages. Journal-first requires a 200-word novelty statement. | [Yu et al.](https://xing-hu.github.io/assets/papers/tse24fire.pdf) test code self-verification. [Della Porta et al.](https://www.computer.org/csdl/journal/ts/2026/11/11640876/2iECBwgzvuo) relate prompt properties to code quality. Hold visible code and output fixed when attributing a decision change to history. |
| [ACM TOSEM](SOURCES.md#acm-tosem-and-tops) | ACM template and CCS terms. Declare prior versions and changes. Check funding coverage and review anonymity. | [Zemín et al.](https://nmaguirre.github.io/assets/pdf/tosem2025.pdf) check test-accepted repairs against specifications. Show what source selection adds beyond test inadequacy. |
| [TMLR](SOURCES.md#tmlr) | Double blind, TMLR LaTeX, justified length, public review after screening. | [Mozannar et al.](https://openreview.net/pdf?id=hGaWq5Buj7) compare benchmarks with programmer performance. Ask whether a model’s choices predict the behavior of its edited code. Human productivity remains unmeasured. |
| [JMLR](SOURCES.md#jmlr) | JMLR LaTeX and cover letter. Scope excludes domain applications alone. | [PromptBench](https://www.jmlr.org/papers/v25/24-0023.html) offers a general evaluation toolkit. A convincing case would require a broadly validated ML method. |
| [IEEE TDSC](SOURCES.md#ieee-tse-and-tdsc) | 12 pages in two columns, up to 18 on submission with excess charges after layout. Dependability or security must be central. | [Kharma et al.](https://doi.org/10.1109/TDSC.2026.3672745) assess quality and security across languages. A dependability claim would need independent system failure and cost measurements. |
| [ACM TOPS](SOURCES.md#acm-tosem-and-tops) | ACM template, 35 pages total. Declare related submissions and rejections. Show practical relevance to security or privacy. | [Mastroeni and Pasqua](https://michelepasqua.github.io/publications/pdfs/TOPS26.pdf) verify confidentiality properties. This thematic comparison highlights the missing privacy outcome. |
| [Nature Machine Intelligence](SOURCES.md#nature-machine-intelligence) | Flexible first submission. Article limits include 3,500 main-text words and six displays. | [Kumaran et al.](https://www.nature.com/articles/s42256-026-01293-x) intervene on confidence to study abstention. Choice patterns alone leave internal mechanisms unresolved. |

## What would strengthen the claim

For TSE, pair choices and edits on the same cases, account for invalid edits, report uncertainty across functions and compare against simple rules and histories from unrelated sources. A mismatch between choice and editing would identify a limitation of the benchmark. Before claiming practical benefit, test a prespecified decision rule on independent projects with genuine requirements and measure regressions alongside fixes and clarification costs.

For a broader ML claim, test whether the same predictions hold across new model families and a second task domain. For a mechanistic claim, independently manipulate the proposed signal while holding plausible alternatives constant.
