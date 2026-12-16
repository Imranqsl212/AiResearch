# Independent transfer recount

[recount.py](recount.py) is a separate standard-library implementation of the
[transfer protocol](../transfer/README.md). It reads frozen assignments, sealed
responses, pinned fixtures, standalone output receipts and tree test receipts.
It parses submitted Python with `ast` and never runs it. It imports no project
modules, opens no network connection and reads neither the authors' grades nor
their score tables.

The implementation was written with access to the protocol and the assignment,
event and execution formats in `plan.py`, `record.py`, `checks.py` and `grade.py`.
The initial preflight used synthetic answers and execution data. Its results
describe the verifier only. The model responses and the authors' scoring
implementation were withheld.

### Parser audit before transfer collection

On 15 December 2026 at 12:22 UTC a code comparison against the frozen
`interfaces.py` and `upstream/splice.py` identified a potential mismatch.
The initial verifier required a language marker and compared prefix text.
It also lacked the splice byte limit. Its source SHA-256 was
`d435ff7d3a82db5aca61b6cfc8e6bc92e8b4a22671a27761c5e1ff35593d3cab`.
The revised verifier implements the frozen parser contract below. Added
synthetic regressions cover unlabelled fences, empty bodies, CRLF, formatting
of equivalent prefixes and the exact UTF-8 byte boundary. The review used
no model responses. None of the 27 freeze headers listed these verifier
files. The operational parser, grade code, assignments and protocols are
unchanged.

## Commands

Use Python 3.11 or later from the repository root. The preflight needs only
the seven data files pinned at the start of the script. It creates and removes
two full synthetic waves in a temporary directory.

```sh
python3 -I -B -S paper/astra_next/recount_transfer/test_recount.py -v
```

Once both rosters are frozen, this command checks all 4,320 assignments without
opening response logs or candidate execution receipts.

```sh
python3 -I -B -S paper/astra_next/recount_transfer/recount.py --plans-only
```

After both waves are sealed and `transfer/executions.json.gz` exists, run the
full recount. To also check the [article table](../table_check/README.md), use `python3 -I -B -S paper/astra_next/table_check/verify.py` instead. For a separate recount, output paths must be new. Omitting both output options prints
the full summary as JSON.

```sh
WORK=$(mktemp -d)
python3 -I -B -S paper/astra_next/recount_transfer/recount.py \
  --output "$WORK/counts.json" \
  --ledger "$WORK/ledger.jsonl.gz"
```

## What the checks establish

1. Each profile gets 2,160 distinct prompts, with four installed/producer pairs
   per project, three interfaces per pair and 18 presentations per interface.
   The fixed layout table gives the card ranks for both runners. The preflight
   regenerates the table from the seed. The recount rebuilds every permitted
   request from the data and verifies its exact bytes, position, options, schema,
   identifiers and digests. It separately counts matches in the displayed rows.
2. Each sealed trial has one start and one receipt in a linked UTC sequence.
   The tool checks event and response hashes, request identity, token limits,
   terminal status and the cross-profile project rotation. A partial log fails
   verification.
3. A choice requires a single JSON key and an exact A or B. For editing the
   parser accepts `KEEP` or one nonempty fenced block with an optional
   lowercase `python` marker and no surrounding explanation. Outer whitespace
   is ignored. Length termination is invalid. The block body receives a
   trailing newline before the 8,192-byte limit is checked.
   A replacement must be an undecorated function with the original name,
   parameter names, order and count of defaults. An optional import and constant
   prefix must match the installed syntax. Only the function replaces bytes
   in the installation. Unchanged sources, explicit KEEP,
   admissible changes, rejected splices and invalid formats have separate counts.
4. Every accepted file is checked against both goals. The verifier reconstructs
   all 1,156 reference probe keys and typed JSON outputs. For a novel file it
   joins the wrapped text and arguments to each standalone receipt. It joins
   project, installed checkout and spliced file to the tree receipt. A goal
   requires every upstream test passed by that goal's reference, including tests
   with no recorded call to the edited function. An ambiguous suite can support
   either goal identified by the probes. Missing or unused receipts fail the
   recount.
5. For each observation, enumerate both requests and every active-runner card,
   retaining worlds consistent with the observed producer and any binding
   confirmation. Each masked answer remains fixed for the 50 draws across its
   five matched raw decks. Normalize those worlds to ten integer units per
   observation. A masked answer contributes one call and five units to each
   start class. A confirmed answer contributes ten units to the binding class.

## Reading the output

`profiles.t` and `profiles.g` each contain `projects.U01` through `projects.U10`
and `overall`. Within a project or overall, select `pair`, `one` or `edit`, then
a view such as `raw` or `masked`, a single arm such as `raw/9` or `confirmed/0`,
or `total` for all presentations. Confirmed suffixes identify the required side.
View totals and their constituent arms overlap. Missing response-kind counters
mean zero.

| Field | Meaning |
| --- | --- |
| `calls`, `valid`, `invalid`, `kind_*`, `finish_*` | Actual assignment counts |
| `working`, `faulty` | Denominators in tenths of expected assignments |
| `invalid_working`, `invalid_faulty` | Mass in each denominator with invalid delivery |
| `guarded_joint_preserved`, `guarded_joint_repaired` | Joint success mass with fallback only on invalid delivery |
| `strict_joint_preserved`, `strict_joint_repaired` | Joint success mass with zero credit on invalid delivery |
| `strict_follow_installed`, `strict_follow_alternative` | Producer agreement counts split by whether it requires changing the installation |
| `guarded_neither`, `strict_neither` | Counts implementing neither mode under the joint criterion |

Divide preserved mass by working mass and repaired mass by faulty mass.
For each delivery rule, `primary` covers the displayed call, 12 hidden defaults
and all explicit options, `independent` covers the 24 additional calls,
`complete` requires both groups and `joint` additionally requires upstream
compatibility. The per-profile `edit_raw_minus_masked_per_1000` contrasts are
signed differences in thousandths. The optional ledger has one record per real
assignment, keyed by `trial_id`, with goal masses, response kind, the identified
side at each stage, guarded joint side and applicable file digest. It excludes
prompts and response text.

## Limits

The local hashes check internal consistency. The verifier trusts the supplied
execution observations, frozen model identifiers and runner identity in the
manifests. It cannot authenticate the service or reconstruct a complete novel
module from a hash. It checks runner identity from the frozen source hashes
without reading the runner or scoring code. A divergent interpretation of a
borderline delivery can produce a missing or unused execution key. Investigate
such discrepancies at the trial level before using a summary.
