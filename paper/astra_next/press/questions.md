# Ten questions after the talk

## 1. Can I get the headline result without reading a line of code?

Yes, for the historical contrast. A table can map the observed value to the program that produced it. With one or nine matches out of ten, any three distinct positions tell you which extreme you saw. Follow at nine, invert at one and leave the other-source decision fixed. That produces a 100-point contrast. It establishes very little about how a model arrived at a decision. The [later test](../PANEL.md) instead uses histories with four or six matches. Even an optimal adaptive reader of four positions gets at most 40 of 60 right in the specified design.

## 2. What if you merely changed the example?

That happens in 110 of 128 endpoint sets per configuration in the original comparison. Requiring both the same output and the same latent request leaves 18 sets. Rematching on installation and observed producer gives 76 with an unchanged display, but the latent request changes in 58 of them. The contrasts on those 76 range from −1.3 to +100 percentage points. They measure selection of the producer. They cannot be read as changes in correctness on the same request. [Trace the three comparisons](../claims/README.md#producer_rematch).

## 3. Isn't the displayed result a perfectly good test oracle?

Only if the client or another binding source says so. Output from an unspecified process can help diagnose what ran. The Pydantic 2.8.0 implementation returns the expected spelling on the shown example and passes all 71 selected project checks across our two revisions. It disagrees with 2.6.4 on 11 of 37 client calls. A second input can reveal the version. Whether that also helps infer the request depends on [how the runner chooses](../usage_evidence/VALUE.md).

## 4. Why not always leave the installation alone?

Keeping protects every working start and repairs none. We compare preservation and repair on separate start classes. A filter that suppresses changes without learning the goal can sometimes pass both point thresholds. Check [what that filter sacrifices](../retention/README.md), actual repair and whether the right edits land on the right cases.

## 5. Aren't 11,040 replies enough to rank the models?

Those replies include diagnostic questions, three profiles, different representations and many histories of just four programming tasks. The main raw decision comparison has 960 prompts per profile. The local profiles also differ in training, size and interface behavior. The historical settings were selected after a screen and collected in different time windows. An effect of reasoning effort cannot be isolated from those records. [Read the sampling units](../readout/panel.md).

## 6. How can an intervention look useless and still change behavior?

On 960 paired Qwen3 decisions, replacing the programs with their known outputs changed 97 incorrect choices to correct ones and 98 correct ones to incorrect ones. A net loss of one hides 195 switches. These are separate calls. To distinguish a stable effect of representation from variation on identical text, a study needs repeats and a suitable control. [Inspect the original pairs](../demo/index.html).

## 7. How far can ten projects take us?

They describe these ten functions. Eight cases change a documented default. Two compare releases. One owner supplies two projects. Hundreds of prompts per model can improve coverage within these cases but cannot add another project. We show the owner weighting, the two strata and what changes if each owner is omitted. Even a favorable point result would need a [new independent study](../registration/README.md).

## 8. Hasn't the choice versus editing comparison already been done?

Yes. [Singhal and colleagues](https://arxiv.org/html/2401.15963v3) compared classification with editing. [Kim](https://www.mdpi.com/2673-2688/7/10/392) separated recognition, action and functional results. [Gao and colleagues](https://arxiv.org/html/2607.24604v3) measured repairs and harm under varied execution evidence. Here we specify why a true output might support opposite requests, fix the displayed example, bound simple ways to read a history and test what actually reaches an installation. [See the side-by-side comparison](../related/README.md).

## 9. When should an assistant ask a question?

Charge for both the interruption and any error left after a reply. Start with six matches, equally likely requests, an error cost of 100 and two perfectly implemented actions. Switching costs 40 in expectation. A question that costs five, resolves the request 80% of the time and otherwise leaves the installation alone costs 5 + 0.2 × 60 = 17. If nobody replies, the same policy costs 65. These are examples with a specified fallback. [Change the assumptions](../demo/index.html).

## 10. Can a laboratory check the central table without your accounts?

The [small export](../central/README.md) recalculates the table from grades with standard Python. It cannot tell you whether a program deserved a grade. Extract a full review copy and run `python3 -B -S -m paper.astra_next.replay` to go back to the archived replies and execution receipts. This checks consistency without running submitted code. A fresh execution requires the pinned projects, test environment and isolation. A new sample of model responses is a separate experiment.
