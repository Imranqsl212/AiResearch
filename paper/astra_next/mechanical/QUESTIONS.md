# Ask for a behavior, with a concrete input

In the [option sweep](README.md), 40 of 548 combinations retain two edits after the visible-output filter. Twenty-four concern sorting and sixteen concern truncation. In 30 cases the proposals agree on the observed input. In the other ten, the installation itself produced the displayed result. Either proposed change alters that result, which is all the filter requires in this case.

Only the installation and one change belong to the original task. The third implementation is a tool proposal that can survive the filter. The written requirement may exclude it. When in doubt, a client could be asked about an informative input. These examples were constructed after inspecting the ambiguities. The [checker](probes.py) compares the three implementations per family on fresh inputs. Its 30 [executions](probes.json.gz) cover two inputs with three sorting functions and eight inputs with three truncation functions. An inconsistent, unrecognized or unresolved answer goes to review. The [model clarification study](../clarify/README.md) is separate.

## Are equal neighbors allowed?

Returning false on an ascending list with a repeated entry is consistent with requiring strictly increasing values or checking a different ordering. One Boolean answer cannot select among three behaviors in the worst case. Two answers suffice.

| Candidate | [137, 137] | [137, 211] |
|---|---|---|
| Ascending, equality allowed | true | true |
| Strictly ascending | false | true |
| Descending, equality allowed | true | false |

Both inputs have minimum length for an informative result. An empty or singleton list passes all three. If the client has already confirmed a change, the second question alone distinguishes the two proposals.

## How should a long word affect the suffix?

With a three-character limit, what should come from the six characters **a xx b**?

| Candidate | Answer | Reason |
|---|---|---|
| Skip the long word | a b | The next word still fits. |
| Clip the prefix | a x | The limit cuts a word in two. |
| Stop at the long word | a | Keep only the preceding complete word. |

Let k denote the positive integer limit. Use ordinary spaces as separators and omit explicit mode arguments. For any k at least three, the string formed from a, a space, k−1 copies of x, a space and b distinguishes all three behaviors. Its length is k+3. The three returns are a followed by a space and b, the first k characters, and a.

**Why no shorter input works.** Trimming outer spaces can only shorten a probe. If the first word fails to fit, stopping immediately falls back to the same clipped prefix as the character rule. Otherwise the two word policies can differ only if at least one word fits before a rejected word and another fits after it. Through the rejected word, the input must already have at least k+1 characters. Collapsing original spaces can only decrease the size used for the fit check. A later word needs at least one separator and one more character. Two retained words separated by a space also require a budget of at least three.

For a shortest input the accepted prefix has length r from 1 to k−2. Every space is single, the rejected word has length k−r and the last word has one character. With both ends of the prefix occupied by letters, the number of ways to place nonadjacent spaces is the r-th Fibonacci number with first two terms 1, 1. Summing gives F(k)−1 distinct space patterns that can work. Repeated letters can merge two answers. Using distinct letters leaves every possible separation intact. The offline check enumerates the space patterns through the first distinguishing length for each of the eight budgets found in the ambiguous cases. See the [verified outputs](questions.json).

The result assumes a reliable client choosing among these three implementations. It gives no guarantee about user burden, answer reliability or correctness of a different program on unseen data.
