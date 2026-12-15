# Draft for author review · IEEE Transactions on Software Engineering

Dear Editors,

Please consider *When Should a Model Put the Bug Back? Choosing and Editing Code from Execution Logs* for IEEE Transactions on Software Engineering.

A maintainer receives an execution trace that conflicts with working code. Should an assistant restore the behavior in the trace? The answer depends on how the program in that trace came to run. We present a way to evaluate whether an assistant uses that information and whether the resulting change works.

The study revisits a benchmark in which the displayed output often changed along with the evidence for trusting it. We reconstruct matched comparisons, exhibit a shortcut that reproduces a large contrast, and design a more demanding test with a proved limit on what a restricted reader can achieve. On ten Python projects we compare selecting a supplied implementation with writing a replacement. We integrate the files into the projects and track preservation, repair and failed delivery separately.

Prior work has compared selection with editing and measured damage to working code. Our contribution concerns the evidentiary value of a truthful run selected by a fallible process. The paper specifies how the same result can justify opposite actions and how to test the decision separately from its implementation. The software, archived responses and execution receipts support offline analysis. The empirical claims are exploratory, with explicit limits on generalization across projects.

The manuscript describes the role of AI in the study and writing. We provide a separate technical supplement and proposed review materials.

Thank you for considering this work.

Sincerely,

*Corresponding author to complete after approval*

---

## Remove this checklist from any final letter

* Confirm the [submission track](../submission/track.md), authorship, correspondence, metadata, permissions, funding, conflicts, concurrent-review status and exact public versions. Describe any related submissions and prior publication history accurately.
* Add the decisive result with its denominator. Check the final title and wording against the [article](../article/study.md), [novelty statement](../submission/novelty.md) and [journal rules](../venues/SOURCES.md). List only files that will actually accompany the submission.
* Obtain approval of all materials and author declarations. This document has no signature, submission status or authorization to send.
