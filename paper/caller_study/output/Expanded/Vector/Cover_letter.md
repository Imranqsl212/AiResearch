# Original Research Paper for Vector

Dear Editors of Vector,

Please consider “How consistently do language models choose Python defaults when the evidence reverses?” for Vector: The Journal of Engineering.

A software maintainer deciding whether to change a default needs to know which setting a caller wants and which inputs would reveal a difference. Our evaluation connects the two questions. We exchange answer labels, reverse the reliability of an example, and score both the resulting decisions and their consequences for programs.

In two designated 7B profiles, explicit probabilities corrected 40 and 81 choices while completing only zero and one additional four-choice blocks. A separate recount of the saved replies agreed on all aggregate counts for the two profiles. In a seven-package execution experiment a calibrated rule reduced expected mismatch from 26.8% to 15.4%. Even knowledge of the request left a 12.5% lower bound with the available edits.

We scanned 302 public GitHub projects before a resource and time limit interrupted collection. In the assertion sample, local formatting choices reduced mean mismatch from 44.08% to 17.49% across 61 eligible projects. The gain was smaller when holding out whole files. These estimates describe the collected projects only.

For engineers assessing a proposed edit, the results support three checks. Can the model select each option on request? Do equivalent labels preserve the decision and opposite evidence reverse it? Which inputs actually distinguish the options? The supporting materials let reviewers replay these comparisons without model weights or an accelerator.

Reference 17 identifies an earlier public draft from which we drew the release frame. This article reports new measurements. The first JSON protocol was public before collection. We recorded the second plan locally before the search and published it during collection. The paper identifies each exploratory analysis.

Sincerely,

The corresponding author

---

**Author review note.** Remove this note before sending. Sign with the approved name and contact information. Verify the author list, contributions, reporting of prior work and data-release rights. Attach the corresponding author profile and graphical entry. Confirm fee coverage before accepting a publishing obligation and ensure no other journal is considering the manuscript.
