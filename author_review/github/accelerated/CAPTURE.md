# Archived GitHub evidence for registration A

**Proposed procedure. No source capture has taken place under this design.** The following defines required evidence irrespective of client implementation. Attach a reviewed, version-locked client and synthetic conformance results before A. No live pilot. If lawful access to the required sources cannot be established, do not file this version.

## What constitutes a case

A candidate is one issue and its uniquely closing merged change. A public suggestion, a later maintainer explanation, an accepted patch and passing tests cannot supply the missing contemporaneous requirement. A researcher writing a plausible specification from the patch would measure agreement with that researcher.

| Evidence | Required record and check |
|---|---|
| Repository and inventory | Check numeric ID on each path or transfer. From the [GitHub PR listing](https://docs.github.com/en/rest/pulls/pulls#list-pull-requests) request all states, sorted by creation descending, 100 entries per page. Use the same settings across repositories. Retain request time, resolved ID, allowed API version, pagination links, status, response digest, filtered field projection and failure log. Omit secrets. |
| Inventory drift | Capture the listing twice before detail work, under the same quota and cycle rule. Use distinct receipt logs for both passes. Compare the ordered in-window ID and creation-time lists. Compare ties as ID sets within a timestamp, then order ties by decreasing numeric PR number. Require valid stopping evidence in both captures. Mark a disagreement as a source gap. Agreement cannot show that no deleted record existed. |
| Resolution | Inspect every page of [closingIssuesReferences](https://docs.github.com/en/graphql/reference/pulls) and the [issue event timeline](https://docs.github.com/en/graphql/reference/issues). The former indicates issues a PR may close. Require a final historical ClosedEvent with the PR itself as closer or a commit uniquely equal to its integration commit, plus evidence of the explicit historical link. Record all closing and reopening events through cutoff. A mention, matching title or present closed state cannot replace attribution. |
| Authority and text | Archive the versioned statement and exact public role basis valid at the statement time. Include edits, comment versions, deleted-history flags and documentation revisions where needed. Verify both author authority and exact paragraph version. A newer edited copy alone fails. Record earlier duplicates, linked backports and prior research exposure. |
| Intervention | Recover the pre-integration target tip, final PR head, unique merge base and full history. Compare every changed path and both blob hashes under [the rules](RULES.md). Store both file versions and common base lock without importing them. Preserve the evidence linking each commit to its implementation clocks. |
| Independent evidence | Separate original upstream assertions and provenance from the contract packet. Record a masked extraction and second-curator review. Commit the specialist test inputs, permitted outputs and comparison rules before measurement. No PR outcome in any judgment packet. |

For each repository run the sequence in [RULES.md](RULES.md). Both listing passes precede detail traversal. Deduplicate prior to hash ranking. Only apply the rank after confirming complete coverage of the required pages for that repository. The endpoint references document field semantics. They cannot certify access, historical completeness, availability of edit versions, branch identity or the accuracy of a timestamp.

## Coverage decisions

* Use one auditable disposition per in-window PR. A verified structural contradiction or a complete search of the specified sources lacking a required record gives an exclusion with the first applicable reason. An unavailable required page, access failure, interrupted pagination, inaccessible historical store or lost response is a gap. Never infer a negative requirement from an inaccessible page.
* Any local acquisition gap suspends ranking for that repository. Record globally pending repositories separately. With no complete repository, no qualifying task or a global stop before all source dispositions, report feasibility only. Freeze the readable denominator, exclusion ledger and unresolved counts in every case.
* Before an issue is admitted, two curators independently certify evidence and log disagreements. Each cites immutable locators and the masked requirement paragraph IDs. Irreconcilable or unverified eligibility cannot be resolved by the writer seeing the fix. Report disputed records separately. Apply the highest-rank blocking rule during contract review.
* No repository replacement, larger time frame, keyword search or manual additions. Report left truncation, right censoring, removed repositories, duplicated code, prior familiarity and reliance on public closure records. The design favors quickly integrated changes with unusually complete evidence. Do not extrapolate to open issues or all maintenance work.

## What can be done in parallel

During acquisition, process metadata and source evidence with an ordered queue, a single global quota and no opportunistic extra requests. During the review window, assign the two independent coders concurrently, holding the next round until all issued cases have a disposition or are logged unresolved at the stop. During test construction, work across cases in parallel. Within a case preserve the dependency of the verifier on the proposed inputs only. During impact review, lock the two verdicts independently. Parallelism never licenses early access to model results or extra model calls.
