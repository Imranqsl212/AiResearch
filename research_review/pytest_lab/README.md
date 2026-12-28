# Can the selected assertion be identified at run time?

The [revision-mix diagnostic](ALIGNMENT.md) uses the saved synthetic verdicts to separate a general shift toward merged files from changes concentrated where the file matters. It introduces no new study inputs or protocol requirements.

**SYNTHETIC DATA ONLY.** Engineering rehearsal for the unfiled A-KG design, outside the OSF attachments. AI-assisted design, code and reporting. This exercise uses no real issues, library revisions, project tests or model answers. It confers no clearance or permission to obtain any of them.

The [oracle specification](../v2/ORACLES.md#binding-a-later-execution) requires an exact node within **one** invocation. It also requires a return followed by a false assertion to be distinguished from an exception that escaped the target. The offline A reducer starts after those judgments. This check supplies deliberately small examples where a plausible shortcut would give a wrong answer.

## Acceptance criteria, set before exercising pytest

* Select the first novel assertion using the existing reference. Exercise both standalone and parameterized functions. Include an expanded row that is not the first row. Use distinct types comparing equal, duplicate row displays, signed zero, bytes and ordered containers. Pass only a fixed menu of fabricated programs to the worker.
* Observe the actual collector, arguments at call entry, imported function, single call site and termination of both the test and the function. Compare literal parameters at collection and entry. Use plain assertions. No fixtures beyond the parameters themselves, no plugin discovery or prior item discovery. An unexpected setup, teardown, deselection, skip or evidence conflict cannot yield a file verdict.
* Include plain passes, false assertions, a handled exception, an escaping target exception (including an AssertionError), a comparison error, divergent repeats, an unsupported observation and mutation of a call argument. A successful process alone is insufficient.
* Deliberately alter the expected path, identity, source row, digest, argument types, import and call site. Check that these controls produce no score for the affected observation. Never select a substitute.
* Run each invocation in a new restricted local interpreter. For complete pairs, use the order previous, merged, merged, previous and check both file verdicts with the existing reducer and a separately specified truth table. Keep the domain synthetic. No experimental journal, tokens, study IDs or project mounting.

This rehearsal cannot validate an observer against arbitrary software. It runs on the local development platform and cannot replace the isolated Linux environment, retained independent evidence, resource checks and explicit authorizations required by [the locks](../v2/LOCKS.md). It does not amend the [separate proposal on name binding](../scope_proposal/README_RU.md).

## Results for the built-in fixtures

On 27 December 2026 the [worker](worker.py) selected one item in each of 48 fabricated invocations. This table excludes 11 negative controls. Counts describe a deliberately chosen test suite. They give no estimate of the rate of failures, eligibility or missing evidence in GitHub.

| Process status | Protocol outcome | Positions | Explanation |
|---|---|---:|---|
| 0 | Verified pass | 24 | One entry, a supported return and a successful assertion |
| 0 | Unknown | 4 | Two repeated executions each of recursion and an unsupported set return |
| 1 | Verified false assertion | 12 | The target returned and the comparison or truth test failed |
| 1 | Verified target exception | 4 | Two each of a deliberately escaping AssertionError and ValueError |
| 1 | Unknown | 4 | A type error while comparing the returned result, or an explicit synthetic MemoryError |

The [static selector](../v2/oracles.py) chose the second source row in all four parameterized examples. For the equal-types example, the first row covers an integer already tested. The next two both use the boolean True and share a row digest. Checking the digest alone would accept the wrong row. The observer checked collection indices and typed values at two points. Changing one item index, even to the identical-valued row, produced no score. The hook observed one target entry for the control that changed a value between collection and test entry and none for the control that changed it before selection. Both stayed unresolved. In the first development run an early mismatch stopped the entry counter. Counting all entries changed only that diagnostic from zero to one. The verdict and all 48 regular records stayed identical.

Of 24 candidate file verdicts after repeats, 12 passed, 8 failed and 4 remained unknown. Both files failed in one example although only one failed at the assertion. In another, both returned 1 and passed. One appended 2 to the list argument while the other left it unchanged. A return-only digest would have missed the change. A separate standard-library test changes only the post-call state in one otherwise successful repeat. The reducer marks that file unknown and keeps the other file's result.

All 11 controls stayed unscored. Eight challenge paths, names, positions, row identity, argument types or the imported function. Three exercise setup, skip or teardown. A skipped item can exit with status 0. A teardown error can follow a successful return. Neither should be used to grade the implementation.

## Can equal observations conceal a caller-visible difference?

A [separate synthetic check](MUTABLE_STATE.md) challenges the assumption that the value of a post-call argument and a return value capture all effects. It uses twelve other pairs, two unchanged file verdicts per pair and a direct caller operation after pytest. Its counts and digests are separate. The result affects how to describe an observed equality. The A-KG rule stays fixed.

## Reproduce from the repository root

The default tests require only CPython 3.11.18. They do not import pytest or run the synthetic implementations.

~~~sh
python3.11 -ISB research_review/pytest_lab/test_lab.py -q
~~~

The optional exercise uses a Homebrew CPython 3.11.18 installation, macOS with sandbox-exec, uv and a pre-existing local wheel cache. Supply an empty temporary directory outside the project for the five packages. To avoid altering the global Python installation, the following commands make a short-lived copy. They stop when the distributions are absent. Never point the command at the study environment or an author archive.

~~~sh
(
  set -eu
  work=$(mktemp -d)
  trap 'rm -rf -- "$work"' EXIT
  uv --offline --no-progress --no-python-downloads pip install \
    --python /opt/homebrew/bin/python3.11 --target "$work/deps" --link-mode copy \
    --no-deps --only-binary :all: pytest==9.2.0 pluggy==1.7.0 packaging==26.4 \
    iniconfig==2.3.1 pygments==2.21.1
  /opt/homebrew/bin/python3.11 -ISB research_review/pytest_lab/run.py --deps "$work/deps"
)
~~~

[The driver](run.py) verifies a manifest digest of the 476 staged Python source and metadata files before any dependency import. It also checks the selector digest. The two original runs and the later joined replay produced identical output with the optional `--json` flag, including one trailing line feed, SHA-256 `1307458c08c1c7bbc29dfed2d493d8bf28285960b4f3f8b43c1c26cd00725561`. The default report checks the digest of just the canonical JSON before adding the line feed. The [compressed synthetic receipt](SYNTHETIC.json.gz) is retained for the offline join below.

The [collector hooks](https://docs.pytest.org/en/stable/reference/reference.html) access implementation-specific item and parameter metadata. The checks distinguish [parameter values](https://docs.pytest.org/en/stable/how-to/parametrize.html) from generated display labels. [Tracing events](https://docs.python.org/3.11/library/sys.html#sys.settrace) alone are ambiguous for a normal return of None versus an escaping exception. The observer additionally checks the specific [CPython instructions](https://docs.python.org/3.11/library/dis.html), source positions and the identity of the exception that reached pytest. This is intentionally narrow. Another interpreter, assertion rewriting, plugins or fixtures may change the observations.

Every worker starts with cleared environment settings, a fresh directory, no network, no home or repository access, writes restricted to the temporary case directory, a 10-second CPU limit, 20-second process timeout and 2 MiB per-file limit. The lab uses isolated mode. It ignores PYTHONHASHSEED and exercises no unordered outputs as verified results. This native development harness is **not** the locked Linux guest. It does not attest complete process isolation, a memory cap, authenticated journaling, behavior with arbitrary projects, the absence of observer effects or the proposed B environment. In-process trace collection is developmental. The synthetic proof dictionaries have no authority outside this exercise.

## Can different test targets look identical?

**Local plan, 28 December 2026 UTC. SYNTHETIC DATA.** The examples, expected verdicts and previous checks are known. The plain and duplicate examples appear to have the same normalized candidates and favor opposite files. Test this deliberately constructed failure of identification by joining the twelve existing fixtures from source projection to final analysis. This exercise is separate from the filing draft.

1. Construct fictional histories with the same invented issue. Apply the unmodified KG source, membership, display and scheduling rules. Retain all selected cases. Record raw file identities, ordered displayed definitions and complete request bytes separately. The roster supplies only scheduling positions.
2. Match each selected test to the previously fixed node and recheck the existing four-position synthetic pytest receipts. Keep pending verdicts unknown. No external tasks, model calls, reranking, substitution or additional project execution.
3. Feed two stipulated response patterns through the request and evidence checks. A constant letter and selecting the previous file when withheld and the merged file when shown provide distinct tests. Compare the two ledger reducers with direct enumeration. Corrupt links individually to ensure that an apparent aggregate match cannot validate the join.
4. Group identical requests within an arm. For each known test label count the failures of either consistent choice. Compare the best attainable total under a common response for identical bytes against separate choices per task and layout. Keep both-pass, both-fail and unknown verdicts distinct. A common answer is an assumption for a deterministic service. A result-dependent rule that minimizes error is only a bound. Also check the existing identical-definition clustering rule. Do not use this exercise to infer an incidence or to filter future tasks.

### Opposite tests behind the same request

**SYNTHETIC DATA, 28 December 2026 UTC.** This [join](joined.py) follows the local plan in `83841b4e`. The 12 examples in [cases.py](cases.py) survived the static screen. Their fictional histories use 12 roster positions for ordering, unrelated to any real history. Eighteen further positions have empty fictional inventories. No GitHub material was retrieved.

Consider these two tests. The new implementation in one file ends in `return x+1`, the other in `return x + 1`. Both previously returned `x`. The file pairs are different after line-ending normalization. The displayed function pairs are identical after parsing and unparsing.

| Fixture | Held-out expectation | Previous | Merged |
|---|---|---|---|
| plain | `step(2) == 3` | Fails | Passes |
| duplicate | `step(7) == 7` on the selected parameter row | Passes | Fails |

Both receive the same fictional issue. In every layout of either arm their full request bytes coincide. The hidden assertions differ. Each arm has 48 positions but just 44 distinct request bodies. Exact source deduplication retains both fixtures. The existing secondary grouping by normalized definitions joins them, taking 12 components to 11. Changing the averaging weight of the two tasks cannot give a model the missing distinction.

For fixed verdicts let $L_{ia}$ be the loss for letter $a$ at position $i$, including its assignment to the files. For a class $C$ of byte-identical requests the minimum number of failures with one common answer is $\min_a \sum_{i\in C}L_{ia}$. The minimum with task identity available is $\sum_{i\in C}\min_a L_{ia}$. These minima allow knowledge of the verdicts when defining the policy. They measure feasibility, without estimating what a model could learn. The same lower bound applies to *expected* loss with a common distribution over letters per request body. A mixture cannot beat the better fixed letter.

One fixture fails for both files. It costs four failures in either arm even with the target label known. Each of the four repeated requests adds one unavoidable failure when responses must agree. All 16 completions of the four unknown file outcomes give the same minima of **4/48 with task identity and 8/48 with only the request** in both arms. The extra four follow from the presentation and conflicting targets. Repeated calls to a real service can also differ because of other state.

**Negative control added after seeing this result.** Replace the final full stop in one fictional issue with an exclamation mark. The changed byte makes the four shown requests distinct without changing any test, definition or setting. The minimum then drops to 4/48 for shown while remaining 8/48 for withheld. The lower bound can therefore improve without any useful new specification. The script compares the bytes and computes the bounds only. No responses are attributed to the edited issue.

### Check the join separately from the mean

The tests come from 48 previously specified isolated local pytest invocations. The two artificial answer rules reuse the same 48 observations. The first always returns A and yields zero gain even with the missing verdicts. The second always selects previous when withheld and merged when shown. This diagnostic uses the concealed assignment. It is unavailable to a model given only the request. It changes files in all 48 matched pairs. In 24 the two observed verdicts differ. Another eight have equal verdicts and different typed observations. In 16 the comparison is unresolved. Allowing the unknown verdicts to vary gives a gain from zero through one third, including the known negative cases.

One [negative check](test_joined.py) swaps the two conflicting outcomes. The total gain on that pair stays zero but the receipt linkage fails. The two draft scorers and a direct enumeration agree on the intact projection. The exercise uses toy token counts checked by two implementations, fabricated response envelopes, hypothetical source histories and genuine local execution of *invented* programs. It cannot attest the host, tokenizer, service, source coverage or independence of any real evidence. The analysis and code were AI-assisted. Nothing changes the draft or its eligibility rules.

~~~sh
python3.11 -ISB research_review/pytest_lab/joined.py
python3.11 -ISB research_review/pytest_lab/test_joined.py -q
~~~

## How much could a split between prompts identify?

**Local analysis plan, 28 December 2026 UTC. SYNTHETIC DATA.** The preceding examples, verdicts and punctuation result are known. Extend that check to a general finite panel, entirely outside A-KG. This is a diagnostic for an interpretation of the planned contrast. It adds no outcome, inclusion rule, claim of registration or model run.

1. Compare the two best *retrospective* rules with one A/B choice per distinct full request within an arm. Accept only complete, balanced sets of four layouts per arm. Verify the two source strings, mapping back to each file, reversal of chronology across tasks, common request envelope and nesting of the partitions. Reconstruct the groups from bytes, without assuming task codes or displayed positions identify the same source across tasks.
2. Establish exactly when showing the issue reduces this in-sample minimum loss. Count one common unknown verdict per file across both arms and all four layouts. Derive sharp finite bounds for the paired difference itself and compare with subtracting separate bounds. Supply witness assignments and cross-check them by direct scoring of complete requests.
3. Separate the resulting difference in minima from the actual stipulated decisions' paired contrast. An invalid is a failure. An absent answer stays unknown and can complete as either letter or invalid. Describe what fails if responses to equal requests disagree. Retain all tasks including ties, both failures and unresolved comparisons. Return no rates on an empty panel.
4. Check with exhaustive small synthetic panels, a full-size synthetic stress case, both existing toy response patterns and the one-byte control. Include cases with and without contradictory preferences, with and without a change to the byte partition, and with corrupted inputs. No fitting or claims about prevalence, semantics, generalization, deterministic model behavior or policy performance on unseen tasks.

[Results, proof and replay](INFORMATION.md). The two hindsight minima differ exactly when a group of otherwise equal requests splits into groups with opposite net test preferences. The recorded decision contrast can have either sign even when this condition fails. The independent sign calculation and a full search over small panels agree with the joint bounds.
