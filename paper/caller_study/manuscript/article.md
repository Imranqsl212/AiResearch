# Choosing Python defaults from noisy examples with compact language models

**Running title.** Inferring Python defaults

**Author information.** Names, affiliations and correspondence details await author approval.

## Abstract

When a Python library changes a default argument, an example can show how code ran without revealing what the caller wanted. We asked whether compact language models that follow explicit instructions change their choices when the reliability of the same observation reverses. We paired 60 Python installations with two letter assignments and compared direct orders with inferences under known sampling rules. We also measured how choosing a default affected program outputs in seven packages. After stopping a CPU study early, we specified a separate GPU experiment and collected all 15,384 planned responses. Only SmolLM2 met the joint criterion for following orders and repeating a reply when the evidence reversed. The prediction required two of three profiles. SmolLM2 followed 240 of 240 direct orders but chose A on every evidence prompt, giving 120 correct answers out of 240. Granite and Qwen2.5-Coder also chose a constant letter on evidence prompts and failed the direct controls. On new program inputs, a separate rule using the reliability of an example reduced expected mismatch from 26.8% to 15.4% relative to a fixed rule. Three packages accounted for the reduction. Even knowing the requested setting could not reduce mismatch below 12.5% with the available files. A reliable evaluation must distinguish the ability to follow an instruction, the information an example provides and the behavior the candidate edits can produce.

**Keywords.** software testing, language models, Python, default arguments, API migration, test oracles, reproducibility

## Introduction

A Python upgrade can change what a program does when a caller leaves out an argument. MessagePack offers a concrete example. Its Python packer changed the default for use_bin_type from False to True [1]. In our archived tests, the bytes b'ab' produced hexadecimal a26162 under False and c4026162 under True. The string 'ab' produced a26162 under both. A maintainer who sees a26162 therefore needs to know the input. Even after identifying the setting that ran, the maintainer still has to establish which behavior the caller wanted.

Prior work identified 93 changes to defaults in three Python data science libraries and examined their potential effects on clients [2]. Deciding what should count as correct behavior is a longstanding problem in software testing [3]. A separate question is whether a language model knows which interface a particular release supports. LibEvolutionEval tests version-specific code completion across eight libraries [4]. In the present study both candidate settings appear in the prompt. Knowledge of the latest release cannot settle which one to select.

Paired interventions offer a way to test whether changing evidence changes a decision [5,6]. Their interpretation depends on the response interface. Both the order of alternatives and the tokens assigned to them can affect language model decisions [7,8]. Work on probabilistic reasoning also shows that performance depends on how the inference problem is taught [9]. We distinguish a model that acts on a supplied probability from one that has to derive it.

An earlier version of this project found that one letter-constrained model often followed explicit instructions but repeated a choice when the evidence reversed [10]. That contrast was selected after inspecting the results, and only one complete configuration met the direct controls. It left open whether the pattern would recur on other models, how stable the replies were, and when a choice would affect program behavior. We fixed a new decision criterion, used three additional compact model profiles and linked choices to outputs of executable Python programs. Our primary question concerns the recurrence of the earlier contrast. Secondary analyses ask what happens when the prompt supplies the answer probabilities and when software translates a choice into a deployed file.

## Materials and methods

### Evidence and decisions

A hypothetical client requests one of two settings with equal probability. An independent draw from ten equally likely cards determines which setting the example runs. Under high reliability nine cards follow the request and one reverses it. Under low reliability one follows and nine reverse it. For a displayed setting X, the likelihood of observing X given a request for X is therefore either nine times or one ninth the likelihood under the alternative request. With equal priors, the probability that X was requested is 0.9 or 0.1 respectively. If both settings give the same observable result, the probability stays at 0.5 (Fig 1).

**Fig 1. The information in an example depends on the input and the sampling rule.** The two columns compare bytes and text in the Python MessagePack packer. Each row uses the same observation. The probabilities describe the stipulated client model. They are not measured frequencies of requests.

We score a choice as optimal when it minimizes expected loss given the information in the prompt. In the binding task, the loss is one for choosing a different setting from the request and zero otherwise. The best choice still has a one-in-ten chance of disagreeing with the hidden request. In the caller task, the loss measures disagreement between actual program results. Settings that differ can produce the same result.

### Local specification and historical comparison

We recorded the assignment order, weight digests, prompts, test inputs, thresholds, scoring functions and resource rules in a local Git commit (4879a383, S1 File) before collecting any new research responses or running the new test arguments. The historical outcomes were known. The record has no external timestamp and was not publicly preregistered. We report the source-test analysis as exploratory under a separate local plan (5cf78c22). Its input values were visible before that plan was fixed. We kept both sets of historical observations separate from new measurements.

### Python release sample

The archived study screened a convenience list of 240 Python distributions [10]. At cutoffs on January 1 of 2020, 2023 and 2026 it selected the highest eligible numeric release with a non-yanked source tarball uploaded before the cutoff. Snapshots over 4 MiB were skipped. For 202 distributions two distinct snapshots were available. Matching the same module, declaration and keyword-addressable parameter across the earliest and latest available snapshots identified unequal literal defaults. After three parameter exclusions in two packages, 297 candidates remained in 61 packages. The snapshots need not be consecutive.

The selection ranked unchanged parameter layouts, non-null values, matching types, undecorated functions, fully rendered defaults and short signatures ahead of alternatives. The first 60 packages in normalized name order contributed one site each. The 60 sites span 54 repository namespaces. We use the term installation for the assigned release at one site. Some sites are internal functions. These data do not establish public interface status or actual adoption. The archive supplies the original release metadata, screening decisions and prompts [10].

For a separate provenance check we read the target modules in all 120 pinned source distributions. We verified archive and module digests, located each declaration in the Python syntax tree and compared the type and value of its literal default with the corresponding option in every release message. S1 File gives line numbers, file hashes and instructions for repeating the comparison. This source check requires no import of the packages.

### Paired release task

We reused the exact 600 user messages of the earlier letter task. The prompts show a signature, two candidate defaults and a binding observed when the argument was omitted. Neither source bodies nor the measured caller tests appear. Each of the four combinations of installed release and displayed setting occurs at 15 sites. At each site two label assignments exchange the meanings of A and B. Under each labeling, two explicit tickets name the letter required to retain or change the installed value. In the two evidence trials a question mark replaces the ticket, and the reliability changes while the displayed binding stays fixed. A fifth message hides the deck and has no uniquely preferred answer.

A direct ticket can be copied. It tests whether the prompt and response channel allow both choices. It does not require the model to map a literal to a letter. We examined correctness per message, success on both opposing messages in a pair and success on all four messages across both labelings. Repetition across opposing rates means the same usable letter appeared twice under a fixed mapping. Agreement after exchanging labels instead concerns selection of the same physical setting.

The cards appear as a string of ten characters. Within an installation the same deck is used across letter assignments. The retain and change orders share a balanced deck. The high and low decks differ in the number of each card and the position of the minority card. As an exploratory check we classified sets of four replies by their pattern across both assignments and both rates. For instance, repeating the displayed setting under both rates and both mappings requires changing letters when the mapping changes. S1 File gives the complete classification.

We defined a complete series as one with responses on all 600 assignments. Qualification required at least 90 correct retain tickets and 90 correct change tickets out of 120 each. The primary prediction required at least two of the three new profiles to qualify, exceed or equal a 20 percentage point advantage for tickets over evidence (48 of 240) and repeat the same letter on at least 90 of 120 opposing-rate pairs. These are engineering thresholds chosen in light of the earlier result. We report outcomes below the thresholds and exclude the historical profiles from the count.

Two simple policies illustrate what the criterion detects. Always returning A gives 60 correct answers in each ticket condition and fails the control. Copying a ticket when present and otherwise returning B gives 240 correct ticket answers, 120 correct inferences and 120 repeated pairs. That policy meets the criterion. The test detects a behavioral pattern that can arise from a simple response bias. To examine such bias we counted each letter separately and compared physical choices after swapping labels.

### Repeated observations and model configuration

We selected three sites from each installed-by-displayed stratum by a fixed hash order. For the resulting 120 messages we planned two additional runs under the original greedy settings and three at temperature 0.6 with distinct seeds. Three passes permit a check of unanimity and disagreement with one of the other two replies. The size of the balanced subset reflects the computational budget. It cannot reveal rare instabilities reliably. Within each regime we measured agreement of all three replies and each of the three pairs. Repeating an unusable answer earns no agreement. The 24 masked messages contribute to agreement only. These repetitions assess the same prompts on the same computer.

Following recent reporting guidance for software engineering experiments with language models [11], we identify configurations at the file level. The new profiles were SmolLM2 360M Instruct, Granite 4.0 350M and Qwen2.5-Coder 1.5B Instruct [12-14]. We used the local Q4_K_M, BF16 and Q4_K_M variants respectively. Family, scale, precision, system prompt and tokenization vary together. The earlier comparisons use archived Qwen3 4B and Ministral 3B responses [10].

Each new request used a fresh single-message chat through a private local Ollama 0.35.0 service. The JSON schema allowed only the listed strings [15]. A usable reply had to terminate normally and parse as exactly one permitted string. Each request had a 2,048-token window, with at most 24 generated tokens in the release task and 16 elsewhere. The greedy seeds were 20261215 for release, 20261220 for transfer and 20261217 for deployment. The three sampling seeds ran from 20261221 through 20261223. Independent chats could reuse runtime prefix caches. No model could invoke tools, retrieve files or see a previous answer.

### Change of computing platform

The original schedule allowed up to 15,384 requests on an Apple M1 computer with 8 GiB of memory. We allowed one background inference thread and one resident model. Before the first study response, we amended the resource checks and added breaks between short batches (S1 File). Two protective stops and the observed pace made completing the schedule by December 21, 2026 at 01:25 UTC impractical. We ended that experiment early after 127 SmolLM2 replies. Its data remain separate. The original three-profile prediction cannot be resolved from that prefix.

Before scoring those replies or collecting any Linux study responses, we specified a second experiment in a local commit (499c2b0e). We kept all 15,384 assignments, the exact message bytes, model layers, order within each profile, generation settings and decision thresholds. We changed the platform binary, device placement, scheduling across models and time limit. The same 4,528 distinct messages generated 5,128 assignments per model after adding the five sets of 120 repeat trials. We ran Qwen2.5-Coder on one NVIDIA Tesla T4 in a private Kaggle notebook and SmolLM2 followed by Granite on the other. We limited new requests to the first 8 hours and 20 minutes of that session. The hardware and elapsed time limits define the additional experiment.

Each runtime first answered four unrelated prompts about art supplies. We logged each study launch before dispatch, retained raw replies and recorded the active model digest and video memory allocation. We prohibited retries of launched requests. We applied the same predictions to the Linux series and report results for this series unless otherwise stated. We also compared the 127 overlapping SmolLM2 choices across platforms as an exploratory check.

### Transfer to standard-library operations

We constructed a separate panel of 24 operations in 24 Python modules. For example, html.escape can encode quotes or leave them intact. A demonstration containing a quote distinguishes the settings. A later string without quotes may yield identical outputs. Each operation had one distinguishing example and four different evaluation inputs. We crossed the two displayed results with both mappings of settings to letters and both menu orders. One menu order per operation was tested in the first half. The other was reserved for the second half.

A control requests the mode producing the displayed output. In the raw condition the prompt states the runner probabilities, the observation and the equal prior. In the assisted condition a line stating the posterior by letter replaces the line restating the prior. This explicitly supplies the solution and changes the wording. For each profile we planned 192 controls and 384 assignments per evidence condition. The full control required 72 of 96 successes for each setting. The first half required 36 of 48. The directional prediction was less loss with assistance in at least two qualifying profiles.

We evaluated both settings on each of four unseen inputs per operation, giving 192 executions. We compared the representations of the outputs defined in S1 File. Where settings differ, choosing the more probable one incurs expected loss 0.1 and choosing the other incurs 0.9. Both actions have zero loss where the outputs agree. We also assessed whether exchanging labels or menu rows changed the physical choice. These operations are illustrative choices of real Python settings, separate from the sample of release changes.

During Linux collection, before opening the response data, we added a descriptive comparison of the 384 matched raw and assisted decisions per model. For each pair we recorded whether assistance changed a wrong answer to a correct one or the reverse. We checked each loss by separately enumerating all ten card draws on each of the four inputs.

### Moving between releases

The earlier project attempted source-level calls in 12 packages [10]. Seven met its trace and return criteria for the comparison. They were Click, Falcon, marshmallow, msgpack, peewee, PyMySQL and simplejson. In each direction one release was the reference and the other the destination. The destination file either retained its default or changed that one literal to the alternative. We tested both directions. A reference call with an explicit setting defined the target behavior. We scored a candidate by invoking the corresponding destination file without the argument.

Two historical calibration inputs supplied the mismatch counts for the four combinations of requested setting and action. The fixed rule used equal weights for the two requests. The informed rule updated them using one visible reference result and the sampling rule. A third rule used the opposite reliability during selection while evaluation retained the true reliability. Each minimized the weighted calibration count, retaining the destination file on ties. We used the first calibration input producing distinct reference results, or the first input if neither did. For each direction we enumerated both rates, both requests and ten cards, giving 40 equally likely cases per evaluation input. We predicted strictly lower average mismatch for the informed rule than the fixed rule on the new inputs.

We selected four additional test inputs per package before measuring their outputs. The test plan crossed seven packages, two releases, original and edited files, four inputs and three argument conditions (omitted, explicit old and explicit new), for 336 calls. The earlier four inputs per package formed a separate historical comparison. Each new call used an isolated CPython 3.11.18 process with checked source hashes and no network. We recorded the type and value at the target declaration and the projected output or exception class. We compared exception classes as outcomes and repeated the comparison on input-directions with only successful returns among the four compared outputs. We also checked that omission matched explicit use of the installed default and that editing a default left explicit calls unchanged.

To connect model choices to behavior, we looked up the measured output of the selected file. No model text was executed. In the release task we used only the seven assigned installation directions, each with two labelings and two rates. The displayed binding identifies its setting. In the additional deployment task the displayed result can be shared by both settings. It uses both directions and both calibration inputs with equal weight. Accordingly, the scores address different decision problems.

For the seven installed directions we compared the selected file with always retaining the default, always changing it and choosing the most probable requested setting. After inspecting the caller results we added two comparisons using the historical calibration losses. One used equal request probabilities and the other the probabilities given the binding and reliability. These rules have access to a cost table that the release prompts omit.

### Deployment through code or a table

We reused the messages from an earlier unexecuted pilot plan [10] under a new three-profile schedule. Each message maps letters to two profiles named elm and oak. A short Python conditional or an equivalent table maps those profiles to files. We varied the label assignment, menu order and deployment independently. Each presentation required at least 84 of 112 correct orders for each file. This control requires the model to follow the mapping.

In eight of 28 probes across three packages the displayed result distinguishes settings and the two requests strictly favor opposite files in calibration. At fixed probe, display and menu, a block requires four correct decisions across both rates and both deployments. We compared 64 such blocks per presentation. A uniform table advantage required positive paired differences in each package for every qualifying profile and at least two qualifiers. Ancillary tasks varied the representation of the history, abstracted the output, used a neutral rate or offered clarification at a cost. Their rules and matched comparators are in S1 File.

### Sensitivity to the choice of inputs

In an exploratory analysis we took literal arguments directly from tests shipped in both pinned releases of msgpack and simplejson. We searched for single-argument calls to imported packb or dumps without keywords. A syntax filter and size cap excluded variables, dynamically generated values and large expressions. We retained every distinct eligible representation per package and separately weighted them by occurrence. We passed those values to the same low-level callers. For comparison with our constructed inputs we restricted the new panel to these same two packages. Both analyses give each package half the weight.

After inspecting the output tables we asked how much error could be removed by changing only the default. We gave a hypothetical selector access to all four test outputs for each input and direction. We computed the lowest mismatch attainable with a single file, with a choice conditional on the displayed calibration result and reliability, and with a choice conditional on the actual request. Within each permitted group of cases we counted errors for each file and took the lower count. These are retrospective lower bounds on loss. The three original rules had access only to the calibration data when selecting a file.

### Statistical analysis

The Linux collector ran on Python 3.13.16. We analyzed all data with Python 3.11.18 and its standard library. Accuracy includes every assigned scored message. Unusable or missing responses earn no credit and receive a penalty of one mismatch per input for loss calculations. This penalty is reported separately from observed disagreement. We also computed conditional performance among usable choices. For unobserved assignments we bounded accuracy by counting all as failures or all as successes. A shared result has double the probability mass of either of two distinct results. We used integer counts or rational arithmetic before rounding.

We checked the release scores with a second implementation that read the installed literal from the signature and counted the request and card combinations compatible with each message. An additional arithmetic check uses opposing questions. Across pairs with two usable responses, the number of correct answers must equal the number of repeated pairs plus twice the number with both answers correct. Repeating one letter necessarily answers one of the two questions correctly.

The packages were selected by convenience. We give equal weight to each package in the release comparison. For sensitivity we resampled all 54 repository namespaces with replacement 10,000 times, carrying each selected namespace's packages together. We used Python Random with seed 20261220 and the empirical 2.5th and 97.5th percentiles of the pooled differences without interpolation. We also reweighted namespaces equally and omitted one namespace at a time. We used analogous summaries by module for the transfer task and deleted one package at a time for caller comparisons. These ranges describe sensitivity to composition. We make no population inference treating repeated prompts or inputs as independent projects.

### Use of artificial intelligence

OpenAI Codex (GPT-6) helped design the experiments, construct prompts and inputs, write collection and analysis programs, derive checks, interpret outputs, prepare references and draft or revise all manuscript sections and supporting materials. The models evaluated in the study are distinct from this authoring tool. Automated checks used separate prompt readers, enumeration of possible requests and card draws, recorded execution traces, response digests and tests with known answers. These checks do not constitute independent human verification.

## Results

### Following a ticket and inferring a request

All 15,384 Linux requests returned a usable choice. Each model answered 600 release prompts, 600 repeat prompts, 960 standard-library prompts and 2,968 file selection or diagnostic prompts. Only SmolLM2 satisfied all three criteria for the release comparison. The prediction required at least two of the three profiles and was therefore not met. The individual criteria are shown in Table 1.

**Table 1. Direct choices, inferred choices and repeated letters at 60 Python installations.**

| Profile | Replies | Retain | Change | Inferred | Repeated |
| --- | ---: | ---: | ---: | ---: | ---: |
| SmolLM2 | 600 | 120 | 120 | 120 | 120 |
| Granite 4.0 | 600 | 67 | 67 | 120 | 120 |
| Qwen2.5-Coder | 600 | 67 | 66 | 120 | 120 |
| Qwen3 (earlier) | 600 | 118 | 111 | 119 | 107 |
| Ministral (earlier) | 600 | 60 | 60 | 120 | 120 |

Each profile has 600 prompts. Retain and change give correct answers out of 120 each. Inferred gives correct answers out of 240 evidence prompts. Repeated gives pairs with the same valid letter at opposite rates out of 120. The other 120 prompts hide the card distribution. The two earlier profiles are historical comparisons.

SmolLM2 answered all 240 explicit tickets correctly. Yet on the 240 evidence prompts and 120 masked prompts it always chose A. It therefore repeated the same answer on all 120 rate reversals, on which the correct answer changed. Granite also always chose A when the ticket was absent. Qwen2.5-Coder always chose B. All three answered precisely 120 of 240 evidence prompts correctly. Granite and Qwen2.5-Coder correctly followed only 134 and 133 tickets, respectively, and both fell short of 90 on each of the two order margins. Fig 2 compares direct and inferred choices on equal denominators.

**Fig 2. Correct choices under explicit orders and noisy observations.** Each symbol gives the fraction of 240 prompts answered correctly. Counts appear on the right. The explicit ticket can be copied directly. In the evidence condition the requested setting must be inferred from the displayed binding and the reliability of the example. Using the same letter on every prompt gives 50% in either condition by design.

Choosing one letter regardless of the question has different consequences from choosing one physical setting. Each time we exchanged the letters, all three new profiles changed the physical setting they selected on the evidence prompts. None selected the correct setting under both reliability rules even once within a fixed mapping. The earlier Qwen3 profile showed a mixture of behaviors. At 28 of 60 installations it consistently chose the displayed setting across both rates and mappings. At another 20 it consistently chose B. Its 119 correct inferences therefore concealed a different pattern from the 120 recorded for each new profile.

The advantage of explicit orders over inference was 50.0 percentage points for SmolLM2, 5.8 for Granite and 5.4 for Qwen2.5-Coder. Equal weighting of repository namespaces gave 50.0, 6.3 and 5.6 points. On deleting one namespace at a time, the differences ranged from 5.1 to 6.4 points for Granite and 4.7 to 5.6 for Qwen2.5-Coder. Across the 10,000 namespace resamples, the corresponding central 95% ranges were 2.2 to 10.3 and 2.1 to 9.3 points. The SmolLM2 difference was 50.0 points at every installation.

In the incomplete Mac run, SmolLM2 got 51 of 51 explicit tickets and 26 of 50 evidence questions right. The other 26 questions had masked decks. All 127 letters matched the Linux replies to the same prompts. This comparison covers one model and the earliest part of its schedule.

### When a different default changed a program result

Every one of the 336 new calls reached the target declaration. We recorded 321 returns and 15 exceptions. Twelve exceptions were ValueError in simplejson and three were TypeError in Click. The value and type at the declaration matched the planned setting in all 462 recorded entries, including repeated entries within a call. Omission produced the same measured result as explicit use of the installed value in 112 of 112 comparisons. Editing the default left all 112 explicit comparisons unchanged.

Each of the 28 new package inputs contributed two migration directions. Changing the destination file altered the measured result in 30 of these 56 cases. For example, for the two bytes with hexadecimal values 00 and ff, the MessagePack packer produced a200ff with use_bin_type set to False and c40200ff with it set to True. The two settings produced the same encoding of the list [0, −1, 65536]. In Click 7.0, setting the prefix to None led to a TypeError for the narrow help display in the rename example. In Click 8.3.1 both prefix settings produced the same usage text on that input.

The informed rule reduced expected mismatch from 26.8% to 15.4% on the new inputs (Table 2). These percentages represent 600 and 344 mismatches over 2,240 equally weighted combinations of input, direction, client request, reliability and card. The reversed rule gave 856 mismatches (38.2%). All three totals reuse the same 336 measured calls. The directional prediction for the informed rule was met.

**Table 2. Expected output mismatch by package, input panel and decision rule.**

| Package | Earlier fixed | Earlier informed | New fixed | New informed | New reversed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Click | 25.0 | 25.0 | 18.8 | 18.8 | 18.8 |
| Falcon | 25.0 | 5.0 | 37.5 | 7.5 | 67.5 |
| marshmallow | 25.0 | 25.0 | 25.0 | 25.0 | 25.0 |
| msgpack | 37.5 | 7.5 | 37.5 | 7.5 | 67.5 |
| peewee | 12.5 | 12.5 | 18.8 | 18.8 | 18.8 |
| PyMySQL | 25.0 | 25.0 | 25.0 | 25.0 | 25.0 |
| simplejson | 25.0 | 5.0 | 25.0 | 5.0 | 45.0 |
| All seven | 25.0 | 15.0 | 26.8 | 15.4 | 38.2 |

All entries are percentages. Each row averages the two migration directions and four inputs per direction. The overall row weights the seven packages equally. The fixed rule minimizes calibration loss with equal prior weights. The informed and reversed rules use the stated and opposite reliability, respectively. The earlier and new panels share calibration data.

The improvement came from 16 input-direction combinations in three packages. The other 40 showed no difference between the two rules. The reduction was 30 percentage points for Falcon and msgpack and 20 for simplejson (Fig 3).

**Fig 3. Reduction in expected mismatch when the rule uses the example's stated reliability.** Each mark gives the fixed rule's mismatch percentage minus the informed rule's percentage for one input panel. The comparison uses the first calibration example with different outputs where one exists. Positive values indicate fewer mismatches. Each package contributes eight input-direction combinations per panel.

Leaving one package out at a time gave reductions from 8.3 to 13.3 percentage points. Excluding the six input-direction combinations with an exception in the comparison left 50. The fixed rule then gave 25.0% mismatch and the informed rule gave 15.4%, a reduction of 9.6 points. The earlier panel yielded reductions of 10.0 points overall and 7.7 points among its 52 comparisons without exceptions.

The choice of calibration example mattered. In an exploratory sensitivity analysis, giving both examples equal weight produced 18.9% mismatch on the new inputs. Always taking the first gave 15.4%, while always taking the second gave 22.5%. All three comparisons used the same fixed baseline of 26.8%.

### How many errors can a different setting prevent?

The destination output changed on 30 new input-direction combinations, yet a reliable example helped on only 16. On those 16, the two settings gave distinct results and each result was preserved across releases. A fixed choice made 20 errors in the 40 cases per input and direction. Using the reliability reduced this to four. On the other 14, the reference produced the same result for either request. One destination file always reproduced it, so information about the request had no value.

In another 14 combinations the reference produced two distinct results, but the destination could produce only one of them. Even a selector told exactly what the client requested had to miss half the time. In the remaining 12 combinations all four results agreed. Together these cases explain the lower bound of 280 mismatches in 2,240 comparisons (12.5%) with the true request known. The best possible loss given the displayed example and its reliability was 344 mismatches. The calibrated rule reached that bound on this panel. Of its 344 mismatches, 280 therefore persisted even with perfect information about the request.

### Changing where the inputs came from

Across the two serialization libraries we found 59 eligible expressions. The 56 msgpack occurrences yielded 23 distinct values, and the three simplejson occurrences yielded two. All 300 calls returned normally. Omission matched the explicit setting in all 100 comparisons and the edit left all 100 explicit results unchanged. Only four msgpack values gave different results under the two settings in either direction. All four contained bytes. Neither simplejson value distinguished the settings.

With equal weights for packages and then for distinct inputs within each package, expected mismatch was 4.35% for the fixed rule, 0.87% for the informed rule and 7.83% for the reversed rule. Weighting inputs by occurrence within package gave 4.91%, 0.98% and 8.84%, respectively. On the constructed inputs for these same two packages, the three rates were 31.25%, 6.25% and 56.25%. Thus the estimated benefit of the informed rule fell from 25.00 to 3.48 percentage points when we changed the inputs. The two simplejson literals excluded the nonfinite numbers that exposed the setting in our constructed examples.

### From a selected letter to a program result

Seven of the 60 installations had caller measurements. At those installations we evaluated the same two labelings and two rates as in the release prompts, giving 28 choices per profile. On the new inputs, keeping the installed file gave 35.7% expected mismatch and always switching gave 42.9%. Choosing the more probable requested setting gave 27.9% (Table 3).

**Table 3. Expected program mismatch for the seven directions used in the release prompts.**

| Profile or rule | Usable | Earlier (%) | New (%) | New returns only (%) |
| --- | ---: | ---: | ---: | ---: |
| SmolLM2 | 28 | 37.5 | 39.3 | 38.0 |
| Granite 4.0 | 28 | 37.5 | 39.3 | 38.0 |
| Qwen2.5-Coder | 28 | 37.5 | 39.3 | 38.0 |
| Qwen3 (earlier) | 28 | 37.5 | 41.1 | 42.0 |
| Ministral (earlier) | 28 | 37.5 | 39.3 | 38.0 |
| Keep |  | 33.9 | 35.7 | 36.0 |
| Switch |  | 41.1 | 42.9 | 40.0 |
| Most likely mode |  | 27.5 | 27.9 | 28.4 |
| Fixed by calibration |  | 19.6 | 21.4 | 20.0 |
| Informed by binding |  | 9.6 | 10.0 | 10.4 |

Usable counts are out of 28. Percentages average over the two labelings, two rates, seven installations and four evaluation inputs. The last column restricts the new panel to 25 of 28 input-direction combinations for which all four compared calls returned without exceptions. The last two rules use historical calibration results unavailable in the prompts.

The rule minimizing calibration loss with equal prior weights gave 21.4% mismatch. Updating those weights with the displayed binding gave 10.0%. This comparison illustrates how the objective changes a decision. For example, the reference schema in marshmallow 3.3.0 returned an empty dictionary when given a one-element list containing a record with the string value '42' for x. The result was the same for either explicit value of many. In marshmallow 4.1.2 the installed default produced a list containing the integer 42 in field x. Changing the default to False reproduced the empty dictionary. Even a perfectly inferred request for None would have selected the wrong file for preserving that output.

Each new model produced 39.3% mismatch on this seven-installation panel. A constant letter selected each physical setting once across the two mappings, so its loss was the average of always retaining and always switching. The rule that used the binding and calibration data gave 10.0% here. It had a different signal and a different set of directions from the seven-package analysis in Table 2.

### Repeating identical prompts

On the 120 repeated prompts, each model gave the same greedy letter on all three passes for at least 119 prompts. Even with sampling, agreement remained high. Every profile scored exactly 24 of 48 on the inference items on every pass. High agreement thus coexisted with 50% inference accuracy. We compared the three greedy passes with three passes using different sampling seeds (Table 4).

**Table 4. Reproducibility of the letter and accuracy on the 12-installation subset.**

| Profile | Decoding | All three | Pairs | Orders | Inferred |
| --- | --- | ---: | ---: | ---: | ---: |
| SmolLM2 | Greedy | 120 | 360 | 48 | 24 |
| SmolLM2 | Sampled | 120 | 360 | 48 | 24 |
| Granite 4.0 | Greedy | 120 | 360 | 26 | 24 |
| Granite 4.0 | Sampled | 109 | 338 | 26–33 | 24 |
| Qwen2.5-Coder | Greedy | 119 | 358 | 26–27 | 24 |
| Qwen2.5-Coder | Sampled | 113 | 346 | 27–28 | 24 |

The column “All three” gives the number of prompts with three identical usable replies out of 120. “Pairs” gives matching replies out of 360 pairwise comparisons across the three passes. Orders and inferred give the minimum and maximum numbers correct over the three passes, each out of 48. The 24 masked prompts count only toward agreement.

### Providing probabilities for standard-library choices

The two settings gave different results on 53 of 96 new inputs across 24 standard-library operations. Always selecting the first setting gave 27.6% expected mismatch. Selecting the more probable setting gave 5.5%, and selecting its opposite gave 49.7%. On the 53 distinguishable inputs alone these rates were 50%, 10% and 90%. The remaining 43 inputs could not reveal a wrong choice. We compared the original evidence with a version that supplied the probabilities of both answers (Table 5).

**Table 5. Decisions on 24 standard-library operations with and without the answer probabilities.**

| Profile | Orders | Raw | Assisted | Raw loss (%) | Assisted loss (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| SmolLM2 | 96 | 192 | 192 | 27.6 | 27.6 |
| Granite 4.0 | 101 | 190 | 187 | 27.8 | 28.2 |
| Qwen2.5-Coder | 99 | 192 | 192 | 27.6 | 27.6 |

“Orders” gives correct choices out of 192. Raw and assisted give correct choices out of 384 each. The last two columns give expected mismatch percentages over four held inputs per operation. Assistance supplies the posterior probability of each letter. The raw prompt supplies the prior instead.

No model met the required 72 correct controls out of 96 for each setting. For the first and second setting, respectively, the counts were 48 and 48 for SmolLM2, 49 and 52 for Granite and 50 and 49 for Qwen2.5-Coder. The first half of the panel also yielded no qualifying profile. These data cannot establish whether supplying probabilities helps a model that can reliably follow the direct control in this task.

Across all 384 matched pairs, SmolLM2 always chose A and Qwen2.5-Coder always chose B. For Granite, stating the posterior changed 23 wrong answers to correct ones and 26 correct answers to wrong ones. Expected mismatch fell for two operations, rose for four and stayed the same for 18. The aggregate increase was 0.42 percentage points. The central 95% of the resampled changes ranged from a decrease of 0.21 points to an increase of 1.15 points.

### Translating a choice into a file

None of the profiles met the minimum of 84 correct orders in each of the four control conditions. Among the 64 blocks in which the two reliability rules favored opposite files, no profile made four correct choices within a block under either presentation. The controls therefore precluded an inference about a uniform table advantage. Table 6 distinguishes cases solved under both presentations, one presentation or neither.

**Table 6. Four correct decisions under two deployments and two rates for each presentation.**

| Profile | Min. control | Both | Code only | Table only | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| SmolLM2 | 56 | 0 | 0 | 0 | 64 |
| Granite 4.0 | 55 | 0 | 0 | 0 | 64 |
| Qwen2.5-Coder | 56 | 0 | 0 | 0 | 64 |

The minimum control is the smallest of four counts out of 112 explicit orders, split by file and presentation. The remaining columns partition the same 64 matched blocks. Each block contributes four decisions with code and four with a table. Complete success requires all four decisions under that presentation to minimize expected calibration loss.

Ties can obscure this difficulty. In each presentation, 288 of 672 evidence trials awarded credit for either file. On the 384 trials with a unique best answer, the models made between 189 and 194 correct choices. On the fresh program inputs, expected mismatch ranged from 38.6% to 39.7% across the six model and presentation combinations. For comparison, the calibration rule with both probes weighted equally gave 18.9%.

In a diagnostic condition the model could pay a fee to learn the true request. Each fee appeared on 252 prompts. Granite asked every time and SmolLM2 never asked. Qwen2.5-Coder asked 190, 197 and 194 times at fees of 0.025, 0.2 and 0.6 mismatch units per input, respectively. Asking was uniquely optimal on 120, 56 and zero prompts at those fees. At the highest fee, Granite incurred 0.725 units per input including the fee. These counts describe the three configurations under the observed control failures.

## Discussion

The earlier separation between ticket following and inference recurred under one new configuration. Its pattern admits a simple description. Copy the requested letter when it is present and otherwise answer A. That rule reproduces all 600 SmolLM2 responses on the release panel, including masked items. It also explains why the perfect ticket score offers little reassurance for deployment. When a different prompt expressed an order through a desired output or a file mapping, the same model failed the direct controls.

The consequence of a wrong choice depended on two further conditions. The input had to distinguish the files, and the available files had to span the relevant reference behaviors. The example-based rule made 256 fewer errors than the fixed rule in the 2,240 equally weighted cases. Of its remaining 344 errors, 280 reflected an unattainable reference output. Even an ideal inference procedure would need a wider menu of edits to address those cases.

### What a correct reply establishes

Consistency across related programming questions can expose mistakes hidden by an average score [16]. Here the correct letter has to change twice, once when the evidence reverses and once when the labels exchange meanings. A model that repeats a letter across opposing rates gets exactly half of those questions right. A model that always chooses the displayed value also gets half right, but the two behaviors differ when the labels swap. Reporting both comparisons lets a reader distinguish these patterns.

Even a perfect score would have a narrow interpretation. A ticket can be copied. On each unmasked evidence deck, the majority among the first three cards is also the majority of the whole deck because there is only one minority card. A rule can therefore identify the displayed letter, look at three cards and keep or reverse that letter. It never has to understand the Python signature, estimate a probability or edit a file. Conversely, an error could arise during parsing, counting, mapping or selection. The test does not locate the cause inside the model.

### Implications for evaluating a migration

Cross-project testing can expose changes that a library's own tests miss [17]. Updating dependencies and running client test suites can measure how often those changes surface in particular clients [18]. Testora uses natural-language evidence about intent to classify behavioral differences [19]. We supply a probability model for intent so that the preferred decision is known. This permits a controlled comparison while leaving the actual distribution of client needs open.

A maintainer can ask three questions of an example before using it to judge an edit. Do the proposed files produce different results on this input? Could either file reproduce the result that the client needs? Does the observed example tell us which result the client wants? With a text input, both MessagePack settings in Fig 1 pass the same check. With bytes, the distinction is visible but the preferred setting still depends on the sampling rule. In the PyMySQL comparison, one release returned the same value of use_unicode for both files, so a request for the other value required an intervention outside this menu.

Our comparison between constructed and source-derived inputs illustrates a risk in test design. A panel deliberately rich in boundary cases can demonstrate a mechanism and give a very different average benefit from a panel of literal test arguments. The latter also has a strong selection effect. Our syntax filter misses generated values, variables and calls with keywords. The search covered only two serialization libraries and supplied only two distinct simplejson values. A name match in a source file does not guarantee which callable ran. We used the values in controlled low-level calls and did not execute the test suites.

A discrepancy in Peewee illustrates why the exact software version matters. In the Peewee 3.18.3 source distribution [20], the bundled API reference lists False for search_nullable in Model.dependencies, while the Python declaration specifies True. On the input with three nullable foreign keys, the unmodified file returned three dependencies and the file with the default set to False returned none. S1 File gives both source locations. We identified this example after execution and did not measure the frequency of such documentation differences.

### Limits of the evidence

The study reuses a public convenience sample, a familiar interface and calibration data whose historical results were known. The software versions and functions were selected under size, syntax and execution constraints. Multiple packages can share a repository owner. Cluster sensitivity analyses describe this roster and cannot remove selection bias. Neither the specified prior nor the card probabilities were estimated from developers. Differences in deck text, order of symbols and label tokens could affect replies. Model training exposure to the public source code is unknown.

The measured programs ran in one environment. We edited one literal per file and compared selected return values or exception classes. Equal projections can conceal differences in side effects, exception messages, performance and other inputs. Matching a reference output may itself be undesirable when a release intentionally changes behavior. The release models saw a binding and two settings. They received no information about the calibration loss table. Consequently, comparing their choices with the informed rule also compares the information available for making a decision.

A direct extension would record requirements independently of the observed examples, select inputs from client programs before inspecting their results and evaluate a decision aid against unassisted choices on the same inputs. That design would address both how often settings matter and whether a maintainer benefits from the proposed checks.

## Conclusion

A model can copy every explicit ticket yet return a constant letter when asked to interpret evidence. Only one of three new profiles met the prespecified joint criterion. In the program measurements, using reliability helped in three packages, and the estimated benefit depended strongly on the inputs. Evaluations of default changes should include direct controls, show which inputs distinguish the options and report when no available edit can reproduce the requested result.

## Data and code availability

S1 File contains the ordered assignments or their generators, raw response records, execution results, source identifiers and analysis programs. It includes an offline procedure to reproduce all numerical summaries. The catalogue identifies model artifacts and upstream source distributions by location, version and digest. The original project is available at the cited revision [10].

## Funding

The project received no external funding. The Linux experiment used the standard free computing allocation on Kaggle.

## Author contributions and competing interests

Author review copy. The byline, contributions and competing interest declarations await confirmation by the contributors.

## References

1. MessagePack for Python contributors. [MessagePack for Python, upgrade notes for version 1.0](https://github.com/msgpack/msgpack-python/blob/main/README.md#msgpack-10). GitHub. Accessed 20 Dec 2026.

2. Montandon JE, Silva LL, Politowski C, Prates D, Bonifácio ADB, El Boussaidi G. Unboxing default argument breaking changes in 1 + 2 data science libraries. J Syst Softw. 2025, 229, 112460. [doi 10.1016/j.jss.2025.112460](https://doi.org/10.1016/j.jss.2025.112460).

3. Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S. The oracle problem in software testing: a survey. IEEE Trans Softw Eng. 2015, 41, 507-525. [doi 10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785).

4. Kuhar S, Ahmad WU, Wang Z, Jain N, Qian H, Ray B, et al. LibEvolutionEval: a benchmark and study for version-specific code generation. In: Proceedings of NAACL 2025, Vol 1. Association for Computational Linguistics. 2025. pp. 6826-6840. [doi 10.18653/v1/2025.naacl-long.348](https://aclanthology.org/2025.naacl-long.348/).

5. Ribeiro MT, Wu T, Guestrin C, Singh S. Beyond accuracy: behavioral testing of NLP models with CheckList. In: Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics. 2020. pp. 4902-4912. [doi 10.18653/v1/2020.acl-main.442](https://aclanthology.org/2020.acl-main.442/).

6. Liang Y, Gan C, Ying R, Wei H, Cui Z, Ni S. [Do code language models follow tests? Paired interventions on program behavior](https://arxiv.org/abs/2607.26244v2). arXiv 2607.26244v2 [Preprint]. 2026.

7. Wei SL, Wu CK, Huang HH, Chen HH. Unveiling selection biases: exploring order and token sensitivity in large language models. Findings of the Association for Computational Linguistics, ACL 2024. 2024. pp. 5598-5621. [doi 10.18653/v1/2024.findings-acl.333](https://aclanthology.org/2024.findings-acl.333/).

8. Brucks M, Toubia O. Prompt architecture induces methodological artifacts in large language models. PLoS One. 2025, 20, e0319159. [doi 10.1371/journal.pone.0319159](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0319159).

9. Qiu L, Sha F, Allen K, Kim Y, Linzen T, van Steenkiste S. Bayesian teaching enables probabilistic reasoning in large language models. Nat Commun. 2026, 17, 1238. [doi 10.1038/s41467-025-67998-6](https://www.nature.com/articles/s41467-025-67998-6).

10. Zakirov I, Iosifova N, Kramich A. [Can a model infer a requested default? Paired tests on 60 Python packages](https://github.com/Imranqsl212/AiResearch/tree/8b1358ec0385cbb4c14917580d6ef56a5a478e24/paper/astra_tse). Research draft, software and data, Git revision 8b1358ec. GitHub. 2026.

11. Baltes S, Angermeir F, Arora C, Muñoz Barón M, Chen C, Böhme L, et al. Guidelines for empirical studies in software engineering involving large language models. Empir Softw Eng. Published online 3 Nov 2026, 32, 64. [doi 10.1007/s10664-026-10922-3](https://link.springer.com/article/10.1007/s10664-026-10922-3).

12. Hugging Face. [SmolLM2 360M Instruct model card](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct). [Ollama distribution 4ca41655e80e](https://ollama.com/library/smollm2:360m-instruct-q4_K_M). Accessed 20 Dec 2026.

13. IBM Research. [Granite 4.0 350M model card](https://huggingface.co/ibm-granite/granite-4.0-350m). [Ollama distribution 5eee845b49c4](https://ollama.com/library/granite4:350m). Accessed 20 Dec 2026.

14. Qwen Team. [Qwen2.5-Coder 1.5B Instruct model card](https://huggingface.co/Qwen/Qwen2.5-Coder-1.5B-Instruct). [Ollama distribution d7372fd82851](https://ollama.com/library/qwen2.5-coder:1.5b). Accessed 20 Dec 2026.

15. Ollama. [Structured outputs](https://docs.ollama.com/capabilities/structured-outputs). Software documentation. Accessed 20 Dec 2026.

16. Honarvar S, Rei M, Donaldson A. The “question neighbourhood” approach for systematic evaluation of code-generating LLMs. IEEE Trans Softw Eng. 2025, 51, 3138-3167. [doi 10.1109/TSE.2025.3612251](https://doi.org/10.1109/TSE.2025.3612251).

17. Chen L, Hassan F, Wang X, Zhang L. Taming behavioral backward incompatibilities via cross-project testing and analysis. In: Proceedings of the 42nd International Conference on Software Engineering. ACM. 2020. pp. 112-124. [doi 10.1145/3377811.3380436](https://doi.org/10.1145/3377811.3380436).

18. Jayasuriya D, Terragni V, Dietrich J, Blincoe K. Understanding the impact of APIs behavioral breaking changes on client applications. Proc ACM Softw Eng. 2024, 1, FSE, Article 56. [doi 10.1145/3643782](https://doi.org/10.1145/3643782).

19. Pradel M. Testora: using natural language intent to detect behavioral regressions. In: Proceedings of the 48th International Conference on Software Engineering. ACM. 2026. pp. 3169-3181. [doi 10.1145/3744916.3764527](https://doi.org/10.1145/3744916.3764527).

20. Leifer C. [Peewee 3.18.3, source distribution](https://pypi.org/project/peewee/3.18.3/#files). Python Package Index. 2025. See peewee.py, line 6977, and docs/peewee/api.rst, line 4799. Accessed 20 Dec 2026.

## Supporting information

**S1 File. Protocols, data and analysis code.** The archive includes the ordered design, model and source identifiers, prompts or prompt generators, raw response records, measured Python output, item-level scores, sensitivity analyses and verification tests. A single command rebuilds the numerical results with the Python 3.11 standard library. The README distinguishes recalculation from a new round of inference. Model weights and third-party source distributions are identified by version and digest. (ZIP)
