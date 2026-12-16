# Independent review of released Python defaults

**Human review is pending.** This packet contains two empty forms. It records no recruitment, participant agreement, ratings or human approval. The [full-function pilot](../human/README.md) has its own review. This extension asks a narrower question. Could a caller reasonably require either value at parameter binding, and do the release declarations support the proposed tests?

The frame follows the [one-literal protocol](../binding/protocol.md). Use the first 60 cases in the [release inventory](../release_expansion/cases.json), or all cases when fewer are available. The [manifest](packets/manifest.json) records the exact count, seed and input and output digests. A review conducted after experiments can assess these materials. It cannot establish prior approval or change the inclusion of projects in the reported model results.

## Hand-off for a coordinator

Use an outcome-blind coordinator and two independent Python practitioners with maintenance experience. Exclude task designers and readers previously exposed to these study items or outcomes. Settle local review, consent, privacy and withdrawal procedures before recruiting anyone. Keep each person's identity and any consent records separate from these files. Results and other readers' judgments stay hidden through adjudication. Preserve reader assignment, dates, incidents, original unedited returns and receipts privately. The tooling cannot authenticate people, their independence or the timing of a review.

Run the commands in this directory with Python 3.11 or later. No package code runs. No model calls, internet access or installation are needed to prepare or process forms.

```sh
python3 -I -B -S review.py check
python3 -I -B -S test_review.py
work=$(mktemp -d)
python3 -I -B -S review.py build "$work/packets"
diff -r packets "$work/packets"
```

1. **Blind round.** Give one person only [r1.html](packets/r1.html) and the other only [r2.html](packets/r2.html). Each opens a local HTML file in a browser. Drafts can be saved and loaded privately. Ask readers to take breaks and keep unfinished drafts off shared devices. Collect the original `blind-r1-return.json` and `blind-r2-return.json` in one new, access-controlled directory outside the repository. Set `private` to that directory. Never distribute the repository, manifest or [orientation key](packets/key.json) to the readers.
2. **Freeze both returns.** Check that each reason addresses a concrete use, implausibility or missing context. Resolve clerical omissions privately before sealing. Do not coach ratings. Run `seal` below. Preserve a separate copy of `blind.lock.json`. Each generated audit form is bound to this receipt.
3. **Source and test audit.** Give each reader their own `audit-r1.html` or `audit-r2.html` and access to the pinned source archives identified in that form. Inspect the named members as text without installing the packages. Verify release, callable, parameter kind, default type and value. Check all 12 [expected bindings](../release_expansion/verify.py) per project, crossing the two declarations, original and swapped defaults and three calls (omission and two overrides). Each reader records supporting lines, traces and any uncertainties. No library behavior after entry is assumed. Collect `audit-r1-return.json` and `audit-r2-return.json` beside the original returns.
4. **Compare.** After both audits arrive and explanations have been checked, run `compare`. Preserve `audit.lock.json` separately. Complete the generated `decisions.json` using the rules below, then run `summarize`. Keep the original data and the resulting `summary.json` private pending review for disclosure.

Run these commands at their respective stages, allowing time for each review.

```sh
python3 -I -B -S review.py seal "$private"
python3 -I -B -S review.py compare "$private"
python3 -I -B -S review.py summarize "$private"
```

For an optional source index, run `python3 -I -B -S review.py sources "$private" "$cache"` immediately after sealing and before the audit. Supply one or more directories of verified `<sha256>.tar.gz` files. The command verifies archive and member digests, reads the declarations as text, writes reader-specific private excerpts and records their hashes. Provide only the matching excerpt file to each reader under the applicable source terms. Use the full pinned file when necessary. Preserve the lock and both excerpts through adjudication. No upstream excerpts belong in the public forms.

The coordinator should stop on exposure to prohibited materials. Preserve affected files and the reason privately. Restart the affected reader's two rounds with an unexposed replacement and fresh receipts. Keep only demonstrably unaffected work. Missing returns leave review pending. The software rejects drafts, absent independence confirmations, blank questions, invalid scores, altered codes or order, cross-reader returns and changes to previously sealed bytes. It refuses to replace receipts, decisions or reports.

## What readers can see

SHA-256 ranks case identifiers separately by reader for presentation order. An independent ranking alternates the side shown first. The other reader sees the opposite orientation in every case. The key records the source identifier, reader-specific code and source index of X (0 for older, 1 for newer). Each reader keeps the same order, code and orientation in round two.

Round one shows the callable, names and kinds of parameters, omitted argument and two candidate values. The generator reconstructs the installed parameter layout from the [binding design](../binding/plan.py) without reading outcomes. Both readers see this layout with all defaults masked, even where the two releases differ in other parameters. Each side is assessed separately, with no proposed use case or preferred outcome. Familiar APIs may still be recognizable. Record recognition separately. The source inventory and public seed allow reconstruction, so blinding depends on distribution. Round two adds normalized signatures, versions, paths, lines, archive URLs and hashes, plus the test specification. It still omits model outputs.

## Prespecified scoring and disagreements

Use the pilot's four ordered categories for each side. A score of 1 indicates no credible application, 2 requires a major assumption, 3 describes a realistic use and 4 a concrete dependency with a clear consequence. U indicates insufficient information and lies outside the ordered scale. The eligibility unit is the whole project. Both readers must independently score **each** side at least 3, support **each** source and approve the binding checks. U, unsure and every failed criterion block eligibility. Recognition is descriptive.

Every difference and shared failure creates an entry in the decision record. Review the unedited reasons and every flagged criterion. Record a method (`consensus`, `third` or `unresolved`), disposition (`retain`, `revise` or `exclude`) and a rationale addressing all concerns for each flagged project. If needed, a third independent practitioner first judges the disputed points without seeing the earlier answers. Only nonblocking differences can be retained. Unresolved disputes require exclusion. Revisions need a new input version and fresh independent review. Withhold an item if a material issue emerges even after the forms close.

Report the original two-reader contingency tables with reader 1 in rows, the number of pairs, exact agreements, agreements on passing the threshold and joint passes. Report recognition by reader. For plausibility also report the number scored by both, exact agreement on this subset and Cohen's linearly weighted kappa using absolute score distance. Kappa is undefined when no pair is jointly scored or the expected disagreement is zero. Report dispositions and adjudication methods separately. Two sides per project are nested observations. No independent-project inference follows from doubling the count. Any subsequent analysis restricted to eligible projects is a sensitivity analysis.

## Optional browser check

With Node, Playwright Core and a local Chromium-compatible browser available, run `node check_ui.cjs "$browser"` where `browser` is the executable path. This opens isolated offline pages, visits every item at two widths, downloads and restores an empty draft and checks rejection across readers. The test records no participant judgments.
