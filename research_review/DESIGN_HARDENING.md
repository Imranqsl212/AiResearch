# Proposed changes to the issue-display experiment

**Author decision required before any case lookup.** The earlier unfiled [full-file design](../author_review/github/no_experts/STUDY.md) and its ZIP are preserved. The proposed [function-view design](v2/STUDY.md) has a different target population and a different model input. Existing measurements cannot arbitrate between them. Never compare yields first and then choose a registration.

## Reduce avoidable attrition without selecting on results

| V1 bottleneck | V2 proposal and evidence required | What cannot be inferred |
|---|---|---|
| Historical default and merge strategy often undocumented | Require an identified integration, its ordered parents, the actual prior target, PR head, one merge base and exact path, mode and byte deltas. Record default status even when unknown. | A repository merge is not necessarily a shipped change. Even a one-parent merge need not be a squash. |
| Time when the closing link first appeared may be unavailable | Current unique public reference nominates the issue. Require a dated closure event naming that PR or its unique integration in the complete in-window census. Require no earlier closure or reopening through cutoff. | A link can be incidental. Current discoverability selects the frame. |
| Blanket exclusion after edits | Only a verified first platform posting before the change, public at capture, can be displayed. Historical public visibility is a separate flag. Accept immutable originals with later edit metadata. A verified empty body permits title only. | A reconstructed diff, present title after a rename and an unavailable body cannot substitute. |
| Two complete files may exceed the fixed context | For **every** task display the complete normalized changed function in both conditions. Verify reparsing and original-file digests. The complete original file runs. Both forms of all four layouts must fit. | This is function selection with file-level consequences. Imports, module context and comments can be lost. |
| Only a newly named plain test could qualify | Add fixed lower priorities for a revised plain check and a novel literal parameter row. Reject duplicated effective assertions. Freeze one check before leakage screening. No replacement if it leaks or fails to run. | More possible structures do not imply more independent tests. A changed expectation can favor the merged revision. |
| Repeated immutable downloads exhaust the acquisition cap | Batch permitted metadata on a frozen route, retain verifiable object references and store identical immutable bytes once. Both inventories remain independent. | No projection proves that all deleted material was available. |
| Complete loss of explanatory output at zero enrollment | Publish first-failure counts and coverage of every stage, including inaccessible sources and design exclusions. Report verified zero separately from interrupted ascertainment. | A flow report alone cannot answer the model question. |

**No measured yield gain.** A synthetic record in test_design_v2 exercises each added route and the corresponding rejection states. The long-comment control shows how a normalized complete definition can omit a very long surrounding file. It does not measure production token counts. New filters can remove cases admitted by V1. No set-containment or improvement guarantee follows. The [independent and correlated yield calculations](POWER_ANALYSIS.md) quantify the sensitivity to assumed frequencies. The fixed frame, dates and caps are retained. Remaining alternatives such as another language, more repositories, a longer window or a second model require a separate proposal before access. Screening capacity is never reallocated in response to early results.

## What can leak

Use the [source procedure](v2/SOURCES.md) to verify the publication, edits, linkage, original clocks, revision parents and census before selecting the check. [Static inspection](v2/oracles.py) then requires a qualifying before/after path and a new effective assertion. An assignment to a temporary variable must not circumvent matching. Both an imported alias and a bare symbol are checked. Direct quotation of the primary assertion or its name disqualifies the PR. A lexical hit on a literal or input is flagged, since a legitimate issue often includes a reproducer. Report the overlap subset and complement including unknown outcomes. No manual polishing or case-specific override.

The [display procedure](v2/protocol.py) checks normalized Unicode shadows for patch headers, commit identifiers and control markers, links to patches and PRs, selection instructions and file names. It also checks changed source lines and calls against raw and masked text. Identifiers are masked in the issue only. The two files receive the same transformation before any comparison. Preserve byte lengths and wrapped token counts. The procedure can both miss indirect descriptions and reject legitimate examples. It cannot strip semantic clues, private training exposure, every language, hidden references or implied chronology. Do not interpret a negative screen as a clearance certificate.

Use only the pinned model. The event window follows the [public OLMo 3 announcement](https://allenai.org/blog/olmo3). The release of a model family cannot establish a training cutoff, the ancestry of every artifact or novelty of the underlying code. Verify registry, layer, renderer, tokenizer and engine digests, record earliest documentary availability of the exact artifact if known and report unknown otherwise. Freeze prior-use disclosures, reuses, literal hits, revision links and duplicates. Report repeat normalized display pairs, possible reliance on older code, source filters and exact model limitations. No new probes, training-corpus search or issue retrieval before permission.

## What the comparison identifies

| Alternative explanation | Planned check | Limit |
|---|---|---|
| A single preferred letter or first option explains improvement | Each constant strategy has two selections of each file in either complete arm. Its expected gain is exactly zero. Compare actual physical switches and joint decisions. | Issue-dependent label bias can still change loss. |
| The model selects the newer or shorter definition | Compare always merged, previous, shorter and uniform policies. Expose byte-length preference and polarity margins. | The chronological baseline knows a fact withheld from the model. Recognition cannot be inferred from similarity. |
| Adjacent requests benefit from warmup or sequence | Match arms within block, counterbalance both printed factors and alternate polarity. Report joint precedence and physical-first cells. | Within a repository the first arm is determined by physical order. Sequence and presentation are not separately identified. |
| The change merely adds tokens | Verify the only changed JSON field, lengths, fit and absence of truncation. | Semantics and additional content length move together. A length-matched placebo would be a different design. |
| Only invalid rates move | Decompose the fixed primary score into helpful switches, harmful switches and invalid transitions. Keep all planned positions. | A format improvement need not improve a chosen file. |
| The test encodes its own implementation | Report all four verdict cells, untouched-test coverage, exact traces and adverse switches. Do not select on separation. | Neither test establishes complete behavioral correctness or maintainer approval. |

The [internal design audit](REVIEWER_AUDIT.md) records the initial objections. The [validity register](THREATS_TO_VALIDITY.md) describes the residual risk and evidence still needed. All judgments here are AI-assisted design work.

## What a pair of matching inventory pages cannot show

**SYNTHETIC DATA, outside the proposed A-KG attachments.** The [source plan](v2/SOURCES.md) requires two independent passes before screening. The [draft checker](v2/frame.py) deliberately sees a reduced page with numbers, timestamps and a digest of each receipt. One unequal opaque node ID behind two identical (number, creation time) pairs is enough to make the full records disagree even when the reduced rows reconcile. A digest does not restore the fields removed before that comparison.

The [offline rehearsal](inventory_lab.py) puts this check before the projection. It has no service client, network route, installation probe or case import. Its invented identifiers and synthetic seconds never represent a repository lookup. Only the already defined 30 design slots enter the draft's in-memory verifier. No source interface is frozen here.

* Check the entire response envelope before the page. GitHub documents [quota errors under HTTP 200 and resource errors with partial data](https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api). A limit or loss of the shared interface stops the whole rehearsal. An explicitly local incomplete page suspends that slot. The fixture's error tags are invented. They cannot classify a real failure.
* Verify identity, visibility and each distinct node, including ties. The public schema describes [the repository connection](https://docs.github.com/en/graphql/reference/repos#repository) and [its node and count fields](https://docs.github.com/en/graphql/reference/pulls#pullrequestconnection). Preserve the end cursor in the receipt. A final nonempty page can have an end cursor. In the projection use a null next cursor when [hasNextPage is false](https://docs.github.com/en/graphql/guides/using-pagination-in-the-graphql-api). Do not request another page solely because the end cursor is present.
* Keep the first completely older page even when more entries exist. Include the start of the event window and exclude its end. Count changes within a pass are unresolved in the rehearsal. Newly observed rows outside the window across passes need not change in-window membership. A different identity for the same visible number is a conflict.

In the complete fixture, 62 invented page receipts cover 30 slots twice and confirm two in-window rows. Switching an opaque ID on pass two suspends one slot. An incomplete first-pass page with status 200 suspends one slot before its second pass, leaving 61 receipts. A simulated quota error stops on receipt two. Interruption after 61 of 62 leaves no final inventory total. Even the completed fixture reports **no eligibility or effect**. The integration list, coverage, exposure, rights, test linkage, execution and measurement locks remain separate.

The [tests](test_inventory_lab.py) cover all 4,096 pairings of page divisions for seven invented rows with reversed boundary ties, every incomplete prefix of the 62-receipt example, each adjacent out-of-order pair, altered bytes and independent attempt, storage and time limits. Examples charge compressed payloads and a compact receipt for each attempt. The byte count omits archive indexes, filesystem overhead and the reserve for a stop. It cannot demonstrate storage feasibility or cache bypass. Neither agreement between passes nor this rehearsal can detect an item missing from both passes.

~~~sh
python3.11 -ISB research_review/inventory_lab.py
python3.11 -ISB research_review/test_inventory_lab.py -q
~~~

## Equal token counts need not mean equal inputs

**SYNTHETIC DATA. No model, engine or real cases.** The [offline lock](v2/LOCKS.md) requires the exact token stream and framing to agree before acquisition, and all eight complete messages to fit at screening. The [draft length counter](../author_review/github/no_experts/tokens.py) returns counts and digests. It does not itself demonstrate agreement of token IDs with the intended host.

In a [constructed vocabulary](token_lab.py), the character sequence `abc` compresses into two tokens under either of two rank orders. The results are `ab,c` (IDs 256 and 99) or `a,bc` (IDs 97 and 257). The input bytes, spelling, length and available context are identical. A checker that compared only counts and input digests would miss the discrepancy.

The [synthetic checks](test_token_lab.py) use the original counter method with a local return observer. An independent scanner and exhaustive search over the remaining adjacent pairs at each step reconstruct the segment boundaries and IDs. The comparison includes all 22,620 nonempty strings of length at most four in a twelve-character alphabet for segmentation and 512 longer or mixed examples for streams. Both implementations share the stipulated toy metadata. Neither simulates the real model's vocabulary.

In a second example, the final punctuation of one function can merge into the JSON separator only when that function appears first. After adding one character to the fictional issue, layouts 00 and 11 require 8,169 tokens, while 01 and 10 require 8,168. All four withheld messages fit. The correct fit decision rejects the whole case at the stipulated limit of 8,192 minus 24. These numbers illustrate a screening error and say nothing about its incidence.

Before any future acquisition, independently export the ordered integer IDs and exact rendered UTF-8 bytes from **the approved installation** on the locked artificial challenges. Compare IDs including markers and any added boundary tokens, exact bytes, per-layout lengths and the all-eight fit decision. Record versions and hashes and stop on disagreement. The local exercise cannot satisfy that lock, validate the real tokenizer, establish permission or authorize staging.

~~~sh
python3.11 -ISB research_review/token_lab.py
python3.11 -ISB research_review/test_token_lab.py -q
~~~

## Which response can be scored?

**SYNTHETIC DATA, outside the unfiled A-KG attachments.** The [response rehearsal](response_lab.py) uses two cases from the [draft exercise](v2/synthetic.py). It reconstructs the exact planned request bytes from fictional functions and verifies the hash at every scheduled position. It then fabricates a journal of intents, sends and terminal envelopes or explicit stops. No client, tokenization, lookup, inference or execution is involved. Simulated token counts and clocks are deliberately invented. The score uses the original synthetic test projections, including after the simulated response stops. This assumes permission and evidence for those verdicts. If an actual incident blocks the test stage, keep affected verdicts unknown.

The [chat interface](https://docs.ollama.com/api/chat) distinguishes the assistant message from completion and token counters. The [error documentation](https://docs.ollama.com/api/errors) describes failure envelopes and incomplete streams. Here the toy representation is narrower than the server interface. The output-limit tag, allowed fields, invented counters and timestamps are fixture conventions. Use the [draft terminal rule](v2/LOCKS.md) to separate damage to the outer record from invalid text inside a verified terminal. Before B an authorized operator still needs the actual schema and version, independent framing check, durable receipt store and trusted runtime observations.

In the two-repository fixture the assistant always selects A. The last of 16 messages is shown at layout 10. A denotes the merged file, which passes the invented primary check. Its contribution has weight 1/8 in the gain. Change only that final receipt.

| Last receipt | Final state | Possible gain, pp |
|---|---|---|
| Complete, content is the JSON string `"A"` | Selected merged | 0 |
| Same content at the 24-token output cap | Selected merged | 0 |
| Complete at the cap, content is the bare letter `A` | Invalid, unit loss | −12.5 |
| Envelope itself lacks its closing byte | Unknown | −12.5 to 0 |
| Prompt count differs by one | Unknown | −12.5 to 0 |
| Intent without a known send, with a recorded ambiguity | Unknown, no retry | −12.5 to 0 |
| Recorded interruption after send | Interrupted | −12.5 to 0 |
| Explicit stop before intent | Unsent | −12.5 to 0 |

Moving the single bare-letter error from the last to the first slot gives **+12.5 pp**. That slot is withheld. Counting malformed answers alone misses the direction. The bounds above give endpoints. In this example the one unknown has only two possible scored losses. A ledger with a missing receipt, broken binding or inconsistent clock cannot be scored by labeling it incomplete.

### Checking the join before the average

The full-size mixed fixture alternates the better arm by insertion order in the selection map. Reconstruct that order from the fictional rank inputs before regenerating labels. During development both roster order and first appearance in the dispatch sequence produced a zero average but disagreed with the draft. The [comparison](response_lab.py) now retains those mistakes as negative controls, together with a canonical JSON reordering. They are counterexamples to a verification shortcut. They do not imply a defect in the draft scorer or a mismatch in observed XQ6EU replies.

| Order for alternating the invented preference | Repositories differing out of 30 | Responses differing out of 240 | Gain, pp |
|---|---:|---:|---:|
| Selection rank | 0 | 0 | 0 |
| Roster | 12 | 96 | 0 |
| First message per task | 16 | 128 | 0 |
| Sorted JSON keys | 16 | 128 | 0 |

Each permutation still assigns 15 repositories to each direction. All four normalized digests differ. Conversely, a changed output-limit marker can change the raw digest without changing any decoded decision. Check the separate raw receipt, UID-to-body relation, terminal cause and projection before accepting agreement. The fabricated hashes identify bytes under a stipulated root. They cannot prove receipt custody, server provenance, absence of reuse or access authorization.

[Tests](test_response_lab.py) exercise five stop types at every slot, verify the unsent suffix and reject later activity. Deletion, duplication, adjacent transposition, clock reversal, request substitution and content damage have separate controls. There is no file input for real observations.

~~~sh
python3.11 -ISB research_review/response_lab.py
python3.11 -ISB research_review/test_response_lab.py -q
~~~

## Could a service that ignores the issue produce stable switches?

**SYNTHETIC DATA. Additional design check outside the unfiled A-KG packet.** The [schedule](v2/STUDY.md) already discloses that the first physical file and the first arm are confounded within a repository. The following example quantifies this limitation without changing the study, randomizing new codes for a real sample or selecting tasks. It gives no estimate of actual service behavior.

Consider two services without access to code, issue content or verdicts. One always selects the first displayed option. The other selects the first displayed option on the earlier request of every adjacent pair and the second on the later request. This is a hypothetical alternating position preference over a continuous sequence of completed requests. An endpoint with no state or variability across requests need not have it. The predicate "earlier" is a property of the execution sequence. It is absent from the prompts.

In the [full synthetic fixture](position_alias.py) all 30 invented primary checks pass only the merged file. The unchanged checks accept both. Both services have an overall gain of zero. The fixed service makes no physical switch in 120 issue pairs. The alternating service **switches in all 120**, with 60 improvements and 60 deteriorations. For the latter, every repository has a constant physical selection across all four displays in each arm. The unchanged check misses every switch. These figures come from two offline ledger reductions of fabricated events. No model or project has been run.

### Why counterbalancing can leave a residual

Let d be the loss of the previous file minus the loss of the merged file on the primary test. It is +1 for merged-only passes, −1 for previous-only passes, and 0 for equal verdicts. Let u be +1 for polarity 0 and −1 for polarity 1. A policy can depend on the first printed letter j and whether this is the early or late request in the pair. Write x = +1 for selecting the first option, −1 for the second, and 0 for a terminal invalid. The same four responses must apply across all tasks. Define

    k = (x[A,early] − x[A,late] + x[B,early] − x[B,late]) / 4.

Within either first-letter level, each arm has one early and one late decision with opposite physical orders. The common losses and the invalid contributions cancel. For polarity 0, withholding puts the previous file first on the early request and the merged file first on the late one. Polarity 1 reverses both. Thus the single repository contrast is k u d, and the mean gain in points is 100 k Σ(u d) / n. This covers all 81 deterministic rules in this restricted class. The fixed service has k = 0, the alternating service has k = 1. The result requires complete schedules and known verdicts. Do not assign missing positions zero, or apply this bound to other kinds of drift or issue-dependent behavior.

### Size of the effect in a finite thought experiment

For k = 1, condition on counts a, b, c of merged-only, previous-only and tied verdicts. Among n = a+b+c distinct repositories assign m = ceil(n/2) to polarity 0. If x, y, z of those come from the three groups, the gain is 100 [2(x−y)−a+b] / n. Count each combination by C(a,x) C(b,y) C(c,z) with x+y+z=m. This counts all balanced allocations for fixed verdicts. A frequency interpretation additionally assumes exchangeable allocation of the opaque codes independently of the cases.

| Synthetic verdict counts a / b / c | Possible gain in points | Balanced allocations | Allocations reaching magnitude ≥10 points |
|---|---:|---:|---:|
| 5 / 0 / 0 | +20 only | 10 | 10 |
| 10 / 0 / 0 | 0 only | 252 | 0 |
| 5 / 0 / 5 | −50 to +50 | 252 | 252 |
| 15 / 0 / 15 | −50 to +50 | 155,117,520 | 72,299,070 |
| 30 / 0 / 0 | 0 only | 155,117,520 | 0 |
| 15 / 15 / 0 | −100 to +100 | 155,117,520 | 72,299,070 |

The ten-point cut illustrates scale. It is neither a decision threshold nor a p-value. With five merged-only tasks, assigning three of them polarity 0 and two polarity 1 leaves a 20-point mean. Reversing the service rule reverses that sign. With 15 merged-only and 15 tied tasks, 46.61% of the allocations reach magnitude ten points under this deliberately extreme policy. These are proportions of assignments under stipulated behavior. They do not predict how many tasks will qualify or how a model will respond.

Report the [planned precedence cells](v2/strata.md) next to the directional switches, file-verdict table and invalid counts. Physical stability within arms and opposite choices between arms do not identify a semantic response to an issue. A service can match the same observable pattern through order alone. Do not use this demonstration to transform the primary gain, remove a polarity group, redraw codes, or authorize data access.

From the repository root, run the following offline checks. The [tests](test_position_alias.py) compare all 81 rules with the proposed scorer under both polarities and all four verdict pairs, enumerate allocations directly through ten tasks, and independently verify exact first and second moments for all 5,455 nonempty verdict compositions through 30 tasks.

~~~sh
python3.11 -ISB research_review/position_alias.py
python3.11 -ISB research_review/test_position_alias.py -q
~~~
