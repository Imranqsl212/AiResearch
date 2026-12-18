# What if the consumer has both labelings?

Internal AI readers proposed this analysis after seeing the one-reply result and the agreement screen. Before the editorial recount they predicted a two-reply bound of 12 installations and 58% expected agreement for Qwen3 evidence, and proposed resolving label disagreements against the display. All comparisons here are retrospective. They add no calls, labels or model families.

## Access and output

Consider a single underlying order or a single evidence condition on an installation. Its two presentations assign letters to the same menu in opposite ways. Give the consumer the common context (including the display), the two menus and the two replies to that **same condition**. Withhold the client letter, deck, changing metadata, responses to the opposite request, and all timing and token counts. The output is one physical binding. Two outputs are scored per site per task. Success requires both outputs to be optimal. This differs from four separately decoded replies.

For letter replies put the presentation listing the displayed binding as A first and the one listing it as B second. This uses only the menus and shared display. AB then means both select the display. BA means both select the other value. AA and BB are disagreements. Retaining only the number of physical votes for the display merges AA and BB.

## Best possible lookups on these records

Write p for the credit on an optimal output, 1 for orders and 0.9 for visible evidence. Credit on the other output is 1 − p. Both underlying conditions have equal weight. A separate fitted table for each site can return both optimal actions exactly when its two response vectors differ. Equal vectors force the same output, worth one optimal action and mean credit 1/2. If D sites among N have distinct vectors, the best complete count is D, the best action count N + D and the best mean credit is

    1/2 + (p − 1/2) D/N.

This argument also covers literal text, including text rejected by the parser. Compute the bound separately for ordered text, ordered **parsed** choices with one rejection symbol, and the unordered multiset of the two parsed choices. These are different information sets. An information-losing transformation cannot increase the number of distinguishable sites. All lookups may use the answers they are scored on. They describe optimistic limits on this finite archive. One draw per prompt cannot bound the underlying probability distribution or a future sequence of draws.

## Shared letter rules

For each completed letter series enumerate all 16 deterministic functions of AA, AB, BA and BB with outputs display (D) or other (O). Restricting AA and BB to the same action gives eight vote rules. Report both the maximum number of optimal actions and the maximum number of sites with both outputs optimal. The objectives can disagree. Show each tied rule and its score on the other task to expose selection. A common rule cannot use package identity, installed side, target, order in the archive or any fields beyond the vector. Separate maxima per task allow different fitted rules. Applying one task's optimum on the other task reuses the same installations and collection history.

Two interpretable rules keep a unanimous decision, then choose D or O on disagreement. Also include both constant actions. An automatic fallback has full coverage here. Comparing its score to a conditional accuracy only makes sense alongside the number of decisions returned by the abstaining policy. No operational effect or deployment cost is identified.
