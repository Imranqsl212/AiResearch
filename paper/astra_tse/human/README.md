# Two blank forms for an independent check of the sixty menu choices

**No participants, judgments, invitations or approvals.** These are draft materials for a possible check of face validity. They have never been sent. The [earlier forms](../../astra_next/human/README.md) cover ten other tasks. No human ratings enter either the present article or its archived scores.

## What a reader can assess

Could a caller of this function plausibly need each of the two values as the default? The forms ask about both candidate requirements independently. Each reader sees the package, function, normalized installed signature, parameter and two requests. They see no model, answer, score, sampled display, card distribution, benchmark hypothesis or preferred alternative. The installed value is visible. A reader can recognize a package or infer that one action keeps that value. This is blinding to model outcomes only.

Credibility is a reader judgment. It cannot establish how often clients make a request, whether a behavior is a defect, the identity of the observed setting, or whether an edit preserves behavior. The authors knew the model results when preparing these forms. Later ratings cannot convert a retrospective analysis into a prospective one. The protocol here never removes sites from the primary sample.

## Files and procedure for a coordinator

* [Packet A](reader-a.zip) and [packet B](reader-b.zip) each contain instructions, a booklet, a blank CSV and a file manifest. Keep the two packets separate. Keep the [mapping](key.csv), article, repository and study outputs away from prospective readers until their private responses are final.
* Both packets use the [same panel](../results/installations.csv) and [normalized declarations](../../astra_next/release_expansion/cases.json). The generator selects fields describing the installation and never reads model event logs. SHA-256 with the fixed seed in [forms.py](forms.py) generates item codes, independent presentation orders and a balanced layout. Each packet presents the installed requirement first at 30 sites. The corresponding second packet reverses the order at every site. The seed and code are public in a checkout. The codes label the items. Anyone with the generator and data can reconstruct them.
* Before any contact, confirm ethics requirements, permissions to share the declarations, recruitment and consent procedures, compensation, withdrawal, storage, retention and a private return channel. These packets alone cannot establish approval. The approach envisages two independent Python practitioners who did not prepare the panel or read the model outcomes. Do not provide both forms to one reader. No contact is authorized by this preparation.
* If a review is later approved, preserve original packet digests and privately record each reader's prior exposure, role and relevant experience without including personal data in the repository. Have the readers work separately and keep the first returns unchanged. Keep returns and comments outside this checkout. Compare only after the two returns are final. A reader who stops early can leave the remaining rows blank.

## Calculations

Each role (keeping and switching) has its own 3 × 3 table in the order credible, unclear, implausible. The coordinator matches item codes to sites before comparing the roles. Skips and blanks appear separately in coverage. No judgment is imputed. A fully observed site has both roles rated by both readers. Record the number of sites with all four judgments. Never treat the two roles from one site as independent packages.

For each role report both reader marginals, raw agreements and the fraction of usable pairs in agreement. The comparison also computes unweighted [Cohen's kappa](https://journals.sagepub.com/doi/10.1177/001316446002000104). If N pairs are observed, A agree and E is the sum of the three products of matching row and column totals, kappa equals (N A − E) / (N² − E). An undefined result is null. With no observed pair, both the rate and kappa are null. Agreement can reflect common response habits. Inspect the cross-table and reasons for disagreement before considering any interpretation. This instrument provides no threshold for acceptance and makes no population claim.

## Offline commands

From the repository root with CPython 3.11, use the first two commands to check the empty forms and the comparison logic. The unit tests use synthetic responses in memory. They do not create completed forms. The last command illustrates how a coordinator with separate, authorized private returns could obtain aggregate counts. It accepts the A file first. It emits no free-text comments.

~~~sh
python3.11 -B -S -m paper.astra_tse.human.forms
python3.11 -B -S -m unittest paper.astra_tse.human.test_forms
python3.11 -B -S -m paper.astra_tse.human.forms --compare "$PRIVATE/a.csv" "$PRIVATE/b.csv"
~~~

The optional `--write` flag rebuilds the two blank ZIPs and the coordinator key. It never sends a message. Check the exact version before any future use. There is no upload, form submission or data collection service here.
