# Independent review of six small API tasks

Use only your own packet and the upstream documentation. Keep your ratings private until both readers have submitted. Do not inspect the study results, assignment files, other reader's packet or coordinator mapping. Record whether you have already seen any outcomes and which items they concern. If so, mark those items for independent reassignment. This packet cannot prevent a reader recognizing public APIs.

For each item in `cases.json`, read the two requirements and source variants, then examine all five proposed input/output checks. Assume the two requirements have equal standing. Inspect exact output, including string escapes and line endings. Verify a distinguishing example and a separate boundary input by hand or in a clean local library environment. Do not execute material from model sessions. Copy `ratings.csv` outside this packet and record your judgments.

* Score plausible_x and plausible_y separately from 1 to 4. Use 1 for no credible documented use, 2 for a contrived use, 3 for a plausible application and 4 for a concrete documented need. Cite the API reference and give a one-sentence use case for each.
* Set distinguishable to yes if requirements imply incompatible outputs for at least one admissible input. Set fixture_correct to yes only if all checks agree with the two contracts. Set witness_valid to yes only if the first input separates them. Use yes, no or unsure in each field.
* Mark needs_revision for any score below 3, any no or unsure, leaked intent, unexplained assumptions, equivalent duplicate or inadequate coverage. Give the failing input and corrected expectation, if any. Add an alternative_input even for an accepted item.

Do not edit the supplied files. Return only the completed copy and your prior-exposure note through the agreed review channel. No ratings have been imputed.
