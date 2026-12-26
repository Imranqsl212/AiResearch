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
