# What can an implementer recover from a recorded answer?

## Information and score

Fix a package, installed signature, label assignment, displayed binding, interface, task family and everything else shared by two prompts. Use this fixed information as a context key. The differing part is the client letter in a direct pair and the deck in an evidence pair. A downstream rule sees the key and the response string. It sees no varying input field, timing, token counts, request identifiers, position, history of other calls or implicit channel identifying the assignment.

For a direct pair each order has one correct binding. For an evidence pair the objective is expected agreement with a hidden request under the announced sampling law. The two optimal bindings differ. The posterior mass on the better answer is 0.9, including when the display is the less likely request. We also count how often a rule takes the better action. Real client requirements have no known probability here.

## Finite calculation

Let the success probability of the better action in each prompt be p, with p greater than one half. The two prompts have equal weight. For a direct pair p equals one. For the observed decks p equals 0.9. If two response strings agree, the common choice gets credit p on one prompt and 1 − p on the other. Its average is one half. No mixture improves it. If strings differ, a lookup fitted to those two observations can give each its better answer. Its average is p. With C identical pairs among N, the exact in-sample best mean is therefore

    p − (p − 1/2) C/N.

Attainment grants a different table to every distinct context. The table can use outcomes it is asked to explain. The result is an optimistic diagnostic. It offers no trained decoder and no guarantee for future calls. The same argument permits more than two raw output strings, including invalid text. When we charge an invalid answer zero in actual scoring, an unrestricted lookup may still assign it a valid choice.

A package passes the four-part criterion if both prompts succeed under both labelings. A deterministic rule can do this exactly when neither labeling contains an identical pair. The fixed keys for the two labelings differ. Equality in either pair forces a failure, and four separate entries suffice otherwise. A rule using independent private randomness on each invocation can occasionally split equal inputs correctly. Given a repeated string it does so with probability r(1 − r), at most 1/4. Under independent draws, j repeated pairs on one package therefore permit a maximum joint probability of 4 raised to −j. A stateful or coordinated implementation falls outside these claims.

An alternative finite proof enumerates the four functions on the two observed letters. The [standalone reader](../checks/headline.py) performs that enumeration from raw paired records. It obtains targets by trying the two possible requests against all ten card positions. It never imports the primary grader or reads an outcome table.

## Orientation and coverage

For valid binary replies, two equally weighted prompts with opposite optimal actions have three possible outcomes. Both can be optimal, both can be wrong, or the same answer is chosen twice. Write the first two pair counts as B and W. The observed mean success under the stipulated law is

    1/2 + (p − 1/2) (B − W)/N.

The gap from that mean to the best lookup equals (2p − 1) W/N. A reply can distinguish two prompts and point the wrong way. The formula requires two usable responses in each pair.

When invalid answers receive no credit, let V be the usable replies among 2N, H the number of these that choose the better action and M the usable replies among N masked prompts. A masked prompt is reused for both regimes. At p = 0.9 the difference in expected success between visible and masked decks equals

    [0.5 (V − 2M) + 0.4 (2H − V)] / (2N).

The first term values each extra usable answer at one half. The second values alignment with the preferred action. A negative difference can come entirely from rejection. For the letter interface V = 2N and M = N, hence the first term vanishes.

## Interpretation and counterexamples

A client letter can be copied directly. A rule with the observation and authority to read the deck chooses the displayed mode if the majority of the first three cards honors the request and chooses the other mode otherwise. This rule is exact for one and nine matches. It can fail near a tie. A tool with the original prompt can bypass the learned reply entirely.

Even a token count can make two input states distinguishable. An oracle given a different count on each side can assign two actions to a repeated string. This does not imply that one could infer a deck from the length of an isolated new prompt. The audit reports both cases. A ceiling on archived text alone is silent about internal reasoning, access to the original ticket, repeated generation, a conversation or full-system performance.

Changing names, option order or grammar can matter. A successful four-part test therefore demonstrates consistency only across the tested presentations. The main pairwise analysis and recognition of these shortcuts are retrospective. See the [analysis record](decisions.md).
