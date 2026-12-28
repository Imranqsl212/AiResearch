# Could a general preference for one revision explain the gain?

## Plan before running the examples

**SYNTHETIC DATA ONLY · 28 December 2026 UTC.** The unfiled A-KG design reports how displaying an issue changes conformance to a selected test. The PR may supply the test and the revised implementation together. Test preferences and selection frequencies are both known potential confounds. This AI-assisted design check uses invented cases outside the draft, with no access to real tasks, tests or models. It does not propose changing the primary comparison. Any use on future outcomes would have to be marked exploratory unless separately adopted before data access.

1. Hold the fractions choosing each chronological revision or returning invalid in each arm fixed at their panel averages. Apply this same mix to each repository's two verdicts. Compare this reference gain with the actual paired gain. Derive the difference as a covariance and separate the change in relative file choice from the change in invalid frequency without privileging one revision. Treat the reference as arithmetic on a finite table, never as a randomized test, deployable policy or measurement of intent.
2. Try to construct panels with the same initial and final losses, the same verdicts per file and the same counts of helpful, harmful and tied switches but different signs of the covariance. Include an example where the gain can come entirely from fewer invalid responses. Find when this distinction collapses, including constant verdict pairs, an empty panel and one repository.
3. Preserve the shared physical verdicts and all missing replies. Derive sharp marginal ranges for the paired gain, reference and difference. Check the difference directly, with attaining completions. Avoid subtracting unrelated extrema. Cover up to the full 30 repositories without interpreting prompts as independent projects. Check the arithmetic by explicit permutations and independent joint enumeration on small panels, and the primary limits against the proposed scorer. Keep all inputs synthetic and the OSF attachments unchanged.

## Same aggregate gain, different allocation

**SYNTHETIC DATA.** After the [local plan](ALIGNMENT.md#plan-before-running-the-examples) in `e811b7e1`, the following three panels gave exactly the same two arm scores, file-verdict pairs and switch summaries. The difference is where the preference for the merged file grows. P and M denote previous and merged, in display-layout order 00, 01, 10, 11. The schedule reader decodes the letters under both label assignments.

In each panel all four repositories choose **PPMM** with the issue withheld. In the first two only M passes, and with the issue shown the choices become **MPMM**. In the remaining two both files pass. Their decisions with the issue shown vary below.

| Shown on the two tied projects | Withheld loss | Shown loss | Gain | Gain from common mix | Difference |
|---|---:|---:|---:|---:|---:|
| PPPP and MMMM | 25% | 12.5% | 12.5 pp | 6.25 pp | +6.25 pp |
| MPPM and MMMM | 25% | 12.5% | 12.5 pp | 12.50 pp | 0 pp |
| MMMM and MMMM | 25% | 12.5% | 12.5 pp | 18.75 pp | −6.25 pp |

In every row two switches help, none hurt, four change file without changing the verdict, and ten positions retain the file. In the last row, the increase in M selection is 25 pp on each project where it helps and 50 pp on each where it makes no difference. Applying the overall increase of 37.5 pp to all four would gain 18.75 pp. The observed gain in the toy data falls short of that reference. The first row instead concentrates the net shift on the two projects where it helps.

## Accounting

Use all four positions per arm, **including invalids**. For each repository $i$, let $d_{ic}$ be the fraction selecting action $c$ with the issue withheld minus the fraction with it shown. Use chronological file IDs and a separate invalid action. Their loss vector is $L_i=(P_i,M_i,1)$ with binary file verdicts. Overbars denote averages over repositories, each with equal weight.

* The proposed primary gain in loss units is $G=\overline{d_i\cdot L_i}$.
* Applying the same marginal mix in both calculations to every repository gives $C=\bar d\cdot\bar L$. This means one common mix for the withheld arm and another for the shown arm.
* The difference $R=G-C$ is the sum of the empirical covariances of action shifts with their file losses, using divisor $n$. It is positive when shifts coincide with more favorable verdict differences than the common mix would deliver. It can also reflect how invalids are distributed.

Averaging the gain over every permutation of **whole** verdict pairs among the observed decision blocks gives exactly $C$, since each pair visits each block equally often. This identity makes no exchangeability claim and provides no p-value. Never split the two file verdicts or shuffle individual requests as independent observations. The reference knows chronological identities, which are withheld from the assistant. Applying the mixture would often require randomization and knowledge of version labels. A result near the reference cannot establish which cues or internal strategy produced the choices.

For symmetric bookkeeping, put $u_i=(d_{iP}-d_{iM})/2$, $z_i=d_{iI}$, $D_i=P_i-M_i$, $A_i=1-(P_i+M_i)/2$. Then

$$
G=\overline{u_iD_i}+\overline{z_iA_i},\qquad
C=\bar u\bar D+\bar z\bar A,\qquad
R=\operatorname{cov}_n(u,D)+\operatorname{cov}_n(z,A).
$$

This follows by eliminating $d_{iP}+d_{iM}=-z_i$. With valid responses throughout, $u_i$ is simply the increase in merged share and $z_i=0$. Otherwise a change from invalid to a file can change both terms. These are symmetric accounting terms, distinct from counting invalid-to-pass transitions. If all files pass, replacing four invalids with four previous-file selections gives a gain of one, all from $z_iA_i$, with zero valid switches.

If all verdict pairs are identical across repositories or all action shifts are identical, then $R=0$. The same holds for one repository. An empty panel has no estimate. For $n>0$, $|R|\le4\lfloor n^2/4\rfloor/n^2$. In fact each file contributes at most the mean absolute deviation of its binary verdict because $|d_{ic}|\le1$. With $k$ failures this deviation is $2k(n-k)/n^2$. The invalid loss is constant. Opposing verdicts on every project, about half favoring each file, with every selection moving from failure to pass attain the bound. Reversing the arms attains the lower endpoint.

## Why unknowns must stay coupled

On the existing [12 invented histories](README.md) one synthetic response rule switches from P to M in every position. The saved test evidence has three cases favoring P, three favoring M, one dual pass, one dual failure and four where P is unresolved and M passes. Hence $G$ ranges from 0 to 1/3 and $C$ has the same range. **The only possible difference is zero.** Subtracting the two ranges would incorrectly give [−1/3, 1/3]. The always-A rule has zero on all three quantities. The adoption example deliberately uses the physical labels and serves only as a diagnostic control.

For each repository fill each unknown file verdict once. Each unavailable decision can resolve to either file or invalid. Each objective has separate attaining completions. To optimize $R$ condition on the panel counts $(p,m)$ of failures for P and M. At fixed counts, a withheld choice scores one coordinate of $(nP_i-p,nM_i-m,0)$, and a shown choice subtracts it. Divide by $4n^2$ at the end. For a maximum, each unknown choice can use the best available coordinate in its arm. For a minimum negate the scores.

For each attainable pair of totals, process repositories in order. Among partial completions with the same partial counts retain just the best sum and one witness. Future choices depend only on the totals and remaining records. Impossible partial counts can be discarded. This gives an exact finite optimum by induction. For $G$ the fixed coefficients are simply $nL_i$. For $C$ they are $(p,m,n)$, so any feasible assignment of verdicts with those totals works. Intervals for the three quantities need not be attained by one assignment. No inferred completion is an observed outcome.

## Interpretation and checks

If the diagnostic is used later, report the four primary verdict cells, the two arm mixes, invalid and unknown counts, $G$, $C$ and $R$ together. With few informative tests or little variation in verdicts, there may be no empirical way to tell selective changes from a blanket tendency using this result. Even a positive difference can reflect visible formatting, test composition, previous exposure or repository difficulty. The quantity tests arithmetic compatibility with the common mix only. The contrast cannot identify test correctness, comprehension of an issue or independence of the test author.

From the repository root, using CPython 3.11.18 and no network or model.

~~~sh
python3.11 -ISB research_review/pytest_lab/alignment.py --witnesses
python3.11 -ISB research_review/pytest_lab/test_alignment.py -q
~~~

The [tests](test_alignment.py) enumerate tiny joint completions and all permutations of their verdict pairs, compare the proposed primary scorer, check each attaining completion, all 33 cuts of a four-repository reply schedule, and the bound for an entirely unknown 30-project panel. The script accepts no external data. All examples are **SYNTHETIC DATA**.
