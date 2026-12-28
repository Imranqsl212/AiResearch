# What can an archived JSON expectation establish?

**Retrospective analysis of the historical S9 sample and S8 HTTPX receipts.**
The [analysis plan](BODY_PLAN.md) records which results were known in advance. The tables here use no XQ6EU decisions and no prospective GitHub cases. They have no assigned confirmatory error rate.

## From a check back to its input

An equality check on a response can provide an expected string. Parsing that string and sending its value to an echo application creates a useful controlled comparison. A service may instead transform the request, enforce a schema or generate the response itself. The reconstructed argument therefore needs a separate label.

* **A** starts with a string at an output-like attribute in a test. The stored compact argument preserves object key order after JSON parsing. The order-insensitive grouping key comes from a separate encoding with sorted keys. A group is a property of that normalization, with no guarantee that a caller considers its members equivalent.
* **B** starts with a literal object or array supplied to a method with an HTTP-like name via a single qualifying `json=` keyword. A linked occurrence uses the same receiver expression or the simple assignment recognized by the frozen S9 extractor. It has a method, file and source location. Co-location alone is insufficient. The link omits many dynamic arguments and does not prove runtime binding, library choice, absence of mutation or an echo contract.
* The S8 receipts compare two versions of HTTPX (0.27.2 and 0.28.0) against an in-memory WSGI echo. Both processing orders must agree. The replay includes 504 A targets and 79 co-located B inputs. Only B inputs with a link to a particular A occurrence can serve as a check on the reconstruction at that site.

The sampling roster has 700 positions, 523 with usable archived scan facts. Across these, 177 repositories yielded 860 A sites, 597 distinct strings within repository, 213 syntactic links and eight links to qualifying literals. One of the eight lies outside the eligible A replay. Its request-body comparisons remain missing.

The original eligibility rule required at least two distinct sorted groups. Columns for links and literal arguments count occurrences. A repeated assertion or a repeat in another project need not supply a new byte string.

| Frame | Eligible repositories | Sites | Within-project targets | Linked sites | Linked literal sites | Same sorted group | Same ordered argument |
|---|---:|---:|---:|---:|---:|---:|---:|
| R, topic search | 9 | 66 | 30 | 21 | 2 | 0 | 0 |
| E, enriched for assertions | 74 | 664 | 466 | 164 | 5 | 1 | 0 |
| T, enriched for operations | 2 | 8 | 8 | 2 | 0 | 0 | 0 |
| All three, inventory only | 85 | 738 | 504 | 187 | 7 | 1 | 0 |
| Remove cross-repository file copies, reapply eligibility | 76 | 562 | 371 | 116 | 7 | 1 | 0 |

The 187 links come from 35 eligible repositories. The seven linked literals in five repositories give five project-specific B identifiers but only four distinct compact argument digests. The sole sorted match (slot 215) differs in the order-preserving representation. On all seven sites, the two B body digests differ, their decoded readbacks agree and neither B body equals the A target. A comparison against the decoded **response expected by the project** would require additional evidence. No originating project test was run in this analysis. A zero in this small subset is not a prevalence estimate, a failed test or a defect report.

## How much can one choice of encoder fit?

Score each distinct target once per project. L denotes the earlier encoder, C the later compact encoder. For each group of targets, let l and c count matches exclusive to L and C and let n count targets met by neither. The cost of choosing L is c + n. Choosing C costs l + n. The best single choice costs n + min(l,c). Targets met by both contribute zero. Grouping by project, then by reconstructed input within project, gives exact hindsight minima. No method may use them as a prediction on new input.

| Reconstructed target set | Targets | Compact | Earlier | Held-out rule | Best per project | Best per sorted group | Best per ordered group | Best per target | Arbitrary output per ordered group |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R | 30 | 14 | 15 | 5 | 3 | 1 | 1 | 1 | 0 |
| E | 466 | 199 | 248 | 82 | 70 | 18 | 18 | 16 | 4 |
| T | 8 | 5 | 4 | 1 | 1 | 1 | 1 | 1 | 0 |
| All eligible | 504 | 218 | 267 | 88 | 74 | 20 | 20 | 18 | 4 |
| Unshared and re-eligible | 371 | 183 | 186 | 60 | 45 | 20 | 20 | 18 | 4 |

Except for the last column all choices are between C and L. In the sorted-group column the same encoder is applied to each ordered input in the group. In the last column a function may emit any one string, even one neither encoder produces. Its minimum for each ordered group of k distinct targets is k − 1.

* **Opposite demands.** Of 504 targets, 200 match only L, 249 only C, 37 both and 18 neither. Opposing exclusive matches occur in 28 of 85 projects, including six with a common path. Ten projects have at least one target outside both encoders. Three have both problems, so 35 admit no single exact fit. After excluding shared files there are 19 projects with opposing matches and 26 without an exact fit out of 76.
* **Where the 74 mismatches arise.** Allowing separate choices by sorted group saves 54. Distinguishing the key order saves zero further mismatches between these two encoders. Two remain from opposing demands within an ordered group. The other 18 persist even with target-specific choice. These components are disjoint. The last column is a different decision problem.
* **A limit even with more encoders.** There are 498 sorted and 500 ordered groups. Four ordered groups each have two distinct targets. Two include an L-only and a C-only target. Slot 305 has them in different files. Slot 509 has both on `content` at lines 905 and 917 of the same file. Neither pair has a recognized method link. The two other groups each contain a target outside both candidates. These facts concern reconstructed inputs. A deterministic service could use other information, including the endpoint and caller state.
* **The held-out rule.** For each sorted group, select the lower-error encoder on all remaining groups in the project, choosing C on ties. Its 88 mismatches exceed the single hindsight fit by 14 across 12 projects. To see why the excess cannot be negative, fix the whole-project minimizer and drop one group. If the other encoder wins on the remainder, its error advantage there is nonnegative. Subtracting remainder costs from whole-project costs shows that on the dropped group it cannot beat the whole-project minimizer. Sum over groups. This is a deterministic property of this training rule. The hindsight comparator has access to the test target.
* **Weights.** The table sums target counts for diagnosis. With equal weights per eligible project across the three frames the held-out error is 21.38% and the best single hindsight fit is 14.22%. Neither pooled figure replaces the separate frame-specific comparisons. The enriched frame supplies 466 of the 504 targets. The later segment differs in selection priority. Shared files and cloned behavior remain potential sources of dependence.

## Check the evidence

[Site ledger](results/body_sites.csv) · [eligibility and links](results/body_funnel.csv) · [per-project costs](results/body_projects.csv) · [collisions](results/body_collisions.csv) · [aggregate costs](results/body_totals.csv).

Rows use roster slots, digests and coordinates. The order and byte columns are blank outside the linked replay. The stage named `order_observed` counts sites with a known comparison, including mismatches. Stages such as older and newer matches are parallel checks. The E subdivisions and unshared subset overlap the corresponding full rows.

The [generator](body_contracts.py) uses compressed scan facts and joins source and replay digests. The [second implementation](check_bodies.py) independently uses the published occurrence tables, fixture rows and raw WSGI observations, enumerates achievable outputs and recomputes the historical rule. Both rely on the same frozen extraction. Agreement does not validate that extraction against unobserved runtime behavior.

~~~sh
python3.11 -ISB paper/xq6eu_tse/test_body_contracts.py
python3.11 -ISB paper/xq6eu_tse/body_contracts.py
python3.11 -ISB paper/xq6eu_tse/check_bodies.py
~~~
