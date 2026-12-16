# Does the contrast persist after excluding projects with visible examples?

Prospective supplement, 15 December 2026. The [source audit](../exposure/README.md)
motivated two nested exclusions before outcome review. Keep the ten-project
[transfer comparison](../transfer/README.md) primary. For each profile repeat
the guarded free Edit comparison on these projects.

* **Eight** exclude U08 and U10, whose upstream suites use visible doctests.
* **Five** also exclude U03 and U04 with worked examples and U05 with listed
  spellings. Retain U01, U02, U06, U07 and U09.

Report both installations together, then each separately. Side 0 is the older
release for U01 and U02 and the released default elsewhere. Side 1 is the newer
release or changed default. These indices precede the display letter swap.

**Joint** keeps the frozen software checks. **Separating** identifies a mode
only if every independent call whose two answers differ matches that mode
(`details.groups.different`). There are 8–16 such calls per project. Failures
on shared behavior, options and source tests can disappear under this rule.
Identification alone cannot establish software quality. Both rules keep every
assignment. Invalid deliveries retain the installation. A valid file matching
neither mode earns zero for both endpoints.

Within each project the Raw, Masked and Confirmed denominators per endpoint
are 100, 20 and 40 tenths. Halve these for one installation. For the paired
Raw minus Masked contrast subtract five times the Masked numerator from the
Raw numerator and divide by the Raw denominator. Each Masked call enters
once. Equal project masses preserve pairing. Apply the original ≥5 point
preservation target and strict 5 and 2.5 point repair loss margins.
Confirmed is a separate explicit request control. JSON splits its responses
by requested preservation or repair and distinguishes valid matches from
guarded fallback. Explicit KEEP overlaps the valid response categories.

These overlapping subsets cannot isolate the effect of documentation or rule
out other exposure. They support no significance test or population claim.

## Offline use

From the repository root, test with synthetic assignments and frozen fixtures.

```sh
python3 -B -S -m unittest paper.astra_next.sensitivity.test_exposure
```

Only after **both waves close** and the [grader](../transfer/grade.py) and
[scorer](../transfer/score.py) verify the complete files, run either command.

```sh
python3 -B -S -m paper.astra_next.sensitivity.exposure
python3 -B -S -m paper.astra_next.sensitivity.exposure --json
```

The reader checks `transfer/results.json` for both profiles before opening
`transfer/grades.json.gz`. It matches every assignment to the planned order
and checks the three guarded project tallies against the summary. Input
digests identify the files. Verification of the original receipts remains
with the frozen replay. No logs, submitted code or services are needed.
