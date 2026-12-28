# Link audit, 26–28 December 2026

The [saved checks](evidence/links.jsonl) separate source reachability from bibliographic identity. [The verifier](references_check.py) reconciles all 47 cited keys and the two IEEE guidance links. For 43 works it also checked the normalized author, title, identifier and date or venue information against a new Crossref or DataCite response, using the same projection as [the bibliography builder](bibliography.py). An arXiv DOI identifies the version series. The version number is a separate field. Registry agreement does not verify a paper's conclusions. Forty-three of 49 HTTPS HEAD requests ended in HTTP 200. The remaining six were checked separately through web retrieval or indexing.

| Key | HEAD result | Additional evidence |
|---|---|---|
| berger | 503 | The [Springer book page](https://link.springer.com/book/10.1007/978-1-4757-4286-2) identified Berger and the title. Its DOI metadata also matched. |
| boot | 302, redirect rejected by HTTPS-only client | [PubMed](https://pubmed.ncbi.nlm.nih.gov/27019512/) identifies the journal article. The [author's preprint](https://arxiv.org/abs/1411.5279) supplies the methodological discussion. |
| computer_society | 403 | Search of the [Computer Society's author instructions](https://www.computer.org/publications/author-resources) located the TSE review model. Recheck before any submission. The [IEEE author guidance](https://journals.ieeeauthorcenter.ieee.org/become-an-ieee-journal-author/publishing-ethics/guidelines-and-policies/submission-and-peer-review-policies/) covers disclosure of generated material. |
| howard | 302, HTTPS-only stop | Crossref metadata matched. Full publisher text via this route remains unverified. |
| ips | timeout | Web retrieval opened the [researchers' PDF](https://www.microsoft.com/en-us/research/wp-content/uploads/2018/01/1703.03539.pdf) and the [arXiv record](https://arxiv.org/abs/1703.03539). |
| mck | timeout | Web retrieval opened the [Digital Technical Journal article](https://www.cs.tufts.edu/comp/150FP/archive/bill-mckeeman/DifferentailTesting.pdf), including its bibliographic header. |

These secondary observations are reading notes. They do not convert the six automatic results to successes. Web and HTTP clients can see different snapshots and access policies.

## Packet-wide link screen

A second check covers the two TeX sources, the welcome note, the new Markdown and the preserved Markdown records in the review packet. HTTP observations are restricted to the public addresses present at the time of the check. Fragments share the same HTTP target. See the [frozen responses](evidence/doc_links.jsonl) and [document-by-document scope counts](results/doc_links.csv). The DOI registry queries in the earlier source audit serve a different purpose.

| HEAD outcome | Web targets | Interpretation |
|---|---:|---|
| 200 | 135 | Completed transport request |
| 202 or 203 | 4 | Three accepted responses and one non-authoritative response |
| 302 | 4 | A redirect stopped by the HTTPS restriction |
| 403 | 16 | Access denied to this client |
| 405 | 1 | Method unavailable |
| 503 | 3 | Service unavailable |
| No HTTP status | 2 | Connection or transfer timed out |

The table above includes all 165 addresses. Among the first 150 distinct addresses, 127 returned 2xx and 23 were inconclusive. The earlier papers, the new review materials and the bibliography source audit share addresses. These totals cannot be added. The 38 registry comparisons available at that stage stand independently. In particular, the [open full text of Qiu et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12864730/) was accessible even though two publisher routes returned 503. The old OpenReview link presented a browser verification page. The current draft cites the [authors' Ambig-SWE record](https://arxiv.org/abs/2502.13069v3). Its author note supplies the conference status. We make no claim of a successful direct read of that OpenReview PDF.

An additional search on noisy program synthesis and misleading premises added three works to both checks. We appended the six new URLs in chronological order, retaining every earlier observation. The three primary sources and the two arXiv DOI redirects returned 200. The ACM DOI redirect returned 403, although the conference paper was accessible from the authors’ site and its Crossref fields matched. The comparison table identifies the exact versions. A three-link check of the older byline returned 200 for both author-hosted sources and 403 for the TU Delft page. The latter comparison relies on the indexed bibliographic text.

The previous draft also cites the earlier [Scikit Learn study](https://doi.org/10.1109/SCAM59687.2023.00030), [GitHub sampling paper](https://doi.org/10.1145/2597073.2597074) and [duplication study](https://doi.org/10.1145/3133908). Their bibliographic identities were visible in the institutional, proceedings and publisher search records. The citations remain in the earlier draft. The current article cites the expanded three-library analysis for default changes. A [Think model listing](https://ollama.com/library/olmo-3:7b-think) was indexed despite the rejected HEAD request. Exact model matching uses the separate registry and layer receipts.

The preceding extension retained the first 135 observations and added 15 distinct targets from the new primary citations and case notes. Thirteen returned 200. A DOI redirect stopped at an insecure destination and another request returned 403. The source and packet screens have different scopes.

## Checking the printed bibliography independently

[registry.py](registry.py) reads the final single-line BibTeX fields without importing the bibliography generator. Its [46 saved records](evidence/registry.jsonl) retain selected fields from separate HTTP responses. The [results](results/registry.csv) contain record locators and normalized receipt digests. The initial 43 identifiers each resolve to the expected work, including the registration. Titles and author sequences agree. For Crossref entries the check includes issue year, journal or proceedings name, volume, issue and page range or article number where supplied. The book's edition was checked separately. Five conference citations give a preprint DOI, including the acceptance record below. Their DataCite metadata identify the archive record. The proceedings venue and year have separate sources. Four works use primary URLs without a DOI assertion. A hash of a live response cannot authenticate an unretained byte stream.

The other three records concern the earlier article. A check of the DOI, title, year and printed surnames found a byline discrepancy for reference 38. The [2014 manuscript](https://gousios.org/pub/promises-perils-github.pdf), [author's BibTeX](https://gousios.org/bibliography/KGBSGD14.html) and Crossref give **Kalliamvakou, Gousios, Blincoe, Singer, German, Damian**. The [TU Delft record](https://research.tudelft.nl/en/publications/the-promises-and-perils-of-mining-github/) in the search index and the earlier AiResearch draft instead give Kalliamvakou, Singer, Gousios, German, Blincoe, Damian. Use the first sequence if citing the conference paper again. The earlier version remains frozen. This work is absent from the new article's bibliography. For the abbreviated duplicate-code citation we checked only the six printed surnames. For the Scikit Learn paper we checked all five family names.

[The offline check](doc_links.py) validates the packet's local links, rejects links outside the allowlist and pairs the external targets with their observations. Repeating it does not contact publishers. It cannot guarantee future access or the validity of a browser fragment. A live audit can be saved separately using `python3.11 -ISB paper/xq6eu_tse/doc_links.py --measure /tmp/new-xq6eu-links.jsonl`. Use an unused destination.

## Bounded follow-up on 27 December

Six of the original 21 inconclusive targets had a timeout, a 405 or a 503. A [separate HTTPS check](link_followup.py) requested bytes 0–8191 from these six addresses. A server could return a full body up to the 2 MiB transfer cap. We recorded [transport metadata and the format of the prefix](evidence/doc_get.jsonl) without retaining bodies. The 15 additional targets checked on 27 December added one denial and one HTTPS stop. No denial or insecure redirect was retried.

The Ollama listing returned HTML with status 200. The Microsoft Research paper returned 8,192 bytes beginning with a PDF signature and status 206. Tufts timed out again. The two Nature routes and the Springer page returned 503. Across the two transport checks, 129 of the first 150 addresses had a 2xx response at least once. Twenty-one from that initial set remained unresolved by those checks. A matching prefix cannot verify the identity or completeness of a document. For bibliographic evidence use the work-specific comparisons above. Running `python3.11 -ISB paper/xq6eu_tse/link_followup.py` checks the fixed scope and the stored observations offline.

## Reader and presentation literature

Four further citations were added on 27 December. The recorded HEADs on all four direct source links returned 200. The packet reuses these four observations. A separate check on the four DOI links ended in 202 for Maton et al., 200 for Liu et al. and 403 for both Staats et al. and Yin et al. The two denials remain unresolved at the DOI redirect destinations. The institutional record, authors' manuscripts and registry metadata remain separate evidence. The PNAS Nexus article is cited using its journal DOI with an author manuscript URL.

At the preceding checkpoint, across 158 distinct packet addresses, 133 returned 2xx in the HEAD check and 135 did so in at least one transport check. There were 23 unresolved addresses after the limited follow-up. A redirect denial does not contradict a successful lookup at the metadata registry.

The first 27 Crossref entries in the article were checked again for a separate subtitle field. Only the ICSE article by Staats, Whalen and Heimdahl supplied one. Its title in the bibliography now includes both parts. The [projected fields](evidence/subtitles.jsonl) retain timestamps and response digests. The [independent check](registry.py) reconciles them with the earlier title fields and verifies the printed BibTeX. No historical receipt was rewritten.

## Selective prediction and referral

The journal record for Franc, Prusa and Voracek, the ICML proceedings for Jeong, Kim and Park, and the author version of Rathnasuriya and Yang each returned 200. The latter paper gives the ICSE NIER track and DOI in its manuscript. The DOI redirect to ACM returned 403. The separate Crossref record verified the two authors, full title, proceedings, year and pages 231–235. Its title check includes an empty subtitle. This brings the current Crossref title count to 28. All earlier receipt lines remain intact.

At this stage, of 162 distinct packet addresses, 136 returned 2xx to HEAD. An additional two had affirmative limited retrievals in the earlier follow-up. The remaining 24 were unresolved by those transport checks. No statistical or content claim rests on an HTTP status.

## Subsequent publication checks on 28 December

He et al.'s [EMNLP paper](https://aclanthology.org/2026.emnlp-main.157/) appears on pages 3613–3637. The [issued DOI](https://doi.org/10.18653/2026.emnlp-main.157) replaces the preprint DOI in BibTeX. The [additional Crossref response](evidence/conferences.jsonl) supplies the issued title, year, page range, venue and author order. The initial DOI panel still checks the archive identity. It covers 43 works with identifiers. The extra Crossref record is a second identifier for one of those works.

The [NeurIPS program](https://neurips.cc/virtual/2026/poster/139459) lists the LibEvoBench poster and the [authors](https://arxiv.org/abs/2606.25402v2) report acceptance in the Evaluations and Datasets Track. The second record in the additional file retains only the relevant fields of the program's structured metadata. Its timestamp is the end of local receipt. The program shortens the last author's name to Arie v Deursen. We kept Arie van Deursen from the author manuscript and DataCite. The citation gives acceptance and a preprint identifier. We assert no proceedings DOI, volume or pages for that paper.

The first 162 URL receipts remain byte-identical. All three additional addresses returned 200. Across 165 addresses, 139 returned 2xx to HEAD, 141 had an affirmative transport observation after follow-up and 24 remained inconclusive. The [regression checks](test_registry.py) also distinguish later metadata from the unchanged archive records.
