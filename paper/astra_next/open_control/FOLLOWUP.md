# Two resources a maintainer might have

Post hoc extension to the [open-file control](DESIGN.md), 16 December 2026 UTC. The first experiment is complete. We have seen the source, locator choices, submitted functions and public returns. We know that the lowercasing neighbor in TextBlob and the requested function can pass the same screen. This document precedes the additional evaluations and lexical rankings. No model prompts or model calls change. All conditions and failures will be retained.

## A second example derived from the instruction

Apply one rule to all explicit assignments. When the prompt contains “without changing letter case” and the input consists of a single ASCII string with letters, swap the case of all letters. Retest each candidate that passed the original check, in both the original and revised module. Keep it eligible only if both calls return strings equal to the case-swaps of their previous values. Otherwise make no additional call and retain the original list of candidates. Require a unique remaining candidate. Keep the installation if there is no unique one. Apply the original scope rule and tests unchanged.

We expect this hand-constructed check to exclude the lowercasing neighbor and retain both correct directions in TextBlob. An ambiguous survivor, an incorrect delivery or failure of either direction would contradict this prediction. Applying a string predicate derived from a known failure to this same task can show feasibility only. Record both the new calls and whether a hidden input already contained the transformed argument. No hidden test is used to choose that argument.

## Search before opening a file

Offer an ordinary lexical search control the exact behavior sentence used for locating a path. First make just the displayed paths available as documents. In a second condition add the complete Python source of each listed file from the installed release. Search the original release tree used by the locator, before any alternate default is introduced. The latter condition can read many files and has a different information budget from the models. Do not use the filenames of the correct modules as query terms or choose a search method on accuracy.

For both conditions use ASCII letters and digits, adding boundaries at lowercase-to-uppercase transitions, and lowercase the results. Use each distinct query term once. No stemming, synonyms or stop list. Rank within each revision by this BM25 score, with N documents, document frequency f, document length L, mean length M and term frequency t.

~~~text
sum over matching terms of
    log(1 + (N - f + 0.5) / (f + 0.5)) × 2.2t / (t + 1.2 × (0.25 + 0.75L/M))
~~~

Round scores to twelve decimal places for ordering. Resolve ties by displayed order in each of the two presentations. Include zeros. Check the exact tied rank interval of the intended file and show how much a top-three list could change coverage. Only the first file is opened. Count single-file revisions separately. Compare with the expectation of sampling one file uniformly per presentation. No significance test.

We have no directional prediction for retrieval. Report both search conditions for all ten multiple-file revisions and both path orders. Connect each to the original unique rule, the new case check, the known-entry control and a perfect downstream implementation on the same 24 explicit orders. A location miss is always invalid. Preserve guarded and strict success, count only final repairs and specify reuse of the same selected path. Treat any gain as a control that uses additional information. No inference to iterative repository search or to unobserved tasks.
