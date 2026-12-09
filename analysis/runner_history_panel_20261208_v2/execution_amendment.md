# Collection runtime amendment

This amendment records a collection-script correction after the first three v2 assignments. The initial sandbox launch failed before sending prompts. The same three slots were retried under the authorized Codex CLI context and returned successful model answers, replacing their earlier infrastructure-failure ledger rows. The dispatcher then stopped because its progress guard compared the number of rows, which correctly remained three, rather than checking whether the rows' statuses and attempt numbers changed.

Before further calls, the guard was corrected to compare each configured trial's `(status, attempt)` state. It does not change the frozen plan, prompts, models, effort settings, history draws, outcomes, or scoring rules. The initial plan digest remains `60a33d074e9d11bf05603f718fc299e1af28470636123e7c790214643ed31fc3`; the correction is recorded separately in `execution_amendment.json`. This is a transparent operational deviation from the initial source-hash receipt. Preserve the first three valid responses and their failed pre-prompt attempts in the raw captures.

## Post-collection reporting amendment

After all 3,072 assignments had been collected, the V2 report renderer was extended to print task-level contrasts and a dedicated four-panel model-by-effort figure. The summary calculations, roster, prompts, responses, scoring rules and article results did not change. The figure helper and updated report hashes are recorded in `analysis_amendment.json`; no additional model calls were made.
