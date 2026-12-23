# Reproducing the expanded GitHub study

Start with [the results guide](results/FINDINGS.md) for a readable account of the comparisons and links to exact source lines.

**Interrupted collection.** Read inputs/cutoff.json with inputs/roster.csv. The acquired portion ends at rank 373 overall, the 253rd assertion candidate. The other 167 assertion candidates and all 160 operation candidates have status not_attempted and no source records. The stopping decision followed a sustained memory warning and a time constraint, before aggregate scoring. The assertion sample is an ordered prefix. It favors higher screening scores. Only the topic sample was attempted in full. The operation analyses describe incidental matches in these two samples. The planned test in the entire assertion sample remains incomplete.

Use the unmodified S6 archive in a fresh directory, with CPython 3.11 and its standard library on a POSIX system. The statistical path works without GitHub access, downloads, model weights or third-party Python packages. It does not run code from any sampled project. S6 contains derived observations and file coordinates, not copies of third-party projects. All commands below start at the root of the extracted S6 archive. Keep S1 and S2 separate.

## Offline replay

~~~sh
python3.11 -B -S check_files.py
python3.11 -B -S -m unittest discover -s paper/caller_study/revision/github_sample -t . -q
python3.11 -B -S -m paper.caller_study.revision.github_sample.analyze inputs reproduced
python3.11 -B -S -m paper.caller_study.revision.github_sample.validate inputs reproduced
python3.11 -B -S -m paper.caller_study.revision.github_sample.audit_snapshots inputs reproduced audit-scratch --plan-only
python3.11 -B -S check_files.py reproduced
python3.11 -B -S -m paper.caller_study.revision.github_sample.paper_tables reproduced
~~~

The first check verifies the supplied file list and checksums. The test command runs synthetic examples. The analysis rebuilds the roster, reconciles inclusions and exclusions, checks the decision denominators and recomputes every statistical table from the supplied records. The second calculation independently reconstructs the selection of each training set, paired losses, two weighting schemes, comparison baselines and project resamples. It reads the same extracted facts. We regenerate the deterministic list of audit targets offline. The next check compares regenerated tables byte for byte with the archived tables. A new network verification would produce a separate receipt, excluded from this comparison. The last command prints the exact rows of Tables 6–8 of the manuscript.

Use a new output directory, away from the supplied inputs and reference results. Hash records check file integrity. They do not establish who made a file or when. The first JSON study and its public protocol are in S5. The [second plan](https://github.com/Imranqsl212/AiResearch/blob/b8ad3d1191c6d64736d56aad60cfa73fb192c6ce/paper/caller_study/revision/github_sample/PROTOCOL.md) was recorded locally before the search. Its publication on GitHub on 22 December 2026 at 12:33:52 UTC followed 373 of 700 acquisition records. The file in paper/caller_study/revision/github_sample matches the public commit byte for byte. See publication.json there. Only the first plan was public before its own collection. EXTRA.md separates additional diagnostics specified during discovery. ATTRITION.md describes a further exploratory sensitivity analysis added during acquisition when archive exclusions were known. No model results were used to decide which public projects to keep.

Tables 1–5 can also be reconstructed from the two smaller supplements, S4 and S5, if available. The following optional command requires no inference or downloads. Substitute the paths to those ZIP files.

~~~sh
python3.11 -B -S -m paper.caller_study.revision.github_sample.previous_tables ../S4_File.zip ../S5_File.zip
~~~

## Optional verification against earlier model receipts

If you have S1 and S2 from the same review edition, leave them compressed. Substitute their actual locations below. The program regenerates each transfer prompt without importing the original scheduler, matches its full request digest, checks the archive digest, walks the launch and completion chain, and compares every recovered label, choice and response digest with S6. It never executes response text.

~~~sh
python3.11 -B -S -m paper.caller_study.revision.github_sample.raw_verify inputs/choices ../S1_File.zip ../S2_File.zip
~~~

The new GitHub analysis does not add model responses. It uses 960 choices for each of 15 profiles from the original standard-library task. The old comparison table in inputs/choices/transfer.csv comes from S4. The first project's JSON expectation identifiers in inputs/prior_a.csv come from the first-sample A_scores.csv in S5. They enter only the additional overlap check.

## Rechecking source revisions

This step is optional and requires a network connection, curl, sufficient free space and access to the indicated public commits. It does not require a token. Do not unpack the project archives or run code from them. In the next command replace ID with an integer repo_id from results/inventory.csv with status ok. Use several space-separated IDs for a subset. Always supply IDs in this edition because the unattempted suffix has no archived source records.

~~~sh
python3.11 -B -S -m paper.caller_study.revision.github_sample.acquire inputs --replay scratch --ids ID
~~~

The fetcher verifies the Git commit recorded in the archive PAX header. It visits regular Python files in memory, compares full per-file and per-stratum hashes, and verifies the recovered rows. GitHub can change container compression, so a match does not require identical transport bytes. A removed, renamed or unavailable source may prevent a later external check. Report such a case separately. Never substitute a newer checkout.

The eight new retrieval targets in results/audit_targets.csv were selected by the fixed hash rule. The interrupted edition did not perform these additional network checks. The predetermined audit can be run separately. Work in a fresh scratch location. The audit writes a dated receipt into the new analysis directory. The date and archive transport details can differ between replays.

~~~sh
python3.11 -B -S -m paper.caller_study.revision.github_sample.audit_snapshots inputs reproduced audit-scratch
~~~

To examine selection without re-downloading anything, regenerate the three selection tables from the filtered search responses.

~~~sh
python3.11 -B -S -m paper.caller_study.revision.github_sample.compatible inputs/pages selected-again
~~~

GitHub rankings and default branches change. A fresh live search would define a different sample. The archived responses include screen flags, repository IDs, case-preserved names, test-path flags and blob identifiers. They do not retain code excerpts. Thus the ranking can be repeated exactly, but rechecking snippet classification depends on an index that may no longer return the same excerpts. The optional discover module uses GitHub's command line client with its normal authentication. Keep any future live search in a separate directory.

The first export stopped at validation. Seven of the 12,000 code-search entries contained 64 hexadecimal characters for the blob identifier. The pre-search validator assumed 40. Before obtaining project archives, we accepted either full length, retaining all original keys and duplicates. The compatibility module changes only this validation during selection. The original protocol, selector, search code and filtered search responses are unchanged. The archive parser accepts either full commit length as well.

The acquisition stopped after three consecutive incomplete transfers following 120 completed projects. The first two incomplete records had curl code 56, HTTP 200 and exactly 32 MiB received on each of three attempts. They retain the raw status transient. No third record had been saved, so the next invocation began there. The dated adapter in resume.py treats the same combination as capped, without further attempts. The at_byte_cap field groups both types of record. An incomplete archive at the limit is evidence that the specified download budget was exhausted. It is not an exact measurement of its full size. The adapter never changes the treatment of a completed archive.

Free-space checks interrupted collection before the records for positions 126 and 127 were saved. We added a resource adapter to wait in place on a short dip in disk availability using the same threshold. A further stop preceded position 143. In each case the first unsaved record was next on restart. No change affected the list, transfer budget or scoring rules.

When the normal three attempts ended with a service restriction, the collector stopped without saving a partial record. The recovery procedure in retry_once.py waits at least ten minutes before permitting one final request to the same public address. It records the last HTTP status and any Retry-After header. A project still unavailable at this point remains in the inventory as a failure. The adapter digest and the number of earlier attempts appear in that project’s input record. The attempts table covers the saved checkpoint for each project. It excludes interrupted attempts before that checkpoint, so it does not measure total network usage.

## Field guide

**Selection and coverage.** inputs/search.csv lists queries, page counts, retry outcomes and index completeness flags. inputs/selection.csv gives candidate counts before and after removing earlier selections. inputs/roster.csv fixes the frame, ranking and repository ID before archive measurement. The rank within each query group uses the screening counts and a deterministic digest. R is selected by topic, E by likely assertions and T by operation names. Search returns are convenience samples. A zero in a scanned project is different from a missing archive. results/inventory.csv records every attempted project and its source counts, including empty and failed cases. attempts.csv records HTTP results. Marked oversize projects did not enter scores. For an interrupted transfer, the number of received bytes is only a lower bound on the archive size. The archive size limit is 32 MiB, with additional safeguards of 1 GiB of uncompressed extent and 300,000 archive members. Only the non-test stratum is dropped when it alone exceeds 64 MiB.

**Sites.** results/sites.csv and inputs/facts/*.json.gz store observations without source text. Original byte digests use SHA-256. A line is one-based. The column is a zero-based UTF-8 byte offset after decoding. The positions refer to the literal expression for A and B and to the call for C and D. In CSV only, a path whose first character could be interpreted as a spreadsheet formula has a leading ./ added. The unmodified relative path is in the compressed facts. A source can be inspected at the repository, exact commit and path listed in the tables. shared_test_blobs.csv identifies repeated contributing test-file digests across all new projects. parse_failures.csv contains failures by path and error class. literal_exclusions.csv accounts for rejected resolved calls. Inputs without a resolvable target are outside the candidate set.

**Expected representation, A.** The fixture ID hashes the original expected bytes. The payload ID hashes an ASCII serialization with object keys sorted and separator spaces removed. L and C are mismatch indicators for the legacy and compact policies. Lower errors are better. A_projects.csv contains one row per scanned project per split. The primary split is payload in E, restricted to eligible rows. One-group rows cannot supply training data and never enter the primary mean. Noncopied removes all observations contributed through repeated test files. File holds out each contributing path and removes the same normalized group from the remaining paths. Linked and new_payload are the additional checks in EXTRA.md. A_fixtures.csv shows per-case training errors, decisions and held-out results, including diagnostic rows for ineligible projects. The gain is compact wrong and selector right. The loss is the reverse. The oracle is the smaller error after seeing both results, an upper bound on achievable prediction accuracy. A_other_projects.csv fits a single policy by the mean error in the other eligible projects. A_deletion.csv gives each result when that project is omitted. A_attrition.csv gives outer limits on the mean when any number of previously unscanned projects are hypothetically eligible. See ATTRITION.md for assumptions. The unscanned count includes both failed and unattempted projects. No bounds are estimated for T, for which there are no observations.

**Request representations, B.** B_fixtures.csv is ordered by one project per round and within-project SHA-256 of compact bytes. Selected marks the first 200 or all available. The full and rotating sets overlap. The columns legacy_bytes, space_bytes, escape_bytes and compact_bytes change neither factor, spacing alone, escaping alone or both. The byte_diff indicator compares the two complete policies. A change says nothing by itself about a broken call. B_projects.csv includes projects with no selected examples.

**Source-derived inputs, C.** The two original settings per operation are executable definitions in paper/caller_study/operations.py. Source-code aliases must resolve to an unconditional module-level import. Any competing binding in the same file, wildcard import or direct reassignment of the relevant attribute disqualifies the match. Built-in sorted must be unshadowed. This deliberately rejects some harmless cases and cannot detect runtime rebinding or local modules with standard-library names. Direct calls only. Input type and expression checks are in literal_calls.py. The call spans at most 4,096 UTF-8 bytes, with at most 256 nodes to depth 12 per literal. Integers have magnitude below 2^63 and finite floats below 10^50. Text and byte literals have at most 4,096 units. JSON dictionaries require unique string keys. Sorted and accumulate use homogeneous literal sequences of at most 64 elements. Quantiles use small numeric sequences of at least two elements and four intervals. We normalize these three sequence inputs to tuples for identity and execution. Strings and bytes remain distinct. The key hashes the API name, a zero byte and the CPython representation of the typed value. JSON object order is retained. The demonstration and four original test inputs are excluded for each API. Unsupported options, dynamic values and unpacking are omitted.

C_projects.csv gives counts and fractions by project and operation. C_operations.csv supplies both project-weighted and pooled results, the prior four inputs and a global typed-input deduplication check. C_decisions.csv gives the profile and operation counts used in the loss calculation. C_profiles.csv compares equal-project averages within operations followed by equal-operation averages. old uses the original four inputs on the same operations. within_pool pools inputs within each operation. micro gives one vote to each within-project distinct input across operations. old_micro uses the same operation weights on the original inputs. unique counts a shared input once per operation across projects. C_by_operation.csv and C_deletion.csv show contributions and omissions. Blank cells are undefined, including deletion of the only operation. Test paths and other files are reported separately. All takes their union after within-project deduplication. It is not their sum.

**Written JSON settings, D.** D_files.csv counts explicit True, explicit False and omitted ensure_ascii arguments. Calls with dynamic values for that option, custom encoders, flexible unpacking or unknown keyword names are excluded. Nonliteral objects can contribute to D. D_folds.csv holds out a whole file at a time. D_projects.csv averages over the eligible calls per repository. explicit uses only literal Boolean settings. including_omitted assigns True to calls without the option. Other_calls uses the unweighted call majority over the other eligible projects. Other_projects gives those projects equal training weight. Every evaluation average gives projects equal weight unless marked pooled. These written choices do not establish runtime behavior or requirements.

**Results.** results/summary.json records the separate samples, pairs, denominators, empty cells and sensitivity checks. Percentages are on the 0–100 scale. A positive difference favors the local rule for A or D and the probability display for C. A composition range describes resampling these selected repositories. It does not justify population coverage.
