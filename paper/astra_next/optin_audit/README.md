# Offline opt-in audit

For the constructed controls, see [feature collisions](FEATURES.md) and the [separate check of every control receipt](../optin/CONTROL-RESULTS.md#check-the-result).

From the repository root, run either command with Python 3.11. The second also
requires `paper/astra_next/optin/executions.json.gz`.

```sh
python3.11 -IBS paper/astra_next/optin_audit/verify.py
python3.11 -IBS paper/astra_next/optin_audit/verify.py --sealed
```

Both commands write one JSON object to stdout and exit nonzero on a failed
check. The verifier uses only the standard library. It treats all source files
in the records as data and does not import project or experiment code.

For U03–U10, the verifier reads `upstream/cases.json` and
`upstream/provenance.json`. Each of 13 examples contributes an omitted option
and both explicit choices. An explicit choice fixes the corresponding output
for both clients. The verifier adds every row in `independent/holdout.json`
and `suite_strength/witnesses.json`, then deduplicates within project by
`[args, kwargs]`. Duplicate inputs must agree on both labels. Input and output
equality use compact, sorted, ASCII JSON with finite numbers, so `false`, `0`,
`0.0`, and `[0]` are distinct. U09 takes text and length as separate arguments.

For each distinct input, one legacy client and one new client request their
respective outputs. A deterministic function of the arguments alone can
satisfy at most one client on each distinguishing input. Always returning
the release output attains this bound. The resulting minimum of 150 errors
in 1,122 requests applies to these equally weighted pairs. Of 561 inputs,
263 omit the option. Separately, 15 of 562 selected tests pass on the release
and fail on the alternative in `trees/references.json`.

The sealed check requires all 64 project, policy and order combinations. It
checks the module hash, status, full test map, exact set of SHA-256 call IDs,
both typed outputs, and each reported option addition. An option supplied by
keyword or position is already bound. Both orders must match the same
expectations. Policy totals count each project once. A joint success requires
both clients to receive all desired outputs and every selected test to pass.
This checks receipt consistency against the recorded labels and references.
It cannot establish how the receipts were produced.
