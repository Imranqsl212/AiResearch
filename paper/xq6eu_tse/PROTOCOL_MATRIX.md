# What XQ6EU fixes and what the archive can establish

Start with [the saved form](../caller_study/revision/intent/osf_answers.json), [the public response comparison](evidence/registration.json) and [the answer index](results/protocol_fields.csv). The index has one row per API answer slot, including six empty arrays. Its digests cover UTF-8 JSON values using sorted keys, compact separators and literal Unicode. These are audit digests for locating changes. The five original commitments retain their separate byte definitions. The status labels refer to portions of the evidence. They give no blanket certification.

| Field suffix within 344 | Check | Residual limit |
|---|---|---|
| 2, 4, 14, 17, 27, 32 | Simulation, directional estimand, earlier data access, no blinding and no causal interpretation. See [chronology](CHRONOLOGY.md). | Earlier outcomes shaped the design. The new replies are the prospective part. No independent clock covers all prior reading. |
| 38 | In S8, `paper/caller_study/revision/intent/package.py` assembles an ordered list of messages. `accelerator.py` enumerates this list after the offset. The model gets a single user turn. The [exposure check](EXPOSURE.md) verifies which data generate that message. | The opaque key is positional within a run, mode and profile. The file has no separate literal array of opaque identifiers. The full semantic UID is available to the scorer. No evidence reveals training exposure. |
| 40, 44, 51, 58 | [Thirteen lanes](results/protocol_clock.csv) match every generated position. All 2,076 messages in each primary lane have distinct text. Every retained supplementary launch follows the final primary terminal, despite overlap among supplementary lanes. | Three profiles share messages. Supplementary repeats intentionally reuse messages. Counting distinct messages within a lane does not justify treating launches as independent. |
| 47, 53, 55 | The [eligibility analysis](results/context.json), [pinned versions](results/roster.csv) and [event sequence](results/timeline.csv) give the observed population and clock evidence. | Convenience panel. Unverified historical quota balance. The public record of registration precedes inference. Local modification times do not prove a freeze. |
| 62, 66, 71, 75 | See [typed execution comparison](design.py), [case witnesses](results/cases.csv), [independent integer calculation](forward.py) and [paired intervals](results/contrasts.csv). | The reference expresses a simulated requirement. The interval measures project composition sensitivity under exchangeability. |
| 77, 79, 81 | [Every control margin](results/controls.csv), [primary population and bounds](results/bounds.csv), further evidence restrictions below. | Failure of the copy-B control constrains interpretation. Original-loader unknowns stay unknown. |
| 83, 86 | [Secondary comparisons](results/order.csv), [recorded settings](results/runtime.json), [supplementary schedules](results/coverage.csv), [model audit](MODEL_AUDIT.md). | The loader differed from its default. The audit matches artifacts and reported counts within the stated scope. It has no transcript of the exact rendered token IDs. |

The [deviation log](DEVIATIONS.md) records the effects of public approval timing, client setup, loader and service limits. The direct links in the field index refer to the new draft's directory.

## Two different kinds of adaptation

The registered files fix the generators, manifests and input panel. They do not separately bind the client execution harness. The final verified calls meet the deterministic explicit-reference check. Earlier failures prompted changes in access to a platform name, serialization of a string subclass and exposure of package data by path. An unrelated model loader option changed before Rnj answered. No model was substituted.

A stricter reader might decline to use either or both adaptations. This [post hoc calculation plan](HARNESS_PLAN.md) was recorded before computing the two additional rows. It applies the missing-loss range in field 344-81 to new evidence restrictions, without changing primary eligibility. The **first two rows** also have a separate [original-scale verification](results/bounds.csv).

| Evidence accepted | Known cells of 90 | Complete projects of 30 | Mean over known cells, pp | Unavailable hidden / stated decisions | Full-panel identification range, pp |
|---|---:|---:|---:|---:|---:|
| Implemented | 90 | 30 | −0.7500 | 0 / 0 | −0.7500 to −0.7500 |
| Require unchanged Rnj loader | 60 | 0 | −0.9063 | 228 / 456 | −33.9375 to +32.7292 |
| Require initial client driver | 81 | 27 | −0.8796 | 72 / 144 | −10.7917 to +9.2083 |
| Require both | 54 | 0 | −1.0069 | 276 / 552 | −40.6042 to +39.3958 |

For each unavailable cell use hidden loss zero and stated loss one at the lower end. Reverse them at the upper end. If the total known contrast is $S$ and $u$ cells are unknown, both ends use all 90 planned cells. The interval in points is $100[(S-u)/90,(S+u)/90]$. The combined restriction affects $30 + 9 - 3 = 36$ cells because P01, P15 and P23 also appear in Rnj. These are deterministic worst-case ranges covering unobserved risks. They answer a different question from paired bootstrap uncertainty. They permit any losses in the unit interval, even if particular choices might be unattainable.

The mean of the available cells changes its population under each restriction. It cannot substitute for the missing settings. See [the exact fractions](results/harness_bounds.csv) and [the script](protocol_audit.py).

```sh
python3.11 -ISB paper/xq6eu_tse/protocol_audit.py
```

## Missingness and completed failures in the verifier

The [primary report](recount.py) checks all three main lanes against the fixed schedule before making any decision. A known planned position must have an explicit state. An unknown result, a server interruption or an unlaunched position contributes its full allowed loss interval at the original weight. An invalid terminal contributes one unit of primary loss and zero control hits when applicable. The signed unit-loss contribution from invalid terminals is reported separately, with a second analysis treating them as unknowns. Here all primary answers were valid. A missing secondary arm within the **main** schedule, or a missing control, blocks a complete-schedule decision even if both H1 loss components remain identified. The optional schedules have no such role.

The [eight regression tests](test_primary.py) alter only in-memory copies. They include no launches at all, an absent terminal, an unscorable project, a missing control, a malformed terminal, the same failure in different block sizes and deliberate inconsistencies. They reproduce two prior reporting faults. Parsing an empty terminal time used to prevent a bounds report. A diagnostic restricted to pairs of valid answers could prevent the unit-loss estimate from being displayed. The primary report now precedes either operation. A discrepancy with a pinned archive, a missing ledger position without an explicit state or a broken launch chain remains an integrity error. No real receipt was removed or reinterpreted.

```sh
python3.11 -ISB paper/xq6eu_tse/recount.py --primary-only
python3.11 -ISB paper/xq6eu_tse/test_primary.py
```
