# Plan for an exploratory historical holdout diagnostic

Prepared 26 December 2026 UTC. This concerns GitHub assertion frame E in historical S9 only. No model output enters it. We have read the earlier article, source and Tables S7.17–18b, including the prior +24.50 pp estimate on 74 projects, the 477 path–expectation pairs from 56 projects, 76 introduced errors versus one correction, the group of 11 related projects, and the shared-file sensitivity intervals. The checks are post hoc. This local plan precedes the calculations below and changes no registration.

## Independent reconstruction

Start at the retained per-repository fact projections. Recompute eligibility, contributing test paths and file hashes, uniqueness across sampled repositories, training choices, matched path–expectation cases, project totals, transitive file components and whole-group sensitivity in S7.18b without importing the released analysis. Check the archived comparison tables only after deriving the results. Keep all original scopes, tie breaking and denominators. For the existing sensitivity table use the original CPython 3.11 random stream, 10,000 group draws of the original group count with replacement and one-based ranks 250 and 9,750 with equal weight by sampled project.

## What changes when a test file is withheld?

Stay on the original matched cases. Each case holds out all occurrences of the evaluated normalized payload. P denotes the set of remaining distinct expected byte strings within a project. F additionally removes the evaluated test path. A string found on another path still counts once. Keep only the original cases with F nonempty. C uses compact serialization, L uses legacy serialization. Fit L only on strictly fewer errors, otherwise C. Compute the following signed **error increases**, in percentage points, using the same test case for every term. This sign is the opposite of a gain.

- Total is error from F minus error from P.
- Size term is the expected error from a uniform subset of P of size |F| minus error from P.
- Composition term is the error from F minus the same uniform-subset expectation.

Enumerate the exact subset expectation via the multivariate hypergeometric law for training strings favoring C, favoring L or tied. Check the result by a second subset-count calculation and by exhaustive enumeration on small examples. Check additivity by case, project and scope. The comparator is a finite reference over training examples. It is not a model of how files are organized and provides no random-assignment test.

Average cases within repository and repositories equally. Report the two original scopes, full and after removing shared test files and recomputing all training sets. Tabulate the denominator where |F| < |P|. Also give the original and alternative tie policies and the earlier and later E segments. Preserve sparse or empty strata. Check sensitivity to weighting each matched case equally. Keep C as the tie policy for the main diagnostic.

## Dependence

For matched cases and for the all-payload contrast reproduce the original grouping by shared, assertion-contributing, byte-identical tests. Additionally inspect same owner namespace (case folded), and the transitive union of both relations. Report group counts, maximum size, equally weighted group means, equal-project intervals drawing whole groups and deletion ranges. On the matched sample report total, size and composition terms together. Use original ordering by first repository name in each component and common draws across terms. Report concentrations of changes in the largest component, including its deletion, without using outcomes to form the graph. A common namespace is a proxy. Unlinked projects can share code or authors. Keep links and observations in the public projection distinct from an attestation of the complete upstream repositories.
