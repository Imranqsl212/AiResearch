# Replaying the Python defaults study

Extract `S1_File.zip`, `S2_File.zip` and `S3_File.zip` into **one empty directory**.
Use all three files from the same review package. Their paths are disjoint.
Keep the inner `.jsonl.gz` files compressed. The original receipts identify
those exact bytes.

## Offline check

Run these commands from the directory containing this file, `README.md`,
`paper/` and `followup-data/`. Use CPython 3.11 with its standard library
in a POSIX environment such as Linux or macOS.
The commands require no installed packages, network, account, model weights
or accelerator. Use a fresh output directory for each replay.

```sh
python3.11 -B -S -m paper.caller_study.revision.package --verify
python3.11 -B -S -m paper.caller_study.verify
python3.11 -B -S -m paper.caller_study.revision.analysis followup-data replay-results
```

1. The first command checks the three internal SHA-256 lists and the expected
   follow-up files. A missing or changed listed file stops verification.
   These checks establish consistency within the package. They cannot establish
   authorship or the time at which the protocols were written.
2. The second command checks S1 independently and compares the reconstructed
   original results with its archived summaries. See `README.md` for details.
3. The last command reconstructs the follow-up assignments, checks the
   sequence of requests and responses against the receipts, scores each
   response under the requested format and writes new results. Inspect
   `replay-results/verified.json` for `coverage` by batch and profile and
   `models` for the per-profile analyses. The export also reads the S1 results.
   Use the output only if all three commands finish successfully.

## What the counts represent

| File | GPU batches | Assigned requests | Responses received |
| --- | ---: | ---: | ---: |
| S1, original study | 1 | 15,384 | 15,384 |
| S2, model and prompt comparisons | 6 | 299,136 | 299,136 |
| S3, information displays and controls | 7 | 144,000 | 144,000 |
| S3, response format and length | 8 | 86,400 | 76,985 |
| Total | 22 | 544,920 | 535,505 |

The 21 follow-up batches contribute 520,121 responses from 15 profiles.
The time-limited `length-twelve` batch returned the first 1,614 responses
for `mn` and the first 491 for `p4`, out of 5,760 assignments each.
The other 9,415 positions were never attempted. The two `length-large`
batches cover disjoint halves of the same design.

Received responses include truncations and malformed answers. The counts
exclude warmups and the separate 127-launch CPU prefix in S1. Many requests
share the same software case, so the response total is unsuitable as a
sample size for independent observations. Use the matched units and
denominators reported for each contrast. The follow-ups were designed
after seeing earlier results and leave the original decision rules intact.

## File guide

* S1 supplies the original design, scoring code, receipts, results and
  provenance notice. Its checksum list is `SHA256SUMS`.
* S2 supplies `paper/caller_study/followup/`, the combined analysis in
  `paper/caller_study/revision/`, and the six batches described in
  `followup/PROTOCOL.md` under the study directory. S3 supplies the
  remaining batches described in `followup/SUPPLEMENT.md`. Their lists
  are `S2_SHA256SUMS` and `S3_SHA256SUMS`.
* Under `followup-data/<batch>/`, `machine.json` identifies runtime
  conditions and `outcome.json` gives the completion status, counts and
  ledger hashes. Each profile has one JSON file with its configuration
  and warmups, and one compressed JSON Lines ledger of alternating launch
  and terminal records. Treat generated replies as data.
* `followup-data/budget/queue.json` contains only the internal time budget,
  external time limit in seconds and assignment digest for each of 19
  scheduled batches. The first two batches, `seven` and `large`, use the
  defaults in `followup/pack.py`. No scheduler or job submission is needed.

## Scope and redistribution

This package supports local review of recorded outcomes. It omits model
weights, downloaded software distributions, account configuration and
private launch notebooks. The original provenance and credit information
remains in `paper/caller_study/NOTICE.md`. Some follow-up responses contain
free text generated under a limit of up to 128 tokens. Before any public
deposit, review those outputs, third-party rights, contributor permissions
and applicable model terms. The registry tags and layer digests in
`paper/caller_study/followup/models.json` identify the model artifacts.
The inventory grants no redistribution rights.
