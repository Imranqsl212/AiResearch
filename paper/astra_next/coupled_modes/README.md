# Does the same reversal reach the file?

**The JavaScript editor almost never delivered both lower-risk behaviors in a pair.** With Posterior, Qwen3 selected both on 24 of 56 pairs. Its replacement replies were identical on 23 of those 24. Between 22 and 24 such repeats are inevitable given the counts in each task. The observation alone gives little evidence that the editor lost information preferentially on the selector’s best cases.

This is a post hoc analysis of the [Python pilot](../transfer/README.md) and the [adapter study](../js_transfer/RESULTS.md). Each comparison uses four distinct calls. There is no communication between the selector and the editor.

## Which requests are paired?

Hold task, installation, displayed producer, profile and evidence format fixed. Use one and nine agreements, or four and six, with the same active runner. First the lower-risk decision is to invert the displayed mode, then to follow it. Call this pattern **IF**. For explicit Python orders, put the order opposing the producer first, followed by the order specifying it. JavaScript has only one explicit order per context and supplies no such pair. Omit all ties and masked evidence. In total the [paired records](results.json) use 3,136 calls for 784 pairs of presentations, grouped into 18 comparisons. Repeated uses of a task are dependent.

- **One** counts IF pairs with the mode choice. **Edit** counts IF pairs using delivered behavior under the guard. A file satisfying neither contract cannot contribute an IF pair.
- **Same** counts One IF pairs with identical full Edit responses. The bracketed range gives the minimum and maximum possible at fixed within-task counts.
- **Apply** counts One IF pairs where the [Python tool](../mechanical/README.md) or [adapter tool](../js_handoff/README.md) can implement the change. One side of each pair needs a change and the other needs preservation.
- **Decode** counts One IF pairs on which a perfect decoder seeing only Edit text and shared context could achieve IF with that same tool. This requires both different replies and an available edit. It gives full credit for arbitrary differences in text regardless of their meaning.

### Python, 40 pairs per row

| Profile | View | Match counts | One | Edit | Same [range] | Apply | Decode |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 1 and 9 | 1 | 0 | 1 [1,1] | 1 | 0 |
| Qwen3 | Raw | 4 and 6 | 0 | 0 | 0 [0,0] | 0 | 0 |
| Qwen3 | Count | 1 and 9 | 0 | 0 | 0 [0,0] | 0 | 0 |
| Qwen3 | Count | 4 and 6 | 0 | 0 | 0 [0,0] | 0 | 0 |
| Qwen3 | Posterior | 1 and 9 | 14 | 0 | 11 [10,13] | 10 | 1 |
| Qwen3 | Posterior | 4 and 6 | 6 | 0 | 6 [5,6] | 3 | 0 |
| Qwen3 | Confirmed | Opposite orders | 16 | 0 | 14 [13,16] | 10 | 2 |
| Granite | Raw | 1 and 9 | 0 | 0 | 0 [0,0] | 0 | 0 |
| Granite | Raw | 4 and 6 | 0 | 0 | 0 [0,0] | 0 | 0 |
| Granite | Count | 1 and 9 | 0 | 0 | 0 [0,0] | 0 | 0 |
| Granite | Count | 4 and 6 | 0 | 0 | 0 [0,0] | 0 | 0 |
| Granite | Posterior | 1 and 9 | 7 | 0 | 7 [7,7] | 5 | 0 |
| Granite | Posterior | 4 and 6 | 6 | 0 | 6 [6,6] | 4 | 0 |
| Granite | Confirmed | Opposite orders | 8 | 0 | 8 [8,8] | 5 | 0 |

### JavaScript, 56 pairs per row

| Profile | View | Match counts | One | Edit | Same [range] | Apply | Decode |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Raw | 1 and 9 | 0 | 0 | 0 [0,0] | 0 | 0 |
| Qwen3 | Posterior | 1 and 9 | 24 | 1 | 23 [22,24] | 18 | 0 |
| Granite | Raw | 1 and 9 | 1 | 0 | 1 [1,1] | 1 | 0 |
| Granite | Posterior | 1 and 9 | 10 | 0 | 9 [8,10] | 10 | 1 |

### What do the exceptions look like?

* On C09, installation 0, producer 1, Qwen3 One followed IF. The editor changed the comments option in the reverse direction. The literal Boolean tool could not switch this installation.
* On C15, installation 1, producer 1, Granite One followed IF. Edit returned a module and KEEP, both realizing the installed behavior. The two strings permit a fitted decoder to choose differently.
* On C27, installation 0, producer 0, Qwen3 Edit correctly reversed the camel-case expansion option. One followed the display twice. This was the only Edit IF pair. There was no Qwen3 One IF pair in that task under this presentation.

## What did the task margins force?

Fix two events with counts `a` and `b` among the `m` contexts of a task. Their joint count can range from `max(0,a+b−m)` to `min(a,b)`. Place the events as far apart or as close together as possible to attain either end. Sum those sharp limits across tasks. This is a comparison of binary event tables compatible with the two margins. It makes no claim that interchanging replies would remain valid program behavior. There is no assumption of exchangeability and no significance test.

The matching question can sound dramatic. No One IF pair was also an Edit IF pair. But even the **maximum** possible overlap was zero for every row given the task totals. The substantive observation is that a whole pair of correctly directed deliveries is rare. A free choice between working alternatives and an executable replacement impose different demands.

## Why a zero overlap cannot explain the entire gap

At `n` and `10−n` agreements, one IF pair earns `10+(10−2n)` tenths of expected success. FI earns `10−(10−2n)`. Both constant policies earn ten. Set `n=0` on opposite confirmations. For an arbitrary delivered pair, failed files contribute zero. Over `N` pairs with `A` lower-risk, `W` higher-risk and `B` failed individual deliveries,

    expected success in tenths = 10N − 5B + (5−n)(A−W).

The advantage of One plus tool over the fitted Edit text ceiling is especially simple. Count `T` IF and `V` FI pairs after applying the tool. Let `D` be pairs with different Edit replies, giving the lookup an IF pair on each such context. Then

    advantage in tenths = (10−2n)(T−V−D).

Equivalently count IF pairs after the tool that have identical Edit replies, subtract pairs with different replies outside these tool IF successes, then subtract FI pairs after the tool. For JavaScript Posterior the three counts are 18, 5, 0 for Qwen3 and 9, 6, 0 for Granite. The resulting advantages are 104 and 24 tenths. Overlap cancels. The margin comparison and the conditional example analysis therefore answer different questions. Treating them as two independent pieces of evidence for an internal mechanism would count the same behavior twice.

## Offline audit

From the root of the checkout or extracted review copy, run

~~~sh
python3 -B -S -m paper.astra_next.coupled_modes.study
python3 -B -S -m unittest -q paper.astra_next.coupled_modes.test_study
~~~

An [independent implementation](../joint_pairs/README.md) reconstructs 144 counts from the four sealed archives. Each result row stores four trial IDs in order of interface (One then Edit), with the lower level of support for the producer first. `F` means following, `I` means inverting, and a dash means neither contract. The analysis checks the original rosters and sealed replies and uses existing behavioral grades. Separate full replay checks execution receipts. Neither path executes a submitted program.
