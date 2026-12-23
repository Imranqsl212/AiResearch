# Sensitivity to unscanned projects

This is an exploratory calculation, separate from PROTOCOL.md and EXTRA.md. It was added during the GitHub collection on 22 December 2026 after 286 of 700 project records were saved. The archive size exclusions, the service restriction, interim counts of eligible projects and prior studies were known. No final comparison of the new projects had been computed. The question is how far an analyst could extrapolate from the scanned projects to the attempted list. No new project, prediction, eligibility rule or test is introduced.

Within each sample let n be the number of observed eligible projects. Each contributes its own compact error rate minus the error rate of local selection, in units of one. Let S be their sum. Let m count the selected projects whose source we could not scan, excluding any established repeat commits. We do not know how many would meet eligibility, nor what rates they would have.

For each integer k from zero to m, suppose k such projects qualified under a larger or successful transfer budget. Hold the observed projects fixed. Each additional difference is bounded by −1 and 1. When n + k is positive, conservative lower and upper bounds on the enlarged mean are

    (S − k) / (n + k)   and   (S + k) / (n + k).

If k is positive, the hypothetical mean among those k that would bring the overall difference to zero is −S / k. We report this threshold even if it is outside the possible interval. In that case a reversal would require more projects. A threshold inside the interval does not establish that these settings, encoders or fixtures could realize that exact value.

The extreme case k = m gives outer bounds over all such k. These deliberately broad limits make no assumption that large downloads resemble small ones. They do not impute any outcome or assign an error to an unavailable repository. They leave untouched failures to parse individual files, exclusions of unsupported syntax, possible duplication among missing cases and the original search process. They cannot justify extrapolation to other GitHub projects. All differences in A_attrition.csv use percentage points.
