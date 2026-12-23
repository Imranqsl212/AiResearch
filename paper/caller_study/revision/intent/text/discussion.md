## Discussion

{{interpretation}}

### What the choice measures

The hidden condition is a useful limit on interpretation. Once we average over both possible reliabilities, any valid hidden choice has the same expected loss. A reduction in loss therefore depends on using the stated rate, weighted by how often the available files produce different outputs. For an informative example, choosing the less likely file raises the probability of a wrong choice from 0.1 to 0.9. If all answers are valid, the project-level gain therefore equals 0.8 times the fraction of differing outputs times the excess of modal-choice accuracy over one half. Always following the example gives exactly one half. Choosing the more probable setting requires only a lookup and a comparison. Success here cannot by itself establish code comprehension or recovery of an unstated human intention.

The archived responses show why a higher average matters differently to a user who can control the prompt and to a user who cannot. Adding posterior probabilities helped when we pooled single decisions. It sometimes completed all four presentations and almost equally often broke a previously complete set. Keeping one menu fixed and requiring a correct reversal gave a different result on those very responses. This difference follows from the grouping rule. A method can become better at reacting to a new fact without becoming more reliable when the facts stay fixed.

A second distinction concerns the consequence of an incorrect choice. For a byte-for-byte compatibility requirement, a changed representation is sufficient evidence of disagreement. For a caller that immediately parses a document, it can greatly overstate the difference. Even if the parsed result changes, the caller may not depend on that field. The MessagePack example isolates a concrete failure under a specified requirement. It also specifies a receiver option under which that failure disappears.

The public tests illustrate a limit of the check itself. An empty JSON object exercises neither the spacing between entries nor the spacing between a key and its value. The strong dependence of the HTTPX example on empty inputs cautions against interpreting a passing comparison as evidence of compatibility. Other examples in the same file may expose a local formatting convention. Removing a whole file changes the evidence available for prediction. Several projects also shared identical tests. The apparent advantage of a local convention was less certain when we held out entire files and kept those projects together. A pattern in nearby tests is useful evidence to inspect, but a project-wide convention cannot be assumed.

### Implications for maintenance

For two known candidates, run them on inputs likely to distinguish the settings. If the outputs differ, ask which result the caller wants and check it at the boundary that matters to that caller. For MessagePack this might mean testing the type returned by the receiver on a byte string. For a TOML writer it might mean testing the exact characters after reading the document back. In this experiment selecting a distinguishing input was more informative than adding a second check that exercised the same behavior. When neither a request nor a defensible sampling rule is available, our data provide no grounds for assigning a probability to either preference.

### Limitations

We constructed the requests, clients and workload. The three model profiles and 30 libraries constitute a convenience panel. Even the dependency blocks cannot account for every shared design, training example or implementation. The references and candidates use the same library and can share defects. Exact matches on eight inputs do not establish correctness elsewhere. The paired order contrasts compare particular recorded generations. They cannot isolate internal attention, and greedy decoding can still vary across hardware.

The historical grouping and decoder examples were selected after inspection. A separate numerical check of the earlier 7B records cannot validate the new panel. An independent recalculation of the new results remains outstanding. The GitHub search favored particular words and accessible, relatively small snapshots. Literal extraction misses dynamic values. A matching expression need not denote the expected runtime callee, and the format prediction supplies the decoded content and key order. Those findings do not estimate error prevalence, developer preferences or the effectiveness of a model on a live repository.

## Conclusions

{{conclusion}}

## Data and code availability

The registration for the 30-library comparison is public [@osf]. The earlier release study [@prior] and both repository protocols [@first,frame] are also public. The supporting files accompany this author copy. They include the selections, machine-readable outcomes, analysis programs and instructions for offline recalculation. Repeating source extraction requires the specified public revisions. Repeating inference requires the pinned model files. The registration DOI identifies the plan only. Public deposit of the new code and observations awaits a redistribution review.

## Research disclosures

The study analyzed software and model responses. No human ratings, private user records or animal observations entered the analysis. The authors report no external funding. Author contributions, competing interests and final approval require individual confirmation.

## References

{{references}}

## Supporting information

**S1 File. Initial replication.** Specifications, source checks, partial CPU run, GPU records, program observations and verification software.

**S2 File. Follow-up design and replay.** Six batches, model inventory, software and instructions for S1–S3.

**S3 File. Information and format comparisons.** Fifteen additional batches, including the incomplete batch, with raw replies and stop reasons.

**S4 File. Archive statistics.** Coverage, paired contrasts, missing-data bounds and earlier sensitivity analyses.

**S5 File. Prior recount and first repository comparison.** Numerical agreement, rule comparisons, release identifiers, protocol, extraction code and JSON tests.

**S6 File. First 373 repository records.** Search, eligibility, interim estimates, input weights, recovery of earlier choices and replay code.

**S7 File. Technical appendix.** Sampling, implementation details, accounting for failures, estimands and additional tables.

**S8 File. Reproducibility package.** Registration record, checksummed design, client executions, model records, archived comparisons, receiver traces, analysis code and an offline interactive example.

**S9 File. Repository continuation.** Fixed ordering, coverage, remaining source locations, derived measurements, interim and later ranks, and verification instructions.
