# What did the editor change?

**Secondary diagnostic fixed locally on 15 December 2026.** The [Python transfer study](../transfer/README.md) was collecting responses. Design used only sources, instructions, grader code and constructed examples. No model replies, grades or execution receipts were inspected. This procedure changes no endpoint, pairing, scope, threshold or stopping rule. A complete readout requires both sealed profiles and verified primary grades.

## A control that bears on difficulty

How many reference changes require a body difference in the supplied solution? Compare each of the ten projects in both directions. Feed the installed text, the opposite reference and, when available, a one-token change to the declared option default through the original parser and splice procedure. Compare the resulting function trees.

| Projects | Directions | Opposite changes body | Opposite changes only the designated default, allowing documentation | Literal flip matches opposite tree ignoring documentation |
|---|---:|---:|---:|---:|
| U01–U02, releases | 4 | 4 | 0 | No designated option |
| U03, recursive call | 2 | 2 | 0 | 0 / 2 |
| U04–U10, other default changes | 14 | 0 | 14 | 14 / 14 |

All 20 self-copies reconstruct the installed bytes exactly. Six of the 20 opposite excerpts differ by a single option token even with docstrings included. In the seven projects in the last row, each simple flip suffices for a match to the opposite tree when the function docstring is omitted. The [controls](controls.json) include both directions. These are syntactic comparisons of supplied solutions. Other correct solutions may exist.

The U03 release calls its own camelize(string) in the branch for a false uppercase setting. Changing only the default to false makes the same branch recur on the same nonempty string. The other reference explicitly passes true in this call. In the reverse direction leaving this explicit argument in place after changing the default can have the same effect as omitting it. A tree difference alone cannot establish a defect.

## Classes fixed before inspection

Use all Edit assignments for each profile separately, including incorrect, repeated, invalid and truncated responses. The first two steps below use the original admission rule. The comparison unit for code is the **inserted excerpt**, after the splice restores the permitted module context. A respondent can submit just the function. No proposed program runs in this analysis.

| Class | Decision |
|---|---|
| Format (invalid) | No valid KEEP or fenced source under the original finish and parser rules |
| Rejected | A parsed replacement fails the original splice checks |
| KEEP | The explicit instruction to leave the code unchanged |
| Identical | A submitted function yields the same inserted bytes as the start |
| Same AST | Bytes differ but the full function syntax tree agrees |
| Doc | Only the initial function docstring differs in the tree |
| Option | After ignoring that docstring, only the designated default expression differs, and it matches the opposite reference |
| Other header | Body agrees after removing the docstring, but a remaining declaration change does not qualify as Option |
| Body | The statement tree differs after removing the initial docstring, with or without header changes |

These classes partition assignments. Whitespace and comments outside the inserted function can disappear at the splice. Parse trees ignore positions and most comments, collapse alternative spellings, and retain annotations, strings and expressions. The procedure omits only the initial top-level function docstring when comparing bodies. It retains nested definitions. A formatter can change bytes without changing the tree. Docstrings are observable, annotations can affect execution, equal trees can interact with different contexts, and a large rewrite can preserve behavior. A changed body is evidence of a different statement tree. Its success depends on the [joint grade](../transfer/README.md#scoring).

Overlapping flags report changes in body, docstring, declaration apart from default expressions, any default expression, and a flip of the designated option even alongside other edits. A narrow one-token flag requires Option, an unchanged docstring, and exactly one token substitution at equal token length. Tokenization uses the standard Python tokenizer, skips comments and nonterminating line breaks, and normalizes indent, dedent and logical newline spelling. Two other flags compare the inserted bytes and the tree excluding the docstring with the opposite reference. The ledger uses the original trial identifiers and never republishes answer text.

## Readout and denominators

The focal diagnostic is Qwen3 Raw. Retain Granite as well. Each profile contributes 200 Raw, 40 Masked, 200 Count, 200 Posterior and 80 Confirmed deliveries. Among the latter, 40 explicit instructions require a change and 40 require retaining the installation. Within each of the three 200-row evidence views, 80 favor a switch, 80 favor retaining and 40 tie. Membership in a preferred-action group concerns the stated probability model. It is independent of the actual response.

Tabulate the classes, admitted behaviors and scores per view. Keep all scheduled assignments. A valid file can meet the installed requirement, the other one or neither. Separate invalid responses from files that failed both. If b is the chance in tenths of needing a switch, credit b toward repair only for the alternative. Credit 10−b toward preservation only for the installed behavior under strict scoring, also for an invalid answer under guarded delivery. The same two scoring rules have identical repair numerators. Use the original full endpoint denominators even when breaking contributions down by class.

For each class take its Raw numerator and subtract five times its Masked numerator. Dividing by 1,000 yields that class’s additive contribution to the guarded Raw minus Masked proportion. The factor five puts the denominators on one scale without creating new observations. All class contributions sum to the primary comparison. Class membership can itself change with the prompt. This decomposition cannot identify why a model retained a file or what a rejected submission would have done.

Show individual project counts, explicit confirmations, both release projects, U03 and the seven cases differing only by a default after documentation removal. These three strata reuse all ten projects. No project population, user intent, source memorization or independent repair mechanism is estimated.

## Reproduction

These checks use only the standard library, control code and public inputs.

~~~sh
python3 -B -S -m paper.astra_next.edit_shape.study
python3 -B -S -m unittest -q paper.astra_next.edit_shape.test_shape
~~~

After both complete archives and the primary score are available, run the following from the review root. The first export adds --write once. This writes results.json and readout.md exclusively. Subsequent replays compare both files. The analyzer uses the no-execution mode of the original grader, compares inserted hashes, assignment IDs, totals and endpoint masses, and stops on a discrepancy.

~~~sh
python3 -B -S -m paper.astra_next.edit_shape.study --sealed
~~~
