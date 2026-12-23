# Two released encoders against the extracted test expectations

Exploratory check specified locally on 22 December 2026 at 18:54 UTC. The previous HTTPX example, GitHub results and client panel outcomes were known. We have counted the expected sample and distinct file hashes. The purpose is to check the implementation of the encoding rules and ask whether two actual encoders can agree on one public example and differ on another from the same project. This is outside the registered comparison and both repository protocols. The estimates from those studies are unchanged.

## Scope fixed for this check

Use S9's 504 distinct expected byte strings from 85 projects in the payload holdout across all three frames. The unit is a project and expected byte string. Include the 466 in E and both other frames, with no filtering for success. Use every test file providing such an expectation. Also include all S9 request literals in those very files, once per project and encoded input. This second set has 79 items. It provides a separate check on inputs as written. A request and an assertion sharing a file need not be related.

Use only the stored commits. Group the 325 source file locations by their 249 exact SHA-256 sums. Obtain a matching copy of each distinct file from a recorded location. Accept a copy only on exact byte agreement. Recover literals at recorded syntax positions, without importing or executing project code. Check each literal against the stored digest. Mark unavailable inputs rather than substituting other values. Do not include source copies or input literals in the new record.

## Measurement

For assertions, parse the expected bytes and preserve member order. For requests use the Python literal value. Post each as JSON through HTTPX 0.27.2 and 0.28.0 to an in-process WSGI application. Record a digest and length of the received bytes. Compare them with the two predicted serializations and with the original expectation, where available. Decode each received body and check type, value and insertion order against the supplied input. Repeat both releases in reverse input order and retain discrepancies. No external request is made by the client under test.

Report coverage separately from agreement. Count expectations matched by both releases, just one or neither. Count projects in which both releases meet a literal expectation and exactly one meets another expectation with different normalized content. Report results by frame and the subset outside the first 373 positions in E. Use one count per eligible project regardless of the number of such pairs. Count byte changes separately on the second set of actual request literals. All counts are descriptive. We do not test directional hypotheses.

## Interpretation

These are reconstructed byte comparisons using an echo receiver. The expected data supply the content, including the key order. Agreement of decoded values is an implementation check under that construction. The original programs could have used different libraries, processed the values further or compared text with other rules. No test suite from the sampled repositories is run, and there is no observation that a maintainer would choose either encoder. A pair of test values is evidence of how much the chosen input matters for these two serializations. It supplies no evidence about a failure in the sampled software.

## Recompute the counts from the supplied measurements

In an extracted S8, the command below uses only CPython 3.11. It makes no network requests. Compare the four output CSVs to the corresponding files under Statistics/Diagnostics. The extras stage of the full offline replay includes this calculation. The cross_files.py script checks the four source table digests and earlier classifications against S9.

~~~sh
python3.11 -BS -m paper.caller_study.revision.intent.public_httpx compare Statistics/PublicBodies checked-bodies
python3.11 -BS -m paper.caller_study.revision.intent.public_pairs Statistics/PublicBodies checked-bodies
~~~

The index expected.csv identifies an input by A (expected bytes) or B (literal request), the three-digit position in S9 inventory.csv, a dash and the S9 fixture digest. Positions start at 1. The source column is a retained file hash. Join the position and fixture to S9 sites.csv to inspect the project, original path and location. For each digest, sources.json records the UTC time, zero-based location in the sorted list of (repository, commit, path), HTTP status, curl exit status, number of bytes and match flag. Multiple paths can share the same bytes. The hash of the compact serialization in input_sha256 retains object order. The payload column sorts object keys for the different-content rule.

A response record gives the input ID, number of bytes received, SHA-256 of those bytes and SHA-256 of the decoded and compactly re-encoded value. File suffixes 0 and 1 denote forward and reverse runs. Column byte_change compares the two received byte strings in the forward runs by length and hash. A read_change flags any disagreement in the four decoded outputs relative to the supplied value, including member order and numerical type. A repeat_change counts any difference between the forward and reverse measurements. A forecast_error is a disagreement with either implemented encoding in the forward runs. An s9_error is a disagreement with the retained pair of S9 expectation match flags for A or the byte-change flag for B. Missing inputs stay outside denominators for measurements. A project with any unmeasured expectation is outside the denominator for the paired criterion.

## Optional source and client replay

The following is a separate online recovery followed by a local receiver experiment. It requires curl, the extracted S9 sibling directory (called ../s9 here), CPython 3.11.18 on macOS with read-only process isolation and the nine public wheels described in HTTPX.md. Verify all pinned source identities and rights before redistributing derived data. The source step contacts public raw.githubusercontent.com URLs. It never imports the projects. It stops on a service limit. A separate private directory holds the extracted JSON only for this check. Do not publish that directory. Availability at a later date can change coverage.

~~~sh
python3.11 -BS -m paper.caller_study.revision.intent.public_inputs ../s9/results private-values
python3.11 -BS -m paper.caller_study.revision.intent.public_httpx inputs ../s9/results private-values new-bodies
python3.11 -BS -m paper.caller_study.revision.intent.public_httpx run wheels private-values new-bodies 0.27.2
python3.11 -BS -m paper.caller_study.revision.intent.public_httpx run wheels private-values new-bodies 0.28.0
python3.11 -BS -m paper.caller_study.revision.intent.public_httpx run wheels private-values new-bodies 0.27.2 --reverse
python3.11 -BS -m paper.caller_study.revision.intent.public_httpx run wheels private-values new-bodies 0.28.0 --reverse
python3.11 -BS -m paper.caller_study.revision.intent.public_httpx compare new-bodies new-summary
python3.11 -BS -m paper.caller_study.revision.intent.public_pairs new-bodies new-summary --s9 ../s9/results --inputs private-values
~~~

Use fresh output directories. Compare the input index, measures and classifications, allowing for changed fetch and execution times. If coverage differs, a difference in denominators is not a change in either encoder. No earlier result is overwritten.

## Sensitivity of the paired examples

We added this check after seeing the overall 30 of 85 projects at 19:39 UTC. Easy inputs could be important. In particular, an empty array or object needs no separator choices. Reuse of an identical test file across projects could also multiply an example. We therefore exclude either empty top-level container by its decoded value, remove occurrences in entire assertion files whose SHA-256 is shared by different projects in the eligible 85, and apply both exclusions together. A case survives removal of copies if any unshared location remains. Retain only projects with at least two different normalized payloads after each restriction. We also ask how many paired examples occur within one path in the same project. This uses file paths, without assuming that two expectations belong to the same test function, implementation or API. Report all four denominators. Treat the results as exploratory descriptions of this pool. Recompute the original encodings only once, with no new selection or measurement.

After finding a strong dependence on empty inputs we inspected the outer container sizes. The additional shapes.csv contains only the kind of container and the number of top-level elements. The offline replay verifies the empty cases against the stored digests. A single-element array can still contain nested values requiring separators. This follow-up does not assume that all singleton arrays give identical bytes. The table httpx_public_shapes.csv gives the observed counts. The path hashes in locations.csv refer to the UTF-8 encoding of the exact path in S9. The cross-file check reconstructs all 584 distinct expectation–path associations from the compressed S9 file.

## Observations

All 249 distinct source digests were recovered. Both releases agreed with the predicted encoding on all 583 inputs. The reverse runs agreed throughout. All 37 instances in which both releases reproduced the expected bytes were empty containers (30) or one-element arrays (7). In 30 of 85 projects a common match coexisted with another input on which only one client matched. The two inputs occurred in a single source file in six projects. Requiring nonempty values and removing copied files reduced the first count to one of 68 eligible projects. The 79 original request literals came from 14 projects. All four with identical bytes were empty containers. On these data, choosing a discriminating test depends strongly on the content of the input.
