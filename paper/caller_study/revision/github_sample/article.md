# How consistently do language models choose Python defaults when the evidence reverses?

**Short title.** Python defaults from noisy examples

**Author information.** Author review copy. The byline, affiliations and correspondence details require approval.

## Abstract

When two software settings are available, an example may show which one ran without revealing which one the caller wanted. We tested whether language models preserved a choice when answer labels were exchanged and reversed it when the stated reliability of an example reversed. Across several tasks we collected 535,505 responses from 15 configurations. At 60 Python package installations only one of three initial configurations met our criteria for following explicit orders while repeating choices under opposing evidence. We predicted at least two. In two designated seven-billion-parameter configurations, displaying probabilities corrected 40 and 81 of 960 decisions without introducing errors. Only zero and one of 240 sets, respectively, became correct across both label assignments and reliabilities. On seven executable packages no model improved on choosing the more likely request. We also examined whether other tests in a project could predict the exact layout of a JSON value. In a first sample of seven eligible projects, learning from nearby examples added one error and corrected none. In a separate, interrupted GitHub study we scanned 302 repositories. In the sample selected for likely assertions, 61 projects supplied 392 eligible expectations. Mean mismatch fell from 44.08% with compact encoding to 17.49% with local selection. The reduction fell to 15.02 percentage points when entire files were held out. These results support testing an edit across equivalent prompts, comparing it with simple rules and verifying which inputs expose the difference.

**Keywords.** software testing, language models, Python, default arguments, API migration, test oracles, reproducibility

## Introduction

The Python MessagePack packer changed its default for `use_bin_type` from False to True [1]. With False, the bytes `b'ab'` produce hexadecimal a26162. With True they produce c4026162. The text `'ab'` produces a26162 with either setting. A maintainer looking at a26162 needs to know the input to interpret the example. Even when the input identifies the setting, the maintainer still needs to know whether the caller wants that behavior preserved.

Choosing a target behavior is part of the test oracle problem [2]. Benchmarks of version-specific code generation ask whether a system can use the interface offered by a particular release [3]. A different problem arises when the maintainer already knows both alternatives. Should the default reproduce the example, or does the example demonstrate the very behavior that needs changing?

Behavioral tests can expose errors hidden by average accuracy [4]. Researchers have tested code generation with families of related questions [5], examined the effects of answer order and labels [6,7] and varied how much probabilistic inference a prompt supplies [8]. Our prompts specify a sampling rule that makes one setting preferable. The same decision can then be scored again with the response labels exchanged.

Gardner et al. measured whether a model answered every member of a set of minimally edited examples correctly [9]. Zhang et al. found that a competitive retriever could struggle when small edits changed which evidence a question required [10]. Here one edit, swapping the letters, should preserve the selected setting. A second edit, reversing the reliability of an informative example, should switch it. Crossing the edits lets us measure whether an improvement on individual questions completes a whole set of decisions.

In probabilistic tasks, Pournemat et al. found that labels affected how often Qwen2.5 7B identified the most frequent outcome. Llama 3.3 70B and GPT-4.1 mini also had difficulty counting outcomes from observations [11]. In our task a ten-card deck specifies the sampling rule. Counting gives frequencies. Inferring what a caller requested from an observed setting requires a further step. Showing the posterior supplies the result of that step and repeats the alternatives.

Scoring can also change a comparison. Molfese et al. found that automated methods for extracting multiple-choice answers varied in their agreement with human judgments [12]. Yuan et al. examined how instructions and output formats influenced performance [13]. We distinguish changing an instruction from applying a different acceptance rule to the same reply.

In software maintenance, a changed default raises a further question. Which callers would observe a difference? Montandon et al. examined 77 default changes in scikit-learn and identified potentially exposed client code for 72 of them through static analysis [14]. Jayasuriya et al. took a complementary approach in Java, running client tests after dependency updates to identify changes in behavior [15]. GitChameleon 2.0 pairs 328 Python code completion problems with executable tests for specified library versions [16]. Our comparison holds the implementation choices fixed. This lets us distinguish a poor choice from a case where neither available file can produce the requested result.

In an earlier public project [17], one configuration followed explicit instructions but often repeated a letter when the evidence reversed. We selected this observation after seeing the results. Here we ask three questions. Does the pattern recur under a fixed decision rule? Does supplying the probabilities of the requested settings help models choose consistently? When a choice improves, how often does that change a program’s output? We examine the last question with executable packages and inputs from public Python code. We also test whether a project’s other examples can supply evidence about which output it expects.

## Materials and methods

### Decision and loss

The caller requests one of two settings with equal probability. A runner follows the request with probability r and runs the other setting otherwise. If the observation identifies setting X, the likelihoods of that observation under requests for X and its alternative are r and 1 − r. The posterior probability of a request for X is therefore r. With equal costs for wrong choices, select X for r = 0.9 and its alternative for r = 0.1. If the settings have the same output, observing it leaves the prior unchanged (Fig 1).

**Fig 1. What a single observed encoding tells a maintainer.** The bytes and text examples give the same observed encoding. Only the bytes distinguish the two possible settings. The probabilities follow from the stipulated runner and prior. They do not estimate how often developers request either setting. OpenAI Codex assisted with the drawing code.

We score a decision as correct if it selects the setting with the greater posterior probability. Even a correct choice at the stronger evidence level disagrees with the hidden request one time in ten. To measure program consequences we count mismatches between the selected and reference outputs. We enumerate all specified requests and runner outcomes, so these expected losses have no Monte Carlo error.

### Selection, timing and execution

The earlier project [17] screened 240 Python distributions at three January cutoffs in 2020, 2023 and 2026, excluding yanked archives and source snapshots over 4 MiB. Of 202 distributions with two distinct snapshots, the search retained 297 candidate literal changes across 61 packages after matching declarations and applying exclusions. It preferred stable parameter layouts, matching types and short, unambiguous signatures. The first 60 packages in normalized name order supplied one site each, spanning 54 repository namespaces. We refer to the assigned release at a site as an installation. The releases need not be adjacent. The sample includes internal functions. The source checks in S1 File compare both versions of each literal against the archived messages.

For the model runs and historical package experiments we used local versioned plans with no public preregistration or independent timestamp. The original plan (4879a383) followed the historical work. After 127 SmolLM2 responses on a resource-limited Mac, we stopped that run. Before scoring the prefix, we specified a separate Linux GPU run (499c2b0e) with the same assignments and thresholds, changing hardware, scheduling, platform binary and time limit. S1 File preserves both records. The follow-up plan in S2 File was written with the initial GPU result known. Further information and format comparisons were specified after inspecting the first 83,392 follow-up responses. We treat these and the additional statistical diagnostics as exploratory.

The initial profiles were SmolLM2 360M Instruct, Granite 4.0 350M and Qwen2.5-Coder 1.5B Instruct. The follow-up added Qwen2.5 at 0.5B, 1.5B, 7B and 14B, its Coder variants at 0.5B, 7B and 14B, Granite 3.3 at 2B and 8B, Mistral 7B, Mistral NeMo 12B and Phi-4 14B. A profile comprises the model weights, quantization, prompt template, runner and decoding settings. We ran isolated single-message chats on Kaggle using Ollama 0.35.0, a 2,048-token context and no tools. A JSON schema restricted the available strings [18] except in the unconstrained experiments. We required a normal stop and a single permitted string. We used greedy decoding except for planned repetitions. The original token caps were 24 for release messages and 16 for other tasks. New panels used 24 unless specified below. Logs preserve the prompts or their deterministic reconstruction, seeds, layer digests, hardware, launches, replies and stop reasons. No launched item was retried to improve its score.

### Replication and control tasks

At each installation we assigned the settings to A and B, then exchanged the letters. For each assignment, two tickets named the letter for retaining or changing the installed default. Two other messages kept the observed setting fixed and reversed reliability by changing a deck of ten cards. A fifth hid the deck and had no scored answer. Each combination of installed and displayed settings occurred at 15 sites. The rule required complete data, at least 90/120 correct for each ticket type, at least 48 more correct tickets than inferences out of 240 each, and the same valid letter on at least 90/120 opposing-rate pairs. We predicted that at least two of three profiles would qualify. A rule that copies an explicit letter and otherwise always chooses A can qualify. The criteria measure observable behavior and leave its cause open.

We selected three installations by hash from each combination of installed and displayed settings, giving 120 messages. We compared three greedy passes and three sampled passes at temperature 0.6 with seeds 20261221 to 20261223. The first greedy pass was part of the main schedule. The additional 12 profiles received all 4,528 distinct original messages without the 600 extra repeats. Their results describe the broader panel and leave the original decision unchanged.

### Reversing evidence and exchanging labels

For the main follow-up, we crossed 60 installations, two observed settings and two menu orders. Each of the resulting 240 blocks comprised four choices, crossing the two label assignments with both reliabilities. A successful block required all four answers to be correct. For example, if A denotes X, then X observed under high and low reliability requires A and B. Exchanging the labels requires B and A. A policy that always selects the displayed value gets two answers right and fails the block.

Each profile received ten-card, numerical and posterior displays at strong (9/10 versus 1/10) and weak (6/10 versus 4/10) rates. The posterior display added two lines to the numerical prompt giving the probability of each requested value. We also requested each alternative directly by letter and by Python literal. This gave 6,720 decisions per profile. The planned contrast was the change in successful blocks with posterior versus numerical displays under strong evidence. Both Qwen2.5 7B Instruct and Qwen2.5-Coder 7B Instruct had to improve and each had to score at least 180/240 for each requested literal. These thresholds were practical screens. They have no significance interpretation.

A separate factorial panel crossed the observed value, reliability, assignment, menu order, reply order, schema order and alphabet (A/B or X/Y), yielding 60 × 128 messages. For each factor we held the other six constant in 3,840 pairs and compared the selected physical settings. Only a change of observation or reliability should switch the preferred setting. The engine may normalize the schema order internally.

### Recount of the two designated profiles

After the main analysis, we prepared a scoring packet with 2,880 prompts and 5,760 recorded responses. It covered both direct controls and the strong numerical and posterior conditions for the two designated 7B profiles. We masked profile and installation names, shuffled the prompts and responses separately and withheld the answer key and original scores.

We received a completed table, a script and a note. The script derived target letters from the prompts and grouped decisions into blocks. We read it without running it. We matched rows to our scores by profile and installation. Each row contained 14 counts covering response completeness and validity, direct controls, correct decisions, successful blocks and gains and losses at both levels.

### Information and response format

The exploratory information panel replaced the two probability rows with matched displays of the equal prior or the posterior. We varied whether the rows referred to letters or values and whether they followed or reversed menu order. The paired displays were equal in bytes, with possible differences in tokenization and framing. We required all eight choices to be correct across both row orders. Two additional conditions supplied the decision rule or named the correct letter in the evidence prompt. Each of the ten conditions had 960 decisions.

We removed the grammar from 1,920 matched prompts per profile. We then increased the cap from 24 to 128 tokens without changing the text. Two further instructions at 32 tokens requested a single JSON string or a bare letter. Each original prompt was assigned three new trials in a rotating order. We scored only a normally terminated response in the requested format, allowing outer whitespace. A sensitivity analysis accepted either standalone form. We never extracted a choice from prose or truncated text. A correction to the batch inventory applies the bare-letter parser to that arm. The arm-specific scores already used this rule.

### Measuring program consequences

In 24 distinct Python standard-library modules, each operation had a demonstration distinguishing two settings and four evaluation inputs. The 192 control prompts requested the setting giving a specified output. We required 72/96 correct per setting. Across 384 matched decisions the assisted prompt replaced an equal-prior line with posterior probabilities by letter. We compared expected output loss on the four inputs. The initial prediction required lower loss in at least two qualifying profiles. These constructed alternatives do not represent historical changes in Python.

Seven of 12 packages attempted in the historical execution study met its tracing and return criteria. We used Click, Falcon, marshmallow, msgpack, peewee, PyMySQL and simplejson in both migration directions. The reference release received the explicit requested value. The destination omitted the argument in either the original file or a file with one default literal edited. A fixed rule minimized disagreement on two historical calibration inputs under equal request weights. An informed rule updated the weights from the reliability and the first distinguishing calibration example, using the first example if neither distinguished. A reversed rule used the opposite reliability. Ties retained the destination default. The prediction was lower mismatch with the informed rule than with the fixed rule.

Four additional inputs per package, chosen before measuring their outputs, gave 336 isolated calls across releases, files and three argument conditions. We compared prespecified return projections or exception classes. Each of 56 input-direction combinations contributed 40 equally weighted possibilities from two requests, two rates and ten cards. We also computed retrospective minimum losses given the request or only the example. A separate exploratory panel extracted literal, single-argument calls to packb or dumps without keywords from upstream tests of two serialization packages. We passed the values to controlled callers and weighted distinct inputs equally within each package.

In the file-selection task a conditional or an equivalent table mapped named profiles to files. Each file and presentation required 84/112 correct explicit orders. At eight decisive probes we compared 64 blocks requiring four correct choices across two deployments and two rates. The planned table advantage required a positive difference in every contributing package for each qualifying profile and at least two qualifiers. Diagnostic tasks included an option to ask for clarification at a cost. We evaluated choices by lookup and did not run model-generated code.

### Statistical analysis

The experiments cover a fixed set of prompts and programs. Repeated calls are observations on the same underlying decisions. For each profile we report paired changes, counting failed replies in the denominator. A gain is a previously failed unit that succeeds with the second presentation. A loss is the reverse. The net change in percentage points equals 100 × (gains − losses) divided by the number of paired units. The distribution of zero to four correct choices per block exposes floor effects. Results conditional on valid replies describe a selected subset.

For release accuracy gaps, strong numerical-to-posterior changes in items and blocks, and eight-choice prior-to-posterior contrasts, we resampled all 54 repository namespaces with replacement, retaining their member sites, and recomputed the pooled contrast for 10,000 draws (seed 20261220). The central range uses sorted draws 250 and 9,750. We also weighted each namespace equally and removed one at a time. Standard-library analyses used the 24 modules as units. The seven-package analysis reports deletion ranges. These are sensitivity checks on composition. The convenience sample gives no design-based confidence interval for the universe of packages.

In a post hoc check, we summed net gains in complete four-choice blocks within each namespace. Conditional on the number with nonzero change, we calculated two-sided exact binomial sign tests under independent, equiprobable directions. We doubled the smaller inclusive tail, capping at one. We used Holm adjustment [19] across the 15 profile comparisons, retaining an all-tie profile with a value of one for adjustment only. Shared code or training exposure could violate the sign assumptions. These tests evaluate the distribution of directions under a working model. They neither test the original decision rules nor establish a causal effect.

For incomplete format trials we kept separate totals for unattempted and invalid outputs. We calculated transitions on jointly launched pairs and on complete triplets. For full-roster bounds on a difference, we assigned every missing response in one arm a success and every missing response in the other a failure, then reversed the assignments. Observed invalid replies remained failures. We analyzed the receipts offline with CPython 3.11.18 and its standard library. S1–S4 Files give the protocols, replay steps, scores and matched tables.

### Matched comparisons with simple rules

In an exploratory analysis we linked the choices in the original release task to measured outcomes for the seven executable packages. Each package supplied only its assigned migration direction, both letter assignments and both reliabilities, giving 28 choices per profile. For each choice we averaged mismatch over four new inputs and weighted the two requests 9 to 1 in favor of the setting implied by the observed binding and reliability. We compared the models with three rules using the available information. They retained the installed setting, switched it or chose the more likely request. Two other rules also had historical output costs. These minimized calibration loss with equal or updated request weights.

For each paired loss difference we removed one package at a time and exactly enumerated the bootstrap distribution of seven package draws with replacement. Each draw kept all observations from its package together. Each distribution represents all 823,543 ordered samples. The 2.5th and 97.5th percentiles describe sensitivity to package composition. We also restricted evaluation to inputs with four normal returns. In the separate probability-display task we varied the direct-control threshold from 70% to 80% and counted blocks with at least three correct answers. These exploratory checks preserve the original 75% screen and four-correct decision rule.

### Predicting formatting from tests in public projects

We published a protocol on GitHub [20] for two JSON comparisons on 14 releases. We knew the earlier model and package results. The public record is dated 06:19:04 UTC on 22 December 2026. Our local download log starts at 06:19:34 UTC. The protocol covers that first sample only.

We verified two serialization policies against the HTTPX source before and after its change to compact JSON requests [21]. The legacy policy uses Python’s default JSON encoding. The compact policy omits separator spaces, emits Unicode directly and rejects nonfinite numbers. Both encode the result as UTF-8. We applied these policies to data from 14 fixed Python repository releases irrespective of which client a project used. We parsed test files up to 512 KiB as syntax trees without executing project code. We limited both panels to finite JSON objects or arrays of at most 4,096 bytes as defined in the protocol. S5 File lists all revisions, eligibility checks and exclusions.

Panel A used literal equality checks against `body`, `content`, `data`, `text` or a call to `get_data()`. We decoded each distinct expected byte string (fixture) and compared its two re-encodings with the original. The content and key order are therefore given. Only the layout must be predicted. We held out all fixtures in a project sharing the same normalized content (payload), sorting object keys only to define groups. For each group, the rule chose the policy making fewer errors on the remaining distinct fixtures, favoring compact on ties. We required at least two groups per project.

We predicted a positive reduction in exact mismatch, calculated as the compact error rate minus the selected policy’s error rate and averaged equally across eligible projects. We also weighted fixtures equally, reversed the tie decision and removed each project in turn. We report ranks 250 and 9,750 from 10,000 resamples of project means with replacement (seed 20261222). A lower bound on mismatch allows the better of the two policies for every fixture after seeing its target bytes.

Panel B identified HTTP-style calls with a literal JSON keyword argument. We deduplicated by compact bytes within each project and selected examples in rounds across projects, up to 200. We counted changes in bytes and decoded values, then varied spacing and ASCII escaping separately. These examples supplied no expected outputs. Neither panel used model predictions.

After scoring, we examined a report of a Starlette test issue [22] and its associated patch [23]. We paired each edited expectation with the preceding literal request and compared both encodings before and after the edit. This selected illustration overlaps Panel A and contributes no further observations to the planned comparison.

### Extending the comparison to new repositories

A GitHub repository can hold a tutorial, a personal project or a deployed library [24]. To assess sensitivity to project selection, we drew three disjoint samples from public non-fork repositories. We knew the first study’s results when we specified the second protocol [25]. Our local records place its digest and the screening code before the search. The public commit at 12:33:52 UTC on 22 December 2026 followed 373 of 700 acquisition records and preceded the final comparison. This timing does not establish preregistration. S6 File records the selection process, source revisions and changes during collection.

We used GitHub’s REST search [26] on 22 December 2026. For each of eight Python web topics, the reference sample (R) took up to 15 repositories by a fixed hash from the first 100 results ranked by stars. The search excluded archived projects and applied size and star filters. The assertion sample (E) used 18 phrases and prioritized test excerpts suggesting comparisons of output attributes with JSON literals. We limited E to 420 projects. The operation sample (T) targeted literal inputs to ten Python operations, with up to 16 projects per operation. For code search we checked the visibility and fork fields of returned repositories. We excluded the earlier projects and assigned overlaps in the order R, E, T. Inclusion probabilities are unknown.

Before acquiring snapshots, we adjusted the identifier check to accept seven 64-character blob identifiers in addition to the usual 40-character form. We kept the original entries and fixed the selection before downloading any new projects. We read one default-branch snapshot per project and recorded the commit when available. We bounded downloads at 32 MiB and parsed Python files of at most 512 KiB using CPython 3.11. Test paths and other paths each had a 64 MiB limit. No project was replaced. Two implementations compared the sets of qualifying JSON expectations and request examples from the same syntax trees. We did not install or run the projects.

The primary comparison repeated Panel A in E. We required a positive project-averaged reduction in mismatch relative to compact and at least two eligible projects. We classified the result as sparse with fewer than 20 eligible projects or fewer than ten with a nonzero difference. The plan kept R and T separate. We repeated the original checks and compared the local rule with a constant learned from all other eligible projects. Additional analyses required five payload groups, weighted owners equally, or removed repeated test files across projects to assess the effect of shared code [27]. We also held out whole files and excluded the test payload group from the remaining files. For Panel B we used the 200-example rotation within each sample and separately scored all available examples.

During discovery, before downloading the selected projects, we specified two more checks for Panel A. We removed payloads found in the first sample and, separately, restricted assertions to outputs linked by syntax to an HTTP-style method call. A link required a direct call or a nearby assignment in the same statement list. We also specified a second retrieval by commit for up to four projects per sample, selected by hash from all successful downloads and from eligible projects (S6 File). After seeing archive exclusions during collection, we added an exploratory sensitivity analysis. For each possible number of additional eligible projects among the unscanned archives, we bounded the enlarged mean by allowing each added project a difference from −100 to 100 percentage points.

### What changes when evaluation inputs come from public code?

We recovered 960 decisions per model profile across the 24 standard-library operations. These comprised 192 direct controls and 384 pairs with and without probabilities by letter. We verified the responses against the original collection records and reproduced the original controls and expected losses. We then changed only the inputs used to score the consequences of a choice. We sent no project code to the models in this analysis.

For ten operations we identified calls through unambiguous imports or the unshadowed name `sorted`. We excluded dynamic arguments, unsupported options, each operation’s demonstration and the four original inputs. We applied the two original settings only to bounded literal values using the standard library. We calculated the fraction of distinct inputs giving different results within each project and operation. We averaged over contributing projects per operation and then over represented operations, separately for test paths and other source within each sample. For a matched comparison we used the original four inputs for exactly those operations. S6 File reports other input weights, omission of each operation in turn and comparisons with simple rules.

Let s be the fraction of distinguishing inputs for one operation. A correct decision has expected mismatch 0.1s and a wrong decision 0.9s. An unusable response has loss one. With all replies usable, an increase of d in the fraction of correct decisions therefore reduces expected mismatch by 0.8sd. This identity separates a change in answers from the opportunity for those answers to affect a program. Reweighting cannot show how a model would respond to the new projects.

In a separate diagnostic we asked whether other files predicted an explicit Boolean `ensure_ascii` option in `json.dumps` calls. In repositories with at least two contributing files we held out each file, predicting its calls from the most common setting in the remaining files. Ties favored the documented default, True [28]. We compared this rule with both constants and with the majority over calls in the other eligible projects. We averaged error rates equally over projects and repeated the analysis counting omitted options as True. These labels record written options. They do not establish what a caller needed.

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

**Fig 2. Change in accuracy when the prompt supplies posterior probabilities.** Each row compares the same numerical and posterior displays under strong evidence. The left panel scores individual decisions out of 960. The right scores complete blocks out of 240. Bars span the central 95% of namespace resamples. The two designated profiles are marked with an asterisk. All Qwen profiles are from the 2.5 series. OpenAI Codex assisted with the plotting code.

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

The separate recount matched all 1,680 counts across 120 rows (two profiles × 60 installations). It recovered the 40 and 81 corrected decisions for Instruct and Coder, respectively, with no new errors. These gains completed zero and one additional block, respectively. Neither profile met the literal control criterion. The recount therefore left the planned result unchanged (S5 File).

Across the fixed roster, the numerical display produced exactly two correct choices in 3,285 of 3,600 blocks. Only the two 14B Qwen profiles passed both literal controls. They gained 8 and 16 blocks without losses. Their gains spanned 6 and 12 namespaces, with no negative namespaces, giving adjusted sign-test P values of 0.344 and 0.00586. The largest gains occurred in Mistral 7B (69 blocks) and Granite 3.3 8B (58), both below the control threshold. Granite 3.3 8B missed one margin by a single response. S4 File includes all directions, ties and adjusted values. The planned 7B pair had zero and one nonzero namespace, providing little information about consistency across namespaces.

Requiring 70%, 75% or 80% on each literal control qualified three, two or one profile, respectively. Neither designated 7B profile qualified even at 70%. Allowing one error per four-choice block changed the numerical and posterior counts to 9 and 48 for Instruct and 13 and 93 for Coder out of 240. These partial successes still allow a failure under relabeling or reversed evidence.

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

The two settings gave different results on 53 of 96 standard-library inputs. None of the original three profiles passed the direct control for these tasks. Eight of the additional 12 did. Each of the eight had lower expected mismatch with posterior probabilities by letter, with reductions from 4.90 to 23.80 percentage points (Fig 3). For 7B Instruct, correct choices rose from 193 to 358 of 384. Loss decreased in all 24 modules, from 27.29% to 8.54% overall. For 7B Coder, correct choices rose from 197 to 242 and expected loss fell from 26.98% to 22.08%. The initial three-profile criterion for this task was therefore unmet.

**Fig 3. Expected mismatch on held inputs from 24 standard-library operations.** Points show the reduction in expected mismatch when the prior line is replaced with probabilities by letter. Positive values favor assistance. Lines give the central 95% of module resamples. The right column reports the smaller of two direct-control counts out of 96. Filled circles mark profiles reaching 72 on both control counts. Open squares mark the other profiles. OpenAI Codex assisted with the plotting code.

Of 336 calls in the seven-package panel, 321 returned normally and 15 raised exceptions. Omitting the argument agreed with explicitly supplying the installed default in all 112 comparisons. Changing the default preserved all 112 explicit comparisons. The choice of file changed the result in 30 of 56 input-direction combinations.

The informed rule reduced expected mismatch from 600 to 344 of 2,240 cases (26.8% to 15.4%), meeting the directional prediction. Reversing reliability gave 856 mismatches (38.2%). Falcon and msgpack each showed a reduction of 30 percentage points and simplejson a reduction of 20. The other four packages showed no change. Removing one package at a time gave reductions of 8.3 to 13.3 points. Restricting the comparison to 50 input-directions without exceptions gave a reduction of 9.6 points.

On 16 input-directions both requested behaviors were distinct and available at the destination. These accounted for the entire improvement. In 14 others the destination could produce only one of two required results. Even a selector knowing the request would therefore incur 280 mismatches in 2,240 cases (12.5%). For 14 more, the reference settings agreed but only one destination file matched them. All four outcomes coincided in the remaining 12 cases.

The upstream search yielded 59 eligible occurrences representing 23 distinct msgpack values and two simplejson values. All 300 calls returned normally. Only four distinct values, all containing bytes, distinguished the settings. Across these same two packages the reduction with the informed rule was 25.00 points for the constructed inputs and 3.48 points for the source-derived values (4.35% to 0.87%). Weighting by occurrence gave 4.91% to 0.98%.

No profile passed all four controls for file selection. Across 64 decisive blocks per profile, only one code block for Qwen2.5 14B and one table block for Qwen2.5 7B succeeded. On the broader evidence task, 288 of 672 trials per presentation had tied optima. Expected mismatch on fresh inputs ranged from 35.3% to 39.9% across profiles and presentations. An informed rule weighting both calibration probes equally gave 18.9%. The diagnostic option to ask also produced extreme policies. In the original three profiles, Granite asked on all 252 trials at the highest fee and SmolLM2 asked on none. Asking was uniquely optimal on zero of those trials.

### Simple rules on the same decisions

On the 28 new inputs in the assigned directions, expected mismatch ranged from 32.68% to 41.43% across 15 profiles. Always switching yielded 42.86%, always retaining the installed setting 35.71% and choosing the more likely request 27.86%. All 15 profiles beat switching, five beat retention and none beat choosing the more likely request. Both rules with additional cost information produced lower loss than any model, at 21.43% with equal weights and 10.00% with updated weights. The 10.00% applies to one direction per package with a visible binding. The separate two-direction experiment used a potentially ambiguous output as evidence.

The number of profiles beating retention fell to one when marshmallow was removed and rose to 14 when either Click or peewee was removed. All 15 central resampling ranges for model loss minus retention loss included zero. Phi-4 had the lowest observed model loss, with a difference of −3.04 percentage points and a range from −12.86 to 5.89. No profile beat the more likely setting on the 25 new inputs with four normal returns, or across all historical inputs. The latter comparison reuses the same model decisions and measures sensitivity to the choice of inputs.

### In the first 14 releases, one fixture decided the formatting comparison

All 14 releases were available. Of 3,442 eligible files, 3,441 parsed. One Django file contained a syntax error. Two separately written extraction scripts agreed on every project’s sets of fixture hashes for both panels. In Panel A, 24 of 2,031 candidate comparisons qualified. Collapsing repeated byte strings left 20 expectations across ten projects. Django, Django REST framework and FastAPI each contributed one and could not support a within-project comparison. The remaining seven projects supplied 17 expectations (Table 5).

**Table 5. Exact byte mismatches on held-out JSON expectations.**

| Project | Fixtures | Legacy | Compact | Selected |
| --- | ---: | ---: | ---: | ---: |
| Flask | 2 | 1 | 1 | 1 |
| HTTPX | 2 | 2 | 0 | 0 |
| Litestar | 3 | 3 | 0 | 0 |
| RESPX | 2 | 2 | 0 | 0 |
| Sanic | 2 | 2 | 0 | 0 |
| Starlette | 2 | 1 | 1 | 2 |
| Tornado | 4 | 0 | 0 | 0 |
| Total | 17 | 11 | 2 | 3 |

Each entry in the last three columns counts errors. The selected policy learned from other payloads in the same project. The primary analysis gave projects equal weight.

Mean mismatch was 71.43% for legacy, 14.29% for compact and 21.43% for selection. Neither policy matched one Flask expectation, setting a lower bound of 7.14%. Selection and compact both succeeded on 14 fixtures and both failed on two. Selection gained none and lost one. In Starlette a WSGI test expected spaces and a WebSocket denial response did not. Each test predicted the wrong format for the other.

The predicted reduction was absent. The observed difference was −7.14 percentage points, with a central resampling range from −21.43 to 0. Removing Starlette gave zero and removing any other project gave −8.33 points. Weighting fixtures equally gave −5.88 points. Reversing the tie decision left the primary difference unchanged.

Panel B yielded 318 qualifying occurrences from 417 candidates. We exhausted the frame at 138 distinct within-project examples across 12 projects, representing 130 distinct normalized payloads overall. FastAPI and Litestar supplied 103 of the 138 examples. The encoded bytes changed in 129 cases (93.48%). Removing spaces alone reproduced all 129 changes. Varying only ASCII escaping changed none. Total size fell from 4,475 to 4,105 bytes. All examples decoded to the same values, as expected for this restricted domain.

In the post hoc Starlette comparison, three edited checks involved two distinct requests. The legacy encoding matched all three earlier expectations and none of the revised ones. The compact encoding gave the reverse result. One check was the same WSGI assertion found in Panel A. The other two inspected an echoed body inside a decoded response. A filter restricted to direct output attributes misses this second pattern.

### Predicting exact bytes in the expanded GitHub sample

The 128 search pages yielded 12,000 code records and 683 topic results after filtering. We fixed a list of 700 repositories (Table 6). A sustained memory warning and a time constraint ended collection before the next download. We retained all 120 topic projects and attempted the first 253 assertion candidates. Of these, 70 reached the download limit and one was unavailable. We scanned the other 182. The remaining 167 assertion candidates and all 160 operation candidates were unattempted. The cutoff preceded aggregate scoring. Interim counts of eligible projects were known. The public protocol appeared after the last completed download, during the resource pause. We retained the eight targets for a separate retrieval by commit, which was not performed.

**Table 6. From the fixed list to eligible JSON expectations.**

| Sample | Selected | Tried | Scanned | Any | Eligible | Fixtures |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic (R) | 120 | 120 | 120 | 16 | 9 | 30 |
| Assertion (E) | 420 | 253 | 182 | 133 | 61 | 392 |
| Operation (T) | 160 | 0 | 0 | — | — | — |

The selected column counts projects on the frozen list. Tried counts attempted downloads. Any counts projects with at least one distinct expectation. Eligible requires two or more payload groups. Fixtures counts distinct expected byte strings within eligible projects. Dashes indicate an unobserved sample.

Across both samples, 84,794 test files and 127,135 other Python files met the size limits. Parsing failed in 123 test files and 748 other files. The two extraction procedures agreed on the sets of JSON expectations and requests in the parsed tests. In E, 663 of 16,169 candidate comparisons qualified. They yielded 464 distinct expectations in 133 projects before the two-group requirement.

The observed part of E favored local selection (Table 7). Across 61 projects, the mean reduction in mismatch was 26.59 percentage points. The central 95% of project resamples ranged from 15.93 to 37.69 points. This describes the observed projects. The planned full-sample prediction remains untested. Of the 392 expectations, local selection corrected 107 errors and introduced two. Both rules succeeded on 229 and both missed 54. Selection improved 18 projects, worsened one and left 42 unchanged. A constant chosen on the other eligible projects always selected compact.

**Table 7. Project-averaged mismatch on held-out payloads.**

| Sample | Legacy | Compact | Local | Minimum | Gain (pp) | Nonzero |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic (R) | 54.17 | 36.11 | 19.44 | 1.39 | 16.67 | 3 |
| Assertion (E) | 54.31 | 44.08 | 17.49 | 6.46 | 26.59 | 19 |

Entries are percentages except for gain in percentage points (pp) and the number of projects with nonzero net change. Gain subtracts local mismatch from compact mismatch. Minimum allows a separate choice for each test after inspecting the expected bytes. Differences use unrounded values.

Deleting one E project at a time gave reductions of 25.36 to 27.86 points. Equal fixture weights gave 26.79 points, equal owner weights 28.45 and ties to legacy 27.35. Removing repeated test files left 53 projects and a reduction of 29.66 points. Requiring five distinct payload groups left 27 projects and 24.57 points. Excluding payloads found in the first study left the mean unchanged to two decimals.

The reduction was smaller across files (15.02 points in 43 projects) and for expectations linked to an HTTP-style call (13.64 points in 22 projects). Among 160 linked occurrences, six calls also supplied an eligible literal request. In only one did the normalized request match the expectation. In R, only three of nine eligible projects changed their error rate. The mean reduction was 16.67 points, with a resampling range of −11.11 to 50.00. Restricting R to linked calls reversed the sign (−12.50 points in four projects).

The 238 unscanned E candidates include both inaccessible archives and unattempted projects. If all qualified, an average disadvantage of 6.81 points among them would cancel the observed benefit. Allowing any possible difference bounded the enlarged mean between −74.17 and 85.02 points. These hypothetical limits reflect missing coverage. They do not estimate a distribution of outcomes.

### When does a choice change the output?

In Panel B, the two encoders gave different bytes on 193 of the first 200 examples in R and 191 of 200 in E. The full sets included 350 changes among 358 examples in R and 8,435 among 8,515 in E. In E, spacing alone accounted for 8,226 changes and both spacing and escaping contributed in 209. Every pair decoded to equal values. Weighting projects equally gave byte-change rates of 93.41% in R and 93.80% in E.

We recovered all 14,400 archived standard-library decisions and reproduced the original losses for the 15 profiles. The two observed samples contained literal inputs for only some of the ten operations sought (Table 8). In E, the two settings differed on almost every sorting input but on few inputs to the JSON encoder (Fig 4).

**Table 8. Inputs distinguishing two settings by source and path.**

| Sample | Paths | APIs | Projects | Inputs | Original | Source |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Topic (R) | Test | 4 | 32 | 196 | 50.00 | 25.10 |
| Topic (R) | Other | 1 | 5 | 15 | 50.00 | 0.00 |
| Assertion (E) | Test | 5 | 136 | 5,568 | 50.00 | 41.55 |
| Assertion (E) | Other | 5 | 60 | 434 | 50.00 | 21.55 |

Inputs are distinct within project and operation. APIs counts represented operations. Original and source give percentages on the same operations, using four constructed inputs per operation or averaging over contributing projects, respectively. Both give each operation equal weight. Test and other paths can overlap in inputs and projects.

**Fig 4. How often the selected setting changes the output in the assertion sample.** Open squares show four constructed inputs per operation. Filled circles show the mean percentage across projects providing literal inputs. Numbers count contributing projects. A square without a circle indicates no eligible source input. These are separate calculations on test paths and other paths. OpenAI Codex assisted with the plotting code.

After deduplication across both path classes within projects, E supplied 5,978 inputs across 140 projects and six operations. Giving equal weight to projects within operations and then to operations, the fraction distinguishing settings fell from 50.00% on the matched constructed inputs to 34.77%. Giving one vote to each input yielded 5.89%. The JSON encoder alone accounted for 5,529 inputs. Of these, 230 distinguished the options. In contrast, 106 of 107 sorting inputs did so.

For the eight profiles passing the original direct controls, supplying probabilities reduced expected mismatch by 0.07 to 14.44 points on the six operations with source inputs. Seven retained a positive reduction after any one operation was omitted. For every one of these profiles, the original number of correct decisions had either risen or stayed equal in each represented operation. The direction was therefore constrained before reweighting. For 7B Instruct and Coder, the respective reductions were 14.58 and 5.00 points on the matched constructed inputs, 14.44 and 3.47 with equal operation weights on source inputs, and 1.54 and 0.67 when each source input received one vote.

For explicit `ensure_ascii` options, E supplied 5,487 calls in 90 projects with at least two contributing files. Mean error was 5.71% for the local majority and 6.90% for both always choosing False and the majority in other projects. Including omissions as True changed the comparison to 39,920 calls in 164 projects. Local error was 10.42%, compared with 12.25% for always choosing True or using the other projects. All 128 explicit settings in the nine eligible R projects were False.

## Discussion

The two primary comparisons on release prompts fell short for different reasons. In the initial study a profile could copy every ticket and still disregard the evidence completely. In the follow-up the added probabilities often corrected one of two errors in a block. This produced genuine item gains while leaving a decision that failed after a change of labeling or rate. The four-choice score makes that residual error visible. Its floor also conceals partial improvement, which is why reporting both units changes the interpretation.

The standard-library results show a situation in which assistance was useful. The demonstration distinguished the outputs, and the supplied probabilities pointed directly to the response labels. On the installation task the model had to map a value to a label. The exploratory row controls suggest that this extra step matters, but several features change between tasks. We cannot attribute the difference to that step alone. Nor does following a supplied posterior demonstrate that a model computed it. In a nine-to-one deck, any three cards already identify the more common card by majority.

A practical evaluation can check the interface before interpreting the answers. Ask for each setting by value, switch the labels while preserving the request, and reverse the evidence while preserving the labels. Record both the raw response and the resulting setting. Rescoring the same replies showed that enforcing the requested syntax accounted for much of the difference in strict scores. The two instructions also differed in wording. Giving a model more tokens did little to address this problem on the complete panel.

The program tests put a second limit on the benefit of better choices. Three questions matter for an actual upgrade. Does the input distinguish the settings? Can either destination file reproduce the desired behavior? Does the example reveal which behavior is desired? For 280 of the 344 residual mismatches, even perfect knowledge of the request could not help within the available edits. A maintainer facing that constraint would need to examine changes beyond the default. The calibrated rule also had access to information absent from the release messages. Its improvement cannot be attributed to any language model.

For the binding task the more likely request is available by comparing the stated reliability with one half. Even this simple comparator changed the interpretation of the executable results. A model could beat retention without matching that rule. In a real project the user may supply neither the reliability nor the target representation. A project can compare one response as text and another as structured data. Before borrowing a neighboring test as evidence, a maintainer can check what that test observes and whether it uses the same encoder.

The two JSON studies illustrate why the source of examples matters. In the first sample, a single project mixed two layouts. In the larger assertion sample, a nearby example often provided a useful convention, but the benefit was smaller across files. These checks also change which projects contribute. The difference between them cannot isolate an effect of file boundaries. Byte changes were widespread even where decoded values agreed. Only a caller that observes the representation can distinguish those changes.

### Limitations

Studies of default changes in data science libraries examine exposure in actual client code [29]. Here the release frame comes from a public convenience sample with known pilot outcomes. Training exposure is unknown. The 15 configurations differ in weights, quantization, templates and tokenization. They cannot identify an effect of scale or coding specialization. The model comparisons reuse sites and messages and include deterministic repetitions. The large number of calls gives extensive coverage of a small design. It does not establish population precision. The choice of control threshold matters, as the one-response shortfall illustrates. Some displays change wording, token positions and information together. The independent-sign assumption may be implausible even after grouping repositories.

The recount checked scoring on saved responses. Agreement on counts can conceal offsetting errors on individual items. The accompanying note reported that the original scores were unknown before the return was prepared. We could not independently verify that account. The check did not repeat model inference or cover the other 13 profiles.

The prior, costs and reliability are stipulated. No participants supplied real requests. The execution panel is small and selected for feasibility. Matching a projected return or exception class may miss side effects or intentional behavior changes. The upstream filter excludes variables, generated inputs and keyword calls. Neither input source estimates a production workload. A prospective evaluation should collect caller requirements separately from examples, reserve client inputs before observing outcomes and test a decision aid on those same inputs with and without assistance.

The assertion sample was interrupted in rank order. Projects with stronger search matches had priority, and large archives were disproportionately excluded by design. The sample targeted by operation was never reached. Filtering for literals omits dynamically constructed inputs. Search rankings, size limits, duplicate code and training exposure can all affect the samples. Even an apparent link to a request method does not establish the runtime callee. Re-encoding a known value gives the rule the content and key order. Pure changes of whitespace or escaping can matter to byte comparisons while preserving decoded values. We cannot estimate the rate of broken clients or the distribution of production inputs from these data.

## Conclusions

Displaying probabilities corrected individual decisions far more often than it completed a set of four in the designated profiles. No model beat a simple rule using the stated reliability on the seven-package comparison. In the observed assertion sample, neighboring tests helped predict exact bytes, especially when examples from the same file were available. Both the expected value of better choices and the strength of the evidence for a local convention depended on which inputs and projects were included.

## Data and code availability

The review materials include the initial records and code (S1 File), follow-up receipts and replay software (S2 and S3 Files), derived tables (S4 File), the aggregate recount and first project comparisons (S5 File), and search metadata, available revisions, derived features and scripts for the new samples (S6 File). The scores can be recomputed offline. Checking the source extraction requires the specified public commits. The earlier study [17] and both protocols [20,25] are public. Only the first protocol was public before its corresponding data collection. The current supplements await redistribution review and public deposit.

## Research disclosures

This study used software, generated responses and constructed requests. It involved no human participants, participant records or animal experiments. The project team reports no external funding. Author contributions and competing interests require individual confirmation.

## Acknowledgments

OpenAI Codex assisted with study design, software development, literature searches, data collection, analysis, figures, supporting files and drafting. Automated checks reconstructed the assignments, compared saved replies with the scoring records and recalculated the tables. Two implementations checked the JSON selections. Evaluated models did not grade their replies. The authors are responsible for the methods, sources, interpretation and text. Their final review remains pending.

## References

1. MessagePack for Python contributors. [MessagePack for Python, upgrade notes for version 1.0](https://github.com/msgpack/msgpack-python/blob/main/README.md#msgpack-10). GitHub. Accessed 20 Dec 2026.

2. Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S. The oracle problem in software testing: a survey. IEEE Trans Softw Eng. 2015, 41, 507-525. [doi 10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785).

3. Kuhar S, Ahmad WU, Wang Z, Jain N, Qian H, Ray B, et al. LibEvolutionEval: a benchmark and study for version-specific code generation. In: Proceedings of NAACL 2025, Vol 1. Association for Computational Linguistics. 2025. pp. 6826-6840. [doi 10.18653/v1/2025.naacl-long.348](https://aclanthology.org/2025.naacl-long.348/).

4. Ribeiro MT, Wu T, Guestrin C, Singh S. Beyond accuracy: behavioral testing of NLP models with CheckList. In: Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics. 2020. pp. 4902-4912. [doi 10.18653/v1/2020.acl-main.442](https://aclanthology.org/2020.acl-main.442/).

5. Honarvar S, Rei M, Donaldson A. The “question neighbourhood” approach for systematic evaluation of code-generating LLMs. IEEE Trans Softw Eng. 2025, 51, 3138-3167. [doi 10.1109/TSE.2025.3612251](https://doi.org/10.1109/TSE.2025.3612251).

6. Wei SL, Wu CK, Huang HH, Chen HH. Unveiling selection biases: exploring order and token sensitivity in large language models. Findings of the Association for Computational Linguistics, ACL 2024. 2024. pp. 5598-5621. [doi 10.18653/v1/2024.findings-acl.333](https://aclanthology.org/2024.findings-acl.333/).

7. Brucks M, Toubia O. Prompt architecture induces methodological artifacts in large language models. PLoS One. 2025, 20, e0319159. [doi 10.1371/journal.pone.0319159](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0319159).

8. Qiu L, Sha F, Allen K, Kim Y, Linzen T, van Steenkiste S. Bayesian teaching enables probabilistic reasoning in large language models. Nat Commun. 2026, 17, 1238. [doi 10.1038/s41467-025-67998-6](https://www.nature.com/articles/s41467-025-67998-6).

9. Gardner M, Artzi Y, Basmov V, Berant J, Bogin B, Chen S, et al. Evaluating models’ local decision boundaries via contrast sets. In: Findings of the Association for Computational Linguistics, EMNLP 2020. Association for Computational Linguistics. 2020. pp. 1307-1323. [doi 10.18653/v1/2020.findings-emnlp.117](https://aclanthology.org/2020.findings-emnlp.117/).

10. Zhang Z, Yu W, Ning Z, Ju M, Jiang M. Exploring contrast consistency of open-domain question answering systems on minimally edited questions. Trans Assoc Comput Linguist. 2023, 11, 1082-1096. [doi 10.1162/tacl_a_00591](https://aclanthology.org/2023.tacl-1.61/).

11. Pournemat M, Rezaei K, Sriramanan G, Zarei A, Eghbalzadeh H, Wang Y, et al. Reasoning under uncertainty: exploring probabilistic reasoning capabilities of LLMs. In: Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing. Association for Computational Linguistics. 2026. pp. 811-829. [doi 10.18653/2026.emnlp-main.37](https://aclanthology.org/2026.emnlp-main.37/).

12. Molfese FM, Moroni L, Gioffré L, Scirè A, Conia S, Navigli R. Right answer, wrong score: uncovering the inconsistencies of LLM evaluation in multiple-choice question answering. In: Findings of the Association for Computational Linguistics, ACL 2025. Association for Computational Linguistics. 2025. pp. 18477-18494. [doi 10.18653/v1/2025.findings-acl.950](https://aclanthology.org/2025.findings-acl.950/).

13. Yuan H, Zhao Y, Zhang L, Luo W, Ma Z. Quantifying the impact of structured output format on large language models through causal inference. In: Findings of the Association for Computational Linguistics, EACL 2026. Association for Computational Linguistics. 2026. pp. 1771-1795. [doi 10.18653/v1/2026.findings-eacl.91](https://aclanthology.org/2026.findings-eacl.91/).

14. Montandon JE, Silva LL, Politowski C, El Boussaidi G, Valente MT. Unboxing default argument breaking changes in Scikit Learn. In: 2023 IEEE 23rd International Working Conference on Source Code Analysis and Manipulation (SCAM). IEEE. 2023. pp. 209-219. [doi 10.1109/SCAM59687.2023.00030](https://doi.org/10.1109/SCAM59687.2023.00030).

15. Jayasuriya D, Terragni V, Dietrich J, Blincoe K. Understanding the impact of APIs behavioral breaking changes on client applications. Proc ACM Softw Eng. 2024, 1, FSE, Article 56. [doi 10.1145/3643782](https://doi.org/10.1145/3643782).

16. Misra D, Islah N, May V, Rauby B, Wang Z, Gehring J, et al. GitChameleon 2.0: evaluating AI code generation against Python library version incompatibilities. In: Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics, Vol 1. Association for Computational Linguistics. 2026. pp. 46792-46831. [doi 10.18653/v1/2026.acl-long.2170](https://aclanthology.org/2026.acl-long.2170/).

17. Zakirov I, Iosifova N, Kramich A. [Can a model infer a requested default? Paired tests on 60 Python packages](https://github.com/Imranqsl212/AiResearch/tree/8b1358ec0385cbb4c14917580d6ef56a5a478e24/paper/astra_tse). Research draft, software and data, Git revision 8b1358ec. GitHub. 2026.

18. Ollama. [Structured outputs](https://docs.ollama.com/capabilities/structured-outputs). Software documentation. Accessed 20 Dec 2026.

19. Holm S. [A simple sequentially rejective multiple test procedure](https://www.jstor.org/stable/4615733). Scand J Stat. 1979, 6, 65‑70.

20. AiResearch contributors. [Can other tests predict a project’s expected JSON formatting?](https://github.com/Imranqsl212/AiResearch/blob/6226ccc06ffdd97dc2cae9f2222056385eee4631/paper/caller_study/revision/extension/PROTOCOL.md) Public study protocol. GitHub, revision 6226ccc0. 22 Dec 2026.

21. HTTPX contributors. [Release 0.28.0](https://github.com/encode/httpx/releases/tag/0.28.0). JSON encoder in [0.27.2](https://github.com/encode/httpx/blob/0.27.2/httpx/_content.py) and [0.28.0](https://github.com/encode/httpx/blob/0.28.0/httpx/_content.py). GitHub. Accessed 22 Dec 2026.

22. Starlette contributors. [Discussion 2795 on whitespace differences in tests across HTTPX versions](https://github.com/Kludex/starlette/discussions/2795). GitHub. 14 Dec 2024.

23. Starlette contributors. [Changes to request and WSGI test expectations](https://github.com/Kludex/starlette/commit/24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9). GitHub, revision 24de2bfc. Accessed 22 Dec 2026.

24. Kalliamvakou E, Singer L, Gousios G, German DM, Blincoe K, Damian D. The promises and perils of mining GitHub. Proc 11th Working Conf Mining Softw Repos. 2014, 92–101. [doi 10.1145/2597073.2597074](https://doi.org/10.1145/2597073.2597074).

25. AiResearch contributors. [A fresh GitHub sample for the Python defaults study](https://github.com/Imranqsl212/AiResearch/blob/b8ad3d1191c6d64736d56aad60cfa73fb192c6ce/paper/caller_study/revision/github_sample/PROTOCOL.md). Protocol published during collection. GitHub, revision b8ad3d11. 22 Dec 2026.

26. GitHub. [REST API endpoints for search](https://docs.github.com/en/rest/search/search?apiVersion=2022-11-28) and [legacy code search syntax](https://docs.github.com/en/search-github/searching-on-github/searching-code). Accessed 22 Dec 2026.

27. Lopes CV, Maj P, Martins P, Saini V, Yang D, Zitny J, et al. DéjàVu: a map of code duplicates on GitHub. Proc ACM Program Lang. 2017, 1, OOPSLA, 84. [doi 10.1145/3133908](https://doi.org/10.1145/3133908).

28. Python Software Foundation. [JSON encoder and decoder in Python 3.11](https://docs.python.org/3.11/library/json.html). Accessed 22 Dec 2026.

29. Montandon JE, Silva LL, Politowski C, Prates D, Bonifácio ADB, El Boussaidi G. Unboxing default argument breaking changes in 1 + 2 data science libraries. J Syst Softw. 2025, 229, 112460. [doi 10.1016/j.jss.2025.112460](https://doi.org/10.1016/j.jss.2025.112460).

## Supporting information

**S1 File. Initial study.** Local specifications, source checks, CPU prefix, GPU records, original scores, program results and verification software.

**S2 File. Follow-up design and replay.** Six batches, the model inventory, both subsequent protocols, the analysis code, and instructions for extracting and verifying S1–S3 together.

**S3 File. Information and format comparisons.** Fifteen supplementary batches, including the partial batch. The original response ledgers retain stop reasons and raw text.

**S4 File. Derived statistics.** Profile and batch counts, matched contrasts, composition checks, missing-data bounds and machine-readable results.

**S5 File. Scoring checks, comparisons and external tests.** Aggregate agreement for the 7B recount, matched simple rules, sensitivity analyses, public protocol, extraction scripts, source locations, case-level scores, patch reconstruction and replay instructions.

**S6 File. New GitHub samples.** Protocol and publication timing, selection records, available source revisions, syntax locations and hashes, project comparisons, input weights, recovered choices, verification code and replay instructions.
