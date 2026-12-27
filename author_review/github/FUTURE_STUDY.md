# Choosing between two revisions against a maintainer's requirement

**Design sketch.** The [separate OSF draft](registration/README.md) specifies the proposed calendar, repository identities, additional baselines and decision rules. Refer to that version wherever the designs differ. Only public repository metadata has been reconciled for the draft. No task collection is authorized.

**Draft for a separate prospective study. Unregistered. Collection disabled.** This is a proposed design for author review. It creates no OSF record, schedule, commitment to participants or authority to collect data. The proposed limits below are design choices. This study cannot fill a missing cell in XQ6EU or the proposed Rnj loader comparison.

## Question and target

For a Python library change with a contemporaneous, documented requirement, does a model's choice between two candidate files reduce the fraction of violated requirements relative to retaining the previous file? A secondary question asks whether a different choice changes the value, type, exception or state seen by a downstream caller. A separate assessment asks whether a developer could reasonably care about that difference.

The target is the eligible sample of newly resolved issues in a frozen library frame. The task is choosing a supplied implementation. It does not measure autonomous repair. The [previous evidence](EVIDENCE.md) motivated this design and disqualifies those examples from its outcomes. There is no directional prediction based on the sign of H1.

## Two prospective commitments

1. **Before any new search, screening, rating or measurement**, obtain an independent, time-stamped public registration for the sampling and assessment protocol. Attach the repository roster, selection code, blank forms, exact role criteria, safety and resource plan, and stopping rules. Record the registration ID, UTC approval time and attachment digests. A saved draft or a pending submission does not open the study.
2. **After blinded construction and before running either candidate on study tests or sending any model prompt**, publish a linked freeze of the case-independent design and salted commitments to the private manifest, source and environment, exact request order, tests, prompts and case-dependent code. Keep identifiers, answer keys, materials, receipts and salts sealed through the impact review and lock as specified in the [operational rules](registration/RULES.md). Require documented authorization and a valid registration at both stages. Stop if an approval, endpoint, budget or necessary source is missing.

The first registration must specify the exact model and runner digests, chat template, context and output limits, decoding settings, and a fixed set of dated UTC collection windows before activation. Use one frozen local profile with no tools, browsing, retrieval or conversation history. Select it on availability and documented compatibility before sampling. No paid calls or model substitutions. The second commitment must retain those choices. If they prove infeasible, close the attempt and disclose why.

## Sampling without looking at candidate performance

* Use the upstream GitHub libraries corresponding to the existing [30-package roster](../../paper/xq6eu_tse/results/roster.csv). Resolve the mapping from already archived records before registration. Register each numeric repository ID and canonical name, any unresolved mapping and the exact eligible roster. Owner strings alone are insufficient. This design deliberately overlaps libraries with XQ6EU. It tests transfer to later tasks in those libraries and cannot establish transfer to unfamiliar projects.
* Proposed observation window is the first 180 complete UTC days following approval of the first registration. Include issue and linked pull request pairs both opened and resolved inside that interval. Require the issue to precede the first implementation commit. Archive all paginated responses, missing pages, filters, interval boundaries, retrieval timestamps and normalized links. Use stable issue, pull request and revision IDs. Do not extend the interval if few cases qualify.
* Require an explicit behavioral statement made or endorsed **before the first implementation commit** by a person whose project role is evidenced at that time. Record the statement permalink, exact revision or preserved event, timestamp, proof of role, applicable API version and conflicting statements. A merge alone, a user report, or a test literal is insufficient. Unverifiable edits, conflicting contracts and unclear authority get distinct screening codes.
* Require one merged change to a single Python implementation file with a stable public interface and an identifiable base tree. Documentation and test changes may accompany it. Compare the exact base file and the exact merged file under the same base environment. Exclude dependency migrations, solution text inseparable from the requirement, and tasks requiring credentials, external services or unsafe execution. Record an exclusion even if the reason is inconvenient.
* Screen for duplicate issues, cherry-picks, forks, shared code and reuse of earlier tasks or probes. Collapse duplicate changes to the first UTC merge, breaking ties by repository ID and pull request number. Keep dependency and owner links for sensitivity analysis. Rank eligible changes within each repository by ascending SHA-256 of the UTF-8 string `repo_id/issue_number/merge_sha` using decimal IDs and lowercase SHA. Retain the first, at most one per library. Publish the flow including all unresolved cases. No replacement after selection.

This is a small finite sample by design. The observation interval and one-case cap limit review cost. They offer no assurance of a useful yield or statistical power. An empty sample ends with a feasibility report.

## Blinded construction and independent tests

| Role | Material available | Locked output |
|---|---|---|
| Source curator | Full issue history, release metadata and changes | Provenance, base and merged hashes, anonymized requirement packet, reasons for every exclusion |
| Two independent Python maintenance specialists | The dated requirement, public API contract and base documentation | Separate decisions on clarity, scope, acceptable alternatives and a concrete consequence if violated |
| Test writer | Only the agreed requirement and base API documentation | One primary test of the requested behavior, one secondary boundary case and one secondary invariant that should survive the change |
| Independent verifier | Requirement, proposed inputs and operations with assertions masked before initial judgment | Expected outputs, permitted alternatives, equality rules and justification for each assertion |
| Operator | Random launch handles and operational status only | Launch and response records, isolated execution receipts and a record of unknown outcomes |
| Two consequence reviewers | Contract and masked downstream observations in randomized order | Independent practical-impact labels and supporting evidence |

Use a third specialist for disagreement over eligibility or the test contract before any outcomes are available. Keep both original ratings and the adjudication. An unresolved requirement stays in the screening log. After the sample is frozen, missing tests or later disputed outcomes stay unknown in the analysis. No person who wrote a patch or test should judge its practical impact. Disclose prior familiarity, authorship conflicts, recruitment, consent, compensation, and any required ethics review. Keep identities and contact records out of the release. AI assistance cannot satisfy a human-review role.

The primary test must instantiate the requested behavior on an input absent from the prompt, implementation examples and upstream tests. Check exact and normalized duplicates before freezing. Do not require that the test distinguish the implementations in execution. Both pass and both fail are informative. Use a documented caller operation wherever the contract permits, such as invoking a decoder with fixed settings or applying a patch to a fresh target. Give each test an independently justified expectation. A value obtained by running the merged file cannot serve as its own oracle. Keep any upstream regression test as a secondary, separately sourced check.

## Assignment, measurement and failure accounting

Present the same requirement and both candidate files with immutable neutral names. Hide commit history, file age, test code, reviewer ratings and actual merge status. Cross the two letter assignments with the two display orders, yielding four requests per task. Balance which candidate appears first. Freeze a permutation of all request IDs with the second commitment. Record request bytes, model digest, response bytes, reason for stopping and mapping to physical file hash. No fallback prompt for an invalid reply. Never resend an unknown request.

Run each physical file on the same locked cases in isolated, network-disabled, read-only environments with verified dependencies, bounded CPU, disk, memory and time. Repeat in reverse order under a fresh process. Preserve expected exceptions, unexpected exceptions, resource stops, refusals and nondeterminism separately. Evaluate the selected file by hash against recorded execution outcomes. Technical repeats add no tasks. An operational failure cannot certify a violated requirement. A reproducible unexpected program exception is a violation if the contract requires a normal return.

The proposed ceiling is 30 tasks and 120 model requests. Bind the exact earlier-of limits for collection time, quotas and resource stops in the registration. Log planned, launched, completed valid, completed invalid, interrupted and unknown states by unique ID. Prevent duplicate launches. Keep the full planned denominator after any interruption.

## Analysis fixed before unblinding

For each issue, let each candidate's primary violation indicator be 0 for an acceptable result and 1 for a documented violation. Compute **previous-file violation minus the mean violation of the four displayed decisions**, then average equally over selected repositories. Positive values favor model selection. Count a completed invalid choice as a failed decision with loss 1 and no selected file. Report invalid replies separately and restrict the downstream execution analysis to valid choices. A missing response or unresolved execution has unknown loss. Also report the always-merged, always-A, always-B and always-first strategies as descriptive comparisons.

For missing data, enumerate the possible binary outcomes of each unknown physical file once per task. Reuse that outcome everywhere the same file occurs, including the baseline. Assign each unknown decision any valid choice or an invalid reply. Minimize and maximize each task's contrast over feasible assignments, then average the respective endpoints. Report these bounds and the counts of missing tasks, decisions and tests. Do not infer an improvement from complete cases alone.

Report every project, the two candidate outcomes, choice frequencies, letter and order switches, consumer-visible differences and the four combinations of candidate pass and fail. Cross-tabulate upstream check success with independent test failures. Give the numerator and denominator among jointly observed checks for selected files, separately from the XQ6EU false-pass measure. Report equal-weight means over connected owner, dependency and copied-code groups as a sensitivity analysis alongside leave-one-group-out ranges. Report descriptive estimates only. Four displays, multiple tests and repeats never count as independent projects.

For consequence review, classify each observation as no observable difference, representation-only difference under the declared contract, changed caller-visible value or type, failed operation, or indeterminate. Record whether each side is required, permitted, in violation or unresolved, cite the supporting statement, and retain the reviewers' initial disagreement table. A plausible consequence is distinct from a documented incident. Present no field prevalence estimate.

## Release boundary

Allocate a new study identifier, private source and rating store, evidence ledger, analysis namespace and release archive. Never append to S8, S9, XQ6EU or an Rnj lane. Publish only redistributable evidence, source locators, checksums, redacted judgments and an offline verifier that reconstructs each decision, test and bound. Publish deviations, failed acquisitions and null findings alongside successes. The next author decision is whether this target population and the cost of independent review justify a separate registration.

## Proposed implementation for review

The [human review templates](../experts/README.md) specify masking, responsibilities and separate records. The [reference functions](design.py) take an already eligible, deduplicated set of integer repository IDs, issue numbers and full lowercase 40-character merge IDs. They retain all ranks and reject repeated issue or change keys pending curator resolution. The first adjudicated eligible rank enters only when each earlier rank is conclusively excluded. Any unsupported ID format requires a prospective decision. The functions do not resolve eligibility, acquire issues, execute candidates or contact models.

The second function takes two binary violation outcomes and four physical decisions for a single task. It enumerates unknown file outcomes once and optimizes each missing decision independently given those outcomes. The [synthetic tests](test_design.py) compare these limits with full enumeration over all 2,304 outcome and response patterns. If every decision keeps the previous file, its unknown outcome cancels against the baseline and both limits are zero. These tests concern arithmetic only. No field data are supplied.
