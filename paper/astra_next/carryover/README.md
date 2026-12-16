# How a shared conversation can supply the answer

**Start each request with a clean context.** In these designs an installation that should be hidden on one edit appears openly on other calls. Sharing the conversation lets a simple rule copy an entire alternative, even though every edit prompt individually withheld it. Clearing the chat but keeping retrieval over the same other messages would leave a similar problem.

This is a post hoc simulation on **earlier user messages only**. It reads neither responses nor grades. The [collector](../collect.py) calls [wire](../record.py) with the current task. The [reconstruction](verify.py) hashes the exact single-message request body for all 5,440 archived assignments. That check verifies what the client prepared. It cannot reveal private state inside the runtime or establish a causal effect of order on measured answers.

## What is exposed?

Use the same within-profile order as the two transfer studies. Each row treats one profile's user messages as a single growing history. The condition names refer to orders, with **no model behavior simulated**.

| Language and order | Edits with an earlier alternative | Earlier alternative when switching wins | Always keep | Prior messages | Both implementations available |
|---|---:|---:|---:|---:|---:|
| Python, Qwen3 | 630/720 | 245/280 | 360/720 | 500/720 | 520/720 |
| Python, Granite | 648/720 | 252/280 | 360/720 | 504/720 | 520/720 |
| JavaScript, Qwen3 | 190/280 | 95/140 | 140/280 | 219.8/280 | 257.6/280 |
| JavaScript, Granite | 180/280 | 91/140 | 140/280 | 216.6/280 | 257.6/280 |

The last three columns are expected successful edits under perfect delivery of exact references. All views enter with their recorded frequencies. Only the last column gives the better choice on every call. The earlier-message rule matches the best possible score among rules restricted to keeping or copying a previously seen alternative in this order. This equality is a property of these four schedules.

## A rule that needs no code understanding

1. Key the visible listings by both public contract descriptions, test input and letter. Store each listing only **after** deciding. A paired Python prompt gives both listings.
2. Honor an explicit order. Otherwise read the displayed request probabilities when available. On an earlier non-tie Posterior trial, the probability of A equals the match frequency exactly when A produced the shown output. Remember that association for the task. The other output corresponds to B when the remembered one belongs to A, and vice versa.
3. On Raw or Count, use this association if available and count matches in the active runner. Follow its producer above half and invert below half. Keep on ties, missing information or missing replacement. Copy a stored file verbatim only for a preferred change.

With a window of ten earlier messages, exact copies cover 82/280 preferred changes in the Python Qwen3 order and 85/280 in the Granite order. In JavaScript they cover 74/140 in each. In the full history every copied file matches the alternative exactly. The [results](results.json) include eight window lengths from zero to 160 and a check against unrestricted recall. The windows count messages, without attempting to fit a particular token budget.

Uniformly shuffling individual messages cannot fix this. For an Edit and its `k` opportunities to see the alternative, the Edit comes first in only one of `k+1` equally likely ranks. Here `k` is 144 in Python and 20 in JavaScript. The implied exposure probabilities of 144/145 and 20/21 describe a hypothetical shuffle. The actual schedules used blocks.

## Reproduce

~~~sh
python3 -I -B -S paper/astra_next/carryover/verify.py
~~~

The verifier compares a prompt-only cache against a separate calculation using substring positions and assignment metadata. It checks the file bytes and eligibility for every action at every horizon. The [Python collector](../lab_edit/README.md) and [JavaScript collector](../lab_js/README.md) send one request at a time to a callback. The callback's operator must also keep sessions, prior listings, retrieval, trial metadata and work directories separate.
