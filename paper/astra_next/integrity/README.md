# What is checked offline

The [27 header hashes](rosters.sha256) were indexed locally after all rosters were fixed. Each header binds a model tag and manifest, service version, assignment order, seed, generation cap, timestamps and source file digests. The [reader](check.py) rebuilds all user messages and verifies the exact request schema as well as the private scoring fields, separately. Every public request contains only one user message. The optional format schema and generation parameters are part of the request. Model identity comes from local service records. A digest alone cannot establish who issued a request or certify an external timestamp.

~~~sh
python3 -B -S -m paper.astra_next.integrity.check
python3 -B -S -m unittest -v paper.astra_next.integrity.test_guards
~~~

The first command re-creates all 30,948 assignments from their generators, including the conditional 212. It reads no answers. With the explicit option --sealed, it also requires each receipt and seal. A given ID has one start and one terminal receipt. Unmatched starts, duplicated receipts, inconsistent options, partial lines or broken hashes stop the replay.

The second command mutates synthetic examples. It checks detection of a changed fixture, damaged plan, switched current runner, duplicated success, interrupted call, false denominator, leaked goal, extra message fields and globally reversed goal labels with a newly computed trial ID for every row. A positive control must still pass. These tests establish that the checker rejects the listed changes. They cannot detect every possible study error or verify an external service's internal context.

The [test inventory](test-modules.txt) names the controls included in the complete suite. The independent history reader uses a separate import root. Its tests run in their own interpreter. The main replay uses the standard library with user packages disabled. Its direct Python children raise on attempted network operations. A full replay checks trusted local reference functions and constructed counterexamples. The replay of evaluated model responses reads recorded execution results and never invokes a submitted function. The optional live runners are separate programs.
