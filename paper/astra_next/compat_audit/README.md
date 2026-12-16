# Reconstructing the compatibility controls

Run these checks from the repository root with Python 3.11 or later. The verifier reads data only. It imports no study modules, makes no network requests and executes neither upstream code nor submissions.

~~~sh
python3 -I -B -S paper/astra_next/compat_audit/controls.py
python3 -B -S -m unittest paper.astra_next.compat_audit.test_controls
~~~

The [verifier](controls.py) recovers the 52 study calls from the literal table in [fixtures.py](../migrations/fixtures.py) with Python's AST reader. It reads another 96 calls from the frozen [holdout](../compat_checks/holdout.json). All 148 input strings are distinct. For every input, a local rule predicts both results before the verifier examines any execution receipt.

| Project | Different on displayed call | Different on 12 hidden study calls | Different on 24 hidden independent calls | Same across releases |
|---|---:|---:|---:|---:|
| Django | 1 | 7 | 14 | 15 |
| packaging | 1 | 6 | 16 | 14 |
| Rich | 1 | 8 | 18 | 10 |
| Tabulate | 1 | 5 | 12 | 19 |
| Total | 4 | 26 | 60 | 58 |

The Django rule uses Unicode normalization, character classes and boundary trimming. The packaging rule replaces characters by a regular expression. Rich doubles bracket matches or rejoins pieces with an escaped opening bracket. Tabulate uses Python floating-point conversion on comma-free text. In 0.8.8 a successful conversion after comma removal also accepts overflow and unusual spellings of infinity. Both versions restrict nonfinite values in inputs without commas.

## Check each identifier

~~~sh
python3 -I -B -S paper/astra_next/compat_audit/controls.py --list
~~~

The command emits 296 JSON lines sorted by byte identifier. Each line identifies the project, release tag, zero-based call index, positional and keyword arguments, and expected typed result. Index 0 is the displayed call, 1–12 are hidden study calls and 13–36 are independent calls. The identifier is the SHA-256 digest of compact ASCII-escaped JSON for the wrapped program and call. The program includes the pinned imports, helper text where needed, exact function excerpt and entry-point adapter. Retaining the explicit Unicode option matters even when it equals the default.

The audit requires exactly the reconstructed identifiers, a successful return for each, and the predicted JSON value. Booleans are distinct from integers. It checks the recorded Python version, hashes of both producer files and the decompressed ledger digest. A successful replay verifies consistency of the stored controls. It cannot attest to the original runtime independently.

## Optional source comparison

~~~sh
python3 -I -B -S paper/astra_next/compat_audit/controls.py --archives /path/to/cache
~~~

Supply the eight local source archives named by revision plus `.tar.gz`. This mode checks every regular file against the revision's aggregate manifest, verifies the target module and license hashes, reconstructs the neighboring file list, and reads exact line spans from the archived modules. No files are extracted to disk.

Each project's 37 arguments were also compared with string literals from its target module, Python files under the top-level test or tests directory, and examples in the target function's docstring. Across 3,747 file visits, no exact match was found for the corresponding project. Unchanged files count once per release. The comparison cannot exclude dynamically constructed calls, exposure in other sources or prior training exposure.

## Reconstruct the assignment before scoring

~~~sh
python3 -B -S -m paper.astra_next.compat_audit.roster
python3 -B -S -m unittest paper.astra_next.compat_audit.test_recount
~~~

The [roster check](roster.py) enumerates each project's factorial design and sorts by three seeded keys. It uses a fixed independent table for the runner layouts and card ranks. It reconstructs the exact messages, schemas, request hashes, metadata and positions using the contracts, code excerpts and independently predicted witness outputs. Both predicted plan digests were recorded before the rosters were frozen. The byte comparison with the two frozen rosters passed for 384 assignments per profile. The checker also pins the two freeze files and checks the 45 source hashes in each.

The [tests](test_recount.py) work without model answers or new execution receipts. In one synthetic run, every choice names the installation and every edit says KEEP. All 768 grades and 5,888 integer fields are checked against the implications of this policy. Every installation passes all selected historical tests, so those tests alone accept both releases and cannot identify a unique release in this run. A second synthetic run cycles through both releases, restored bodies, malformed answers, truncation and inadmissible replacements. It pins the resulting grade and count digests for regression checks. Other tests corrupt receipt chains, choices, output types, individual example returns and selected test outcomes. These are checks of the procedure.

## Recount only after both seals and scoring

~~~sh
python3 -B -S -m paper.astra_next.compat_audit.recount
~~~

The recount reads the sealed migration journals and verifies the request chains, response digests, UTC order, rotation and local cutoffs. It does not inspect other experiments or establish predecessor eligibility. The [reader](evidence.py) decodes each raw reply and derives every admissible function span from its syntax tree. It looks up each of 37 call results by byte identifier. Published bodies use the verified controls. Other bodies use the new execution ledger. For installed checks it finds which selected nodes failed, then asks whether each release also failed every such node on that installation. Missing or incomplete results cannot establish compatibility.

The [comparison](recount.py) rebuilds the complete grade record for each trial, including the six endpoint decisions, the failing call indices and the selected test summary. It rejects extra or missing execution receipts and compares the ledger digest. For scoring it enumerates ten possible requests per trial. The masked arm distributes five to each behavior. Confirmed assigns all ten to the confirmed behavior. Guarded delivery credits the installation when the response was invalid. Accepted edits satisfying neither target earn no target credit under either delivery rule.

For each profile the comparison checks 1,920 primary integers across three interfaces, strict and guarded delivery, four individual projects and the pooled set, and eight conditions. Each condition reports assignments, valid and identified answers, matches to the producer, working and faulty mass, and kept and repaired mass. The conditions include five separate match counts, pooled Raw, Masked and Confirmed. It also compares the exact contrasts and 1,024 integers for alternate endpoints and installation direction. These checks reuse recorded outcomes for submitted programs and cannot establish what an independent execution would have returned. They do not cover every secondary table in the report.
