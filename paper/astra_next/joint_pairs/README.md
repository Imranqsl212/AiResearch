# One and Edit on the same pairs

From the repository root, use Python 3.11 or later. Both commands run offline
with the standard library. The first compares [counts.json](counts.json) byte
for byte. Add `--print` to emit the reconstructed JSON on standard output.

~~~sh
python3 -I -B -S paper/astra_next/joint_pairs/verify.py
python3 -I -B -S paper/astra_next/joint_pairs/test_verify.py -v
~~~

Each row fixes language, profile (`t` Qwen, `g` Granite), view and contrast.
Each task, installation and displayed producer contributes one pair of
presentations, shared by One and Edit. The low and high match counts give
the producer that many tenths of target mass. Python Confirmed instead
orders the other mode and then the producer, with certainty. JavaScript
has only one confirmation per context. Ties and masked histories are excluded.

| Field | Number of pairs |
| --- | --- |
| `pairs` | All contexts in the row |
| `one_good`, `edit_good` | The respective interface delivers the other mode first and the producer second |
| `both_good` | Both succeed on the same context |
| `one_same` | One succeeds and both raw Edit replies are byte-identical |
| `one_tool` | One succeeds and the designated editor can implement both choices |
| `one_decoder` | One succeeds and a perfect lookup from Edit text to the same editor's actions can implement both choices |
| `different` | Raw Edit replies differ, across the entire row |

The lookup can vary by row and context. It sees exact UTF-8 reply bytes,
including whitespace and rejected replies. It cannot see which presentation
elicited them. This is an upper bound fitted to these pairs. A switch needs
one eligible Python edit on the displayed probe with joint success, or the
JavaScript Boolean editor's primary eight-example success. Keeping is always
available. Invalid delivery keeps the installation. A valid file that passes
neither mode gets no credit.

[The verifier](verify.py) pins the four run seals, the independent Python
[ledger](../recount_transfer/README.md), the two [JavaScript grade archives](../js_transfer/README.md)
and the [Python](../mech_audit/README.md) and [JavaScript](../js_bound_check/README.md)
editor controls. It joins trials to sealed receipts and checks displayed
cards, binding letters, source hashes, interface evidence and complete grids.
It trusts the archived test outcomes and delivery classifications. It runs
no submitted code. The rows reuse tasks and should be read separately.
