# How consistently do language models choose Python defaults when the evidence reverses?

**Short title.** Choosing Python defaults from noisy examples

**Author information.** Author review copy. The byline, affiliations and correspondence details require approval.

## Abstract

An example of a software call may show which setting ran without revealing which setting the caller wanted. We tested whether language models followed a change in the stated reliability of an example when choosing between two Python defaults. We varied reliability and exchanged the labels assigned to the settings. At 60 package installations, only one of three initial model profiles met a prespecified criterion for following explicit orders while repeating a choice under reversed evidence. The prediction required two. In a follow-up with 15 profiles, we compared numerical descriptions of reliability with prompts that also gave the probability of each requested setting. For the two designated Qwen2.5 7B profiles, the added probabilities corrected 40 and 81 of 960 decisions without introducing new errors. Yet the number of blocks with four correct answers across both labelings and both rates rose from zero to one out of 240 for Coder and stayed at zero for Instruct. Neither profile met the direct control for selecting a setting by value. In a separate panel of 24 Python standard-library operations, all eight profiles meeting its controls had lower expected output mismatch with probabilities supplied by letter. Across seven packages, a separate decision rule using the reliability reduced expected mismatch from 26.8% to 15.4% on constructed inputs. Three packages accounted for the reduction. The results distinguish improvements on individual prompts from consistent decisions across relabelings and from the consequences of a change in executable code.

**Keywords.** software testing, language models, Python, default arguments, API migration, test oracles, reproducibility

## Introduction

The Python MessagePack packer changed its default for `use_bin_type` from False to True [1]. In one of our archived examples, packing the bytes `b'ab'` gives hexadecimal a26162 with False and c4026162 with True. Packing the text `'ab'` gives a26162 with either setting. A maintainer looking at a26162 needs to know the input to interpret the output. Even if the input identifies the setting, the maintainer still needs to know whether the example represents the desired behavior.

Choosing a target behavior is part of the test oracle problem [2]. Benchmarks of version-specific code generation ask whether a system can use the interface offered by a particular release [3]. A different problem arises when the maintainer already knows both alternatives. Should the default reproduce the example, or does the example demonstrate the very behavior that needs changing?

Behavioral tests can expose errors hidden by average accuracy [4]. Related work evaluates code generation across closely related questions [5]. This approach is especially relevant to multiple-choice decisions, where order and the tokens used as labels can affect answers [6,7]. Probabilistic tasks also vary in how much of the inference the prompt supplies [8]. In our binding task the sampling rule determines a uniquely preferred setting when the stated reliability differs from one half. A correct answer can then be checked against the same decision with the labels exchanged.

An earlier public version of this project reported a profile that followed explicit tickets but often repeated a letter when the evidence reversed [9]. That observation was selected after seeing the results. We first tested a fixed criterion for recurrence on three other profiles. We then asked whether displaying the probabilities of the requested settings improved consistency. Finally, we examined when a different decision would change an observable program result. The last question matters because a wrong setting can be harmless on one input and impossible to compensate for on another.

## Materials and methods

### Decision and loss

The caller requests one of two settings with equal probability. A runner follows the request with probability r and runs the other setting otherwise. If the observation identifies setting X, the likelihoods of that observation under requests for X and its alternative are r and 1 − r. The posterior probability of a request for X is therefore r. With equal costs for wrong choices, select X for r = 0.9 and its alternative for r = 0.1. If the settings have the same output, observing it leaves the prior unchanged (Fig 1).

**Fig 1. What a single observed encoding tells a maintainer.** The bytes and text examples give the same observed encoding. Only the bytes distinguish the two possible settings. The probabilities follow from the stipulated runner and prior. They do not estimate how often developers request either setting.

A correct decision minimizes expected loss under the information provided. For a displayed binding, loss is one for a wrong setting and zero otherwise. A correct decision under the stronger evidence can still disagree with the hidden request one time in ten. In the execution experiments we instead count disagreement with a reference output. We enumerate the possible requests and runner outcomes, so the reported expected loss has no simulation error.

### Selection, timing and execution

The earlier project [9] screened 240 Python distributions at three January cutoffs in 2020, 2023 and 2026, excluding yanked archives and source snapshots over 4 MiB. Of 202 distributions with two distinct snapshots, the search retained 297 candidate literal changes across 61 packages after matching declarations and applying exclusions. It preferred stable parameter layouts, matching types and short, unambiguous signatures. The first 60 packages in normalized name order supplied one site each, spanning 54 repository namespaces. We refer to the assigned release at a site as an installation. The releases need not be adjacent. The sample includes internal functions. The source checks in S1 File compare both versions of each literal against the archived messages.

We used local versioned plans with no public preregistration or independent timestamp. The original plan (4879a383) followed the historical work. After 127 SmolLM2 responses on a resource-limited Mac, we stopped that run. Before scoring the prefix, we specified a separate Linux GPU run (499c2b0e) with the same assignments and thresholds, changing hardware, scheduling, platform binary and time limit. S1 File preserves both records. The follow-up plan in S2 File was written with the initial GPU result known. Further information and format comparisons were specified after inspecting the first 83,392 follow-up responses. We treat these and the additional statistical diagnostics as exploratory.

The initial profiles were SmolLM2 360M Instruct, Granite 4.0 350M and Qwen2.5-Coder 1.5B Instruct. The follow-up added Qwen2.5 at 0.5B, 1.5B, 7B and 14B, its Coder variants at 0.5B, 7B and 14B, Granite 3.3 at 2B and 8B, Mistral 7B, Mistral NeMo 12B and Phi-4 14B. A profile comprises a model artifact, template, runner and decoding settings. We ran isolated single-message chats on Kaggle using Ollama 0.35.0, a 2,048-token context and no tools. A JSON schema restricted the available strings [10] except in the unconstrained experiments. We required a normal stop and a single permitted string. We used greedy decoding except for planned repetitions. The original token caps were 24 for release messages and 16 for other tasks. New panels used 24 unless specified below. Logs preserve the prompts or their deterministic reconstruction, seeds, layer digests, hardware, launches, replies and stop reasons. No launched item was retried to improve its score.

### Replication and control tasks

Each installation appeared with two assignments of settings to A and B. Within each assignment, two tickets named the letter for retaining or changing the installed default. Two further messages held the observed binding fixed and reversed reliability by changing a deck of ten cards. A fifth hid the deck and had no scored answer. Each installed-side by displayed-side combination occurred at 15 sites. The original decision rule required complete data, at least 90/120 correct for each explicit ticket type, at least 48 more correct tickets than inferences out of 240 each, and the same valid letter on at least 90/120 opposing-rate pairs. The prediction required at least two of three profiles. A policy that copies an explicit letter and otherwise always chooses A can satisfy all criteria. The rule identifies this observable dissociation without specifying its cause.

We selected three installations per stratum by hash, giving 120 messages. We compared three greedy passes and three sampled passes at temperature 0.6 with seeds 20261221 to 20261223. The first greedy pass was part of the main schedule. The additional 12 profiles received all 4,528 distinct original messages without the 600 extra repeats. Their results describe the broader panel and leave the original decision unchanged.

### Reversing evidence and exchanging labels

For the main follow-up, we crossed 60 installations, two observed values and two menu orders. Each of the resulting 240 blocks comprised four choices, crossing the two label assignments with both reliabilities. A successful block required all four answers to be correct. For example, if A denotes X, then X observed under high and low reliability requires A and B. Exchanging the labels requires B and A. A policy that always selects the displayed value gets two answers right and fails the block.

Each profile received ten-card, numerical and posterior displays at strong (9/10 versus 1/10) and weak (6/10 versus 4/10) rates. The posterior display added two lines to the numerical prompt giving the probability of each requested value. We also requested each alternative directly by letter and by Python literal. This gave 6,720 decisions per profile. The planned contrast was the change in successful blocks with posterior versus numerical displays under strong evidence. Both Qwen2.5 7B Instruct and Qwen2.5-Coder 7B Instruct had to improve and each had to score at least 180/240 for each requested literal. These thresholds were practical screens. They have no significance interpretation.

A separate factorial panel crossed the observed value, reliability, assignment, menu order, reply order, schema order and alphabet (A/B or X/Y), yielding 60 × 128 messages. For each factor we held the other six constant in 3,840 pairs and compared the selected physical settings. Only a change of observation or reliability should switch the preferred setting. The engine may normalize the schema order internally.

### Information and response format

The exploratory information panel replaced the two probability rows with matched displays of the equal prior or the posterior. We varied whether the rows referred to letters or values and whether they followed or reversed menu order. The paired displays were equal in bytes, with possible differences in tokenization and framing. We required all eight choices to be correct across both row orders. Two additional conditions supplied the decision rule or named the correct letter in the evidence prompt. Each of the ten conditions had 960 decisions.

We removed the grammar from 1,920 matched prompts per profile. We then increased the cap from 24 to 128 tokens without changing the text. Two further instructions at 32 tokens requested a single JSON string or a bare letter. Each original prompt was assigned three new trials in a rotating order. We scored only a normally terminated response in the requested format, allowing outer whitespace. A sensitivity analysis accepted either standalone form. We never extracted a choice from prose or truncated text. A correction to the batch inventory applies the bare-letter parser to that arm. The arm-specific scores already used this rule.

### Measuring program consequences

In 24 distinct Python standard-library modules, each operation had a demonstration distinguishing two settings and four evaluation inputs. The 192 control prompts requested the setting giving a specified output. We required 72/96 correct per setting. Across 384 matched decisions the assisted prompt replaced an equal-prior line with posterior probabilities by letter. We compared expected output loss on the four inputs. The initial prediction required lower loss in at least two qualifying profiles. These constructed alternatives do not represent historical changes in Python.

Seven of 12 packages attempted in the historical execution study met its tracing and return criteria. We used Click, Falcon, marshmallow, msgpack, peewee, PyMySQL and simplejson in both migration directions. The reference release received the explicit requested value. The destination omitted the argument in either the original file or a file with one default literal edited. A fixed rule minimized disagreement on two historical calibration inputs under equal request weights. An informed rule updated the weights from the reliability and the first distinguishing calibration example, using the first example if neither distinguished. A reversed rule used the opposite reliability. Ties retained the destination default. The prediction was lower mismatch with the informed rule than with the fixed rule.

Four additional inputs per package, chosen before measuring their outputs, gave 336 isolated calls across releases, files and three argument conditions. We compared prespecified return projections or exception classes. Each of 56 input-direction combinations contributed 40 equally weighted possibilities from two requests, two rates and ten cards. We also computed retrospective minimum losses given the request or only the example. A separate exploratory panel extracted literal, single-argument calls to packb or dumps without keywords from upstream tests of two serialization packages. We passed the values to controlled callers and weighted distinct inputs equally within each package.

In the file-selection task a conditional or an equivalent table mapped named profiles to files. Each file and presentation required 84/112 correct explicit orders. At eight decisive probes we compared 64 blocks requiring four correct choices across two deployments and two rates. The planned table advantage required a positive difference in every contributing package for each qualifying profile and at least two qualifiers. Diagnostic tasks included an option to ask for clarification at a cost. We evaluated choices by lookup and did not run model-generated code.

### Statistical analysis

The experiments enumerate a fixed roster. Counts of model calls describe coverage. For each profile we report paired changes on the same decisions and blocks, retaining failures in the denominator. A gain is a previously failed unit that succeeds with the second presentation. A loss is the reverse. Net change in percentage points equals 100 × (gains − losses) divided by the number of paired units. We report the distribution of zero to four correct decisions per block to expose floor effects. Results conditional on valid replies describe a selected subset.

For release accuracy gaps, strong numerical-to-posterior changes in items and blocks, and eight-choice prior-to-posterior contrasts, we resampled all 54 repository namespaces with replacement, retaining their member sites, and recomputed the pooled contrast for 10,000 draws (seed 20261220). The central range uses sorted draws 250 and 9,750. We also weighted each namespace equally and removed one at a time. Standard-library analyses used the 24 modules as units. The seven-package analysis reports deletion ranges. These are sensitivity checks on composition. The convenience sample gives no design-based confidence interval for the universe of packages.

In a post hoc check, we summed net gains in complete four-choice blocks within each namespace. Conditional on the number with nonzero change, we calculated two-sided exact binomial sign tests under independent, equiprobable directions. We doubled the smaller inclusive tail, capping at one. We used Holm adjustment [11] across the 15 profile comparisons, retaining an all-tie profile with a value of one for adjustment only. Shared code or training exposure could violate the sign assumptions. These tests evaluate the distribution of directions under a working model. They neither test the original decision rules nor establish a causal effect.

For incomplete format trials we kept separate totals for unattempted and invalid outputs. We calculated transitions on jointly launched pairs and on complete triplets. For full-roster bounds on a difference, we assigned every missing response in one arm a success and every missing response in the other a failure, then reversed the assignments. Observed invalid replies remained failures. We analyzed the receipts offline with CPython 3.11.18 and its standard library. S1–S4 Files give the protocols, replay steps, scores and matched tables.

## Results

### Coverage and replication

Of 544,920 assigned GPU requests, 535,505 returned a response (98.3%). Of these, 463,675 met the requested response format, 28,300 reached the length limit and 43,530 were otherwise unusable. All 9,415 unattempted requests belonged to a single supplementary format batch. No original or main follow-up endpoint was incomplete (Table 1).

**Table 1. Coverage by collection stage.**

| Stage | Batches | Assigned | Received | Missing |
| --- | ---: | ---: | ---: | ---: |
| Initial study | 1 | 15,384 | 15,384 | 0 |
| Original tasks and new panels | 6 | 299,136 | 299,136 | 0 |
| Information displays | 7 | 144,000 | 144,000 | 0 |
| Format and length | 8 | 86,400 | 76,985 | 9,415 |
| Total | 22 | 544,920 | 535,505 | 9,415 |

The totals exclude equipment checks, the Mac prefix and 828 program calls. Each of the first three profiles contributed 5,128 initial GPU responses. All 127 Mac choices agreed with the corresponding GPU choices on the one profile tested.

Only SmolLM2 met all criteria for the initial prediction (Table 2). All three profiles chose one letter throughout the evidence trials. Necessarily they each achieved 50% accuracy while changing the physical setting whenever the labels were exchanged. On the 120 repeated prompts, unanimity across the three greedy passes was 120, 120 and 119 in table order. Across sampled passes the counts were 120, 109 and 113. Each pass gave 24/48 correct inferences for each profile.

**Table 2. Prespecified replication criteria in the initial GPU study.**

| Profile | Retain | Change | Inferred | Gap (pp) | Same letter | Met |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| SmolLM2 360M | 120 | 120 | 120 | 50.0 | 120 | Yes |
| Granite 4.0 350M | 67 | 67 | 120 | 5.8 | 120 | No |
| Qwen2.5-Coder 1.5B | 67 | 66 | 120 | 5.4 | 120 | No |

Retain and change each have 120 targets. The gap compares all 240 explicit tickets with 240 inferences. The last count covers 120 matched reversals. The control thresholds were 90 per ticket type, a gap of 20 percentage points and 90 repeated letters. The prediction required two qualifying profiles.

Six of the 12 additional profiles met these criteria. Across all 15 profiles, the number of correct inferences ranged from 110 to 136 out of 240. No profile made all four inference decisions correctly at any of the 60 installations in this original task. The additional results leave the initial prediction unmet.

### A gain in individual decisions seldom completed a block

Instruct and Coder, the designated 7B profiles, correctly copied 449 and 466 of 480 named letters. When asked for a literal value, they obtained 134 and 133 correct choices for the two targets, and 154 and 148, respectively. Neither cleared 180 on both targets. The Instruct profile gained no full blocks and the second gained one. The follow-up prediction therefore also failed (Fig 2).

**Fig 2. Change in accuracy when the prompt supplies posterior probabilities.** Each row compares the same numerical and posterior displays under strong evidence. The left panel scores individual decisions out of 960. The right scores complete blocks out of 240. Bars span the central 95% of namespace resamples. The two designated profiles are marked with an asterisk. All Qwen profiles are from the 2.5 series.

The individual counts tell a different part of the story (Table 3). The 7B Instruct profile gained 4.17 percentage points, with a namespace resampling range of 3.13 to 5.23. The Coder profile gained 8.44 points (7.31 to 9.60). For Instruct, 38 blocks went from two to three correct and one from one to three. For Coder, 79 moved from two to three and one from two to four. All other blocks retained their hit counts. At the weaker rates neither profile completed a block under either display.

**Table 3. Correct decisions and fully correct blocks in the planned 7B pair.**

| Profile | Display | Strong decisions | Strong blocks | Weak decisions | Weak blocks |
| --- | --- | ---: | ---: | ---: | ---: |
| Instruct | Cards | 484 | 0 | 478 | 0 |
| Instruct | Numerical | 488 | 0 | 485 | 0 |
| Instruct | Posterior | 528 | 0 | 496 | 0 |
| Coder | Cards | 490 | 0 | 479 | 0 |
| Coder | Numerical | 493 | 0 | 484 | 0 |
| Coder | Posterior | 574 | 1 | 566 | 0 |

Each row has 960 decisions and 240 blocks at each strength. Both strong numerical-to-posterior contrasts had zero losses. The complete-block gain for Coder was 0.42 percentage points. Its deletion range was 0 to 0.45 and the central resampling range was 0 to 1.36.

Across the fixed roster, the numerical display produced exactly two correct choices in 3,285 of 3,600 blocks. Only the two 14B Qwen profiles passed both literal controls. They gained 8 and 16 blocks without losses. Their gains spanned 6 and 12 namespaces, with no negative namespaces, giving adjusted sign-test P values of 0.344 and 0.00586. The largest gains occurred in Mistral 7B (69 blocks) and Granite 3.3 8B (58), both below the control threshold. Granite 3.3 8B missed one margin by a single response. S4 File includes all directions, ties and adjusted values. The planned 7B pair had zero and one nonzero namespace, providing little information about consistency across namespaces.

### What changed the selected setting?

In the factorial order panel, changing the reliability changed the chosen setting on only 363 and 113 of 3,840 pairs for the two designated profiles. Both choices were correct in 258 and 78 pairs. Swapping the label assignment, which should preserve the chosen setting, changed it on 2,897 and 2,499 pairs. Reversing menu order changed 601 and 519 choices, while reversing only schema order changed 29 and 23. The same response can therefore appear stable in letter space and inconsistent in terms of the actual edit.

When the supplementary posterior rows referred to literal values, the two profiles got 529 and 576 of 960 choices right with rows in menu order. Reversing the rows yielded 484 and 498. With probabilities attached to letters, the corresponding counts were 590 and 580, then 592 and 586. Neither profile completed an eight-choice block in any of these conditions. Even naming the correct answer alongside the evidence produced only 632 and 589 correct responses out of 960.

Across 15 profiles, neither reference type produced a complete eight-choice block with equal priors. With posterior probabilities, literal references yielded 38 complete blocks and letter references 349 out of 3,600. Of these, 34 succeeded under both, 315 under letters alone and four under literals alone. Mistral 7B and Granite 3.3 8B contributed 324 of the 349 letter successes. The pooled difference thus depends heavily on two profiles.

### Response validity and decision quality

Among the 13 profiles with complete format data, raising the cap alone reduced length stops by 6,360 yet produced ten fewer valid answers. Under the 32-token instructions, requesting a bare letter greatly increased strict validity. The difference in correct answers shrank from 9,880 to 1,839 when either single-answer format counted (Table 4).

**Table 4. Response format and scoring for 13 profiles with all arms observed.**

| Instruction | Limit | Length stops | Valid | Correct | Either correct |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original JSON | 24 | 15,258 | 623 | 330 | 1,053 |
| Original JSON | 128 | 8,898 | 613 | 318 | 1,043 |
| One-line JSON | 32 | 12 | 7,497 | 4,633 | 12,674 |
| Bare letter | 32 | 0 | 24,504 | 14,513 | 14,513 |

Each row covers 24,960 assignments without a grammar. Valid and correct use the requested format. The final column accepts either standalone format. Values summarize this roster with equal weight per profile.

For 7B Instruct, strict scoring gave 180/1,920 correct under one-line JSON and 1,321 under bare letters. Accepting either format gave 1,319 and 1,321. Among just the 273 strict JSON replies, 180 were correct (65.9%). That conditional score hides a usable fraction of only 14.2%. Removing the schema at the original cap reduced strict correct choices from 1,155 to 31 on the same text.

The interrupted batch returned 1,614 of 5,760 new responses for Mistral NeMo and 491 of 5,760 for Phi-4. These covered 538 and 163 complete triplets, with two additional observations for Phi-4. The paired bare-letter advantage over one-line JSON was 61.0 and 69.9 percentage points for strict correctness on jointly observed prompts. Full-roster bounds were −54.9 to 89.1 and −85.6 to 97.4 points. Neither direction is identified for those profiles.

### Choices and executable outcomes

The two settings gave different results on 53 of 96 standard-library inputs. None of the original three profiles passed the direct control for these tasks. Eight of the additional 12 did. Each of the eight had lower expected mismatch with posterior probabilities by letter, with reductions from 4.90 to 23.80 percentage points (Fig 3). For 7B Instruct, correct choices rose from 193 to 358 of 384. Loss decreased in all 24 modules, from 27.29% to 8.54% overall. For 7B Coder, correct choices rose from 197 to 242 and expected loss fell from 26.98% to 22.08%. The initial three-profile prediction remains unsupported.

**Fig 3. Expected mismatch on held inputs from 24 standard-library operations.** Points show the reduction in expected mismatch when the prior line is replaced with probabilities by letter. Positive values favor assistance. Lines give the central 95% of module resamples. The right column reports the smaller of two direct-control counts out of 96. Filled circles mark profiles reaching 72 on both control counts. Open squares mark the other profiles.

Of 336 calls in the seven-package panel, 321 returned normally and 15 raised exceptions. Omitting the argument agreed with explicitly supplying the installed default in all 112 comparisons. Changing the default preserved all 112 explicit comparisons. The choice of file changed the result in 30 of 56 input-direction combinations.

The informed rule reduced expected mismatch from 600 to 344 of 2,240 cases (26.8% to 15.4%), meeting the directional prediction. Reversing reliability gave 856 mismatches (38.2%). Falcon and msgpack each showed a reduction of 30 percentage points and simplejson a reduction of 20. The other four packages showed no change. Removing one package at a time gave reductions of 8.3 to 13.3 points. Restricting the comparison to 50 input-directions without exceptions gave a reduction of 9.6 points.

On 16 input-directions both requested behaviors were distinct and available at the destination. These accounted for the entire improvement. In 14 others the destination could produce only one of two required results. Even a selector knowing the request would therefore incur 280 mismatches in 2,240 cases (12.5%). For 14 more, the reference settings agreed but only one destination file matched them. All four outcomes coincided in the remaining 12 cases.

The upstream search yielded 59 eligible occurrences representing 23 distinct msgpack values and two simplejson values. All 300 calls returned normally. Only four distinct values, all containing bytes, distinguished the settings. Across these same two packages the reduction with the informed rule was 25.00 points for the constructed inputs and 3.48 points for the source-derived values (4.35% to 0.87%). Weighting by occurrence gave 4.91% to 0.98%.

No profile passed all four controls for file selection. Across 64 decisive blocks per profile, only one code block for Qwen2.5 14B and one table block for Qwen2.5 7B succeeded. On the broader evidence task, 288 of 672 trials per presentation had tied optima. Expected mismatch on fresh inputs ranged from 35.3% to 39.9% across profiles and presentations. An informed rule weighting both calibration probes equally gave 18.9%. The diagnostic option to ask also produced extreme policies. In the original three profiles, Granite asked on all 252 trials at the highest fee and SmolLM2 asked on none. Asking was uniquely optimal on zero of those trials.

## Discussion

The two planned model comparisons fell short for different reasons. In the initial study a profile could copy every ticket and still disregard the evidence completely. In the follow-up the added probabilities often corrected one of two errors in a block. This produced genuine item gains while leaving a decision that failed after a change of labeling or rate. The four-choice score makes that residual error visible. Its floor also conceals partial improvement, which is why reporting both units changes the interpretation.

The standard-library results show a situation in which assistance was useful. The demonstration distinguished the outputs, and the supplied probabilities pointed directly to the response labels. On the installation task the model had to map a value to a label. The exploratory row controls suggest that this extra step matters, but several features change between tasks. We cannot attribute the difference to that step alone. Nor does following a supplied posterior demonstrate that a model computed it. For the strong decks even a three-card majority suffices to identify the more common card.

A practical evaluation can check the interface before interpreting the answers. Ask for each setting by value, switch the labels while preserving the request, and reverse the evidence while preserving the labels. Record both the raw response and the resulting setting. Rescoring the same replies showed that enforcing the requested syntax accounted for much of the difference in strict scores. The two instructions also differed in wording. Giving a model more tokens did little to address this problem on the complete panel.

The program tests put a second limit on the benefit of better choices. Three questions matter for an actual upgrade. Does the input distinguish the settings? Can either destination file reproduce the desired behavior? Does the example reveal which behavior is desired? For 280 of the 344 residual mismatches, even perfect knowledge of the request could not help within the available edits. A maintainer facing that constraint would need to examine changes beyond the default. The calibrated rule also had access to information absent from the release messages. Its improvement cannot be attributed to any language model.

### Limitations

Studies of default changes in data science libraries examine exposure in actual client code [12]. Here the release frame comes from a public convenience sample with known pilot outcomes. Training exposure is unknown. The 15 configurations differ in weights, quantization, templates and tokenization. They cannot identify an effect of scale or coding specialization. The model comparisons reuse sites and messages and include deterministic repetitions. The large number of calls gives extensive coverage of a small design. It does not establish population precision. The choice of control threshold matters, as the one-response shortfall illustrates. Some displays change wording, token positions and information together. The independent-sign assumption may be implausible even after grouping repositories.

The prior, costs and reliability are stipulated. No participants supplied real requests. The execution panel is small and selected for feasibility. Matching a projected return or exception class may miss side effects or intentional behavior changes. The upstream filter excludes variables, generated inputs and keyword calls. Neither input source estimates a production workload. A prospective evaluation should collect caller requirements separately from examples, reserve client inputs before observing outcomes and test a decision aid on those same inputs with and without assistance.

## Conclusions

On this panel, more correct answers after displaying probabilities rarely yielded consistent choices in the two designated profiles. Some other profiles used explicit probabilities effectively in a simpler task. The value of any improvement depended on the behaviors that the available edits could produce. Reporting matched reversals, response validity and executable consequences together reveals where an apparent improvement ends.

## Data and code availability

The review package contains the original data and analysis (S1 File), follow-up receipts and analysis code (S2 and S3 Files), and derived tables (S4 File). The replay uses no network or model downloads. The earlier public study is identified in reference [9]. The current supplements await redistribution review and public deposit.

## Research disclosures

This study used software, generated responses and constructed requests. It involved no human participants, participant records or animal experiments. The project team reports no external funding. Author contributions and competing interests require individual confirmation.

## Acknowledgments

OpenAI Codex assisted with study design, code, statistical analysis, figures and drafting. Automated checks reconstructed the assignments, verified receipt continuity and recalculated the tables. The models under evaluation did not grade their own responses. Human verification of the analysis, references, interpretation and final wording remains pending.

## References

1. MessagePack for Python contributors. [MessagePack for Python, upgrade notes for version 1.0](https://github.com/msgpack/msgpack-python/blob/main/README.md#msgpack-10). GitHub. Accessed 20 Dec 2026.

2. Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S. The oracle problem in software testing: a survey. IEEE Trans Softw Eng. 2015, 41, 507-525. [doi 10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785).

3. Kuhar S, Ahmad WU, Wang Z, Jain N, Qian H, Ray B, et al. LibEvolutionEval: a benchmark and study for version-specific code generation. In: Proceedings of NAACL 2025, Vol 1. Association for Computational Linguistics. 2025. pp. 6826-6840. [doi 10.18653/v1/2025.naacl-long.348](https://aclanthology.org/2025.naacl-long.348/).

4. Ribeiro MT, Wu T, Guestrin C, Singh S. Beyond accuracy: behavioral testing of NLP models with CheckList. In: Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics. 2020. pp. 4902-4912. [doi 10.18653/v1/2020.acl-main.442](https://aclanthology.org/2020.acl-main.442/).

5. Honarvar S, Rei M, Donaldson A. The “question neighbourhood” approach for systematic evaluation of code-generating LLMs. IEEE Trans Softw Eng. 2025, 51, 3138-3167. [doi 10.1109/TSE.2025.3612251](https://doi.org/10.1109/TSE.2025.3612251).

6. Wei SL, Wu CK, Huang HH, Chen HH. Unveiling selection biases: exploring order and token sensitivity in large language models. Findings of the Association for Computational Linguistics, ACL 2024. 2024. pp. 5598-5621. [doi 10.18653/v1/2024.findings-acl.333](https://aclanthology.org/2024.findings-acl.333/).

7. Brucks M, Toubia O. Prompt architecture induces methodological artifacts in large language models. PLoS One. 2025, 20, e0319159. [doi 10.1371/journal.pone.0319159](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0319159).

8. Qiu L, Sha F, Allen K, Kim Y, Linzen T, van Steenkiste S. Bayesian teaching enables probabilistic reasoning in large language models. Nat Commun. 2026, 17, 1238. [doi 10.1038/s41467-025-67998-6](https://www.nature.com/articles/s41467-025-67998-6).

9. Zakirov I, Iosifova N, Kramich A. [Can a model infer a requested default? Paired tests on 60 Python packages](https://github.com/Imranqsl212/AiResearch/tree/8b1358ec0385cbb4c14917580d6ef56a5a478e24/paper/astra_tse). Research draft, software and data, Git revision 8b1358ec. GitHub. 2026.

10. Ollama. [Structured outputs](https://docs.ollama.com/capabilities/structured-outputs). Software documentation. Accessed 20 Dec 2026.

11. Holm S. [A simple sequentially rejective multiple test procedure](https://www.jstor.org/stable/4615733). Scand J Stat. 1979, 6, 65–70.

12. Montandon JE, Silva LL, Politowski C, Prates D, Bonifácio ADB, El Boussaidi G. Unboxing default argument breaking changes in 1 + 2 data science libraries. J Syst Softw. 2025, 229, 112460. [doi 10.1016/j.jss.2025.112460](https://doi.org/10.1016/j.jss.2025.112460).

## Supporting information

**S1 File. Initial study.** Local specifications, source checks, CPU prefix, GPU records, original scores, program results and verification software.

**S2 File. Follow-up design and replay.** Six batches, the model inventory, both subsequent protocols, the analysis code, and instructions for extracting and verifying S1–S3 together.

**S3 File. Information and format comparisons.** Fifteen supplementary batches, including the partial batch. The original response ledgers retain stop reasons and raw text.

**S4 File. Derived statistics.** Profile and batch counts, matched contrasts, composition checks, missing-data bounds and machine-readable results.
