# Independent offer-order recount

Run from the checkout root with Python 3.11 or newer. The checker uses only the standard library. It reads files locally and imports no collector, planner or scoring code.

~~~sh
python3 -I -B -S paper/astra_next/menu_recount/verify.py --plans
python3 -I -B -S paper/astra_next/menu_recount/test_verify.py
~~~

The first command verifies the [registration](../menu_order/PROTOCOL.md) against 45 prior plans and both frozen menu plans. It rebuilds all 1,280 requests from the two original [clarification](../clarify/README.md) rosters. It checks the three permutations, exact prompt and schema bytes, generation settings, trial IDs, ordered plan hashes, source bindings, schedule, token limits and prior overlaps. Each profile has 640 requests, 320 distinct prompts, eight repeated texts and eight repeated full requests. This mode reads no response archives.

The tests use two complete synthetic profiles in memory. They cover order and availability effects, tied predictions, invalid responses, shared owners, elapsed time, a corrupted result, changed events with recomputed seals, and dispatch order.

After both archives are sealed and the final ledger and result have been written, run

~~~sh
python3 -I -B -S paper/astra_next/menu_recount/verify.py --sealed
~~~

This repeats the plan checks, requires both seals before opening either event archive, validates the receipt chains and serial schedule, and checks the ledger against the preceding compact ledger. It recomputes the complete tables from responses before comparing every field of [the scorer's](../menu_order/score.py) published result. A discrepancy exits nonzero.

In the primary comparison each of 160 triplets contributes three ASK indicators in protocol order. A is Unavailable with ASK last in the descriptions, B is Unavailable with ASK first, and C is Standard with ASK last. The order change is A−B and the availability change is C−A. The checker also derives their difference from the eight possible patterns using 2A−B−C. The directional prediction requires a positive order change and a strictly positive difference. This applies separately to Qwen3 (primary) and Granite (secondary).

The checker does not open live journals, analyze incomplete runs, revalidate all predecessor receipts or independently establish wall-clock accuracy. The estimates describe the recorded decisions on the fixed project set.
