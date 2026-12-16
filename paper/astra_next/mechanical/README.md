# Can a small tool implement a switch?

Changing one default token works in **15 of 16 directions** across eight projects with a documented option. The failure comes from a recursive call in inflection. Preserving the old recursive argument restores all 16 directions under the behavioral tests. This intervention needs the parameter name. A separate procedure without that list implements 15 directions and declines one. Neither procedure updates the docstring. The [documentation audit](../doc_examples/README.md) found stale claims or examples in eight directions.

A [two-client control](../optin/README.md) checks a different service. Supply the option at the boundary for a client who asks for it. Keep the default for other callers. Test nested calls separately.

[Protocol](PROTOCOL.md) · [Reference results](controls.json) · [Policy calculations](policies.json)

A direction is one project and an order to switch a specified starting implementation to the other behavior. These are constructed controls on the projects that motivated the tool. The two remaining projects compare published releases of Pydantic and Click. Neither generates a proposal. They remain in the all-project denominator.

## Run the controls

~~~sh
python3 -B -S -m paper.astra_next.mechanical.control
python3 -B -S -m paper.astra_next.mechanical.policies
python3 -B -S -m paper.astra_next.mechanical.probes
python3 -B -S -m paper.astra_next.doc_examples
python3 -B -S -m unittest -q paper.astra_next.mechanical.test_control
~~~

The [tool](rule.py) reads the installed excerpt. It flips each unbound Boolean default or exchanges decimal and hexadecimal base literals individually. It proposes 22 variants across 20 installations. One omitted self-call contributes a 23rd source for comparison. The [grader](control.py) reuses verified references and records 1,071 additional isolated file and input combinations plus 17 project test runs. Each replacement passes through the same parser, insertion and [joint assessment](../transfer/README.md#scoring) as an Edit submission.

The original camelize calls itself without the uppercase option inside the branch selected by false. Setting the default to false keeps entering that branch on the same string. The 29 omitted and 17 explicit false calls failed with RecursionError. Seventeen explicit true calls ran normally. Spelling out true inside the recursion restores behavior. In the reverse direction that argument is already present.

## Which setting should change?

Keep only candidates whose output differs from the installation. If today’s result differs from the installation, also require that exact return. The only ambiguity on the original inputs concerns is_sorted on [3, 5, 5, 7] when equal neighbors are allowed. Making the comparison strict returns false. Reversing the ordering also returns false. Only the former satisfies the alternate requirement. Language specifying ascending order can distinguish them. The ambiguity concerns the output filter alone.

Of 302 frozen inputs with no keyword arguments, 121 give the same result from both references. Treat each of the 181 distinguishing calls in turn as visible. The option tasks contribute 137. Crossing both installations and both producers gives 548 scenarios. Many reuse identical code. This sensitivity analysis overlaps the grading inputs.

| Service on the eight option tasks | Original, pass / 32 | Varied, pass / 548 | Varied, declined | Varied, neither behavior |
|---|---:|---:|---:|---:|
| Named literal change | 30 | 502 | 0 | 46 |
| Named with recursion preserved | 32 | 548 | 0 | 0 |
| Only unambiguous candidate | 30 | 508 | 40 | 0 |
| First eligible parameter | 30 | 524 | 0 | 24 |
| Last eligible parameter | 32 | 532 | 0 | 16 |

Choosing the last parameter works on the original calls. Varying the input exposes sixteen failures in python-slugify, where preserving word order can also change the return. See [the distinguishing questions](QUESTIONS.md). The unambiguous rule happens to be correct whenever it acts here. Outside a proposal family containing the correct implementation that property can fail.

## What the fixed policy delivers

Compute the probability of a faulty start from the displayed output, installed return and current runner’s log. Change only when this probability exceeds one half. This requests 64 changes across 160 Raw situations on the option tasks. Score each delivery under both targets with the trial probabilities. Each column of 800 tenths represents expected mass over the same 160 assignments.

| Tool | Changed | Preserve / 800 | Repair / 800 | Expected success |
|---|---:|---:|---:|---:|
| Named literal | 64 | 640 | 450 | 68.125% |
| Named with recursion preserved | 64 | 640 | 480 | 70% |
| Unambiguous | 60 | 650 | 450 | 68.75% |
| First | 64 | 640 | 450 | 68.125% |
| Last | 64 | 640 | 480 | 70% |

The unambiguous tool gains 10 tenths of preservation over the named service but sacrifices 30 tenths of repair. Always keeping gives preservation 100%, repair 0% and success 50%. Including both real release migrations gives expected success 66% with the named service and 65% with the unambiguous one. An ideal implementation of all ten would achieve 70% under this policy. The [model comparison](policies.py) separately replays recorded One choices with the option `--sealed` after both profiles close.

## Evidence boundaries

Standard replay executes no candidate. To repeat live checks on an empty scoring copy, provision the [isolated tree runner](../trees/README.md), keep the [reference bank](../transfer/controls.json.gz) and original plans, then invoke `mechanical.control --execute-in` with the work directory and `mechanical.probes --execute-isolated`. Existing evidence files are write-once. The automatic tool and the model grader have separate candidate caches. No live client was asked. No model saw these test results.
