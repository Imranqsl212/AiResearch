# What remains distinct after comparison with prior work

**Scope.** We ask a tool to choose one of two real Python defaults. The installed signature, the candidates and the observed binding remain the same within an evidence pair. A change in the stated sampling rule reverses the more probable request. We inspect both assignments of the labels. A separate check asks which of the two files a caller test would accept.

The related-work search focused on potential counterexamples to the contribution. It covered paired tests of programs, library evolution, test oracles, acceptance of unchanged code, example selection and decision rules. We checked the sources below on 16 December 2026. This comparison cannot establish priority or completeness. The [reading guide](READINGS.md) gives locations and limits for every citation in the article.

## Closest designs

| Precedent | What already exists | What we change or measure |
| --- | --- | --- |
| [Liang et al., §2.2 and §3.2](https://arxiv.org/pdf/2607.26244v2#page=3) | Paired interventions on expected test outputs, explicit implementation controls and joint success on fresh inputs. | We hold the displayed binding fixed and reverse its interpretation through a sampling rule. Selecting a supplied value removes implementation search. |
| [X. Chen et al., §3 and §4.1](https://arxiv.org/pdf/2611.08269v3#page=6) | Finite choices, unchanged controls, hidden obligations and release checks across runtime migrations. | At one installed release the requested binding can be either candidate. The observation rule can favor either of them. |
| [Pradel, §2.5–2.6](https://software-lab.org/publications/icse2026_Testora.pdf#page=4) | A differential test exposes a change. Pull-request text and other artifacts help classify the difference as intended or unintended. | We give both possible orders for the same edit site, then ask whether a test could tell the candidate files apart. |
| [J. Chen et al., §3.1–3.2](https://arxiv.org/pdf/2610.09267v1#page=7) | A correct adaptation may break an old test. The benchmark uses the reference change to define post-upgrade expectations. | We separate compliance with a literal change from agreement with the opposite release on selected inputs. Either result can occur without the other. |
| [Montandon et al.](https://doi.org/10.1016/j.jss.2025.112460) | Empirical study of changed default arguments and consequences for client code. | A declaration pair supplies a decision menu. We make no estimate of the incidence of downstream breakage. |
| [Honarvar et al., Definition 4](https://www.doc.ic.ac.uk/~afd/papers/2025/TSE.pdf#page=5) | Consistent correctness across neighborhoods of related programming questions. | Our four decisions combine a required action reversal with invariance under an exchange of labels. |
| [Gloaguen et al.](https://proceedings.colm.cc/paper_files/paper/2026/file/b328c5bd9ff8e3a5e1be74baf4a7a456-Paper-Conference.pdf) | Tests of agents on issues that no longer require code changes. | A preserve order is paired with a switch order at the same site. Either constant policy fails a complete pair. |
| [Si et al., §§2 and 5](https://aclanthology.org/2023.acl-long.632.pdf) | Demonstrations compatible with different rules, and interventions on instructions and labels. | We specify the likelihood for each candidate and evaluate the posterior mass of the selected one. |
| [Shafto et al., Experiment 3](https://shaftolab.com/assets/papers/shaftogg14.pdf) and [Alister et al., Experiment 1](https://doi.org/10.1037/xge0001939) | The selection mechanism can change what a person infers from the same observations. | The choice is a typed software value. Each of the two sampling regimes has a unique optimal action and a known expected score. |
| [Vijayvargiya et al., §§2–3](https://arxiv.org/pdf/2502.13069#page=3) | Interactive repair agents obtain details of underspecified issues. | Our one-response protocol removes clarification. Asking appears only in a decision calculation. |
| [Alvim et al., Definition 3.3](https://doi.org/10.1109/CSF.2012.26) and [Nielsen, equation (44)](https://arxiv.org/pdf/1401.4788#page=7) | Optimal gain from an observed message and the relation between Bayes error and total variation. | We apply those facts to archived pairs, classify which four-decision successes remain possible and change exactly what a consumer may see. |
| [Hanna and Feng, Tables 1–2](https://arxiv.org/abs/2608.11947v2) and [Gao and Lai, abstract](https://doi.org/10.1093/jamiaopen/ooag149) | A preprint separates order sensitivity from accuracy. A journal study models response variation to support abstention. | We count physical values surviving a binary exchange, show how the acceptance rate relates to errors on two different tasks and compare the selected files with release observations. |
| [Lee et al.](https://proceedings.colm.cc/paper_files/paper/2026/file/ccf4d038975434f974374fcc18119e4d-Paper-Conference.pdf) | Prompting for a format and enforcing it can have different effects. | The matched release comparisons concern a combined change. They cannot identify which component caused a difference. |

The linked versions of Liang et al., X. Chen et al. and J. Chen et al. are preprints. Their inclusion avoids relying on the absence of an archival version to justify a contribution.

## Limits on the contribution

* Passing the explicit control shows that the selection rule would reach the requested file on these trials. Copying the ticket can suffice without understanding source code.
* Failing the inference test leaves open how much is due to notation, tokenization, priors or the implementation of the output constraint. A simple rule reading three cards would succeed on this construction.
* The finite decoder limit applies to the specified input fields and the recorded strings. Token counts, history, multiple calls or access to the prompt change the question.
* The separate caller probes cannot establish how many real clients would accept either edit. They illustrate when a test is unable to verify a proposed change.
* Selection of the main contrast after seeing the release results makes this a descriptive study. No priority, causal or general capability claim follows from combining these ingredients.
