# Research article for Vector

Dear Editors of Vector,

Please consider “How consistently do language models choose Python defaults when the evidence reverses?” for publication as a research article.

A software maintainer deciding whether to edit a default argument faces two questions. Which behavior does the caller need, and can the available files reproduce it? Our study connects a controlled test of language-model decisions with program executions in both directions between Python releases.

Reversing the reliability of an example should reverse the choice. Exchanging response labels should preserve the setting. At 60 installations, the two designated 7B profiles improved on individual choices with explicit probabilities but rarely met both requirements together. In separate executable tests, a calibrated rule reduced expected mismatch from 26.8% to 15.4%. Three packages accounted for the reduction. Even knowledge of the true request left a 12.5% lower bound with these edits.

The paper gives engineering teams a practical way to test a decision aid before relying on its recommendations. It also identifies situations in which the solution requires a change beyond the default. The supporting files let researchers reproduce the scores from recorded responses without running a model.

Reference 17 identifies the earlier public project from which we drew the release frame and messages. This article reports new experiments, marks the analyses designed after earlier results were known and retains all recorded outcomes.

We also compared the profiles with simple rules and tested whether neighboring fixtures predict a project’s expected JSON format. Only 17 expectations from seven projects qualified. Using a project’s other tests introduced one error and resolved none. We link the public protocol (reference 20) and reconstruct a historical Starlette patch to show how formatting affected an actual test.

Sincerely,

The corresponding author

---

**Before sending, remove this note.** Confirm the byline, contact information, prior dissemination, author approvals and any declarations requested by the editor. Include the separate corresponding author profile and graphical entry. Do not submit while another journal is considering the work.
