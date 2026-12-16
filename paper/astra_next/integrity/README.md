# What is checked offline

The [27 header hashes](rosters.sha256) were indexed locally after all rosters were fixed. Each header binds a model tag and manifest, service version, assignment order, seed, generation cap, timestamps and source file digests. The [reader](check.py) rebuilds all user messages and verifies the exact request schema as well as the private scoring fields, separately. Every public request contains only one user message. The optional format schema and generation parameters are part of the request. Model identity comes from local service records. A digest alone cannot establish who issued a request or certify an external timestamp.

~~~sh
python3 -B -S -m paper.astra_next.integrity.check
python3 -B -S -m unittest -v paper.astra_next.integrity.test_guards
~~~

The first command re-creates all 30,948 assignments from their generators, including the conditional 212. It reads no answers. With the explicit option --sealed, it also requires each receipt and seal. A given ID has one start and one terminal receipt. Unmatched starts, duplicated receipts, inconsistent options, partial lines or broken hashes stop the replay.

The second command mutates synthetic examples. It checks detection of a changed fixture, damaged plan, switched current runner, duplicated success, interrupted call, false denominator, leaked goal, extra message fields and globally reversed goal labels with a newly computed trial ID for every row. A positive control must still pass. These tests establish that the checker rejects the listed changes. They cannot detect every possible study error or verify an external service's internal context.

The [test inventory](test-modules.txt) names the controls included in the complete suite. The independent history reader uses a separate import root. Its tests run in their own interpreter. The main replay uses the standard library with user packages disabled. Its direct Python children raise on attempted network operations. A full replay checks trusted local reference functions and constructed counterexamples. The replay of evaluated model responses reads recorded execution results and never invokes a submitted function. The optional live runners are separate programs.

## Direct agreement

A second implementation of each technical screen reads the original observations, reconstructs all 336 deliveries and joins them to the recorded typed execution outputs. The main replay checks the whole result against [the independent recount](../recount_edges/screens.json) and compares both original tables, including all 323 exported scalar fields. The word "shown" in those two old score files labels the first test index. The interface screens did not show that test to a model.

For the history panel the [comparison](agreement.py) requires agreement on the context, layout, arm, prompt digest, trial ID, both runner counts, parsed letter, validity, copying, retention, decisive optimum, expected correct mass and prompt length for each assignment. It checks the common score cells for both retention groups, task deletions, both rates and all views. Both fixed and adaptive error counts are compared at budgets zero through four for each of 16 contexts per view. The primary scorer also computes higher budgets. The independent scorer also computes paired transitions. The shared range has no fitted tolerance. The two presentations of a tie are pooled for this comparison. Only complete pairs enter repeat disagreement.

~~~sh
python3 -B -S -m paper.astra_next.integrity.agreement --screens
python3 -B -S -m paper.astra_next.replay --panel
~~~

The second command requires the sealed panel. These checks detect differences between the two programs. Both depend on the same local service records and archived execution outputs.

## Reading the review copy

The packet builder checks inline relative Markdown links against the case-sensitive file list of each edition. This includes images linked from Markdown, simple heading names, explicit section identifiers and line references. The check ignores ordinary web and mail destinations and does not test a hosting site's rendering. It accepts folder links. Test the actual local ZIP files by passing one or both paths.

~~~sh
python3 -I -B -S paper/astra_next/integrity/links.py paper/astra_next/output/bundles/anonymous.zip paper/astra_next/output/bundles/authors.zip
~~~

The historical review ZIP omitted a browser-test receipt named by its demonstration guide. Both new editions add that previously tracked [receipt](../../astra/demo/browser-test.txt) under its original relative path. Its SHA-256 starts with 1f7b0064909f. The historical archives and files remain unchanged.
