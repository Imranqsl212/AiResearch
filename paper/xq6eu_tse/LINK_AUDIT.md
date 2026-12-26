# Link audit, 26 December 2026

The [saved checks](evidence/links.jsonl) separate source reachability from bibliographic identity. [The verifier](references_check.py) reconciles all 30 cited keys and the two IEEE guidance links. For 28 works it also checked the normalized author, title, identifier and date or venue information against a new Crossref or DataCite response, using the same projection as [the bibliography builder](bibliography.py). An arXiv identifier denotes that version. Registry agreement does not verify a paper's conclusions. Twenty-seven of 32 HTTPS HEAD requests ended in HTTP 200. The remaining five were checked separately through web retrieval or indexing.

| Key | HEAD result | Additional evidence |
|---|---|---|
| berger | 503 | The [Springer book page](https://link.springer.com/book/10.1007/978-1-4757-4286-2) identified Berger and the title. Its DOI metadata also matched. |
| boot | 302, redirect rejected by HTTPS-only client | [PubMed](https://pubmed.ncbi.nlm.nih.gov/27019512/) identifies the journal article. The [author's preprint](https://arxiv.org/abs/1411.5279) supplies the methodological discussion. |
| computer_society | 403 | Search of the [Computer Society's author instructions](https://www.computer.org/publications/author-resources) located the TSE review model. Recheck before any submission. The [IEEE author guidance](https://journals.ieeeauthorcenter.ieee.org/become-an-ieee-journal-author/publishing-ethics/guidelines-and-policies/submission-and-peer-review-policies/) covers disclosure of generated material. |
| ips | timeout | Web retrieval opened the [researchers' PDF](https://www.microsoft.com/en-us/research/wp-content/uploads/2018/01/1703.03539.pdf) and the [arXiv record](https://arxiv.org/abs/1703.03539). |
| mck | timeout | Web retrieval opened the [Digital Technical Journal article](https://www.cs.tufts.edu/comp/150FP/archive/bill-mckeeman/DifferentailTesting.pdf), including its bibliographic header. |

These secondary observations are reading notes. They do not convert the five automatic results to successes. Web and HTTP clients can see different snapshots and access policies.

## Packet-wide link screen

A second check covers the two TeX sources, the welcome note, the new Markdown and the preserved Markdown records in the review packet. HTTP observations are restricted to the public addresses present at the time of the check. Fragments share the same HTTP target. See the [frozen responses](evidence/doc_links.jsonl) and [document-by-document scope counts](results/doc_links.csv). The DOI registry queries in the earlier source audit serve a different purpose.

| HEAD outcome | Web targets | Interpretation |
|---|---:|---|
| 200 | 104 | Completed transport request |
| 202 or 203 | 3 | Two accepted responses and one non-authoritative response |
| 302 | 3 | A redirect stopped by the HTTPS restriction |
| 403 | 10 | Access denied to this client |
| 405 | 1 | Method unavailable |
| 503 | 3 | Service unavailable |
| No HTTP status | 2 | Connection or transfer timed out |

Overall, 107 of 126 distinct addresses returned 2xx. Nineteen were inconclusive. The earlier papers, the new review materials and the bibliography source audit share addresses. These totals cannot be added. The 28 registry comparisons stand independently. In particular, the [open full text of Qiu et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC12864730/) was accessible even though two publisher routes returned 503. The old OpenReview link presented a browser verification page. The current draft cites the [authors' Ambig-SWE record](https://arxiv.org/abs/2502.13069v3). Its author note supplies the conference status. We make no claim of a successful direct read of that OpenReview PDF.

The previous draft also cites the earlier [Scikit Learn study](https://doi.org/10.1109/SCAM59687.2023.00030), [GitHub sampling paper](https://doi.org/10.1145/2597073.2597074) and [duplication study](https://doi.org/10.1145/3133908). Their bibliographic identities were visible in the institutional, proceedings and publisher search records. The citations remain in the earlier draft. The current article cites the expanded three-library analysis for default changes. A [Think model listing](https://ollama.com/library/olmo-3:7b-think) was indexed despite the rejected HEAD request. Exact model matching uses the separate registry and layer receipts.

[The offline check](doc_links.py) validates the packet's local links, rejects links outside the allowlist and pairs the external targets with their observations. Repeating it does not contact publishers. It cannot guarantee future access or the validity of a browser fragment. A live audit can be saved separately using `python3.11 -ISB paper/xq6eu_tse/doc_links.py --measure /tmp/new-xq6eu-links.jsonl`. Use an unused destination.
