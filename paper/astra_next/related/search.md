# Search record and citation decisions

15 December 2026 · [Behavioral comparisons](README.md) · [Combinatorial design](design.md) · [Bibliography](sources.bib)

This was a targeted search for precedents, negative findings and alternative explanations. We began with the prior Astra manuscript and its 13 December review. We searched both the public web and a full-text arXiv index, then consulted primary papers, proceedings and author versions. Index summaries and citation lists were leads only. We favored designs that could invalidate a proposed distinction even when authors used different terminology. A paper with several versions counts once.

## Tested queries

The following are literal examples. The arXiv lines identify searches of paper titles, abstracts and full text. Additional searches used paper titles, arXiv identifiers and publication venues.

### Combinatorial design

* Web `"Steiner quadruple system" "10" 2-(10,4,2) halving blocks quadruple 15 15 halves 2 design`
* Web `"intersection matrices" Wilson eigenvalues subsets intersection exactly s nonsingular rank t design arxiv direct formula`
* Web `"strength four" "Steiner quadruple" covering arrays complements set system order 10 combinatorial testing`
* Web `"Steiner quadruple system" "junta" testing software shortcut positions Boolean functions design majority`

### Observation budget

* Web `randomized query complexity symmetric partial boolean functions two Hamming weights distinguisher majority hypergeometric arxiv`
* Web `optimal decision trees classification fixed maximum depth dynamic programming MurTree misclassifications JMLR recurrence subsets`
* Web `"Junta distance approximation with sub-exponential queries" site:arxiv.org OR site:dl.acm.org`
* Web `testing juntas property testing k-junta decision tree adaptive fixed query site:arxiv.org distribution free k junta`

### Option order and coverage

* Web `"combinatorial testing" language models prompt permutations covering arrays multiple choice software short-cut dependence inputs interactions position bias`

### Selection and advice

* arXiv `process of selecting examples biased sample evidence data likelihood pragmatic inductive inference teaching inference modeling sampling examples intentional AI language models social Bayesian selection`
* arXiv `program selection using observed execution results program outputs inputs test output examples bias adversarial demonstrations selecting code candidate verify misled`
* Web `"LLMs" source reliability "track records" evidence historical accuracy decision benchmark previous predictions bias`
* arXiv `LLMs whether to trust historical reliability reports calibrated following advice evidence history conflicting claims`
* arXiv `historical information choosing whether to act advice posterior recommendations bounded answer LLM history signal same evidence binary statistical decisions`

### Raw labels and counts

* arXiv `Bayesian reasoning LLMs observed sequences of binary outcomes versus aggregate frequencies summary statistics counts representation natural frequencies`

### Choice, output and scoring

* arXiv `distinguishing correct programs binary classification vs generation maintaining HumanEval classify fixed buggy versions classification generative edits NoFunEval code reasoning same code language models`
* arXiv `code editing acceptance syntactically valid JSON vs markdown fenced output format programming experiments full repair generated code evaluation HumanEval language models JSON format restrictions`
* Web `site:aclanthology.org strict JSON constrained decoding reduces accuracy of language models reasoning prompt format Markdown natural benchmark`
* Web `site:aclanthology.org "code editing" "edit format" models performance diff edit full file rewrite patches`

### Protection and repair

* Web `"Jindae Kim" "PRESERVE" "REVISE" code generation execution judgement sites 2026 repair preserve pass LLM prompt`
* arXiv `coded program repair history execution evidence wrong and correct starts binary choices instruction benchmark stale feedback regressions`
* arXiv `LLMs self correct correct code preservation paired correct buggy programs HumanEval repair abstain keep already correct programs`
* Web `site:arxiv.org LLM repair correct versions start overcorrection correct functions code regression bias over-editing code errors clean paired benchmark tests`

## Evidence and version checks

* **Incidence and query models.** The publication year on [Brier and Bryant's issue cover](https://bica.the-ica.org/Volumes/91/Reprints/BICA2020-20-Reprint.pdf) is 2021 despite the file name. The spectrum is taken from [Ghareghani et al. v4](https://arxiv.org/pdf/0902.4367v4#page=11), with journal metadata from [Wiley](https://onlinelibrary.wiley.com/doi/10.1002/jcd.21308). The [STOC paper](https://www.cs.columbia.edu/~rocco/Public/stoc18.pdf) lists Liu first. [The arXiv record](https://arxiv.org/abs/1802.04859v1) lists Chen first. Use the STOC ordering and DOI together. The [IWCT program](https://conf.researchr.org/details/icst-2025/iwct-2025/6/Evaluating-Large-Language-Model-Robustness-Using-Combinatorial-Testing) confirms the presentation. [DBLP](https://dblp.dagstuhl.de/rec/conf/icst/ChandrasekaranP25.html) supplied its pages and DOI. We used the authors' manuscript for the method.
* **Choice versus editing.** [COLM's 2024 abstract](https://proceedings.colm.cc/paper_files/paper/2024/hash/c85107521f0565bf3d6bb6bb14a9eec8-Abstract-Conference.html) mentions 22 models. [NoFunEval v3](https://arxiv.org/html/2401.15963v3) mentions 27. The reported 81% and 20.7% are from v3 §4.4. The indexed [OpenReview text, p. 6](https://openreview.net/pdf/4fa7ef5531a46ca3ebccddd344e74341a9f3f881.pdf#page=6) also specifies both orderings. Direct PDF access encountered a browser check. Treat the versions as one study.
* **Updated records.** Use the [COLM 2026 FixedBench paper](https://proceedings.colm.cc/paper_files/paper/2026/file/b328c5bd9ff8e3a5e1be74baf4a7a456-Paper-Conference.pdf#page=6) for the functional regression result and [conference record](https://proceedings.colm.cc/paper_files/paper/2026/hash/b328c5bd9ff8e3a5e1be74baf4a7a456-Abstract-Conference.html) for author names. The [EMNLP 2026 Pournemat paper](https://aclanthology.org/2026.emnlp-main.37/) has a longer author list and different section numbering from [the earlier manuscript](https://arxiv.org/abs/2509.10739v2). The bibliography follows ACL Anthology, including the DOI spelling. The direct DOI redirect was inaccessible. For ExPairT-LLM we used [v3](https://arxiv.org/html/2511.10855v3), the [indexed AAAI paper](https://ojs.aaai.org/index.php/AAAI/article/download/40755/44716#page=1) and [institutional publication metadata](https://cris.iucc.ac.il/en/publications/expairt-llm-exact-learning-for-llm-code-selection-by-pairwise-que/). The journal landing page denied direct access.
* **Execution evidence.** The earlier local pilot discussion pointed to Kim and Gao. [Gao v3](https://arxiv.org/abs/2607.24604v3) is listed on the [AgenticDev program](https://conf.researchr.org/home/ase-2026/agenticdev-2026) as paper 114. We cite the author version. [Farrag §2](https://arxiv.org/html/2611.39209v1) led to [Zhan et al.](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ESEM.2026.21) and the [second Kim article](https://www.mdpi.com/2673-2688/7/10/416). Their different prompts and reused benchmark families preclude pooling effect sizes. The [migration study's December v3](https://arxiv.org/abs/2611.08269v3) adds two free-form replications to the earlier work. Preserve the authors' distinction between confirmatory tests and descriptive comparisons.
* **Selection effects.** [Barnett et al.](https://pubmed.ncbi.nlm.nih.gov/36439072/) give the published record for the human experiment. Figure numbering refers to [their v3 manuscript](https://arxiv.org/pdf/2112.03799v3#page=10). The [Pu et al. record](https://proceedings.mlr.press/v235/pu24c.html) is used at abstract level. Pu and Zhang are retained from the prior review because example selection and source swapping directly challenge the new claim.
* **Status.** Entries labeled preprint use the specific versions linked in the evidence tables. That label describes the evidence inspected. It is not a claim of nonpublication. Official indexed text was available for the [TSE scope](https://www.computer.org/digital-library/journals/ts/cfp-ieee-transactions-on-software-engineering) despite a failed direct open. The [TMLR criteria](https://www.jmlr.org/tmlr/editorial-policies.html) were readable directly.

The combined search for SQS(10), juntas and model shortcuts mostly returned unrelated material. Searching the components separately exposed stronger prior results, particularly the exact two-family partition and the standard intersection spectrum. Terminology, ranking, inaccessible pages, indexing delays and the absence of a complete citation graph all limit recall. No exhaustive review or priority finding follows.

**Finite missing cells.** On 15 December 2026 we searched for identification bounds for binary responses and missing outcomes. The indexed [publisher abstract and metadata for Manski (2005)](https://www.sciencedirect.com/science/article/pii/S0888613X04001124) support the general idea of combining recorded data with the full set of possible missing responses, then evaluating restrictions. Direct article access was unavailable. The [paired binary construction for V2](../anchors/README.md), exact disagreement-cost formula, endpoint examples and code checks are our derivations. No theorem about this specific experiment is attributed to that source.
