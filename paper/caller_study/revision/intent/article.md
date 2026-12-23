# What a passing test can miss when language models choose Python defaults

**Short title.** Language models and Python defaults

**Author information.** Author review copy. The byline, affiliations and correspondence details await confirmation.

## Abstract

Two programs can pass the same test and disagree elsewhere. Does knowing how reliably an example reflects a request help a language model choose? In a preregistered experiment, three model profiles returned 6,228 responses, including controls. For each of 30 Python libraries, two files differed in one default. The example used the requested setting with probability 0.1 or 0.9. We varied labels, menu order and probability line order independently. We compared the selected files with explicit reference calls on eight withheld inputs per library, weighting libraries and profiles equally. Across the three profiles, expected disagreement was 34.17% with the rate hidden and 34.92% with the rate stated. Stating the rate increased disagreement by 0.75 percentage points (95% project resampling interval 0.19 to 1.31). One profile required a loader adjustment and missed a control threshold. Without it the planned comparison is incomplete. A rule choosing the more probable setting reduced disagreement to 9.33% with the rate stated. In 21 libraries both files passed a separate check despite differing elsewhere, partly by design. When both request probabilities were given, swapping their order changed the chosen file in 271 of 1,368 pairs. Both files passed the check in 191 switches. On six libraries, repeating the prompts reproduced 50 of 52 switches in the same direction. In an exploratory check, one TOML writer lost a carriage return in 3 of 236 strings from a separate test suite. Maintainers can test inputs that distinguish the alternatives and check what the caller receives.

**Keywords.** software testing, language models, default arguments, probabilistic inference, regression testing, Python

## Introduction

A service receives integers and byte strings. Its regression test serializes a list of integers and checks the resulting bytes. Two versions of its Python client pass. Yet the same two clients disagree on a byte string. With one default, the receiver recovers the original bytes. With the other, the receiver tries to decode them as text and raises an exception. The difference turns on one argument of the MessagePack packer [1]. How could an assistant choose between these clients, and what would a passing test tell us about that choice?

A recorded call answers a question about what ran. A change request asks what should run next. A maintainer may have supplied the call to illustrate a behavior worth preserving or to reproduce a fault. This distinction is one aspect of the test oracle problem [2]. Studies of default changes in scikit-learn, NumPy and pandas have traced which client calls rely on the old settings [3, 4]. Running client tests across dependency updates can identify behavioral changes that affect those clients [5]. Benchmarks for library evolution measure whether generated code works with a target version [6, 7]. Testora compares behavioral differences with intentions expressed in pull requests [8]. Work on dependency repair also uses executions to locate breaks that leave the public interface intact [9].

In Ambig-SWE, an agent can ask a user to clarify an incomplete issue before implementing a solution [10]. Here we fix the available evidence and give the model two ready-made files. We can then ask how much a decision costs when the model must choose without further dialogue. Table S7.1c relates these choices to earlier evaluation methods.

A small test suite may accept a patch that fails on additional inputs. This problem is documented in automated repair and code generation [11, 12]. We ask whether the format of a decision can determine which side of such a discrepancy a caller sees. For a fixed request, exchanging the menu entries should preserve the physical file chosen. Reversing the meaning of an informative example should change it. A model can succeed at one of those tasks while failing the other.

Behavioral tests, contrast sets and families of related code questions motivate measuring success across related prompts [13, 14, 15]. Prior work separates sensitivity to option order from preferences for answer tokens [16, 17, 18]. In experiments with GPT-4 and Llama 3.1, warning the models about randomized labels and order did not remove these biases [19]. In software maintenance the ambiguity can be greater. A prompt may move both the menu of edits and a second list giving their probabilities. We can keep one list in place while moving the other, and test whether the selected program still behaves the same. A further difficulty is that a probability statement can do part of the inference for the model [20, 21]. We therefore distinguish revealing how the example was chosen from supplying the probabilities of the requests themselves. We keep the response parser fixed across those conditions [22, 23].

An earlier study of Python releases suggested that a model could follow an explicit instruction yet repeat a choice when the evidence reversed [24]. We reanalyzed those decisions and related experiments to ask whether gains on individual prompts survived other presentations of the same problem. We then registered a single comparison on a new panel of 30 libraries [25]. Does revealing the reliability of a recorded example reduce expected disagreement with a requested implementation on inputs withheld from the model? The registration covers that comparison. The earlier analyses and a separate study of public test files provide context.

## Materials and methods

### Decision problem

Consider two clients that differ only in the default value of one argument. A request specifies one of the values, each with probability one half. A runner uses the requested setting with probability r and the other setting with probability 1 − r. Independently of the request, r is equally likely to be 0.1 or 0.9. The model sees a calibration input, the outputs of both settings on that input and the result of a recorded call. It chooses a file. We enumerate all possibilities under this sampling rule. No real user's intentions enter the calculation.

If the outputs distinguish the settings and the recorded result matches file 0, the conditional probability that the request was for file 0 is r. If it matches file 1, the probability is 1 − r. With indistinguishable outputs both requests remain equally likely. Hiding r also leaves both requests equally likely. Fig 1 shows how this decision differs from checking a file after selection.

**Fig 1. Exchanging two probability lines changed the selected file and the text a caller recovered.** This illustrative pair was selected after inspecting the Olmo 3 results. The setting assigned to each letter, the menu and the recorded output remain fixed. The two probabilities describe the requests, independent of the model. Both choices pass the check. The withheld string distinguishes the choices after reading the file back. Python escape sequences identify the line endings. S8 File includes the exact messages and output bytes. OpenAI Codex (GPT-6) wrote the plotting code, which verifies the choices and parsed strings against the saved records.

### Registered panel and execution

We registered the hypothesis, roster, prompt design, scoring, exclusions and stopping rule with OSF on 22 December 2026 at 14:24:45 UTC [25]. The first attempt to measure a client began at 14:25:30 UTC, after submission and before we verified public approval. We had already examined public code, package metadata and earlier results on other projects. The registration contains checksums of the ordered input panel, the client and prompt generators, and the package and model manifests.

We chose 30 small Python distributions with configurable behavior, different repository owners and no target in our earlier sampling frames. Two support dependencies had appeared in those frames. We selected the projects for feasibility. We have no information about their inclusion in model training. This pilot fixes the number of projects at 30. Under an illustrative independent-project calculation, standard deviations of 10, 20 or 30 percentage points across paired contrasts would give approximate 95% half-widths of 3.7, 7.5 or 11.2 points. These scenarios illustrate the precision available with this panel. They are not an empirical power calculation.

For each project we constructed two clients and a reference function requiring an explicit argument. All use the same pinned implementation. We fixed one calibration input, one separate check and eight withheld inputs. Some deliberately exercise behavior common to both settings. The model receives neither the check nor the withheld inputs. We measured both candidates and both explicit references on all ten inputs, then repeated the measurements in reverse order in a new process. We compared typed outputs or specified exception classes. A mismatch between a candidate and its own explicit reference, or a failure to reproduce a measurement, would prevent a complete analysis. We never executed model output.

Three first attempts failed before returning a complete record. The execution harness supplied the operating system name to a platform query blocked by isolation, allowed a string subclass from the font renderer, and made packaged dictionary data available as files. The registered inputs, settings, client sources and model prompts stayed fixed. We repeated the affected client checks before measuring model choices. S7 File documents the changes and their timing.

### Presentation and control tasks

A profile comprises a model, its quantization and template, the runner, decoding settings and response format. We specified Olmo 3 7B Instruct, Rnj-1 8B and Gemma 4 E4B [26, 27, 28]. These models come from three teams. Essential AI describes training Rnj-1 from scratch with an architecture similar to Gemma 3 and global attention throughout [27]. We treat the profiles as fixed, with no assumption of independent architectures. We used single-turn prompts, Ollama 0.35.0, a 4,096-token context, temperature zero, seed 20261222 and at most 24 generated tokens. The response schema allowed the JSON strings A and B in that order [29]. We decoded one JSON string and stripped surrounding whitespace from its value. The model had no tools, feedback or separate reasoning mode in the primary comparison.

Rnj-1 failed during initialization in the default loader, before any study prompt reached that profile. Its model file specifies a positive window size and disables windowing in every layer. We set the window size to zero at load time after checking the manifest and the layer mask. The weights, template, prompts and decoding options stayed fixed. We recorded this compatibility decision locally before inspecting the new model responses. It was outside the registration. S7 File describes the change, and we also report bounds treating this profile as unavailable.

The hidden condition states both possible reliabilities. The stated condition also identifies the actual rate. The posterior condition adds two lines giving the probabilities of the possible requests. We crossed the physical file assigned to A with the letter printed first in the menu. For the posterior condition we independently crossed the file described first in the probability lines. Each layout occurred once per applicable observation and displayed rate. We reused a single hidden answer across the two underlying rates. We held the order of the calibration table fixed. Changing the letter assignment alone changes the order of physical settings in the menu. Changing both assignment and letter order exchanges labels while keeping physical order fixed.

Two controls asked for a letter directly or named the setting to select. For an interpretation in terms of request inference we required 90 correct answers out of 120 for each letter in each control and for each setting index in the named control. The threshold applied separately to six margins per profile. Every profile remained in the primary comparison. For profiles below any threshold we interpret the results only as behavior of the tested interface.

### Loss, false passes and simple rules

For request t and selected file a, D(t,a) is the fraction of withheld outputs that differ from the reference for t. Let p be the conditional probability of request 0 given the observation and the actual rate. Loss for a valid choice is p D(0,a) + (1 − p) D(1,a). We score a hidden answer at both possible rates and average the two losses. A malformed reply has unit loss and fails controls. A missing result is unknown. We also compute the contrast with invalid replies treated as unknown. For the lower bound we assign zero to missing hidden losses and one to missing stated losses. The upper bound reverses those assignments.

A false pass means the selected client matches the reference on the separate check and differs on at least one withheld input for the same request. We report its probability and the fraction of passes that are false, using the ratio of the two weighted probabilities. Separately, we count project–request pairs in which both candidates pass the check and differ on at least one withheld input. This property of the files requires no model responses.

We paired prompts that differed only in menu order or only in the order of the probability statements. For each valid pair we compared the selected files, their outputs and whether both passed the check. A switch between distinct files that both pass creates a missed error for one request and removes it for the other. To estimate each direction, we weighted requests by their conditional probabilities. Pair counts refer to prompts. Expected percentages give every library equal weight. We report the axes separately because the same answer appears in several comparisons.

Comparators always chose a fixed file, a fixed letter, the file reproducing the example or its opposite. A fifth rule used the more probable request given the information supplied. It needs only a comparison with 0.5 and a lookup in the calibration table. Rules used file 0 to break physical ties. For valid choices let d be the fraction of withheld inputs that distinguish the files. Because each file matches its own reference, every valid hidden decision has expected loss d/2. When the example distinguishes the files, the optimal stated decision has loss 0.1d. Otherwise disclosure cannot help a valid decision. We checked these identities by enumerating the underlying requests and runner events separately from the posterior calculation.

### Statistical analysis

Our sole registered contrast is hidden minus stated loss. We averaged equally over observations, underlying rates and layouts within project and profile, then across the three profiles within each project, then across the 30 projects. We express differences in percentage points. We resampled 30 whole projects with replacement 10,000 times using CPython 3.11, seed 20261222, and took ordered draws 250 and 9,750, counting from one. The resulting 95% interval describes sensitivity to project composition under exchangeability. The profiles are fixed. We also omitted each project in turn and resampled dependency groups as blocks, keeping member projects together with equal weight per project.

Directional support requires a complete schedule and a lower endpoint above zero. The practical benchmark requires a lower endpoint of at least five points, equivalent to one fewer expected disagreement per 20 calls under this workload. No other comparison can satisfy that criterion. The stopping rule specified completion, the free compute limit with one accelerator hour reserved, or 21:30 UTC on 22 December 2026, whichever occurred first. Operational failures could end collection earlier. A launched request without a terminal result could not be repeated.

We reserved four descriptive comparisons for after the main schedule. We removed the code while retaining the calibration table for all projects. For six prespecified projects we scheduled an exact repeat, a choice of Boolean values without letters and a separate Olmo 3 Think profile with a 768-token budget. The latter comparison changes both the model and its interface. S7 File gives the matched items and accounting rules. Controls, layout changes, false passes and alternative output definitions are also descriptive. After seeing the main estimates, we omitted each profile in turn, examined the profiles meeting all six control thresholds together and counted gains and losses across matched sets of presentations. In a further exploratory check we classified switches by which probability line supplied the choice and resampled projects and dependency groups to assess sensitivity to the library mix. We also measured the share of expected output disagreements that arose on choices passing the fixed check. We divided the joint probability of passing and disagreeing on a uniformly weighted withheld call by the probability of disagreement, after combining projects and profiles. These exploratory analyses and simulations for future project samples are in S7 File.

### Earlier decisions and the two meanings of four correct answers

The motivating contrast came from a retrospective reading of a Qwen3 4B experiment [24]. A screen of 240 Python distributions identified changes to default arguments between release snapshots. The first 60 eligible packages in normalized name order contributed one installation each, spanning 54 repository namespaces. Internal functions were eligible. The releases need not be adjacent.

In a subsequent collection, 15 fixed profiles received direct controls and choices based on recorded settings. We focus here on strong evidence (0.1 and 0.9) with the rate stated, with or without the two posterior probabilities. The observation was the value of a setting. Each profile received both observations, both rates, both assignments of settings to letters and both menu orders at all 60 installations. The result is 960 decisions per display. Probability rows followed the menu. We recovered choices by matching reconstructed requests to the stored records. The 5,760 records in the masked recount comprise both displays and two sets of 480 controls for each of two designated Qwen2.5 7B profiles. These records are a subset of the archive.

The original group of four fixed the observation and menu, then crossed reliability and letter assignment. It tests whether a profile follows a reversal in evidence under both assignments. Our exploratory group of four fixes the observation and reliability, then crosses assignment and menu. It asks whether the same decision succeeds in every presentation. Requiring all eight answers tests both properties. We computed gains and losses within the same group. For composition checks we resampled 54 repository namespaces with replacement, keeping all member sites and all models together and weighting sites equally. We used the same number of draws and percentile ranks as for the registered panel. Eight profiles carried a Qwen2.5 tag. To check whether that concentration dominated the result, we also averaged profiles within each of five groups defined by model name, weighted those groups equally and omitted each in turn from the original average. This weighting analysis was retrospective.

### From a changed answer to a changed output

A separate archived experiment independently varied which physical setting appeared first in the two posterior statements. We paired prompts differing only in that order. We linked the physical file each response selected to earlier executions for seven packages with usable traces. We used the assigned destination release at each site, comparing its installed default and a one-literal edit against explicit settings in the other release. This permits differences between versions even for the same setting. Each package supplied four inputs. We examined both the exact recorded output and, for serialization examples, what a receiver read. We chose the MessagePack illustration after inspecting these results. The decoder was the Python implementation in msgpack 1.1.2.

After seeing that example, we asked whether a check from a published client could distinguish the two encodings. We reconstructed the MessagePack round-trip assertion in Kombu 5.6.0 [30, 31]. It compares the decoded result of a fresh encoding with the decoded result of a stored message. We passed both explicit encoder settings through the released Kombu reader, first on the data in that assertion and then on all four archived inputs. Kombu itself specifies True. Changing the library default alone would leave that explicit call unchanged.

For the new clients we also repeated the analysis on inputs with ordinary returns, and examined five clients with a defined parser. We parsed the actual serialized outputs and compared the resulting values or HTML trees. A separate comparison ignored the order of mapping keys recursively. Finally we enumerated sets of one to seven checks drawn without replacement from the eight withheld inputs, counting the fraction of sets that missed every difference. These exploratory calculations do not change the registered check or outcome.

After inspecting the TOML result, we repeated the string round trip on external inputs. We extracted every string value in the expected outputs for valid documents from toml-test v2.2.0 [32]. We gave each distinct string to the original two clients and read their output with Python’s tomllib and tomlkit 0.13.3. We compared recovered characters with the original string. This separate requirement of exact preservation can differ from an explicit request for a particular setting.

### Expectations in public test files

We asked a separate question about evidence that real software projects make available. Can other tests in the same project predict the exact representation of a held-out JSON value? A Starlette packaging report describes tests that failed under one supported HTTPX version because their expected body included different spacing from the serialized request [33]. We also examined three assertions in a specific Starlette revision [34]. From the test source we extracted the preceding request literals and the expected representations before and after the edit. We compared those strings and the JSON values they encode. In a separate retrospective check we used the released HTTPX 0.27.2 and 0.28.0 packages to send the same two inputs to an in-process Python application over the Web Server Gateway Interface (WSGI). The application returned the body directly or inside a JSON object. We recorded the bytes received, the text recovered by the client and the value it decoded. We used our own receiver and ran no source from the repository samples.

A first public protocol targeted 14 repository releases [35]. We implemented the two encoding conventions used before and after the change to compact JSON requests in HTTPX [36, 37]. The compact convention omits separator spaces and emits Unicode directly. The older convention uses Python's default JSON encoding. We decoded literal expectations, retained content and key order, and predicted only the layout. For each distinct payload we removed all fixtures with that normalized content. A rule chose the convention with fewer errors on the remaining fixtures, favoring compact on ties. Projects needed at least two payload groups. We averaged differences in mismatch rates equally over eligible projects.

A second search targeted 120 repositories from web topics, 420 enriched for assertions, and 160 targeted by operation [38, 39, 40]. Its public timestamp followed the first 373 acquisition records. We preserved that interim analysis and fixed a continuation cutoff before examining further outcomes. We present the later ranks separately. The first 428 positions were processed locally. Collection resumed at rank 429 in a private CPU notebook on Kaggle, retaining the original order, limits and scan code. We parsed Python syntax with CPython 3.11.18 without executing repository code. We report exclusions, unavailable projects and worst-case bounds for unscanned projects. Sensitivity checks held out whole files and accounted for repeated inputs [41]. After examining the complete sample, we compared the holdouts on identical path–expectation pairs and resampled groups of projects linked by exact copies of assertion files. We also compared JSON encodings of literal requests in tests and reweighted archived standard-library decisions using literal inputs found in public code. None of these repositories supplied model responses for the registered panel.

After inspecting the repository results we checked the two encoding rules against both released HTTPX clients. We used the content of every eligible JSON expectation in the three frames, preserving key order. We separately tested all distinct literal JSON requests in the same files. Each client sent each input to an in-process echo application. We compared the received bytes with the predicted encodings and, where available, with the public expectation. We counted projects in which both clients met one expectation but only one met another with different content. This reconstructs the comparison at the receiver. It does not run the original application.

### Use of AI in the research process

OpenAI Codex (GPT-6) helped design the comparisons, select candidate libraries, prepare the protocol, search the literature and interpret the results. It generated much of the code for the new clients, prompts, execution service, scoring, statistical checks, figures and supporting files. It also drafted and revised the manuscript. A supplied revision memo and analysis script motivated the exploratory presentation groups. The assistants evaluated in the study supplied file selections. Deterministic routines scored these selections against measured reference calls.

The automated checks matched saved requests to reconstructed prompts, repeated client executions in reverse order, compared two calculations of expected loss and checked interval endpoints with integer arithmetic. The figure scripts read measured or derived values. Checks written with the same assistant can share mistakes. The historical recount concerns numerical agreement. We collected no developer ratings and used no human evaluation as evidence for the primary hypothesis. This author copy awaits the authors’ account of their own review of the generated materials.

## Results

### The separate check missed some differences by design

Both execution orders completed for all 30 projects. We recorded 2,400 calls across the two candidate files and the two explicit requests. Every candidate agreed with its own explicit reference on all ten inputs and every repeat reproduced the first observation. The candidates differed on 164 of 240 withheld inputs, ranging from one to eight per project. Three calibration outputs were ambiguous, in json5, w3lib and prettytable. The remaining 27 distinguished the settings. This produced 27 × 72 + 3 × 44 = 2,076 primary prompts per profile, including 480 controls, 228 hidden, 456 stated and 912 posterior prompts.

Both files passed the fixed check and differed on at least one withheld input in 21 of 30 projects, or 42 of 60 project–request combinations. This fraction depends on the chosen checks. Across the same projects, a single input drawn uniformly from the eight withheld inputs would miss all differences 31.67% of the time. Drawing two without replacement reduced this fraction to 10.36%. These calculations describe this set of inputs only.

### Revealing how an example was chosen

The mean expected disagreement increased from 34.17% with the rate hidden to 34.92% with the rate stated. The registered difference, hidden minus stated, was −0.75 percentage points (95% project resampling interval −1.31 to −0.19). We had predicted a reduction. Both endpoints favored hiding the rate.

These results include the documented change to the Rnj-1 loader. With default loaders alone we observed 4,152 responses. Allowing all unobserved Rnj-1 losses to vary freely gives bounds of −33.94 to 32.73 points. That analysis cannot decide the direction of the three-profile effect.

Differences between profiles are descriptive (Table 1). A constant file, a constant letter, the observed setting and its opposite all had the same mean risk under the balanced workload. The simple rule using the rate reduced that risk by 24.83 points. It chose the more probable request when the example distinguished the settings and file 0 otherwise.

**Table 1. Expected output mismatch and the limitations of a passing check.**

| Procedure | Hidden | Rate | Posterior | Pass | False pass | Of passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | 34.17 | 36.73 | 27.18 | 84.00 | 37.33 | 44.44 |
| Rnj-1 | 34.17 | 34.60 | 34.00 | 85.00 | 35.50 | 41.76 |
| Gemma 4 | 34.17 | 33.42 | 31.50 | 85.33 | 34.17 | 40.04 |
| Mean | 34.17 | 34.92 | 30.89 | 84.78 | 35.67 | 42.07 |
| Copy example | 34.17 | 34.17 | 34.17 | 85.00 | 35.00 | 41.18 |
| Rate rule | 34.17 | 9.33 | 9.33 | 93.00 | 7.00 | 7.53 |

All entries are percentages. The first three numerical columns give loss on withheld inputs. For the rate condition, Pass is the probability of passing the separate check, False pass is the joint probability of passing with one or more withheld mismatches, and Of passes divides the second by the first. Mean covers the three model profiles. Copy example chooses the observed setting or file 0 when ambiguous.

Of 30 libraries, 7 had fewer expected mismatches, 14 had more and 9 were tied (Fig 2). Omitting one library at a time gave signed differences from −0.86 to −0.63 points. Resampling the 25 dependency blocks gave a 95% interval of −1.24 to −0.19 points. Restricting the workload to ordinary returns gave a difference of −0.73 points. All 6,228 replies parsed successfully, so the invalid-response sensitivity gave the same estimate.

**Fig 2. Effect of disclosing the example reliability in each library.** Each entry gives hidden minus stated expected loss in percentage points. Positive differences indicate fewer mismatches after disclosure. The project mean weights all three profiles equally. Libraries appear in the fixed roster order. An asterisk marks an example compatible with either setting. OpenAI Codex (GPT-6) wrote the plotting code, which reads the project estimates and checks coverage of the roster.

### How much disagreement did a passing check conceal?

With the rate stated, the selected file passed the check in 84.78% of the weighted cases. Among those passes, 42.07% hid at least one mismatch with the requested behavior. For the simple rate rule the corresponding fraction was 7.53%. These probabilities refer to the constructed requests and checks.

The false pass measure counts a file once whether it disagrees on one input or all eight. Counting the affected calls instead, 23.06% of all weighted calls disagreed with the reference despite a passing check. They accounted for 66.03% of expected disagreements with the rate stated (95% project resampling interval 47.80 to 83.75%). This exploratory estimate depends on the checks we selected (S7 File).

### Direct instructions and changes of evidence

For each informative observation we paired the two opposite rates at the same assignment and menu. Choosing the same file twice gives exactly one more-probable choice. A reversal can give two or none. We also grouped the four layouts at a fixed observation and rate (Table 2).

**Table 2. Following direct instructions, responding to changed evidence and surviving four layouts.**

| Profile | Copy A / B | Name A / B | Name 0 / 1 | Same | Both | All four |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | 120 / 114 | 120 / 102 | 107 / 115 | 180 | 8 | 4 |
| Rnj-1 | 102 / 81 | 114 / 95 | 99 / 110 | 191 | 11 | 2 |
| Gemma 4 | 120 / 120 | 120 / 120 | 120 / 120 | 205 | 9 | 39 |

In each control cell the denominator for either count is 120. Name refers to a requested setting, grouped by target letter or physical setting. Same counts repeated files and Both counts correct reversals among 216 informative rate pairs. All four counts the 108 fixed observation–rate combinations for which every layout selected the more likely setting. These columns use the stated rate without posterior lines.

Olmo 3 and Gemma 4 met all six thresholds. We limit interpretation of the remaining selections to interface behavior.

Rnj-1 copied B in 81 of 120 trials, below the threshold of 90. The mean hidden-minus-stated difference for Olmo 3 and Gemma 4 together was −0.91 points (−1.51 to −0.34). Omitting Olmo 3 instead gave 0.16 points, and omitting Gemma 4 gave −1.50 points. These comparisons change the set of profiles and are exploratory.

### When changing a display changed a file

Swapping only the two posterior lines changed the selected file in 271 of 1,368 valid pairs. In 191 of those switches both files passed the check. These cases involved 21 libraries. Across 10,944 comparisons of withheld inputs, 1,467 selected outputs differed (Table 3).

**Table 3. Matched presentations in the new library panel.**

| Change | Pairs | Switches | Missed | Outputs | Added % | Resolved % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Menu with rate | 684 | 98 | 78 | 514 | 6.19 | 4.64 |
| Menu with posterior | 1,368 | 225 | 163 | 1,179 | 5.24 | 6.08 |
| Assignment only | 1,368 | 761 | 561 | 4,173 | 20.17 | 18.78 |
| Letters only | 1,368 | 725 | 533 | 3,997 | 19.20 | 17.81 |
| Probability rows | 1,368 | 271 | 191 | 1,467 | 6.83 | 6.44 |

Pairs have two valid replies. Missed counts switches where both files passed the check and their withheld outputs differed. Outputs counts different results among eight comparisons per pair. Added and Resolved give expected percentages of all pairs in which a missed error appeared or disappeared, averaging within projects, then equally across projects and profiles. We move from A first to B first, file 0 assigned to A to file 1 assigned to A, or file 0 described first to file 1 described first. Letters only also reverses the menu so the settings stay in physical order. The same responses enter multiple rows.

In 210 switches the model picked the setting in the first probability line in both presentations. In the remaining 61 it picked the second in both. This pattern was most pronounced for Olmo 3 (122 first and 3 second). These counts condition on a switch. They do not measure how often a model chose the first line overall.

Giving each project equal weight, the file changed in 20.49% of all paired presentations (95% project resampling interval 17.85 to 23.12%). In 13.26% of all pairs both files passed despite such a change (9.72 to 16.74%). Moving the probability for file 0 to the second line changed the expected frequency of false passes by 0.39 percentage points (−0.56 to 1.39). Added and resolved errors partly offset each other.

Adding the two posterior probabilities lowered mean mismatch from 34.92% to 30.89%, a difference of 4.02 points (3.19 to 4.86). This was a secondary comparison.

With the rate alone, the more probable choice was selected in all four layouts in 45 of 324 informative groups. Holding the number of layouts at four, the corresponding counts were 71 when the posterior for file 0 appeared first and 70 when file 1 appeared first. Only 39 groups succeeded under both orders. This last criterion requires eight correct choices. Relative to the original four, 7 groups met the stricter criterion after previously failing, and 13 previously successful groups failed it.

Among the two profiles meeting all control thresholds, swapping the probability lines changed the file in 168 of 912 pairs. Both files passed the check in 111 of those switches.

### When outputs mean different things to a receiver

Five document-producing clients contributed 40 withheld input pairs. The serialized outputs differed for 29. Only two pairs differed when read back using the chosen parsers. For hjson the difference disappeared when we ignored nested mapping order. For tomli-w 1.2.0 a string containing a carriage return followed by a line feed came back with the line feed alone under one setting. The other preserved both characters. The two files had passed the separate check on a short string. The writer documents this risk of multiline strings [42]. Preserving the exact sequence matters to a caller that requires that behavior. A consumer that normalizes line endings can accept both.

The Olmo 3 profile changed files in five of the 16 paired presentations of this TOML task when only the two probability lines exchanged places. Consider prompts 1686 and 1689 in Fig 1. The request for file A had probability 0.9 in both. Olmo 3 chose A in the first and B in the second. The files differed on six of the eight withheld inputs. The expected fraction of exact mismatches was therefore 0.1 × 6/8 = 7.5% for A and 0.9 × 6/8 = 67.5% for B. Only the line-ending example produced different parsed values. If the caller requested A, changing to B lost the carriage return despite the passing check. If the caller requested B, the same change corrected the choice. These are measured outputs under specified requests. We did not observe either request in a production system.

The external test suite yielded 237 distinct strings. We removed the empty string, the sole overlap with our constructed inputs. The two writers produced different documents for 25 of the remaining 236 strings. Both parsers recovered all 236 strings exactly with the default set to False. With True, each recovered 233 exactly and lost a carriage return in the other three. Across the three profiles, moving the probability for False to the second line changed the choice from False to True in nine of 48 pairs and from True to False in one (Table S7.11b). Thus the same presentation change could introduce or resolve a mismatch for a caller requiring exact preservation.

### How often did a switch recur?

On six prespecified libraries we presented the same prompts a second time. The selected file changed in 9 of 1,212 matched decisions, including controls.

On the same six libraries, exchanging the probability lines changed the file in 52 of 264 pairs in the original run and 51 in the repeat. With line order held fixed, repeating the identical prompt changed the file in 3 of 528 comparisons. Of the 52 original switches, 50 recurred in the same direction. Both files passed the check despite differing elsewhere in 32 original switches, of which 30 recurred in the same direction (Table S7.10b).

Removing the client code while retaining the calibration table changed 889 of 6,228 matched choices across the full panel. With the rate stated, expected loss averaged 34.92% in the matched original and 34.43% in this comparison.

The counts of switches after exchanging the probability lines were similar with code (271) and without it (251), but the affected prompts differed. Of the 271 original switches, 124 recurred in the same direction without code, 9 reversed direction and 138 disappeared. Another 118 occurred only without code. This exploratory comparison matched 1,368 pairs across formats (Table S7.10f).

We also compared the 462 inference items common to four runs on the six libraries. Relative to the original, the selected file changed 7 times on an identical repeat, 89 times without code and 151 times with a Boolean response. The Boolean task changed the action descriptions and the answer format together. We chose both cross-format comparisons after examining the first two profiles. The runs occurred at different times.

All 404 calls to Olmo 3 Think [43] finished, but 394 final answer fields were empty. The service reported a length limit for 374 of these and a stop code for the other 20. Nine of the ten usable answers were controls. Only one of 308 inference prompts yielded a file choice, with both probabilities shown. The maximum losses in the hidden and stated conditions therefore reflect the penalty for an unusable answer. We cannot compare the two Olmo profiles on the quality of their file choices (Table S7.10d).

### Earlier experiments separated following an instruction from following evidence

Qwen3 4B made 229/240 correct explicit choices and 119/240 correct inferences in the earlier study. It answered both opposing questions correctly in 109/120 explicit pairs and 6/120 inference pairs. In 107 inference pairs it repeated its answer. In seven it reversed in the wrong direction. It completed all four decisions at 50/60 installations with explicit requests and 0/60 with inferred requests. We selected this contrast after seeing the results.

A later attempt to reproduce a related pattern at these installations fell short of its target. Only one of three initial profiles met all behavioral criteria. The prediction required two. The wider archive contains 535,505 returned responses across multiple tasks. One supplementary format batch accounts for 9,415 unattempted requests. S1–S4 Files retain the original endpoints, failures and coverage. We linked 187,200 recorded choices to the request designs used for the following analyses. These are repeated observations on the same installations.

### Improved single choices did not translate into more correct sets of presentations

In the two designated 7B profiles, adding the request probabilities corrected 121 of 1,920 choices and spoiled none. All 121 gains occurred with A first. With B first, the profiles answered B in all 1,920 responses across the two displays. In Qwen2.5-Coder 7B accuracy rose from 493/960 to 574/960, and in Qwen2.5 7B it rose from 488/960 to 528/960. Only four and one of those gains, respectively, made both menu orders correct. The other 116 changed a pair with neither answer correct into a pair with one correct answer.

Each profile scored 0/240 on all four presentations both before and after the addition. Always selecting the observed setting completed 120/240 groups. A fixed physical setting did equally well. Both rules fail whenever the task requires a correct reversal across both rates. The rule using the stated reliability completed 240/240 groups and every reversal. Neither 7B profile reached 180/240 for each named literal. On the original grouping of four, one profile gained one group and the other gained none. The planned joint criterion failed. A separately returned recount agreed on 1,680 aggregate entries (S5 File). The files do not establish who produced it or whether the calculation was independent.

Across all 15 profiles, accuracy rose from 49.94% to 57.30% (Table 4). The number of problems correct in all four presentations fell by one. The net change conceals 118 newly successful groups and 119 that lost at least one correct answer.

**Table 4. The same archived replies scored under five definitions of success.**

| Unit | Groups | Rate | Posterior | Gained | Lost | Change in points |
|---|---:|---:|---:|---:|---:|---:|
| One choice | 14,400 | 7,191 | 8,251 | 1,457 | 397 | 7.36 (6.90 to 7.82) |
| Both menus | 7,200 | 3,162 | 3,538 | 632 | 256 | 5.22 (4.51 to 5.94) |
| Four displays | 3,600 | 289 | 288 | 118 | 119 | −0.03 (−0.89 to 0.86) |
| Reversal set | 3,600 | 2 | 172 | 172 | 2 | 4.72 (4.13 to 5.37) |
| All eight | 1,800 | 0 | 4 | 4 | 0 | 0.22 (0.05 to 0.47) |

The rate column uses the numerical reliability. The posterior column adds the two request probabilities. Every answer in a group must be correct. The last column reports percentage points with 95% namespace resampling intervals.

The totals for four correct answers were nearly identical. To see whether the same decisions succeeded each time, we compared each group before and after adding the probabilities (Fig 3).

**Fig 3. How many presentations of each decision were correct?** Each entry counts groups at the intersection of the number correct with the rate alone and the number correct after adding posterior probabilities. Each group holds the installation, observation, rate and model fixed across two letter assignments and two menu orders. The final column and final row separate gains from losses in complete groups. All 15 profiles are included. OpenAI Codex (GPT-6) wrote the plotting code, which checks the total number of groups and transitions into and out of complete success.

Giving each of the five model groups equal weight yielded a gain of 7.72 points for individual decisions and 0.25 points for complete presentations (95% namespace interval −0.81 to 1.35 for the latter). Dropping one group at a time left individual gains between 6.34 and 10.07 points. Changes for complete presentations ranged from −1.70 to 2.62 points (S7 File). The near-zero overall change thus obscures differences among the tested profiles.

Excluding the two designated 7B profiles, the other 13 gained 7.52 points in individual accuracy and lost 0.03 points in complete presentations. In a separate sensitivity check, just two profiles, the Qwen2.5 and Coder 14B variants, met a 75% screen on both original target indices for copying and naming a value. Their individual successes rose from 973 to 1,235 of 1,920. Their complete presentation groups fell from 167 to 123 of 480. This subset is small and selected on observed controls. It cannot establish the performance of a family of models.

### Moving just two probability statements changed a program's output

In the seven-package comparison, changing the order of the two probability statements switched the selected file in 188 of 1,680 matched pairs. Of these, 156 changed at least one of four outputs. Across 6,720 paired executions by lookup, 467 outputs changed (6.95%, 95% project resampling interval 4.18% to 9.36%). We enumerated all 823,543 ordered resamples of seven packages with replacement. Placing the second setting first lowered expected mismatch in 84 pairs and raised it in 72. There were 129 pairs for which one input could pass with either file and another could expose a disagreement for the same request.

The MessagePack example illustrates the distinction (Fig 4). The calibration evidence favored `use_bin_type=True` with probability 0.9. Both 7B profiles selected B (False) when the line for False appeared first, and A (True) when the line for True appeared first. The probabilities, menu and assignment did not change. Both files produced the same bytes for `[0, −1, 65536]`. For the two bytes `00 ff`, the False file produced `a2 00 ff`. The default receiver treated the payload as text and raised `UnicodeDecodeError`. The True file produced `c4 02 00 ff` and the receiver recovered the two bytes.

**Fig 4. An answer change that reaches a receiver.** The paired choices come from stored responses of both Qwen2.5 7B profiles. The outputs come from recorded executions of the corresponding installed and edited files. The final step replays those bytes through msgpack 1.1.2. The example was selected retrospectively and represents a possible consequence under the specified request. OpenAI Codex (GPT-6) wrote the plotting code, which checks the bytes, selections and receiver outcomes against the archived records.

Across all profiles, the 33 MessagePack file switches in 240 pairs changed 99 serialized outputs and 66 decoded outcomes among 960 comparisons. With the receiver configured to read raw bytes, none of those decoded pairs differed. Whether a switch matters therefore depends on the reader as well as the argument and input. The experiment records no production incident.

Both writers satisfied the Kombu assertion on its original data. The fresh messages occupied 156 and 158 bytes but decoded to the same object. On the four archived inputs, Kombu's own writer preserved all four values and their types. Substituting the False writer preserved two. In addition to the decoding error, one dictionary value changed from bytes to text without raising an exception. This comparison concerns a single check with a substituted writer. We did not run the full Kombu suite.

### What public tests revealed about local conventions

The three Starlette assertions concerned two distinct requests. The older encoding matched all three earlier expectations and none of their replacements. The compact encoding matched all three replacements. The decoded request values were identical across versions. In two of the assertions the test decoded an outer JSON object but compared its body field as a string. A change in spacing inside that field therefore still affected the test (S5 and S8 Files). The WSGI application received 16 versus 15 bytes for one request and 12 versus 11 for the other. The one-byte difference persisted in the returned text for both. Parsing each body again produced the same value across versions. This reproduces the representation difference in our client without establishing an application failure in Starlette.

In the first 14 releases, seven projects contributed 17 eligible expectations. Using other tests to choose the encoding increased mean error from 14.29% to 21.43%. The initial prediction failed.

In the second search we attempted 700 of 700 selected repositories and completed 523 scans. Of the other 177 positions, 173 reached the archive size limit, three encountered service or transfer problems, and one duplicated a commit. Table 5 separates the interim and later results.

**Table 5. Holding out JSON expectations in public repository snapshots.**

| Sample | Scans | Eligible | Cases | C % | Local % | Gain | 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Early E | 182/253 | 61 | 392 | 44.08 | 17.49 | 26.59 | 15.93 to 37.69 |
| Later E | 104/167 | 13 | 74 | 57.41 | 42.71 | 14.71 | −6.96 to 39.19 |
| All E | 286/420 | 74 | 466 | 46.42 | 21.92 | 24.50 | 14.77 to 34.58 |
| Topics | 120/120 | 9 | 30 | 36.11 | 19.44 | 16.67 | −11.11 to 50.00 |
| Operations | 117/160 | 2 | 8 | 50.00 | 10.00 | 40.00 | 0.00 to 80.00 |

Scans are completed extractions out of selected positions. Eligible counts projects. Cases are distinct expected byte strings within each eligible project. C is the error rate under compact JSON. Local uses the other payload groups in the same project. Gain is C minus Local in percentage points. Intervals resample eligible projects. A dash indicates insufficient observations. Early E and Later E form the 420 assertion-enriched positions. The second plan specified a directional comparison for All E alone.

The mean difference favored the local rule. Of 74 eligible projects, 22 improved, 4 worsened and 48 were tied. At the level of individual expectations the rule corrected 126 mismatches and introduced 9. The legacy convention alone had 51.08% error. Holding out whole files gave a gain of 12.67 points across 56 eligible projects.

The later, lower-ranked positions contributed 13 eligible projects. The estimated reduction was 14.71 points. Its interval included zero. The local rule improved 4 projects and worsened 3. After removing owners from the first 373 positions and normalized payloads seen there or in the first 14 releases, 6 projects remained eligible. Their mean difference was 9.03 points. This filtered comparison was sparse.

Exact copies of assertion files linked the 74 projects into 63 groups. Resampling whole groups gave an interval of 13.46 to 38.05 points for the local advantage. Removing shared files before fitting either rule left 65 eligible projects and a 27.12-point advantage. When entire files were held out on the original sample, 16 projects improved and 15 worsened. The group interval for that comparison was −8.95 to 37.89 points (S7 File).

If all 134 unscanned, nonduplicate E projects qualified and each could contribute any difference between −100 and 100 points, the mean would lie between −55.71 and 73.14 points. The interval in Table 5 does not include this uncertainty.

The separate commit replay matched the original extracted facts for 12 of 12 hash-selected targets. S9 File retains the selected revisions and all retrieval statuses.

In a separate comparison of 12,501 literal request bodies, counted once per distinct encoding within a project, 12,356 differed in bytes between the two conventions. Every pair decoded to the same JSON value. This is consistent with the restricted input domain and does not establish application compatibility.

We next sent the content reconstructed from all 504 eligible expectations through the two HTTPX releases. Both clients matched the expected bytes in 37 cases, only one matched in 449, and neither matched in 18. Of 79 separate request literals in the same files, 75 produced different bytes. The observed encodings agreed with the predictions on 583 of 583 inputs (Table S7.19b).

In 30 of 85 projects both clients matched one expectation but only one matched another with different content. However, 30 of the 37 common matches were empty arrays or objects. The other 7 were single-element arrays. In an exploratory check excluding empty inputs and files copied across projects, the pattern remained in 1 of 68 eligible projects (Table S7.19c). These comparisons used our own receiver. They cannot tell us which client the projects used or which tests they would pass.

The operation-enriched sample yielded 1,106 distinct project–operation–input combinations from 46 projects and 7 operations. The settings differed in 51 cases (4.61%). Weighting operations and then contributing projects equally raised this fraction to 38.07%, compared with 57.14% on the earlier constructed inputs for those operations. The two estimates answer different questions because JSON serialization alone supplied 968 cases. Neither measures how a model would answer on these repositories.

## Discussion

Telling a model how reliably an example represented a request did not produce the five-point reduction we specified. With the documented loader adjustment, the mean discrepancy increased by 0.75 percentage points. The increase was small relative to the 24.83 points a lookup rule saved with the same information. The mean was also sensitive to which models we tested. Omitting Olmo 3 changed the sign of the estimate. Omitting any one library did not. The result describes these three interfaces on this workload.

Direct instructions often worked when a reversal of the evidence did not. Across 648 informative pairs, the profiles kept the same file 576 times even though the more likely request changed. They chose the more likely file in both members of 28 pairs and the less likely one in both members of 44. Repeating a choice accounts for most of the near-even score on single decisions. The imbalance between the two kinds of reversals helps explain why the average moved slightly in the wrong direction.

Writing out the probability of each request changed the task. On the 27 informative projects the three-profile mean discrepancy fell in every project relative to the rate alone. In this comparison a model could select the larger number alongside a setting without deriving it from the observation. Which problems it solved still depended on the order in which the two numbers appeared. Moving the probability lines exposed errors in some presentations and removed them in others. Averaging those directions can obscure how frequently an individual answer changes.

On the six repeated projects most switches recurred when we presented the same prompts again. Across the full panel we also saw switches when we removed the client code and retained the table of example outputs. Thus a file change after exchanging two lines can occur even when the model has no program text to inspect. Removing that text changes the length and structure of the message as well. The comparison leaves open which information each model used.

### What the choice measures

The hidden condition is a useful limit on interpretation. Once we average over both possible reliabilities, any valid hidden choice has the same expected loss. A reduction in loss therefore depends on using the stated rate, weighted by how often the available files produce different outputs. For an informative example, choosing the less likely file raises the probability of a wrong choice from 0.1 to 0.9. If all answers are valid, the project-level gain therefore equals 0.8 times the fraction of differing outputs times the excess of modal-choice accuracy over one half. Always following the example gives exactly one half. Choosing the more probable setting requires only a lookup and a comparison. Success here cannot by itself establish code comprehension or recovery of an unstated human intention.

The archived responses show why a higher average matters differently to a user who can control the prompt and to a user who cannot. Adding posterior probabilities helped when we pooled single decisions. It sometimes completed all four presentations and almost equally often broke a previously complete set. Keeping one menu fixed and requiring a correct reversal gave a different result on those very responses. This difference follows from the grouping rule. A method can become better at reacting to a new fact without becoming more reliable when the facts stay fixed.

A second distinction concerns the consequence of an incorrect choice. For a byte-for-byte compatibility requirement, a changed representation is sufficient evidence of disagreement. For a caller that immediately parses a document, it can greatly overstate the difference. Even if the parsed result changes, the caller may not depend on that field. The MessagePack example isolates a concrete failure under a specified requirement. It also specifies a receiver option under which that failure disappears.

The public tests illustrate a limit of the check itself. An empty JSON object exercises neither the spacing between entries nor the spacing between a key and its value. The strong dependence of the HTTPX example on empty inputs cautions against interpreting a passing comparison as evidence of compatibility. Other examples in the same file may expose a local formatting convention. Removing a whole file changes the evidence available for prediction. Several projects also shared identical tests. The apparent advantage of a local convention was less certain when we held out entire files and kept those projects together. A pattern in nearby tests is useful evidence to inspect, but a project-wide convention cannot be assumed.

### Implications for maintenance

For two known candidates, run them on inputs likely to distinguish the settings. If the outputs differ, ask which result the caller wants and check it at the boundary that matters to that caller. For MessagePack this might mean testing the type returned by the receiver on a byte string. For a TOML writer it might mean testing the exact characters after reading the document back. In this experiment selecting a distinguishing input was more informative than adding a second check that exercised the same behavior. When neither a request nor a defensible sampling rule is available, our data provide no grounds for assigning a probability to either preference.

### Limitations

We constructed the requests, clients and workload. The three model profiles and 30 libraries constitute a convenience panel. Even the dependency blocks cannot account for every shared design, training example or implementation. The references and candidates use the same library and can share defects. Exact matches on eight inputs do not establish correctness elsewhere. The paired order contrasts compare particular recorded generations. They cannot isolate internal attention, and greedy decoding can still vary across hardware.

The historical grouping and decoder examples were selected after inspection. A separate numerical check of the earlier 7B records cannot validate the new panel. An independent recalculation of the new results remains outstanding. The GitHub search favored particular words and accessible, relatively small snapshots. Literal extraction misses dynamic values. A matching expression need not denote the expected runtime callee, and the format prediction supplies the decoded content and key order. Those findings do not estimate error prevalence, developer preferences or the effectiveness of a model on a live repository.

## Conclusions

In a controlled choice between Python defaults, disclosing the reliability of an example slightly increased mean disagreement across the tested profiles. A simple rule used the same information to reduce expected disagreement substantially. Reordering equivalent evidence sometimes changed the selected file while both alternatives passed the same check. The consequence ranged from a change in representation to a lost character or a decoding exception. For a maintainer deciding between two known candidates, the practical question is which input distinguishes them and which result the caller actually requires.

## Data and code availability

The registration for the 30-library comparison is public [25]. The earlier release study [24] and both repository protocols [35, 39] are also public. The supporting files accompany this author copy. They include the selections, machine-readable outcomes, analysis programs and instructions for offline recalculation. Repeating source extraction requires the specified public revisions. Repeating inference requires the pinned model files. The registration DOI identifies the plan only. Public deposit of the new code and observations awaits a redistribution review.

## Research disclosures

The study analyzed software and model responses. No human ratings, private user records or animal observations entered the analysis. The authors report no external funding. Author contributions, competing interests and final approval require individual confirmation.

## References

1. MessagePack for Python contributors. [MessagePack for Python, upgrade notes for version 1.0](https://github.com/msgpack/msgpack-python/blob/main/README.md#msgpack-10). GitHub. Accessed 20 Dec 2026.

2. Barr ET, Harman M, McMinn P, Shahbaz M, Yoo S. The oracle problem in software testing: a survey. IEEE Trans Softw Eng. 2015, 41, 507-525. [doi 10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785).

3. Montandon JE, Silva LL, Politowski C, El Boussaidi G, Valente MT. Unboxing default argument breaking changes in Scikit Learn. In 2023 IEEE 23rd International Working Conference on Source Code Analysis and Manipulation (SCAM). IEEE. 2023. pp. 209-219. [doi 10.1109/SCAM59687.2023.00030](https://doi.org/10.1109/SCAM59687.2023.00030).

4. Montandon JE, Silva LL, Politowski C, Prates D, Bonifácio ADB, El Boussaidi G. Unboxing default argument breaking changes in 1 + 2 data science libraries. J Syst Softw. 2025, 229, 112460. [doi 10.1016/j.jss.2025.112460](https://doi.org/10.1016/j.jss.2025.112460).

5. Jayasuriya D, Terragni V, Dietrich J, Blincoe K. Understanding the impact of APIs behavioral breaking changes on client applications. Proc ACM Softw Eng. 2024, 1, FSE, Article 56. [doi 10.1145/3643782](https://doi.org/10.1145/3643782).

6. Kuhar S, Ahmad WU, Wang Z, Jain N, Qian H, Ray B, et al. LibEvolutionEval: a benchmark and study for version-specific code generation. In Proceedings of NAACL 2025, Vol 1. Association for Computational Linguistics. 2025. pp. 6826-6840. [doi 10.18653/v1/2025.naacl-long.348](https://aclanthology.org/2025.naacl-long.348/).

7. Misra D, Islah N, May V, Rauby B, Wang Z, Gehring J, et al. GitChameleon 2.0: evaluating AI code generation against Python library version incompatibilities. In Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics, Vol 1. Association for Computational Linguistics. 2026. pp. 46792-46831. [doi 10.18653/v1/2026.acl-long.2170](https://aclanthology.org/2026.acl-long.2170/).

8. Pradel M. Testora: Using natural language intent to detect behavioral regressions. International Conference on Software Engineering. 2026. [doi 10.1145/3744916.3764527](https://doi.org/10.1145/3744916.3764527).

9. Chen J, Bi T, Wang Y, Thongtanunam P. [Who broke me? Execution-guided repair of behavioral dependency breaks](https://arxiv.org/abs/2610.09267). arXiv 2610.09267 [preprint]. 2026.

10. Vijayvargiya S, Zhou X, Yerukola A, Sap M, Neubig G. [Ambig-SWE: interactive agents to overcome underspecificity in software engineering](https://openreview.net/pdf?id=X2yzXtH4wp). International Conference on Learning Representations. 2026.

11. Xin Q, Reiss SP. Identifying test-suite-overfitted patches through test case generation. International Symposium on Software Testing and Analysis. 2017. pp. 226–236. [doi 10.1145/3092703.3092718](https://doi.org/10.1145/3092703.3092718).

12. Liu J, Xia CS, Wang Y, Zhang L. [Is your code generated by ChatGPT really correct? Rigorous evaluation of large language models for code generation](https://proceedings.neurips.cc/paper_files/paper/2023/hash/43e9d647ccd3e4b7b5baab53f0368686-Abstract-Conference.html). Adv Neural Inf Process Syst. 2023, 36.

13. Ribeiro MT, Wu T, Guestrin C, Singh S. Beyond accuracy: behavioral testing of NLP models with CheckList. In Proceedings of the 58th Annual Meeting of the Association for Computational Linguistics. 2020. pp. 4902-4912. [doi 10.18653/v1/2020.acl-main.442](https://aclanthology.org/2020.acl-main.442/).

14. Gardner M, Artzi Y, Basmov V, Berant J, Bogin B, Chen S, et al. Evaluating models’ local decision boundaries via contrast sets. In Findings of the Association for Computational Linguistics, EMNLP 2020. Association for Computational Linguistics. 2020. pp. 1307-1323. [doi 10.18653/v1/2020.findings-emnlp.117](https://aclanthology.org/2020.findings-emnlp.117/).

15. Honarvar S, Rei M, Donaldson A. The “question neighbourhood” approach for systematic evaluation of code-generating LLMs. IEEE Trans Softw Eng. 2025, 51, 3138-3167. [doi 10.1109/TSE.2025.3612251](https://doi.org/10.1109/TSE.2025.3612251).

16. Zheng C, Zhou H, Meng F, Zhou J, Huang M. [Large language models are not robust multiple choice selectors](https://proceedings.iclr.cc/paper_files/paper/2024/hash/54dd9e0cff6d9214e20d97eb2a3bae49-Abstract-Conference.html). International Conference on Learning Representations. 2024.

17. Pezeshkpour P, Hruschka E. Large language models sensitivity to the order of options in multiple-choice questions. Findings of NAACL 2024. 2024. pp. 2006–2017. [doi 10.18653/v1/2024.findings-naacl.130](https://aclanthology.org/2024.findings-naacl.130/).

18. Wei SL, Wu CK, Huang HH, Chen HH. Unveiling selection biases: exploring order and token sensitivity in large language models. Findings of the Association for Computational Linguistics, ACL 2024. 2024. pp. 5598-5621. [doi 10.18653/v1/2024.findings-acl.333](https://aclanthology.org/2024.findings-acl.333/).

19. Brucks M, Toubia O. Prompt architecture induces methodological artifacts in large language models. PLoS One. 2025, 20, e0319159. [doi 10.1371/journal.pone.0319159](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0319159).

20. Qiu L, Sha F, Allen K, Kim Y, Linzen T, van Steenkiste S. Bayesian teaching enables probabilistic reasoning in large language models. Nat Commun. 2026, 17, 1238. [doi 10.1038/s41467-025-67998-6](https://www.nature.com/articles/s41467-025-67998-6).

21. Pournemat M, Rezaei K, Sriramanan G, Zarei A, Eghbalzadeh H, Wang Y, et al. Reasoning under uncertainty: exploring probabilistic reasoning capabilities of LLMs. In Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing. Association for Computational Linguistics. 2026. pp. 811-829. [doi 10.18653/2026.emnlp-main.37](https://aclanthology.org/2026.emnlp-main.37/).

22. Molfese FM, Moroni L, Gioffré L, Scirè A, Conia S, Navigli R. Right answer, wrong score: uncovering the inconsistencies of LLM evaluation in multiple-choice question answering. In Findings of the Association for Computational Linguistics, ACL 2025. Association for Computational Linguistics. 2025. pp. 18477-18494. [doi 10.18653/v1/2025.findings-acl.950](https://aclanthology.org/2025.findings-acl.950/).

23. Yuan H, Zhao Y, Zhang L, Luo W, Ma Z. Quantifying the impact of structured output format on large language models through causal inference. In Findings of the Association for Computational Linguistics, EACL 2026. Association for Computational Linguistics. 2026. pp. 1771-1795. [doi 10.18653/v1/2026.findings-eacl.91](https://aclanthology.org/2026.findings-eacl.91/).

24. Zakirov I, Iosifova N, Kramich A. [Can a model infer a requested default? Paired tests on 60 Python packages](https://github.com/Imranqsl212/AiResearch/tree/8b1358ec0385cbb4c14917580d6ef56a5a478e24/paper/astra_tse). Research draft, software and data, Git revision 8b1358ec. GitHub. 2026.

25. Zakirov I. [Does knowing how an example was selected help language models choose a Python default?](https://doi.org/10.17605/OSF.IO/XQ6EU) OSF Registries. 22 Dec 2026. doi 10.17605/OSF.IO/XQ6EU.

26. Allen Institute for AI. [Olmo 3 7B Instruct](https://huggingface.co/allenai/Olmo-3-7B-Instruct). Model card. Accessed 22 Dec 2026.

27. Essential AI. [Rnj-1 Instruct](https://huggingface.co/EssentialAI/rnj-1-instruct/blob/429367510d47e8789a2ddf06e2ae8b83d9fa1bbd/README.md). Model card. Accessed 22 Dec 2026.

28. Google DeepMind. [Gemma 4 E4B instruction-tuned model](https://huggingface.co/google/gemma-4-E4B-it). Model card. Accessed 22 Dec 2026.

29. Ollama. [Structured outputs](https://docs.ollama.com/capabilities/structured-outputs). Software documentation. Accessed 20 Dec 2026.

30. Kombu contributors. [Serialization tests, release 5.6.0](https://github.com/celery/kombu/blob/4e74395e44d6cf5a06b6cd1a40e3b3d3fac2c476/t/unit/test_serialization.py#L196-L219). GitHub. Accessed 22 Dec 2026.

31. Kombu contributors. [MessagePack serializer and reader, release 5.6.0](https://docs.celeryq.dev/projects/kombu/en/v5.6.0/_modules/kombu/serialization.html). Software documentation. Accessed 22 Dec 2026.

32. TOML contributors. [toml-test, valid test expectations, release v2.2.0](https://github.com/toml-lang/toml-test/tree/ce08da1ddb075d1c7596d663c7fcba9a2ae02c5c/tests/valid). GitHub. Accessed 22 Dec 2026.

33. Starlette contributors. [Discussion 2795 on whitespace differences in tests across HTTPX versions](https://github.com/Kludex/starlette/discussions/2795). GitHub. 14 Dec 2024.

34. Starlette contributors. [Changes to request and WSGI test expectations](https://github.com/Kludex/starlette/commit/24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9). GitHub, revision 24de2bfc. Accessed 22 Dec 2026.

35. AiResearch contributors. [Can other tests predict a project’s expected JSON formatting?](https://github.com/Imranqsl212/AiResearch/blob/6226ccc06ffdd97dc2cae9f2222056385eee4631/paper/caller_study/revision/extension/PROTOCOL.md) Public study protocol. GitHub, revision 6226ccc0. 22 Dec 2026.

36. HTTPX contributors. [Release 0.28.0](https://github.com/encode/httpx/releases/tag/0.28.0). JSON encoder in [0.27.2](https://github.com/encode/httpx/blob/0.27.2/httpx/_content.py) and [0.28.0](https://github.com/encode/httpx/blob/0.28.0/httpx/_content.py). GitHub. Accessed 22 Dec 2026.

37. Python Software Foundation. [JSON encoder and decoder in Python 3.11](https://docs.python.org/3.11/library/json.html). Accessed 22 Dec 2026.

38. Kalliamvakou E, Singer L, Gousios G, German DM, Blincoe K, Damian D. The promises and perils of mining GitHub. Proc 11th Working Conf Mining Softw Repos. 2014, 92–101. [doi 10.1145/2597073.2597074](https://doi.org/10.1145/2597073.2597074).

39. AiResearch contributors. [A fresh GitHub sample for the Python defaults study](https://github.com/Imranqsl212/AiResearch/blob/b8ad3d1191c6d64736d56aad60cfa73fb192c6ce/paper/caller_study/revision/github_sample/PROTOCOL.md). Protocol published during collection. GitHub, revision b8ad3d11. 22 Dec 2026.

40. GitHub. [REST API endpoints for search](https://docs.github.com/en/rest/search/search?apiVersion=2022-11-28) and [legacy code search syntax](https://docs.github.com/en/search-github/searching-on-github/searching-code). Accessed 22 Dec 2026.

41. Lopes CV, Maj P, Martins P, Saini V, Yang D, Zitny J, et al. DéjàVu: a map of code duplicates on GitHub. Proc ACM Program Lang. 2017, 1, OOPSLA, 84. [doi 10.1145/3133908](https://doi.org/10.1145/3133908).

42. Tomli-W contributors. [Why does Tomli-W not write a multi-line string if the string value contains newlines?](https://github.com/hukkin/tomli-w) Software documentation. Accessed 22 Dec 2026.

43. Ollama. [Olmo 3 7B Think](https://ollama.com/library/olmo-3:7b-think). Model distribution. Accessed 22 Dec 2026.

## Supporting information

**S1 File. Initial replication.** Specifications, source checks, partial CPU run, GPU records, program observations and verification software.

**S2 File. Follow-up design and replay.** Six batches, model inventory, software and instructions for S1–S3.

**S3 File. Information and format comparisons.** Fifteen additional batches, including the incomplete batch, with raw replies and stop reasons.

**S4 File. Archive statistics.** Coverage, paired contrasts, missing-data bounds and earlier sensitivity analyses.

**S5 File. Prior recount and first repository comparison.** Numerical agreement, rule comparisons, release identifiers, protocol, extraction code and JSON tests.

**S6 File. First 373 repository records.** Search, eligibility, interim estimates, input weights, recovery of earlier choices and replay code.

**S7 File. Technical appendix.** Sampling, implementation details, accounting for failures, estimands and additional tables.

**S8 File. Reproducibility package.** Registration record, checksummed design, client executions, model records, archived comparisons, receiver traces, analysis code and an offline interactive example.

**S9 File. Repository continuation.** Fixed ordering, coverage, remaining source locations, derived measurements, interim and later ranks, and verification instructions.
