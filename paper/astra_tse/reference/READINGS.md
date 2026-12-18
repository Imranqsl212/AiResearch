# What each reference supports

Checked on 16 December 2026. This is a targeted comparison for the article, without a systematic review or a priority claim. Each entry links to a record or text, identifies the part used and limits the inference. Numbers follow the article. The source of every measured count is separate from this guide. See the [claim register](../text/claims.json) and the [tables](../text/index.json).

Crossref supplied bibliographic metadata for the 30 DOI records. The [snapshot](crossref.json) retains only citation fields. The check allows author spellings on the paper for Mário S. Alvim and Antonio Ruiz-Cortés, the given names A. Colin for Cameron, and omission of the parenthetical nickname of Tse-Hsun Chen. We ignore title-final periods and DOI case. The journal locator 112460 is an article number. The [editable bibliography](../text/article.bib) also includes the conference records, preprints and documentation.

The 2026 COLM index labels its listings as pre-proceedings. The PDFs of FixedBench and The Format Tax identify themselves as conference papers. The bylines use the PDFs for Mark Müller, Ivan Yee Lee and Loris D’Antoni. The LibEvoBench project and version 2 report acceptance. The other arXiv citations without a publication venue identify the versions read. No review status is inferred from an arXiv record alone.

## 1. MessagePack for Python contributors · Documentation

[Upgrade notes for msgpack 1.0](https://github.com/msgpack/msgpack-python#msgpack-10).

Upgrade notes, msgpack 1.0. The notes describe the change to use_bin_type and its relation to binary data. The actual release comparison in the article uses the fallback packer.

Used in “The maintenance decision”.

## 2. Barr · IEEE Trans. Softw. Eng. 2015

[The Oracle Problem in Software Testing: A Survey](https://doi.org/10.1109/TSE.2014.2372785). [Additional source](https://coinse.github.io/publications/pdfs/Barr2015qd.pdf).

Abstract and introduction. An oracle judges whether observed software behavior is correct. A repeatable output alone leaves the desired outcome unresolved.

Used in “The maintenance decision”.

## 3. Alvim · Proc. IEEE CSF 2012

[Measuring Information Leakage Using Generalized Gain Functions](https://doi.org/10.1109/CSF.2012.26). [Additional source](https://homepages.dcc.ufmg.br/~msalvim/publications/2012-CSF.pdf).

Definition 3.3, posterior gain. Expected gain optimizes over actions for each possible message. Our finite lookup uses binary actions and the stated ticket distribution.

Used in “Requests, observations and replies”.

## 4. Nielsen · Pattern Recognit. Lett. 2014

[Generalized Bhattacharyya and Chernoff upper bounds on Bayes error using quasi-arithmetic means](https://doi.org/10.1016/j.patrec.2014.01.002). [Additional source](https://arxiv.org/pdf/1401.4788#page=7).

Section 2, equation (44). Equal-prior binary decision error is expressible in terms of total variation distance. Applying that identity requires probability laws for replies. One received response per prompt supplies a finite comparison.

Used in “Requests, observations and replies”.

## 5. Blackwell · Proc. 2nd Berkeley Symp. Math. Stat. Probab. 1951

[Comparison of Experiments](https://doi.org/10.1525/9780520411586-009). [Additional source](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf).

Page 93, summary and introduction. Compares experiments by the risks attainable with their observations. The exact value ratio here follows by partitioning the stored two-prompt contexts. We do not attribute this study-specific calculation to Blackwell.

Used in “Requests, observations and replies”.

## 6. Liang · Preprint 2026

[Do Code Language Models Follow Tests? Paired Interventions on Program Behavior](https://arxiv.org/abs/2607.26244v2).

Section 2.2, Fig. 1 and Section 3.2. Expected outputs vary for fixed inputs. Both generated programs must implement their respective rules on held-out inputs. Direct descriptions provide a capability check.

Used in “Relation to existing evaluations”.

## 7. Segura · IEEE Trans. Softw. Eng. 2016

[A Survey on Metamorphic Testing](https://doi.org/10.1109/TSE.2016.2532875). [Additional source](https://eprints.whiterose.ac.uk/id/eprint/110335/1/segura16-tse.pdf).

Introduction and overview of metamorphic relations. Correctness can sometimes be checked through relations across related inputs and their outputs.

Used in “Relation to existing evaluations”.

## 8. Ribeiro · Proc. ACL 2020

[Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://aclanthology.org/2020.acl-main.442/).

Test types, invariance and directional expectations. CheckList distinguishes behavior that should remain stable from changes expected to follow a direction.

Used in “Relation to existing evaluations”.

## 9. Honarvar · IEEE Trans. Softw. Eng. 2025

[The “Question Neighbourhood” Approach for Systematic Evaluation of Code-Generating LLMs](https://doi.org/10.1109/TSE.2025.3612251). [Additional source](https://www.doc.ic.ac.uk/~afd/papers/2025/TSE.pdf).

Definition 4 and construction of question neighbourhoods. A generator and test oracle support consistent correctness over families of related questions. Our success criterion combines a required change and label invariance.

Used in “Relation to existing evaluations”.

## 10. Chou · Findings of EMNLP 2026

[MuCoCo: Automated Consistency Testing of Code LLMs](https://aclanthology.org/2026.findings-emnlp.112/).

Abstract and method. Meaning-preserving mutations probe whether code models behave consistently. A fixed behavior is desirable in that comparison.

Used in “Relation to existing evaluations”.

## 11. Wu · Preprint 2026

[SpecPath: Testing Coding Agents Across Contract-Equivalent Specification Histories](https://arxiv.org/abs/2608.09799v1).

Abstract and construction of specification histories. Different update paths lead to the same active requirement. Our visible-deck contrast asks for opposite decisions.

Used in “Relation to existing evaluations”.

## 12. Jin · Autom. Softw. Eng. 2026

[Are LLMs reliable code reviewers? systematic overcorrection in requirement conformance judgement](https://doi.org/10.1007/s10515-026-00638-5). [Additional source](https://link.springer.com/article/10.1007/s10515-026-00638-5).

Sections 3.2 and 3.4. Pairing a correct and a faulty implementation permits separate measurement of false acceptance and rejection under a common requirement.

Used in “Relation to existing evaluations”.

## 13. Luo · Preprint 2025

[Success is in the Details: Evaluate and Enhance Details Sensitivity of Code LLMs through Counterfactuals](https://arxiv.org/abs/2505.14597v1).

Abstract and CTF-Code construction. Counterfactual changes in problem details can call for different code despite a similar description.

Used in “Relation to existing evaluations”.

## 14. Singhal · Proc. COLM 2024

[NoFunEval: Funny How Code LMs Falter on Requirements Beyond Functional Correctness](https://proceedings.colm.cc/paper_files/paper/2024/hash/c85107521f0565bf3d6bb6bb14a9eec8-Abstract-Conference.html).

Abstract and task definitions. NoFunEval studies requirements beyond functional correctness and includes editing and classification.

Used in “Relation to existing evaluations”.

## 15. Gloaguen · Proc. COLM 2026

[Coding Agents Don't Know When to Act](https://proceedings.colm.cc/paper_files/paper/2026/hash/b328c5bd9ff8e3a5e1be74baf4a7a456-Abstract-Conference.html). [Additional source](https://proceedings.colm.cc/paper_files/paper/2026/file/b328c5bd9ff8e3a5e1be74baf4a7a456-Paper-Conference.pdf).

Abstract and introduction. FixedBench includes issues for which the existing code already meets the requirement. This supplies a precedent for testing appropriate inaction.

Used in “Relation to existing evaluations”.

## 16. Du · Proc. IEEE ISSRE 2022

[AexPy: Detecting API Breaking Changes in Python Packages](https://doi.org/10.1109/ISSRE55969.2022.00052). [Additional source](https://www.stardustdl.top/assets/pdfs/aexpy/aexpy-paper.pdf).

Abstract and method. The AexPy system models Python API elements to detect breaking changes. The present study takes the edit site as an input.

Used in “Relation to existing evaluations”.

## 17. Montandon · J. Syst. Softw. 2025

[Unboxing Default Argument Breaking Changes in 1 + 2 data science libraries](https://doi.org/10.1016/j.jss.2025.112460). [Additional source](https://www.sciencedirect.com/science/article/pii/S0164121225001281).

Published abstract. The authors report 93 default argument changes across pandas, NumPy and scikit-learn and examine possible effects on clients. Their counts are separate from this corpus.

Used in “Relation to existing evaluations”.

## 18. Kuhar · Proc. NAACL 2025

[LibEvolutionEval: A Benchmark and Study for Version-Specific Code Generation](https://aclanthology.org/2025.naacl-long.348/).

Abstract and benchmark construction. LibEvolutionEval studies code generation for specific library versions. The present choice depends on an explicit or inferred request in addition to version information.

Used in “Relation to existing evaluations”.

## 19. Cipollone · Adv. Neural Inf. Process. Syst. 2026

[LibEvoBench: Probing Temporal Knowledge Stratification in Code Generation Models](https://arxiv.org/abs/2606.25402v2). [Additional source](https://jetbrains-research.github.io/LibEvoBench/).

Abstract and project overview. LibEvoBench measures model knowledge of evolving library functions across releases. Version 2 reports acceptance to the 2026 NeurIPS Evaluations and Datasets Track.

Used in “Relation to existing evaluations”.

## 20. Chen · Proc. ICSE 2020

[Taming behavioral backward incompatibilities via cross-project testing and analysis](https://doi.org/10.1145/3377811.3380436). [Additional source](https://lingming.cs.illinois.edu/publications/icse2020a.pdf).

Abstract and introduction. DeBBI uses client suites to expose backward incompatibilities and prioritizes projects so that informative tests can run earlier.

Used in “Relation to existing evaluations”.

## 21. Jayasuriya · Proc. ACM Softw. Eng. 2024

[Understanding the Impact of APIs Behavioral Breaking Changes on Client Applications](https://doi.org/10.1145/3643782). [Additional source](https://kblincoe.github.io/publications/2024_FSE_behavioral.pdf).

Section 3 and Figure 2. The authors run client suites on existing and updated dependencies. They distinguish behavioral changes that affect tests from changes that may remain undetected. The Crossref page range corresponds to Article 56 in the author PDF.

Used in “Relation to existing evaluations”.

## 22. Monce · Proc. ICSME 2025

[Client-Library Compatibility Testing with API Interaction Snapshots](https://doi.org/10.1109/ICSME64153.2025.00081). [Additional source](https://arxiv.org/pdf/2507.20814v1).

Sections III.C and IV.A in the author manuscript. Gilesi records API interactions during client tests and compares snapshots after library changes. The case study includes injected changes. The ICSME program lists this contribution in the new ideas track.

Used in “Relation to existing evaluations”.

## 23. McKeeman · Digit. Tech. J. 1998

[Differential Testing for Software](https://www.cs.tufts.edu/comp/150FP/archive/bill-mckeeman/DifferentailTesting.pdf).

Opening definition of differential testing. Differences between executions of related implementations can flag questions for investigation. Picking a preferred behavior requires an additional criterion.

Used in “Relation to existing evaluations”.

## 24. Jia · IEEE Trans. Softw. Eng. 2011

[An Analysis and Survey of the Development of Mutation Testing](https://doi.org/10.1109/TSE.2010.62). [Additional source](https://kelloggm.github.io/martinjkellogg.com/teaching/cs684-sp24/assets/mutation-testing.pdf).

Introduction and mutation testing process. Tests can be evaluated by whether they distinguish a changed program from its original. The alternative literals here come from real declarations.

Used in “Relation to existing evaluations”.

## 25. Qi · Proc. ISSTA 2015

[An analysis of patch plausibility and correctness for generate-and-validate patch generation systems](https://doi.org/10.1145/2771783.2771791). [Additional source](https://people.csail.mit.edu/rinard/paper/issta15.pdf).

Abstract and assessment of generated patches. A patch can pass the available tests and still fail the intended correctness criterion.

Used in “Relation to existing evaluations”.

## 26. Pradel · Proc. ICSE 2026

[Testora: Using Natural Language Intent to Detect Behavioral Regressions](https://doi.org/10.1145/3744916.3764527). [Additional source](https://software-lab.org/publications/icse2026_Testora.pdf).

Sections 2.5–2.6.2. Testora compares behavior before and after Python pull requests, then uses change intent to judge observed differences.

Used in “Relation to existing evaluations”.

## 27. Chen · Preprint 2026

[Who Broke Me? Execution-Guided Repair of Behavioral Dependency Breaks](https://arxiv.org/abs/2610.09267v1).

Sections 3.1.1–3.2.3. Post-upgrade tests derive from the reference change. Requiring unchanged behavior can penalize a correct adaptation.

Used in “Relation to existing evaluations”.

## 28. Chen · Preprint 2026

[Accepted but Wrong: Silent Failures of LLM Code Repairs after API Migrations](https://arxiv.org/abs/2611.08269v3).

Section 3, Definitions 1–2 and Section 4.1. The paper holds a client obligation fixed across a migration, enumerates repairs and compares release checks with hidden correctness. It includes unchanged controls.

Used in “Relation to existing evaluations”.

## 29. Shafto · Cogn. Psychol. 2014

[A rational account of pedagogical reasoning: Teaching by, and learning from, examples](https://doi.org/10.1016/j.cogpsych.2013.12.004). [Additional source](https://shaftolab.com/assets/papers/shaftogg14.pdf).

Experiment 3 and Figs. 13–14. Sampling assumptions can change a learner's interpretation of the same examples. Here sampling is stipulated independently of any strategic teacher.

Used in “Relation to existing evaluations”.

## 30. Alister · J. Exp. Psychol. Gen. 2026

[When a helpful bias is unhelpful: Limitations in reasoning about random and deliberately misleading evidence](https://doi.org/10.1037/xge0001939). [Additional source](https://www.researchgate.net/publication/405988835_When_a_Helpful_Bias_Is_Unhelpful_Limitations_in_Reasoning_About_Random_and_Deliberately_Misleading_Evidence).

Experiment 1, target blocks, pp. 1791–1793 and Fig. 6. The target clues stay fixed across conditions while histories and descriptions give the learner information about the provider. The model predictions concern generalization by people.

Used in “Relation to existing evaluations”.

## 31. Pu · Adv. Neural Inf. Process. Syst. 2020

[Program Synthesis with Pragmatic Communication](https://proceedings.neurips.cc/paper/2020/hash/99c83c904d0d64fbef50d919a5c66a80-Abstract.html).

Abstract and pragmatic synthesis model. How a teacher chooses examples helps select among programs that are all consistent with those examples.

Used in “Relation to existing evaluations”.

## 32. Si · Proc. ACL 2023

[Measuring Inductive Biases of In-Context Learning with Underspecified Demonstrations](https://aclanthology.org/2023.acl-long.632/).

Section 2.1 and Sections 5.1–5.2. Demonstrations can be consistent with multiple rules. The study tests preferences for a feature and interventions such as giving instructions and changing labels.

Used in “Relation to existing evaluations”.

## 33. Vijayvargiya · Proc. ICLR 2026

[Ambig-SWE: Interactive Agents to Overcome Underspecificity in Software Engineering](https://openreview.net/pdf?id=X2yzXtH4wp). [Additional source](https://arxiv.org/pdf/2502.13069#page=3).

Sections 2–3, Fig. 1. The design removes information from software issues and studies an interactive agent that can ask for details. Our recorded decisions allowed one response.

Used in “Relation to existing evaluations”.

## 34. Yuviler · Proc. AAAI 2026

[ExPairT-LLM: Exact Learning for LLM Code Selection by Pairwise Queries](https://doi.org/10.1609/aaai.v40i41.40755). [Additional source](https://arxiv.org/abs/2511.10855v3).

Abstract and query design. Pairwise questions help select among candidate programs. The task here fixes two alternative default values and makes a single call.

Used in “Relation to existing evaluations”.

## 35. Pournemat · Proc. EMNLP 2026

[Reasoning Under Uncertainty: Exploring Probabilistic Reasoning Capabilities of LLMs](https://aclanthology.org/2026.emnlp-main.37/).

Abstract and distribution tasks. Replacing explicit frequencies with samples and changing outcome labels affected the models studied. We use one representation.

Used in “Relation to existing evaluations”.

## 36. Wei · Findings of ACL 2024

[Unveiling Selection Biases: Exploring Order and Token Sensitivity in Large Language Models](https://aclanthology.org/2024.findings-acl.333/).

Abstract and option permutations. Option order and token identity can each affect selection. The two mappings used here change both.

Used in “Relation to existing evaluations”.

## 37. Rafi · Proc. ICSE 2026

[Order Matters! An Empirical Study on Large Language Models' Input Order Bias in Software Fault Localization](https://doi.org/10.1145/3744916.3764524). [Additional source](https://arxiv.org/html/2412.18750v4).

Abstract and empirical design. The authors study changes in model fault localization under reordered input information. They provide a reason to examine presentation, without identifying its effect here.

Used in “Relation to existing evaluations”.

## 38. Tam · Proc. EMNLP Industry Track 2024

[Let Me Speak Freely? A Study On The Impact Of Format Restrictions On Large Language Model Performance](https://aclanthology.org/2024.emnlp-industry.91/).

Abstract and evaluation of format restrictions. The study compares free-form with constrained responses on language tasks. The present interfaces also differ in the decision the parser has to extract.

Used in “Relation to existing evaluations”.

## 39. Lee · Proc. COLM 2026

[The Format Tax: Separating the Cost of Requesting Structure from the Cost of Enforcing It](https://proceedings.colm.cc/paper_files/paper/2026/hash/ccf4d038975434f974374fcc18119e4d-Abstract-Conference.html). [Additional source](https://proceedings.colm.cc/paper_files/paper/2026/file/ccf4d038975434f974374fcc18119e4d-Paper-Conference.pdf).

Abstract and experimental design. The authors separate requesting a format in the prompt from enforcing it during generation. Here the letter and literal trials differ on both dimensions.

Used in “Relation to existing evaluations”.

## 40. Hanna · Preprint 2026

[A, B, C, or Stable? Accuracy and Order Sensitivity Diverge in LLM Multiple-Choice Evaluation](https://arxiv.org/abs/2608.11947v2).

Tables 1 and 2, order sensitivity versus accuracy. Order sensitivity and accuracy can move differently in general multiple-choice tests. This preprint motivates reporting the direction of decisions on the subset that survives a label exchange.

Used in “Relation to existing evaluations”.

## 41. Gao · JAMIA Open 2026

[A novel method for analyzing output variations from large language model caused by different input option orders and improving applications of large language models in medicine](https://doi.org/10.1093/jamiaopen/ooag149). [Additional source](https://pubmed.ncbi.nlm.nih.gov/43142108/).

Abstract, materials and methods. Gao and Lai use conditional probabilities from Gaussian mixtures over option orders to study abstention. Here the rule requires equality of two physical values and uses no probabilities from a model.

Used in “Relation to existing evaluations”.

## 42. Qwen Team · Documentation

[Qwen3-4B-Instruct-2507 model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507).

Model card, model overview. The developer identifies the 4B Instruct 2507 model. The archived manifest pins the local quantization separately.

Used in “Study design”.

## 43. Mistral AI · Documentation

[Ministral 3 3B Instruct model card](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512).

Official family card. Mistral describes the 3B Instruct family. The recorded Ollama tag and manifest identify the actual local package used here.

Used in “Study design”.

## 44. Cameron · J. Hum. Resour. 2015

[A Practitioner’s Guide to Cluster-Robust Inference](https://doi.org/10.3368/jhr.50.2.317). [Additional source](https://www.econ.ucdavis.edu/faculty/cameron/research/Cameron_Miller_JHR_2014_July_09.pdf#page=12).

Pairs cluster bootstrap discussion. Sampling intact groups preserves dependence among observations within a group. This motivates a grouping check. It gives no reason to treat repository namespaces as verified independent clusters.

Used in “Study design”.

## 45. Manski · Int. J. Approx. Reason. 2005

[Partial identification with missing data: concepts and findings](https://doi.org/10.1016/j.ijar.2004.10.006). [Additional source](https://www.sciencedirect.com/science/article/pii/S0888613X04001124).

Abstract and introduction. Incomplete outcomes can leave a range of compatible values. The counts for interrupted rosters enumerate the extremes under the stated binary rules.

Used in “Study design”.

## 46. simplejson contributors · Documentation

[JSON encoder and decoder, changes in 3.19.0](https://simplejson.readthedocs.io/en/latest/).

Encoder options, changes in 3.19.0. The documented default for allow_nan changed to False. The observed exception class is from the archived runs.

Used in “RQ3. What would a caller test establish?”.

## 47. Falcon contributors · Documentation

[Routing in Falcon 4.0.0, DateTimeConverter](https://falcon.readthedocs.io/en/4.0.0/api/routing.html#falcon.routing.DateTimeConverter).

Routing, DateTimeConverter, changes in 4.0. The documentation identifies the change from a literal Z to a time-zone directive. The comparison of returned values comes from the stored executions.

Used in “RQ3. What would a caller test establish?”.

## 48. Dong · Proc. ACL 2026

[Value of Information: A Framework for Human–Agent Communication](https://aclanthology.org/2026.acl-long.1987/).

Abstract and decision framework. The analysis weighs the expected benefit of asking against user effort. The perfect-information threshold in this paper follows directly from its own binary loss.

Used in “Implications and limits”.
