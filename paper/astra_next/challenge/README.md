# Testing a reading limit with private histories

**Fifty-seven questions suffice to test an eight-position explanation against a responder with at least 95% conditional agreement.** Use fresh histories of ten cards. Accept up to three mistakes or four if the first four answers were all correct. The maximum false rejection probability is 0.023885. The minimum power against that alternative is 0.802453. With one fewer call even the best randomized test of the scores misses 80% power.

This is an exact design calculation developed after the near-tie panel. The [private reissue](../reissue/README.md) asks whether a rule can reproduce a model’s old choices. This design instead asks whether the answers match the **lower-risk program**. None of the models has been evaluated in this new procedure. The [example command](#try-the-audit) uses a scripted rule.

## What the auditor specifies

Fix one of the 16 [panel contexts](../PANEL.md). The two possible programs have different outputs on one displayed input. An independent runner uses a deck of ten cards. Each card selects either the requested program or its alternative. The entire past deck is displayed once. Today’s execution uses a fresh uniform draw and only its true output is shown. For a client equally likely to request either program, following the producer is optimal with six matching cards and choosing the alternative is optimal with four.

Draw the **history** anew for each question, uniformly with replacement among all 420 ten-bit words of weight four or six. Here a one means that the historical execution matched the request. The requested row, other runner, installation, display and labels stay fixed. The current history is independent of everything the respondent knows at the start of that trial. A trial is correct if the delivered answer picks the lower-risk program. Even a perfect score corresponds to only 60% expected success on the latent requirement.

The null comparison is any randomized reader that sees at most d individual agreement bits from this history. It can choose positions adaptively, see all prior trials and change strategies between trials. Unread positions must convey no information. Free access to a tally, record order that reveals the answer, or a cache key identifying the whole message violates that premise. The actual model receives the complete message. Rejecting the comparison class cannot explain the model’s mechanism.

## One rule for each budget

Set one read limit, context and revision before drawing. For one claim, require false rejection probability at most 1/40 and power at least 4/5 when conditional success is always at least 19/20. Fix a maximum of n questions. Reject the reading limit if there are fewer than k errors. At exactly k errors also require perfect answers in the first s positions. Any other completed result is inconclusive. Invalid responses count as errors. Count the first s trials even on repeated inputs. The special treatment of the first positions spends part of a discrete probability mass. They have no privileged scientific role.

| Reads | Best conditional agreement under the limit | n | k | s | Maximum size | Minimum power | Mean calls at null boundary | Mean calls at .95 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1–2 | 3/5 | 11 | 1 | 3 | .022977 | .808295 | 2.97 | 9.01 |
| 3–4 | 2/3 | 15 | 1 | 0 | .019411 | .829047 | 5.93 | 13.67 |
| 5–6 | 31/42 | 24 | 2 | 3 | .024575 | .830672 | 9.04 | 21.45 |
| 7–8 | 5/6 | 57 | 4 | 4 | .023885 | .802453 | 26.67 | 52.59 |

Stop only when every completion would give the same decision. At depth eight, four immediate errors end the test as inconclusive. With 53 initial successes even four subsequent mistakes would pass. This accounts for early stopping in the expected calls at the two independent planning laws. These means do not bound the cost for all other responders. A procedure that tolerates four errors anywhere in 57 calls has size about 2.89%, above the limit.

The 95% alternative is a demanding planning example. A marginal rate of 95% alone does not suffice for the power guarantee. For example, on the 57 potential trials choose five error positions uniformly with probability .57 and make no errors otherwise. Each answer has a .95 marginal since .57 × 5/57 = .05. The chance of rejection is only .43. The five-error paths always fail. See the [proof](proof.md) for the exact condition.

## How the test can be shorter than a deterministic witness

A [fixed test](../adaptive_once/README.md) at depth eight needs at least 98 distinct histories for a guaranteed miss by every **single** deterministic reader. Systematically using all 420 makes the average error at least one in six. Sampling a hidden, independent history from those 420 each time gives a probabilistic test even when the strategy changes. With a demand for perfect responses, 21 private successes have probability at most $(5/6)^{21}=0.021737$ under the limit. At .95 success this has only .341 power. Tolerating some mistakes requires a longer horizon.

| Reads | Minimum with randomization | Minimum deterministic, ordered scores | Minimum deterministic, only the final count |
|---|---:|---:|---:|
| 1–2 | 11 | 11 | 12 |
| 3–4 | 14 | 15 | 15 |
| 5–6 | 23 | 24 | 25 |
| 7–8 | 57 | 57 | 59 |

These minima concern a fixed maximum sample size. They compare tests that see one binary score per trial. A deterministic rule may exploit score order. Tests using a hidden coin or the individual histories for tie breaking do not belong to that deterministic class. The counts follow from an [integer bound](proof.md) and a [second derivation](../challenge_audit/README.md). The rates and planning assumptions are available as [exact fractions](bounds.json).

## A small witness can be a poor random test

Take a smallest set that forces a mistake. Delete any one history. Some allowed reader now gets every remaining row right. Restoring the deleted history forces that particular reader to fail exactly there. Thus the least error under any weights on this set is the weight of its lightest member. Equal weights maximize that error.

| Allowed reader | Distinct histories | Fewest errors | Best correct fraction | Perfect private answers needed at 1/40 |
|---|---:|---:|---:|---:|
| Eight fixed positions | 24 | 1 | 23/24 | 87 |
| Eight adaptive reads | 98 | 1 | 97/98 | 360 |
| Either reader | 420 | 70 | 5/6 | 21 |

On the first two supports, **a 95% responder can belong to the comparison class**. Choose uniformly among the readers that fail on a single designated row. This gives conditional correctness 23/24 or 97/98 on every row, even under a new sampling distribution on that support. No number of draws then provides the size and power separation requested above. This is why the private procedure uses 420 possible messages even though it sends at most 57.

The [fixed](../eight_min/README.md) and [adaptive](../adaptive_verify/README.md) lower bounds require different arguments. The [support file](supports.json) lists every word and loss at budgets zero through ten on these three constructions. The [checker](witness.py) verifies every possible sole-error location separately from the proofs of minimality.

## Try the audit

Offline example from the repository or extracted bundle root, using Python 3.11 or later. Choose an unused writable path **outside** an extracted review copy. The fresh path in the second command stores the illustration. The third verifies its journal.

~~~sh
python3 -B -S -m paper.astra_next.challenge
python3 -B -S -m paper.astra_next.challenge.witness
python3 -B -S -m paper.astra_next.challenge --example ../example-read-eight
python3 -B -S -m paper.astra_next.challenge --check ../example-read-eight
python3 -B -S -m unittest -q paper.astra_next.challenge.test_challenge
~~~

For an authorized new collection, supply a trusted adapter using the [same interface](../lab/README.md). Only the caller can initiate such an experiment.

~~~python
from paper.astra_next.challenge.runner import collect

def audit_new_reader(predict, revision, fresh_directory):
    return collect(fresh_directory, revision, predict,
                   depth=8, task="C35", start=0, producer=1)
~~~

The callback receives prompt, schema and options and returns the raw string and either "stop" or "length". Use isolated requests and keep the private journal away from the tested service. Record the invocation, environment, revision and tested claim before collecting data. The harness archives a parameter and catalog hash, draws one item from operating-system randomness before each call, records the start durably and stops after an ambiguous transport failure. An unmatched call remains unresolved. There is no retry or resume operation. An interrupted sequence supports no rejection. Inspect every started series, including abandoned ones. Do not rerun until a favorable result occurs.

The digest chain detects mismatches with the recorded result. It cannot establish that sampling was private, prove model identity, or exclude deliberate rewriting of the whole journal. A split for multiple claims would require redesigning the constants at the new error budget. The current results do not authorize adaptive selection of settings after inspecting the answers.
