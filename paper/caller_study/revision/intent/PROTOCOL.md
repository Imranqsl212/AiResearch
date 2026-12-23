# Does knowing how an example was selected help language models choose a Python default?

Study plan for the new client panel, 22 December 2026. This file describes the design. Its existence alone does not establish registration or its time. The source of the timestamp and any deviations must accompany the results.

## Question and prior evidence

A recorded call may demonstrate what a client wants to keep or what a client wants to remove. We ask whether stating how the example was chosen helps a model select the requested file. We treat each request as a draw from a specified distribution. We measure the cost of selecting a file by executing Python on inputs withheld from the model.

**H1.** Across 30 new Python projects and three fixed profiles, disclosing the reliability of a calibration example reduces expected output mismatch. The primary contrast is hidden minus stated mismatch. A difference of 0.05 corresponds to one fewer expected disagreement in 20 calls under the study workload. We chose it as a practical benchmark for this design.

We know earlier results from different packages, including exploratory reanalyses of two 7B profiles, sensitivity to answer order and a study of public repositories. Those results informed this design. We consulted public release metadata and code to select settings and construct examples. We checked the design on dummy observations. Those activities did not include executing the new library tasks or measuring new model responses. The earlier experiments, any human review and the repository study fall outside H1.

## Fixed sample

Each library contributes two constructed Python clients that differ only in one default. A third client with a required argument supplies the reference for each possible request. All three call the same pinned library. They can share implementation errors. The task concerns selection between supplied alternatives. It does not establish the intentions of real maintainers, the incidence of inadequate tests, or full application correctness.

We selected small platform-independent public releases with deterministic, configurable behaviour. The ordered targets have different repository owners and do not repeat a target in the prior 240-package frame, earlier upstream or migration samples, 14-repository study or 700-repository frame. Two support dependencies occurred in earlier frames. No claim is made about overlap with training data.

| ID | Distribution | Version | Setting |
|---|---|---|---|
| P01 | natsort | 8.4.0 | reverse |
| P02 | humanfriendly | 10.0 | binary |
| P03 | tomli-w | 1.2.0 | multiline_strings |
| P04 | tomlkit | 0.13.3 | sort_keys |
| P05 | json5 | 0.12.1 | quote_keys |
| P06 | tinycss2 | 1.4.0 | skip_comments |
| P07 | html5lib | 1.1 | omit_optional_tags |
| P08 | markdownify | 1.2.0 | heading_style |
| P09 | idna | 3.10 | transitional |
| P10 | w3lib | 2.3.1 | keep_fragments |
| P11 | polyline | 2.0.3 | geojson |
| P12 | haversine | 2.9.0 | unit |
| P13 | pathvalidate | 3.3.1 | replacement_text |
| P14 | webcolors | 24.11.1 | spec |
| P15 | pyfiglet | 1.0.2 | font |
| P16 | python-dotenv | 1.0.1 | interpolate |
| P17 | parse | 1.20.2 | case_sensitive |
| P18 | semver | 3.0.4 | optional_minor_and_patch |
| P19 | dictdiffer | 0.9.0 | expand |
| P20 | hjson | 3.1.0 | sort_keys |
| P21 | flatten-dict | 0.4.2 | reducer |
| P22 | dicttoxml | 1.7.16 | attr_type |
| P23 | pypinyin | 0.53.0 | tones |
| P24 | python-bidi | 0.4.2 | base_dir |
| P25 | prettytable | 3.12.0 | sortby |
| P26 | texttable | 1.7.0 | precision |
| P27 | iso8601 | 2.1.0 | assume_utc |
| P28 | url-normalize | 2.2.1 | default_scheme |
| P29 | sqlglot | 26.33.0 | identify |
| P30 | roman | 5.1 | special_case |

For each project we fixed one calibration input, one separate check and eight withheld inputs. Some examples deliberately exercise invariance. The check models a small regression test. Input choice reflects the study designers' judgement. These are thirty projects, even when thousands of choices or comparisons are available. With 30 independent project contrasts, hypothetical standard deviations 0.10, 0.20 and 0.30 give approximate 95% half-widths 3.7, 7.5 and 11.2 percentage points using a t multiplier of 2.045. The previous seven-package comparison measures a different endpoint. Its variance would be an unreliable basis for a power guarantee.

## Data collection

The request is equally likely to specify either setting. Independently, the recording procedure uses the requested setting with probability r and the other with probability 1 − r. Give r = 0.1 and r = 0.9 equal weight. For a distinct calibration output produced by setting k, the conditional probability of request k is r. With a common output it is 0.5 for each setting. Enumerate both observations when distinct or the single observation otherwise, all at equal probability within a project.

Cross both mappings from the letters A and B to the physical files with both letter orders in the menu. Within each of these four layouts include two letter-copy controls and two named-setting controls. Hide r for one choice per possible observation. Show each value of r for two further choices per observation. Show r plus the posterior distribution for four choices per observation, varying which physical setting is described first independently of the letter assignment and menu. The calibration table always uses physical order. A hidden response is reused under both possible true rates. The resulting 44 or 72 requests per project and model give 3,960 to 6,480 primary generation requests in total. The 480 controls per profile remain separate from the risk measure.

We fix the Ollama tags olmo-3:7b-instruct, rnj-1:8b and gemma4:e4b. Use Ollama 0.35.0 with each registry template, no reasoning mode, a single user turn, temperature zero, seed 20261222, a 4,096-token context and at most 24 generated tokens. Constrain the reply to a JSON string with the fixed enum A then B. Decode one JSON string and trim whitespace. Only A or B is valid. Record the model, manifests, hardware, quantization, template and status. The inference file excludes withheld inputs, reference files, scores and feedback. No generated text is executable.

Use SHA-256 of the UTF-8 string 20261222|project to order projects and 20261222|key for prompts within each project. The key joins project ID, arm, mapping bit, first-letter bit, observation index, rate numerator, first posterior option and control target with periods. Use −1 for inactive fields and 2 for an ambiguous observation. The generator gives the exact prompts.

Verify repeatability and agreement of each file with the corresponding explicit reference before model inference. Compare the exact returned representation, including type, or the exception class for prespecified rejections. The witnesses and direct reference are fixed independently of model choices. Each project uses 10 inputs × 2 settings × 2 clients (candidate and reference) × 2 runs. A mismatch in the repeat or reference check prevents a complete analysis. Keep coincident outputs and settings even when all withheld outputs agree. Do not replace projects, profiles or inputs in response to their results.

## Analysis

For requested setting t and chosen file a let D(t,a) be the fraction of the eight withheld inputs on which their outputs differ. For each response compute p D(0,a) + (1 − p) D(1,a), with p the probability of request 0 conditional on the actual r and calibration output. Score hidden and stated responses at identical weights. Average over observations, both rates, layouts and, where present, posterior row order. Take the hidden minus stated contrast for each project and profile. Average profiles equally within each project and then average the 30 projects equally. All differences are reported in percentage points. Use a tie tolerance of 1e−12.

For a two-sided 95% paired percentile interval, use CPython 3.11 random.Random(20261222). Draw 30 indices using randrange(30) with replacement, 10,000 times from roster order. Take sorted elements 250 and 9,750, counting from one. Keep all choices, inputs and profiles of each project together. This measures sensitivity to project composition under exchangeability. A convenience panel cannot establish population prevalence. Report project contrasts, positive, zero and negative counts, the range after omitting one project, and sensitivity to resampling connected dependency groups. The linked blocks are P06/P07/P08/P21/P24 and P09/P28. Other projects are singletons.

H1 receives directional support only for a complete schedule with an interval entirely above zero. A lower endpoint of at least 0.05 supports the design benchmark. Intervals crossing or touching zero are inconclusive. An interval entirely below zero favours hiding the rate. There is one primary comparison. A secondary analysis cannot replace it. For interpretation in terms of request inference a profile must reach 75% for each letter in copying, each letter in named-setting selection and each setting position in named-setting selection, 90 of 120 in every margin. All profiles remain in H1. Control failures limit the interpretation to behaviour of that interface.

Observed invalid decisions have unit loss and fail controls. Report how much of the contrast is due to invalid replies. A missing launch, interruption without a terminal answer or unscorable output is unknown. For a lower bound give every missing hidden decision zero loss and every missing stated decision unit loss. Reverse these for an upper bound. A missing project contributes [−1,1]. Also report bounds treating invalid responses as unknown, and complete blocks with denominators. Incomplete primary data do not support a confirmatory decision.

A false pass means satisfying the separate check and disagreeing on at least one withheld input for the same request. Report its unconditional probability and conditional fraction among passes. Also measure how often both files pass the check yet differ on a withheld input across all eligible project–request pairs. This latter property belongs to the offered files. For switches caused by changing one presentation factor, hold all other factors fixed, compare physical choices and compare their eight outputs. Give denominators for the valid pairs. Include fixed settings, fixed letters, matching the observed output, choosing the opposite and using the posterior mode as deterministic comparisons. Break physical ties in favour of option 0. Report ambiguous observations separately.

## Stopping and supplementary work

Start new inference after timestamped OSF submission and a frozen manifest. Stop on completion, at the free resource limit with at least one hour reserved per accelerator type, or by 21:30 UTC on 22 December 2026, whichever comes first. Account access, connection, disk, memory, hardware and shutdown constraints can stop collection earlier. No spending, adaptive stopping, extension based on performance or substitutions. Test model loading with unrelated text. Resume only requests that were never launched from a verified checkpoint. A launched request without a terminal record is missing.

After the main schedule, resources permitting, repeat P01/P05/P07/P17/P23/P30 with unchanged decoding and test Boolean responses on their inference prompts without letter labels. Compare all projects with the client code removed while retaining the outcome table. Use olmo-3:7b-think as a supplementary reasoning profile on those six projects. All supplementary assessments are descriptive.

## Frozen files

| File | SHA-256 |
|---|---|
| panel.json | 900b856ddeebee3e1be29d4e9a8316935ee2e1b7de9c094b6508c060923e18fe |
| panel.py | 94079ab16911f46d904680926818d3f5c8383d79e1eabc3021120600f0675b53 |
| schedule.py | bfe57f908dd9121c8100b74a1400c8d5e2d65d4fe71aff6e4220411e319ee319 |
| packages.json | 868b0db2daf6798fe240b822e502a864777d18a892965f4ce884bb2ee69d98af |
| models.json | a43ce58b24df43d6dcb020986817a4b7b707f22a8bad461fffb757bd32128337 |

The protocol text is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This statement covers the plan alone.
