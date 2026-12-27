# Which upstream assertion determines the outcome?

**Proposed registration A · issue-contrast-v2.** The unit of test selection is a pull request (PR). Freeze one primary assertion and, where available, one unchanged check for the same callable. [oracles.py](oracles.py) defines the static selector and reduces verified execution records. It cannot establish source completeness, run a project or authenticate a receipt. These rules authorize no retrieval, model call, test collection or execution.

## Interpretation

The primary check records an expectation in the integrated project tests. The contributor may have written the change and the check together. A revised check may change only the expected result. Both can favor the merged file by construction. The issue can come from a reporter without maintainer endorsement. Withholding the test from the prompt does not establish independent authorship or evidence of user intent.

Measure **conformance to the selected check under the locked harness**. A passing assertion need not establish correctness beyond that input. A failure need not imply a production incident. If both files pass an unchanged check but disagree on the primary, the unchanged check missed that distinction. This says nothing about the rest of the suite. [Switch accounting](SWITCHES.md) separates a change of file, a different typed observation and a different verdict.

## Static screen during the authorized screening window

Follow the [source protocol](SOURCES.md) and use the complete change and issue projection from [provenance.py](provenance.py). Supply the exact implementation path and previous and merged bytes, both complete test inventories and the first verified issue title and body. The title is required. The body may be empty. Apply [protocol.py](protocol.py) `displays(case)`, which calls `oracles.select` before and after fixed masking. Screen without importing the project, executing code, collecting tests or reading CI outcomes.

An observed violation of a fixed rule (`Ineligible`) excludes the PR. Incomplete, contradictory or unverifiable evidence (`EvidenceGap`) suspends the repository during screening. Apply the study stop rule to systemic failures. Never silently omit a module, discard a difficult row after selection or substitute a check.

1. **Module and revision.** Use CPython 3.11, the pinned patch release and the 3.11 AST grammar. Require UTF-8 bytes and a UTF-8 encoding declaration if present. Exclude a BOM, incompatible encoding or unsupported syntax. A parser resource limit leaves a gap. Derive the dotted module from the relative Python path by stripping the suffix, optional leading `src/` and terminal `__init__`. Require non-keyword identifiers.
2. **Changed callable.** Require equal module statement counts and exactly one changed statement by position and AST. It must be an undecorated synchronous module function with a unique syntactic binding, the same name and argument AST, and a changed body after removing a leading docstring. Reject wildcard imports. `view` unparses each complete definition and requires an AST round trip and distinct renderings. Original full file bytes determine execution. A normalized view can omit relevant imports, globals and comments.
3. **Test inventory and linkage.** Use Python files in a directory path containing a component `test` or `tests` and a basename matching `test_*.py` or `*_test.py`. Parse every such file in both trees. Require a uniquely bound synchronous top-level `test_` function without a return annotation. A module with a wildcard import or binding for `pytestmark` supplies no qualifying call. Require a unique local binding from a top-level direct absolute import of the symbol, its module or that module from its parent package. Permit aliases. Do not infer re-exports.
4. **Assertion grammar.** After optional row expansion the function must have no parameters or decorators. Ignore one leading docstring. Admit exactly one message-free `assert`. Its subject is the direct target call or a single local name assigned that call immediately beforehand, without rebinding the import. Permit a truth test or a single comparison against a literal on either side, with optional outer `not`. Arguments must be positional literals or explicit named literals. Admit `None`, booleans, integers, finite floats, strings, bytes, signed numeric constants and nested lists, tuples and dictionaries without unpacking. No helper calls, chained comparisons, fixture parameters, mock setup or other statements.
5. **Literal row expansion.** The only permitted decorator is a single `pytest.mark.parametrize` with two positional arguments and no keywords. Require one direct unaliased `import pytest`. The comma-separated string of stripped names must exactly match distinct, unannotated ordinary parameters in order, without defaults. Each name must be used and must neither shadow the target import nor be rebound. Require a literal tuple or list of 1–100 rows. For one name the whole row is its value. For multiple names each row must be a tuple or list of matching arity. An unsupported row prevents expansion of that function. Substitute copied literal ASTs for parameter loads in a temporary syntax tree. Apply the assertion grammar per expanded row. Never execute the expansion or rewrite the real test.

The static restrictions favor small, directly imported functions and simple assertions. They cannot establish that a call reaches the intended implementation at runtime.

## Choose once before checking clues

Build the prior reference sets across **all** previous test modules. For a merged candidate to qualify as novel it must pass **both** screens.

* Its docstring-stripped body AST must be absent from prior bodies collected by `_tests` for synchronous top-level definitions emitted by `_rows`. This includes ordinary undecorated functions and supported expansions, even when the prior body failed the assertion grammar.
* Its effective assertion AST must be absent from prior qualifying checks of that callable. `_effective` inlines the immediately assigned result and replaces the imported callable spelling with one fixed symbol. A renamed test, import alias or intermediate variable alone cannot make the same assertion new. This comparison does not prove semantic novelty.

Order all novel qualifying merged candidates by the following tiers, highest priority first.

| Priority | Stored stratum | Eligibility |
|---|---|---|
| 1 | `new` | Standalone function whose path and name pair is absent from previous top-level function, async function and class definitions. |
| 2 | `revised` | Standalone function whose path and name pair occurs among those previous definitions. |
| 3 | `parameter` | One qualifying literal parameter row, irrespective of prior function name. |

Within each tier sort by ascending UTF-8 path bytes, starting line of the definition, identifier and zero-based source row. Use −1 for ordering a standalone function. Select the first candidate. For a parameterized function this is the **first novel qualifying row**, which can be later than row zero. In the synthetic example in [test_design_v2.py](test_design_v2.py) `Oracles.test_three_paths`, the first row repeats an old assertion and the second qualifies. A novel standalone test outranks both. If no candidate remains, exclude the PR. Do not require a failing previous file, a passing merged file or disagreement.

For the **secondary** independently take the first qualifying merged check in the same path, line, identifier and row order without tiering. Restrict this search to checks qualifying in both versions at the same path, name and row with the **entire test module byte-identical** and equal function-line hashes. Even a comment change elsewhere in that file prevents its use. No matching check means structural absence. A selected check that later cannot run remains present with unresolved evidence. Never promote a secondary or add a third check.

For both selections record the case identity, implementation path, module, symbol, both implementation SHA-256 digests, full test path, function name, definition, call and assertion lines, module digest and function digest. The latter covers original lines from `def` through the last AST line inclusive, retaining terminators. The module digest also covers decorators. Bind each parameter row by its zero-based index and SHA-256 of the UTF-8 encoding of `ast.dump` of the original row expression. Both row fields are null for a standalone check.

## Issue overlap and exclusion

After ranking, apply `_signals` separately to the title and body. Repeat on the masked issue. Preserve both sets of flags. The **primary test name or assertion** appearing in either representation excludes the entire PR. Never try the next row or function. Preserve secondary signals without changing membership. Other prompt and exposure screens remain in force.

* Check case-sensitive word-bounded names for the test, callable and fully qualified callable. Naming the callable is optional.
* Match code sequences with whitespace runs collapsed and word boundaries as in `_signals`. For calls use source, unparsed and bare-symbol spellings. For assertions use source, unparsed and inlined spellings with the imported and bare names. Also check assertion substrings after removing whitespace.
* Record literal overlap for a string constant of at least three trimmed characters or an integer or float constant of magnitude at least ten in the call or assertion. Match its string form as a whitespace-collapsed substring. A match to an input or call in a test is diagnostic on its own. A separate match to changed lines or calls in the candidate definitions can exclude the PR under protocol.public_issue. Apply both screens.

The issue may give a useful example without copying the assertion. Common values can match by accident. Different spellings, paraphrases and previous model exposure can evade this screen. Send no selected test, verdict, evidence flag or observation to the model.

## Binding a later execution

Before B pin the pytest distribution, collector, node mapping, invocation, dependency lock, observer, serialization and failure mapping. Exercise the collector **only on synthetic fixtures**. Require it to select one item and detect altered path, function, row index, row digest, typed parameters, import source and call site. Include duplicate-looking rows and equal-valued parameters of different types. Block use of an unverified instrument. Passing the selector and ledger unit tests alone cannot validate the collector or observer.

B binds the complete static node key and row-to-item procedure. Do not discover generated pytest IDs by collecting any study tests. Require both public locks, separate permission, the sealed model ledger and the authorized test window before any study test collection or execution. Use the same original integrated test module for both candidates and change only the implementation file under the locked environment.

Within each authorized invocation, record the full collected node ID, including its parameter suffix if any. Select exactly one item for execution. Check its module path, original function and code location against the frozen key. For a parameter row also reconcile each parameter's collection index to the original row, verify the row digest, and compare names, exact types and ordered values with the frozen expansion at collection and call entry. Preserve float, container and byte distinctions. Printed IDs and equality alone cannot distinguish all rows. Any ambiguity or mismatch makes the observation unknown. No separate collection probe, alternate item or retry.

## From execution receipts to two file verdicts

For each selected check independently supply `reduce_test(test, runs)` with the locked record and four ordered tuples `(file, status, proof)` for previous, merged, merged, previous. Retain all unavailable positions. [ledger.py](ledger.py) binds these projections to the ordered schedule. Require protected raw evidence of the imported file, module, target code object, exact test item and the target's single entry from the locked call site during the call phase. Reconcile collection, setup, call and teardown. A pytest exit code, import or coverage hit alone cannot establish the result.

| Status | Required origin | Required observation |
|---|---|---|
| `pass` | `completed` | The target returned and the specified assertion succeeded. |
| `assertion` | `assert_false` | The target returned and the exact assertion evaluated false. Exclude comparison errors and unrelated assertions from this category. |
| `exception` | `target_exception` | A verified program exception escaped the target invocation before the return required by this test. Attribute framework, dependency and resource failures separately. |

For a verified terminal include every field in `oracles.PINNED` matched to actual evidence and the corresponding `implementation_sha256`. Require `phase` equal to `call`, integer `hits` equal to one, the matching `origin`, `verified` true and `observation_sha256` of the canonical typed return or exception and required post-call state. Preserve supporting values and provenance in the protected journal. A flag or digest cannot authenticate itself.

For other positions use `resource`, `setup`, `harness`, `skip`, `missing` or `uncertain` with null proof. Include ambiguous attribution, unexpected fixtures, expected-failure handling, observer failure and unsupported serialization among unresolved events. Retain all underlying causes. A malformed or unbound ledger blocks the join.

Compare the two positions of each file independently. Require both verified terminal classes and observation hashes to agree. A repeatable pass gives 0. A repeatable assertion failure or target exception gives 1. Missing proof, identity conflict, unavailable observation or divergence gives an unknown verdict and no resolved trace. The reducer returns `outcomes`, `reasons` and `traces` in previous then merged order, recording the first blocker per file. Preserve any other causes separately. Keep both passes, both failures and unresolved cases. Reuse the same physical verdict across every selection of that file. Two matching observations establish agreement for those repeats only.
