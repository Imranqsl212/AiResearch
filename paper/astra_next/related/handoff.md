# When the downstream implementer has only the reply

Focused follow-up on 15 December 2026 UTC, after observing the ten-project Python pilot. This search concerns the new [reply calculation](../mailbox_control/README.md). It does not establish priority. We checked the linked primary reports without replicating their experiments.

## Four comparisons that change the claim

| Source and location | What it already establishes | Implication for this manuscript |
|---|---|---|
| [Alvim et al., CSF 2012, Definitions 3.3 and 3.5](https://homepages.dcc.ufmg.br/~msalvim/publications/2012-CSF.pdf#page=3) | Given an observation, choose the action with the largest posterior expected gain. The special case of guessing one hidden value correctly gives a sum of maxima of joint masses. | The bound is a direct application of a familiar decision rule. Use context and the complete reply as the observation and the requested contract as the hidden value. Exact repetitions give the particularly simple count here. |
| [Bilous et al., 2026, §§4.4 and 5, Tables 6–7](https://www.mdpi.com/2504-4990/8/10/336) | They separate optimal use of an experiment from what a particular model achieves with its context. Their replication compares sources on constructed coding tasks and reports harm in all 12 augmentation contrasts, with 11,516 of 11,520 scheduled observations completed. | Harm after adding correct context is established elsewhere. Here we also restrict which information a subsequent service can receive. One comparison concerns the maximum attainable on fixed responses from different interfaces. A gain over that bound for one decision does not order the two sources for every task. |
| [Luo et al., preprint v1, §§3.1–3.2 and 5.1](https://arxiv.org/html/2505.14597v1) | CTF-Code uses nearby specifications requiring different solutions, holds test inputs fixed and constructs changed expectations. Solving the original problem despite a changed requirement is among the reported failures. | Sensitivity to a small edit to a specification is established as an evaluation target. Here two contracts, their installation and an actual execution are common to a pair. One changed letter assigns the client’s choice. We compare exact message collisions with behavior after splicing and with an independently elicited decision. |
| [Richter et al., ClarifySDK, preprint v1, §§III-C and III-D](https://arxiv.org/html/2612.04314v1) | They use reference clarifications, simulated replies and implementation tests, discounting success by turn count. They also assess question quality. | We fix what will be asked and explicitly vary its cost and chance of a timely reply. This removes question generation as an explanation while leaving an implementation bottleneck. Free-form question quality is outside the pilot. |

## What the restriction buys and what it gives away

A context here includes the installed program and the displayed producer. The two opposed orders differ only in the client field. A hypothetical second stage that may read the original message can recover the field without analyzing a single character of the model reply. The reported ceiling is irrelevant to that architecture. Its use is to ask whether improving only the recipient of the generated code would suffice. Any exact text difference, even whitespace, can help the in-sample oracle. The rate is an optimistic bound on these fixed records, without a claim about independent future samples.

We searched for minimal counterfactual changes in code generation, model sensitivity to changed requirements, a single clarifying turn, decision order and context selection, and posterior optimal gain for finite channels. We followed the article and conference records where available. The [CCL accepted paper list](https://cips-cl.org/static/CCL2026/en/cclProgram/accepted/index.html) entry DI-2026-0632 has a different author list from [Luo et al. v1](https://arxiv.org/abs/2505.14597v1). The citation and description above identify the preprint we read. All four entries are in the [bibliography](sources.bib).

## Boundary of the release experiment, 16 December 2026

[CTF-Code](https://arxiv.org/abs/2505.14597) already probes sensitivity to small changes in requirements. Our estimand is the joint success of opposite orders on a single installation after reversing the labels. Holding the execution evidence still also gives an exact downstream ceiling from identical replies.

[Zhu, Lim and Kan](https://arxiv.org/abs/2609.04061v2) study excess edits using injected syntax-tree changes with a known minimal solution. Our default tool enforces locality mechanically. Two real releases can agree on the output before an edit and disagree after a single localized change. The [caller check](../runtime_pairs/README.md) reports the denominators including missing traces.

[Feng et al.](https://arxiv.org/abs/2610.35488v2) evaluate refinement of requirements over time in FeatureLoop. They report human review across 34 repositories. Our tickets are alternatives presented in separate chats and the human judgments remain pending. The new corpus cannot establish realistic request frequencies or multi-turn agent performance.
