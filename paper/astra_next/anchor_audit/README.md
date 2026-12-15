# Historical V2 anchor audit

This independent offline check reads only `plan.json` and `responses.jsonl` from
`analysis/runner_history_panel_20261208_v2/`. It uses Python 3.9+ and the
standard library. From the repository root, run

```sh
python3 -B paper/astra_next/anchor_audit/audit.py
python3 -B paper/astra_next/anchor_audit/audit.py --json
python3 -B -m unittest discover -s paper/astra_next/anchor_audit -v
```

[The checked readout](readout.md) contains all integer endpoints and both input
digests. The test suite compares the default CLI output to that file.

## Reconstruction

The plan reader hashes the raw archive and decodes only the ID, model, effort,
prompt and prompt hash in each trial. It expects the original pretty-printed
V2 layout. The response join checks both hashes, the setting, unique IDs,
successful status and exact KEEP or SWITCH actions. All four settings have
the same multiset of public prompts.

A history holds the exact program blocks in display order, task input,
named current runner, both ordered requested rows and fixed wording. The
installation and the producer of the displayed output complete the context.
The producer is the unique program matching that output. Eight exact public
source/input signatures have hand-derived outputs, verified by separate
standard-library calculations in the tests. No archived code runs. The
sealed installation request remains unknown. Y is 1 when the chosen program
equals the producer. KEEP chooses the installed program and SWITCH the other.

For each runner, count agreement between its ten requested and executed
entries. C1 and C9 vary the current runner while fixing the other at five
agreements. O1 and O9 do the reverse. Each history supplies a single
execution row per runner and level. Substituting one such row into a
five/five baseline constructs each candidate. Moving between endpoints of
the same family changes exactly that runner's executed line. Moving from C
to O generally changes both. Every observed extreme text matches its
reconstruction byte for byte, and all 1,024 factorial extreme texts are
distinct within a setting. Of these, 512 have an observed action. The
remaining 256 calls are pairs on 128 distinct five/five texts, excluded
from the contrast.

## Populations and sharp bounds

For each selected context, compute
`D = Y(C9) − Y(C1) + Y(O1) − Y(O9)`. Its range is −2 to 2. Divide each
reported integer endpoint by the denominator in its row to get a mean.
The O anchor contains exactly the 128 contexts observed under both O arms.
The C1 and C9 anchors each select the 128 contexts with that arm observed.

Across 64 histories, 38 have two complete quartets each. The other 26 have
two triples and two singletons each. This gives 180 contexts with any
extreme observation. The ordinary union weights them equally. The history
union weights each history equally, then each observed context within it
equally. Its integer weights are two for a context in a two-context history
and one in a four-context history. The denominator is 256. The factorial
population adds 76 entirely unseen contexts to the ordinary union, crossing
every history with both installations and both producers. The quartet row
conditions on the 76 complete contexts and requires no imputation.

The algorithm enumerates binary completions within each context and combines
their attainable weighted sums. It checks that every integer between the
endpoints occurs. The tests independently realize the lower endpoint in
every population at once by filling missing C1 and O9 actions with one and
missing C9 and O1 actions with zero. Reversing the fill realizes all upper
endpoints. These completions respect all observed actions and correspond to
valid KEEP or SWITCH decisions on distinct public texts.

## Interpretation and counterexamples

The O and union lower bounds are strictly positive for Luna high and both
Sol settings. Luna low admits either sign. The factorial population admits
either sign in **all four** settings. Thus even a positive lower bound on
the observed union cannot establish a positive factorial effect. The raw
four arm means use different contexts. Their signed sums, in readout column
order, are 0, 127, 125 and 129 divided by 128. They answer a different
question from the matched contrasts.

There is also a shortcut that scores +1 on every factorial quartet. Use Mica
for configparser and statistics and Jade for decimal and textwrap. Follow the
producer exactly when the selected runner has more than five matches. This
policy ignores the runner named in today's observation. The archive always
pairs each task with the same current runner, so the policy follows only in
C9. The tests demonstrate this on all 256 contexts. Varying the named
runner within task would distinguish this shortcut from genuine use of the
name. This construction makes no claim about which policy generated the data.

The bounds describe possible completions of this finite table of recorded
actions. They impose no link across missing actions and give no sampling or
rerun uncertainty. Some identical neutral prompts received different
answers, so treating each archived action as a stable model propensity would
require additional assumptions. Producer choice alone does not establish
success on the sealed request.
