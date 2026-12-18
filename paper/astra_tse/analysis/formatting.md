# How much of the interface gap could parser rejection explain?

The comparison is retrospective. The original strict reader and the previously specified secondary one still determine the reported results. The bounds here ask what any treatment of **the saved rejections** could do while keeping usable replies fixed. A new prompt or a fresh completion falls outside that question.

## Two ceilings and a comparison

Fix a task, installation and menu assignment. There are two replies with opposite targets. Let H count correct replies, U count unusable replies and E indicate that both raw strings are identical.

* Grant a correct answer to each rejection independently. This gives H + U. If a usable reply chose the other value, the error persists. This calculation grants privileged access to the target.
* Require a deterministic interpretation for each rejected string, using only this fixed context and the exact text. Its maximum is H + U − I(U = 2 and E = 1). An identical rejection on the two sides can satisfy just one of the opposing requests. Otherwise every rejected string has its own key and can be assigned its target. A rejected string cannot also be a usable response in the same context.
* For comparison, a lookup that may also reinterpret usable values reaches 2 − E. This is the unrestricted [reply-only bound](decoder.md). Removing the restriction on usable replies can both improve on the second calculation and fall short of the first. The first allows identical rejections to receive different interpretations.

The two assignments have separate keys. Thus each ceiling can be attained simultaneously in its two pairs by a lookup fitted directly on the four observed targets. A site passes when both ceilings reach two. The keys may also vary across sites. The result is an exact maximum on the archive. It estimates neither future performance nor the effect of deploying an improved parser.

## Checks on the recorded prompts

Among 240 explicit Qwen3 literal replies, 186 are correct, 23 choose the wrong available value and 31 are unmatched. The 23 errors occur on 20 different sites. Even full credit for the 31 leaves at most 40 successes. Requiring the same output on identical input reduces this to 39. At Jinja2 (R022) the requests in positions 528 and 530 have the same menu and opposite tickets. The returned string is True in both. It denotes neither of the offered values, None and False. The other labeling succeeds. The fixed secondary reader raises the empirical count from 28 to 32. It leaves the same two upper bounds. Qwen3 letter choices give 50.

On the visible decks the deliberately generous bound for Qwen3 literal replies is 12, or three if repeated rejections have to agree. That last value can exceed the corresponding letter ceiling of one even when the two observed counts are zero. A better result with letters on explicit tickets does not order the two interfaces under every way of using their replies.

The distinction matters most with Ministral. Its strict reader rejects every literal reply. Giving every rejection the correct answer would make every installation pass in both tasks. Deterministic interpretation of identical texts instead yields maxima of 19 explicit and four inferred successes. The secondary reader leaves 15 and three respectively as maxima if its own usable choices must be honored.

## Evidence files

[The block table](../results/formatting.csv) gives the four scores and indicators for each combination of series, task, reader and installation. [The totals](../results/formatting.json) also classify all literal replies, including the masked prompts. Spelling means exact agreement after trimming outside whitespace. Equivalent means the same typed scalar with different spelling. Literal, letter, assignment and call count new matches under the secondary rule. Unresolved denotes a remaining rejection. Flags for fences, unquoting, a quoted call and other arguments overlap these categories. Treating a call as evidence about a proposed value does not certify its syntax as an edit. No text from a model is run.

From the root of the source package, use these two commands.

~~~sh
python3.11 -B -S -m paper.astra_tse.analysis.formatting
python3.11 -B -S -m paper.astra_tse.checks.formatting
~~~

The first uses the protocol graders and counts conflicts. The second reconstructs choices from the original prompts and receipts, assigns both possible values to every free key, and checks all 588 rows and their totals. This requires 10,584 assignments across the three bounds. The two readers share raw inputs. The 588 rows include alternative scores on the same records.
