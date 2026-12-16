# What the Python prompts reveal

**Two projects use the displayed documentation as their upstream test source.**
In colour and boltons, the release excerpts reproduce all nine upstream calls
with their expected values. Four distinguish the references. Across all twelve
revisions, these account for 9 of 97 target-calling nodes and 4 of 26
distinguishing nodes (680 nodes collected). The [public pytest audit](PYTEST.md)
maps the other 670 nodes to 154 test bodies. None of 65 statically
recoverable target calls with a return value repeats a complete displayed
sample or literal doctest. Indirect tests can exercise further inputs.

The [suite selectors](../trees/suite.py#L23-L25) and
[doctest driver](../trees/child.py#L77-L93) fix the test to the original
docstring, even when the prompt shows a changed default. The adjusted
snippets retain five calls verbatim and add the old default explicitly to
four, preserving the displayed answers. The [acceptance rule](../trees/check.py#L7-L13)
requires the tests passed by each intended reference. Thus all nine calls
are required for the release side, only the five shared calls for the changed
side. The colour import is a tenth node without a target call.

The [runtime follow-up](../call_trace/README.md) covers every selected node. The 88 pytest nodes that reached the target made 148 calls to the released function and 153 to the other version. None repeated the first argument of a displayed sample or literal docstring call as the same typed value. The nine doctest calls remain visible.

## Project evidence

Each project contributes one deliberate sample, 12 further default calls
and 24 independent calls. U03–U10 also have 26 explicit overrides each.
H and I count calls separating the two behaviors among the 12 and 24.
Tree counts show calling nodes / all nodes, followed by distinguishing
nodes in parentheses, in revision order. L numbers refer to the decoded
function excerpt in [cases.json](../upstream/cases.json), counting from 1.

| Project | H | I | Tree | Visible evidence and limits |
|---|---:|---:|---|---|
| U01 Pydantic | 6 | 16 | 17/35 (0), 18/36 (1) | Both releases show regexes. L13–20 in the newer excerpt explains split rules. No worked calls. |
| U02 Click | 7 | 13 | 1/16 (0), 16/31 (10) | New L16 compares the backspace marker, itself independent input 7. The literal gives no return pair. |
| U03 inflection | 9 | 13 | 6/455 (5) | L10–13 demonstrates both casings on `device_type`. Counterfactual L10,18,23 states the old option in examples and changes default prose. L28 changes recursion too. |
| U04 more-itertools | 5 | 8 | 1/1 (0) | L18–21 shows both tie answers. Release `is_sorted([1, 2, 2]) → True` exactly matches supplemental pool `late_tie`, outside the 13-call subset. The adjusted call adds `strict=False`. |
| U05 Python-Markdown | 4 | 8 | 2/2 (1) | L7–15 lists the spellings. All 22 independent strings lower to listed tokens. All eight separating ones are case variants of the displayed `"None"`. Two others are null inputs with options. |
| U06 Jinja | 6 | 9 | 9/9 (4) | L8 changes the documented radix 10 to 16. L19 illustrates `"42.23" → 42` in a comment. A shared result 42 alone is weak evidence. |
| U07 TextBlob | 6 | 11 | 3/3 (1) | L11–12 describes both branches. The entire released excerpt matches the independent alphabet anchor. No worked target call. |
| U08 colour | 6 | 8 | 4/5 (2) | L15–16 and 20–21 change to explicit `force_long=False`. L25–26 and 28–29 remain exact. L25 has the same channels and value as hidden example 8. |
| U09 python-slugify | 6 | 10 | 15/82 (0) | L12–14 names options. Full module L190–195 also exposes the caller forwarding options. No worked target call. |
| U10 boltons | 8 | 12 | 5/5 (2) | L4–5 revises default prose. L12 and 20 add `groups=False`. L10,14,22 stay exact. Four independent unique-input cases share the empty result only. |

## Distinct types of reuse

* **Exact typed calls.** Across either snippet, no literal doctest with the
  same positional arguments, keyword arguments and a matching expected
  value occurs among 120 hidden defaults, 208 overrides or 240 independent
  calls. The [additional pool](../suite_strength/witnesses.json) has one
  such match in 68. On each side, 12 of 16 worked calls have fully literal
  arguments and results. The other four use nested calls or callable
  options. Their source and expected text can still be matched to doctests.
* **Equivalent values.** U08 shows `(0.23,1.0,1.0) → '#3bffff'`. Hidden
  `[0.23,1,1]` has the same numeric channels and output on both sides.
  Two derived overrides reuse those channels with different options.
  Sixteen other overrides reuse the deliberate sample's arguments. Only
  one override per project matches the sample output for a fixed producer.
* **Weaker overlap.** Three independent first arguments occur as entire
  source literals (U02 marker and U05 null twice). Twenty-eight independent
  expected values appear in worked examples across the same project,
  specifically 24 Booleans and four empty lists. Literal counts exclude
  docstrings, include defaults and annotations, and treat a list as one
  argument. They do not count individual digits or arbitrary substrings.
  Of [22 evidence anchors](../independent/sources.json), three overlap
  release excerpts (U07, U08 partially, U10), plus U09 in its full module.
  Repeated rules can make distinct fixtures easy.

## Matched displays

Per profile, 2,160 transfer prompts form 120 groups of 18. Each pair prompt
shows both sources. One-source choices and edits show the installation.
Of 720 edits, 72 show the original upstream doctests and 72 the adjusted
versions. All 1,000 clarification decisions show the sample. The 40 tickets
omit it and explicitly name the requested mode. Twenty-two module locations
show paths only (two have one choice). The 84 complete-module edits cover
U01, U07 and U09 only. The audit also compares 400 forecasts, 480 prior/cost
choices and 240 Python authority prompts. Authority quotes both proposed
values, with 80 table prompts giving the mapping directly. Its 64 fictional
tile prompts per profile are excluded.

Within fixed project, installation, producer and interface, transfer,
forecast and module edit displays are byte-identical outside the designated
history, tally, probability and confirmation fields. Clarification also
varies price and availability. Source, sample and layout changes cannot
alone explain within-group differences. Attention to the same source can
still interact with these fields. Between installations, projects or
interfaces, the visible information differs. A planned prompt establishes
availability only. This audit infers neither use nor training contamination.

For sensitivity, report paired contrasts excluding U08/U10, then excluding
all four worked-example projects and U05. Split by installation and compare
independent separating calls alone. Drop U04 `late_tie` from the extra pool
and U08 example 8 with its overrides. In a new study, cross the same
evidence with masked documentation and use unseen external test bodies.

## Offline verification

Run from the repository root using the Python standard library.

```sh
python3 -B -S -m paper.astra_next.exposure
python3 -B -S -m unittest discover -s paper/astra_next/exposure -t .
```

The default recomputes and byte-checks [snapshot.json](snapshot.json).
`--json` prints the recomputation. Only frozen rosters, manifests, fixtures,
reference data, named source files and portable pytest facts are read by
default. Add `--archives PATH` to verify the public tarballs too. No
evaluated code is run.
Both profiles' prompt and request hashes are checked. In each project's
`prompts`, add `excerpt_line_offset` to a function line for its prompt span.
Witnesses use raw edits, one match and producer 0. For example, U08 release
prompt `8c779c985f5e…` L33–34 shows the RGB match, and U10 release
`68e345ba30e4…` L23–24 shows the ungrouped case. The snapshot gives full
hashes, roster positions and changed lines. Fixture indices are zero-based.
