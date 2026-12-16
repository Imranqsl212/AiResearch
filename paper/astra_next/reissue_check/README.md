# How four readings fail on the selected histories

The two supports in the [reissue protocol](../reissue/PROTOCOL.md) force at least one miss in 21 for Granite and two in 30 for Qwen3. Here is a proof using only the preceding Raw choices and the literal prompts. The [checker](audit.py) imports no study code. It reads the old panel receipts, the proposed [sampling weights](../noise_floor/certificates.json) and, in design mode, the draw and both rosters. This is a check of the **test design**. The last command below measures subsequent answers separately.

## Two paths in a decision tree

The C35 inputs contain a Go CSV example. In each of the two selected contexts the code, installed mode, displayed output, runner and all other text remain fixed. The only varying field is ten executed letters. Read the request and executed columns left to right and mark a bit for each match. All 60 words in each context are different. The actual labels to reproduce are the original answers A and B. Holding the producer fixed makes this equivalent to imitating follow versus invert.

Each path in a deterministic four-query tree observes a subset of positions. Pad unused queries with arbitrary unread positions, carrying the same action to all children, so every path reaches four distinct positions. A leaf then contains exactly the histories sharing those four bits. We enumerate all 210 possible sets of positions containing any particular history in such a cell. Call a projection pure if no other history in its cell requires the opposite answer. History numbers refer to the one-based canonical deck. Position numbers refer to the displayed order, starting at one.

**Granite.** Among the 21 selected histories, only rows 47 and 59 returned B. Their words are 1010001010 and 1010010100. No pure projection contains both. Each separately has seven pure projections. To reach separate leaves, the two rows must first diverge on the same query. The only possible divergence positions in a pure projection of 47 are 6 and 8. For 59 they are 7 and 9. The sets are disjoint. Thus the two leaves cannot both be pure, even if each next query depends on previous answers. A single pure projection of 47, predicting B on its cell and A elsewhere, makes just one error.

**Qwen3.** Among the 30 selected histories, only rows 15 and 57 returned A. Their words are 0001011010 and 0110000101. Every four-position projection of each includes at least one B and excludes the other A. They must reach two different leaves, each costing at least one mistake. Always choosing B attains two mistakes.

As a separate check of sharpness, we reconstruct 21 and 20 candidate decision rules, respectively, from the certificate’s exception lists over all 60 rows. The checker tests whether each is expressible by a tree of depth at most four. It tries all first splits and recurses on both children until each has a single label. Mixing these maps with their prescribed weights limits disagreement on **each** history to the rate in the table. Thus no other choice of audit weights within the same context forces a higher rate.

## What can be inferred from a private reissue?

| Selected context | Support | Minimum discrepancy | Fresh calls | Upper bound for all matches |
|---|---:|---:|---:|---:|
| Granite C35/00 | 21 | 1/21 | 76 | (20/21)^76 < 0.024526 |
| Qwen3 C35/01 | 30 | 2/30 | 54 | (14/15)^54 < 0.024099 |

The claim is conditional on the original choices. It requires fresh independent draws with replacement, hidden from the responder except for the queried bits. Conditional on the past, a randomized tree is a mixture of deterministic trees on that draw. Multiplying the conditional bounds gives the last column. The sum is below .05. Any mismatch or invalid reply leaves that profile inconclusive. The proof does not cover free global features, advance knowledge of the draws or an average rather than a maximum query cost. Identical decisions need not indicate good code selection or explain how the decisions were made.

## Reproduction

From the repository or extracted review root, run

~~~sh
python3 -I -B -S paper/astra_next/reissue_check/audit.py --eligibility
python3 -I -B -S paper/astra_next/reissue_check/audit.py --design
python3 -I -B -S paper/astra_next/reissue_check/test_audit.py -q
~~~

The design check independently decodes the rejection sampler, verifies the old panel seals and compares the full request payload bytes for all 130 assignments. None of these commands opens new answers. The tests use an in-memory synthetic receipt chain for the final stage.

Only after both archives are sealed, run

~~~sh
python3 -I -B -S paper/astra_next/reissue_check/audit.py --sealed
~~~

This adds checks of event hashes, response identities, eight-block sequencing, deadlines and counts of identical choices and text. It requires both complete seals and makes no decision on a partial run. No checks here can authenticate the entropy source, secrecy, service behavior, other experiments’ schedules or absence of caching.
