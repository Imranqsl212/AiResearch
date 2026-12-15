# Prior results on the smallest hard distributions

15 December 2026 · [Bibliography](sources.bib) · [Earlier design comparisons](../related/design.md)

How few ten-bit strings of weight four or six can force the largest possible classification error? **Support counts distinct strings of positive probability.** Earlier results cover optimal stopping on uniform strings, the rank calculations and a classification used at support 210. I found no source deriving the balanced adaptive minimum of 308 at five reads, the unique hardest distribution at six reads, or uniqueness at four mean reads in this model.

## What is already known at a fixed depth?

Encode a low string by its four ones and a high string by its four zeros. Call this set $B$. The two strings for $B$ are its orientations.

**One and two reads.** The [one-read condition](../first_two/README.md) makes every position occur in $B$ with probability $2/5$. At two reads this holds separately in each class. For equally likely histories the incidence problem is exactly a tactical configuration. [Grafström and Prentius, v2 (2026), Proposition 1, p. 5 and Lemma 1, p. 8](https://arxiv.org/pdf/2603.24439v2#page=5) give the divisibility bound $10/\gcd(10,4)=5$. Using $11000$ in their cyclic construction gives the five unions of adjacent pairs after relabeling.

That bound counts columns with multiplicity. The local weighted example has four distinct blocks with multiplicities $2,1,1,1$. [Pea, Qualité and Tillé (2007), reprint, Definition 2.1, p. 31 and Lemma 2.1, p. 34](https://libra.unine.ch/server/api/core/bitstreams/92228e6a-31c1-417a-9e21-14c347b90487/content#page=31) use “minimum support” for inclusion minimality. Even the five-cycle is minimal in this sense, since alternating changes to adjacent masses must vanish around an odd cycle.

**Five and six reads.** The ranks in the [depth proof](../depth/README.md) follow from [Ducey et al. (2025), author version, Definition 1.4 and Theorems 1.3 and 1.7, pp. 3–4](https://arxiv.org/pdf/2310.09227v2#page=3). Transpose the matrices to put four-sets on the rows. Let $A_{k,\ell}$ have columns indexed by $k$-sets and entries indicating intersection size $\ell$. Their change of basis gives a block upper triangular matrix. These are the scalars $f_i(i)$ multiplying its diagonal identity blocks, for $i=0,\ldots,4$.

| Constraint | Matrix | Diagonal scalars |
|---|---|---|
| Five-read majority errors | $A_{5,3}+A_{5,4}$ | $66,30,8,-3,-6$ |
| Six-read ties, complementing the six-set | $A_{4,1}$ | $80,-20,-4,8,-4$ |

Each has rank 210. The decision argument supplies the equations forcing constant combined mass and, at six, equal orientation masses.

The scalars must be **added before testing for zero**. The criterion as written in [Maliakas and Stergiopoulou, v2 (2025), Theorem 1.3, p. 2](https://arxiv.org/pdf/2505.02505v2#page=2) would give rank 210 for $\sum_{\ell=0}^4 A_{5,\ell}$ because their $\lambda_j(4,5,10;4)=5-j$ never vanishes. That sum is the all-ones matrix of rank one. The calculation above uses Ducey et al.

**Adaptive equality cases.** At support 210 the [five-read](../depth_check/README.md) and [seven-read](../seven/README.md) arguments force the low fraction of $B$ to be Boolean and affine in its membership indicators. [Filmus and Ihringer (2019), author version, Theorem 1.2, p. 2 and §3](https://arxiv.org/pdf/1801.06034v4#page=2) record the classical classification on $J(10,4)$. Excluding constants leaves exactly one fixed bit, with either value. At 308 the fractions can be strictly between zero and one, beyond that theorem.

**Paired uniform histories at seven.** [McKay and Radziszowski (1996), Theorem 3(a), p. 182](https://users.cecs.anu.edu.au/~bdm/papers/McKayRadziszowski12_6_6_designs.pdf#page=6) counted 10,977 simple $3$-$(10,4,3)$ designs up to isomorphism. These are the candidates for the omitted blocks at $d=4$. The [local exclusion](../seven/paired.md) additionally requires that removing any triple and its three extension points leaves an omitted block.

## What changes under a mean budget?

[Ben-David et al. (2022), §I.C, pp. 625–626](https://ieee-focs.org/FOCS-2022-Papers/pdfs/FOCS2022-4Bu7jGV9xIcveUWYj3oWoi/551900a624/551900a624.pdf#page=2) define $\bar D_\epsilon$ by fixing error and minimizing mean reads under each input distribution before maximizing over distributions. This reverses the axes of the [mean frontier](../mean_design/README.md). Their Theorem 5 separates this quantity from worst-input expected complexity for some partial functions at small bias. Equality here follows from permuting positions and complementing bits, which act transitively on the promise.

[Kalman and Moscovich, TMLR 2026, v2 (13 December), §§2.1–2.3, Problems 2 and 5](https://arxiv.org/pdf/2606.15237#page=6) give an exact linear program for random-order majority stopping. Set $N=10$ and put probability $1/2$ on each of $n=4,6$. Under uniform histories every fresh read has their transition probability $(n-j)/(10-i)$ after $j$ ones in $i$ reads. The completion counts depend only on $(i,j)$, so one can average stopping probabilities within that state and majority is Bayes optimal. Thus their **Minimean** problem at disagreement $143/695$ has optimum four mean reads by the local calculation.

The priced recursion also follows from [Novikov (2010), Eqs. 31–32, Theorem 3.1 and Remark 3.2, p. 762](https://www.kybernetika.cz/content/2010/4/754/paper.pdf#page=9) with equal priors, zero-one loss and all terms scaled by 420.

A rule seeing only counts in uniformly random order sees the same process on two equally likely opposite-class strings as on all 420 uniform strings. A reader who knows the two strings can classify perfectly by probing one position where they differ. The local uniqueness proof exploits the choice of position after a given prefix.

This was a targeted web and arXiv search across query complexity, survey sampling, combinatorial designs and sequential testing. It cannot establish priority.
