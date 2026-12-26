# Readback with fixed and coordinated settings

26 December 2026 UTC. Exploratory plan recorded **after** inspection of the study, model replies, wire differences, all three constructed input lists and original returns, and the earlier release-test screen. These cases were chosen because the same package supplies a complementary operation and the consumer's configuration can be made explicit. We expect a coordinate-order and a separator mismatch to survive an incompatible decoder, while grouping a patch might have no effect after applying it. No such readback results have been measured for this note. It is not a registration, independent replication, probability sample or change to any registered endpoint.

## Fixed scope

Use P11 polyline 2.0.3, P19 dictdiffer 0.9.0 and P21 flatten-dict 0.4.2. Keep every registered withheld input, in recorded order, separate from the 10, 2 and 0 additional arguments selected by the earlier [release-test screen](UPSTREAM_PLAN.md). No replacements. No calibration/check calls in the readback denominators. Keep all original decisions, with both posterior orders, even when the code operation could be determined by other means. No new inference.

Recreate each of the two generated clients and the two explicit calls from the original sources. Compare each typed return tag to the appropriate existing execution or earlier release-test tag. Run both input and file orders in fresh, serial, isolated, resource-limited CPython 3.11 processes under the existing read-only macOS policy. Verify release and wheel digests including six for P21. Test files remain data. Record typed result digests and class names for exceptions. Retain failed and unsupported entries explicitly. No altered projection or sample-size rule in response to a failure.

| Project | Producer output | Consumer |
|---|---|---|
| P11 | Encoded polyline | `polyline.decode(value, precision=5, geojson=setting)`. Each pair's position and order matter. |
| P19 | List of differences from an empty dictionary | `dictdiffer.patch(changes, {})` on a fresh target. Both choices have the same consumer. |
| P21 | Flattened dictionary | `flatten_dict.unflatten(value, splitter=setting)`. Use the same two named separators as the producer. |

Source context from [polyline](https://github.com/frederickjansen/polyline), [Dictdiffer](https://dictdiffer.readthedocs.io/en/latest/) and [flatten-dict 0.4.2](https://pypi.org/project/flatten-dict/0.4.2/). No recommendation about a preferred setting follows from these interfaces.

## Comparisons fixed before measurement

Let $a$ be the chosen file and $t$ the simulated request. For each original input and each combination of $a,t$ compare the producer's typed return with the explicit result for $t$. Then perform both comparisons below. Keep the consumer of the explicit result at the requested setting in both.

1. **Fixed consumer.** Read the chosen output using $t$. This represents changing the producer alone while keeping a downstream convention unchanged.
2. **Coordinated consumer.** Read the chosen output using $a$. This counterfactual requires changing the consumer at the same time or passing metadata. It is not a model action.

Use exact ordered numeric coordinate pairs, normalizing lists and tuples and treating equal int and float coordinates as equal. Do not round, fit a tolerance, or discard duplicates. For mappings preserve key and value types, sequence order and nesting, ignoring only mapping insertion order. Compare class names for exceptional outcomes. Separately compare each readback with the original input, including the explicit side. Report when both producers agree after reading but fail this separate check. Any precision loss survives as a failed input recovery under this rule. Do not treat a difference as proven harm, or a successful round trip as proof of a compliant application.

Report per-project counts under each fixed convention, recovery of the original input, and expected mismatch by arm with the original request weights and equal profile weights. Show an equal-project descriptive mean only within each defined support, keeping 3 projects on the constructed inputs and 2 on the additional arguments. For the posterior row-order change, record different file choices and how many paired output changes survive readback under each convention. Check both orders of the fixed consumer. Publish the index of the first distinguishing constructed case per project, in original order, with a trace to stored choices. No new significance tests or extrapolation to unsupported projects.
