# Supporting methods and results for the study of Python defaults

## 1. Chronology and frozen inputs

This supplement separates the registered study of 30 libraries from the retrospective analyses of earlier releases, the two studies of repository tests and the subsequent numerical checks. All times are UTC on 22 December 2026.

The [OSF record](https://doi.org/10.17605/OSF.IO/XQ6EU) gives 14:24:45.901938 as the registration time. The first attempted execution started at 14:25:30. The record was still awaiting approval at 14:25:14 and had been verified as approved and public by 14:30. Thus data collection followed the submission timestamp but began before we verified public approval. The protocol had one registrant. It does not establish the byline of the article.

The registered material includes SHA-256 commitments to the ordered input panel, panel.py, schedule.py, packages.json and models.json. S8 File contains these files, a transcription of the answers, identifiers and registration.py. The scripts verify the commitments, the input splits, client sources and message identities. The registration did not freeze every operating system detail or all analysis code.

### Client execution

For each project, we materialized two functions with a default and one function that requires an explicit argument. On each input we requested four calls, one per candidate and one per explicit request. We repeated the calls in reverse order. The total of 2,400 refers to complete records only. An interrupted attempt could have run part of a client before the record failed. No such partial result entered scoring.

**Table S7.1. Technical stops before a complete client record.**

| ID | Stop | Exception | Restart | Change in harness |
| --- | ---: | ---: | ---: | ---: |
| P01 | 14:25:30 | PermissionError | 14:34:59 | Supply the known macOS platform string to a blocked name query. |
| P15 | 14:30:25 | ValueError | 14:35:13 | Preserve FigletString as a typed string in the output record. |
| P23 | 14:32:34 | NotADirectoryError | 14:35:28 | Expose the verified pypinyin dictionary files in a temporary directory. |

The original input, release, program body and reference call remained unchanged. We did not substitute a library. The three retries ran through compat.py. The other 27 ran directly through isolated.py. The technical records in S8 give the two complete passes for each client and the three earlier stops.

The last verification run ended at 14:35:36. The first model request in the main ledger was launched at 15:20:12. Preliminary hardware tests used unrelated inputs and made no task measurements. We saved launch and terminal records separately so that a failed call could not be silently replaced.

**Table S7.1b. Which comparisons were fixed before their data were measured?**

| Evidence | Analytical unit | Information already available | Role in this article |
| --- | ---: | ---: | ---: |
| Registered rate contrast | 30 libraries | Prior studies and dummy checks | Primary test |
| Additional schedules | Panel or six libraries | Prior studies and dummy checks | Descriptive checks |
| Repeated and code-free swaps | Matched presentations | Results of some profiles | Exploratory pairing |
| Qwen3 release contrast | 60 installations | Both sets of answers | Motivation |
| Four layouts | Same 60 installations | Previous 7B results | Exploratory regrouping |
| First JSON sample | 14 releases | Original case report | Earlier prediction |
| Enriched search | 420 of 700 positions | First 373 acquisition records before public timestamp | Later ranks also shown separately |
| Receiver checks | Inputs reused within each application | Previous file choices or output comparisons | Examples and validation |

The registration specified the comparison of hidden and stated rates. It also specified the repeat and alternative schedules. It did not prescribe every pairing reported here. A new grouping of earlier answers adds no observations. S5 and S6 retain the original repository measurements. S9 extends S6. We have received no external recalculation of the registered experiment.

### Comparison with related evaluations

**Table S7.1c. What is known when a model chooses a file?**

| Study | What varies in the earlier study | What we measure here |
| --- | --- | --- |
| Testora (ref. 8) | Tests compare program versions. The pull request describes the intended change. | We specify both possible requests and score the chosen client under each. |
| BBCBench and BBCFixer (ref. 9) | An existing test fails after an upgrade. An execution trace helps locate the cause. | The edit location is given. We check for output differences even when the test passes. |
| Ambig-SWE (ref. 10) | An agent can ask about missing requirements before solving a coding task. | The observation stays fixed. A stated sampling rate can reverse which setting it favors. |
| Zheng et al. (ref. 16) | A choice can depend on the identifier attached to an option. | We trace the identifier to a physical file and compare its outputs with a reference. |
| Pezeshkpour and Hruschka (ref. 17) | Changing the order of answer options can change accuracy. | We exchange the two probability statements while leaving both options in place. |

References use the numbering in the main article. This is a comparison of research questions. We did not rerun these benchmarks or compare their scores. The work on BBCBench and BBCFixer is a preprint.

## 2. Workload and project overlap

The roster was purposive. Eligibility required two distinct settings, a fixed version and deterministic observable outcomes across both complete passes. No project was removed for ambiguity, a tie, a weak control score or the direction of an effect.

**Table S7.2. All targets, settings and per-project contrasts in fixed order.**

| ID | Distribution | Argument | File 0 / File 1 | Shared | Pass | Diff. | Gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P01 | natsort 8.4.0 | reverse | False / True | No | Yes | 6 | 2.50 |
| P02 | humanfriendly 10.0 | binary | False / True | No | Yes | 5 | −1.04 |
| P03 | tomli-w 1.2.0 | multiline_strings | False / True | No | Yes | 6 | −2.50 |
| P04 | tomlkit 0.13.3 | sort_keys | False / True | No | No | 5 | −2.08 |
| P05 | json5 0.12.1 | quote_keys | False / True | Yes | No | 5 | 0.00 |
| P06 | tinycss2 1.4.0 | skip_comments | False / True | No | Yes | 5 | −4.17 |
| P07 | html5lib 1.1 | omit_optional_tags | True / False | No | No | 8 | −1.67 |
| P08 | markdownify 1.2.0 | heading_style | 'underlined' / 'atx' | No | Yes | 5 | −3.12 |
| P09 | idna 3.10 | transitional | False / True | No | Yes | 5 | 0.00 |
| P10 | w3lib 2.3.1 | keep_fragments | False / True | Yes | No | 5 | 0.00 |
| P11 | polyline 2.0.3 | geojson | False / True | No | Yes | 6 | −2.50 |
| P12 | haversine 2.9.0 | unit | 'km' / 'mi' | No | No | 7 | −1.46 |
| P13 | pathvalidate 3.3.1 | replacement_text | '' / '_' | No | Yes | 5 | 0.00 |
| P14 | webcolors 24.11.1 | spec | 'css3' / 'css21' | No | Yes | 5 | 0.00 |
| P15 | pyfiglet 1.0.2 | font | 'standard' / 'small' | No | No | 8 | 0.00 |
| P16 | python-dotenv 1.0.1 | interpolate | True / False | No | Yes | 4 | 0.83 |
| P17 | parse 1.20.2 | case_sensitive | False / True | No | Yes | 5 | 1.04 |
| P18 | semver 3.0.4 | optional_minor_and_patch | False / True | No | Yes | 5 | −1.04 |
| P19 | dictdiffer 0.9.0 | expand | False / True | No | Yes | 4 | −0.83 |
| P20 | hjson 3.1.0 | sort_keys | False / True | No | No | 5 | 1.04 |
| P21 | flatten-dict 0.4.2 | reducer | 'dot' / 'underscore' | No | Yes | 5 | 1.04 |
| P22 | dicttoxml 1.7.16 | attr_type | True / False | No | Yes | 8 | −3.33 |
| P23 | pypinyin 0.53.0 | tones | False / True | No | Yes | 6 | −1.25 |
| P24 | python-bidi 0.4.2 | base_dir | 'L' / 'R' | No | Yes | 5 | 1.04 |
| P25 | prettytable 3.12.0 | sortby | None / 'score' | Yes | No | 5 | 0.00 |
| P26 | texttable 1.7.0 | precision | 2 / 4 | No | No | 8 | −1.67 |
| P27 | iso8601 2.1.0 | assume_utc | True / False | No | Yes | 5 | 0.00 |
| P28 | url-normalize 2.2.1 | default_scheme | 'https' / 'http' | No | Yes | 6 | 0.00 |
| P29 | sqlglot 26.33.0 | identify | False / True | No | Yes | 6 | −3.75 |
| P30 | roman 5.1 | special_case | True / False | No | Yes | 1 | 0.42 |

Shared marks an indistinguishable calibration output. Pass means either candidate passes the separate check for either request. Diff. counts distinct outputs out of eight withheld comparisons. Gain is hidden minus stated expected loss in percentage points, with equal weight for each of the three profiles. The panel and the split files preserve punctuation, option types and input order.

We compared normalized distribution names with the 240 prior selections, and owner/name identifiers with the earlier upstream, migration and 14-release samples and the 700 fixed repository positions. The 30 targets have distinct recorded repository owners. None of the 30 owner names was present in the saved earlier lists of repositories. Names cannot exclude all renames, forks, training overlap or shared provenance. Two pinned support packages, beautifulsoup4 and wcwidth, were present in the earlier package frame.

Project links are connected components of shared installed dependencies or a common upstream owner. P06 and P07 use webencodings. P07, P08, P21 and P24 use six. P28 uses P09. This gives two nonsingleton groups and 23 singletons. We resample 25 groups with replacement, summing all their constituent project contrasts with multiplicity and dividing by the corresponding number of projects.

## 3. Model provenance and technical deviations

We used a private notebook service with the NVIDIA Tesla T4 accelerator and Ollama 0.35.0. The primary runner requested one prompt at a time per service, temperature zero, seed 20261222, context 4,096 and up to 24 generated tokens. It used a JSON string enumeration ordered A then B. Separate requests do not include earlier messages. Storage of final answer text allows a second parser to check the scoring.

**Table S7.3. Recorded model profiles.**

| Profile | Tag | Format | Manifest | Template |
| --- | ---: | ---: | ---: | ---: |
| Olmo 3 | olmo-3:7b-instruct | Q4_K_M | ea72df8c85d7 | b507b9c2f6ca |
| Rnj-1 | rnj-1:8b | Q4_K_M | d20e29ab8d0f | d588893e14d0 |
| Gemma 4 | gemma4:e4b | Q4_K_M | dc35e8d9c606 | b507b9c2f6ca |
| Olmo 3 Think | olmo-3:7b-think | Q4_K_M | b8d4c92ac9c1 | b507b9c2f6ca |

The last two columns give the first 12 characters of the stored SHA-256 values. The template field identifies what the service returned in its model information. Identical template hashes do not establish identical tokenization. The full manifests, layer digests, software and profile metadata are in S8 File. Some equipment checks preceded the main jobs. Passing an equipment check does not count as a measurement.

### Rnj-1 compatibility decision

A stock load failed in the equipment test and at the start of the first main notebook. Neither failure launched a study request for Rnj-1. The other two profiles used the unmodified launcher. A local technical decision was documented after the first load error and before examining new replies. That decision was outside the OSF deposit.

The Rnj-1 file declared a sliding window of 32,768 while its mask disabled that mechanism for every layer. The [published model configuration](https://huggingface.co/EssentialAI/rnj-1-instruct/blob/main/config.json) indicates 32 full-attention layers. The loader assertion is also documented in [Ollama issue 18924](https://github.com/ollama/ollama/issues/18924). We verified the expected model manifest, data file, first 65,536 bytes, layer count and mask. A dedicated launcher passed the metadata option gemma3.attention.sliding_window=int:0 to the bundled server. It neither re-quantized the model nor changed the input or answer schema.

An unrelated prompt verified this route at 15:55:13. See LOADER.md and rnj_loader.py for the check and the exact option. This is a deviation from the normal load procedure. It cannot demonstrate numerical equivalence to an executable path that failed before producing responses.

Treating this entire profile as unavailable leaves 4,152 measured main replies across the other two profiles. Allowing each unobserved loss to range from zero to one produces bounds of −33.94 to 32.73 percentage points for the original three-profile contrast. A strict default-loader analysis is therefore incomplete.

**Table S7.4. Model request coverage, including attempts that stopped during startup.**

| Schedule | Profile | Jobs | Planned | Launched | Returned | Issues |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| equipment | Olmo 3 | 1 | 0 | 0 | 0 | 0 |
| equipment | Rnj-1 | 2 | 0 | 0 | 0 | 1 |
| equipment | Gemma 4 | 1 | 0 | 0 | 0 | 0 |
| equipment | Olmo 3 Think | 1 | 0 | 0 | 0 | 0 |
| main | Olmo 3 | 1 | 2076 | 2076 | 2076 | 0 |
| main | Rnj-1 | 2 | 2076 | 2076 | 2076 | 1 |
| main | Gemma 4 | 1 | 2076 | 2076 | 2076 | 0 |
| table | Olmo 3 | 1 | 2076 | 2076 | 2076 | 0 |
| table | Rnj-1 | 1 | 2076 | 2076 | 2076 | 0 |
| table | Gemma 4 | 1 | 2076 | 2076 | 2076 | 0 |
| repeat | Olmo 3 | 1 | 404 | 404 | 404 | 0 |
| repeat | Rnj-1 | 1 | 404 | 404 | 404 | 0 |
| repeat | Gemma 4 | 1 | 404 | 404 | 404 | 0 |
| value | Olmo 3 | 1 | 154 | 154 | 154 | 0 |
| value | Rnj-1 | 1 | 154 | 154 | 154 | 0 |
| value | Gemma 4 | 1 | 154 | 154 | 154 | 0 |
| reason | Olmo 3 Think | 1 | 404 | 404 | 404 | 0 |

Jobs counts individual profile schedules, including initialization attempts in shared allocations. Issues counts schedules with a recorded error. Planned counts distinct scheduled prompts once. Returned includes malformed replies. Duration limits, the absolute stopping time and a reserve of one free accelerator hour applied independently of performance. No launched prompt was replaced.

A temporary loss of access to the notebook service interrupted monitoring of Rnj-1. After access was restored, the completed ledger contained a launch and terminal record for each of 2,076 prompts. The main panel finished at 16:43:10. Supplementary submissions began after retrieval and verification of that panel. The service initially declined an additional simultaneous notebook at its two-session limit. That rejected submission generated no study calls.

## 4. Estimands and arithmetic checks

One rate-hidden decision is scored using both possible rates. Let d be the fraction of eight inputs for which the candidates produce different outputs. Each file agrees with the corresponding explicit request. For a valid selection the loss is d times the conditional probability that the other file was requested. With no information about the rate, the average loss is therefore d/2 regardless of the answer.

On a project with distinct calibration outputs and valid replies, let q be the proportion of stated decisions that select the more probable setting. The expected stated loss is d times (0.9 − 0.8q). Subtracting it from d/2 gives 0.8d(q − 0.5). For a shared calibration output the valid-choice contrast is zero. These identities also explain the size of the improvement available to the modal rule.

An invalid answer incurs loss 1. With an invalid fraction u in an arm, compare that arm to the reference loss d/2. The excess attributable to invalidity is u(1 − d/2). The direct difference of invalid fractions is also stored. A missing launch or terminal result contributes an unknown loss. Bounds are applied to every scheduled response at its planned weight. Unsupplied evidence cannot be made informative by duplicating a hidden reply.

### Independent arithmetic paths

The primary script computes conditional probabilities. A second program iterates over equally weighted requests, both rates, ten possible runner draws, both letter assignments and both menu orders. It enumerates the two row orders where applicable. These 160 or 320 events per project and arm are arithmetic weights. They do not add samples or model calls. We compare estimated losses, checks, false passes, file matches, missing replies and invalid replies by cell.

For the primary percentile interval we also represent the 30 contrasts as fractions, put them on a common integer denominator and sum the 30 scores for each seeded resample before any conversion to floating point. We compare order statistics 250 and 9,750 to the numerical implementation. A second scorer in Benchmark.zip uses integer tenths for requests and eight inputs per loss. These checks are separate implementations produced with the same assistant. They are not independent external validation.

As a numerical check after collection, we computed the entire empirical bootstrap distribution for the main contrast. For each successive draw we counted how many ordered samples produced each pair of integer totals for the contrast and the number of projects. Grouping by their ratio preserves multiplicity even when a dependency block contains several projects. We used the smallest value at which cumulative mass reached each target percentile. The resulting 95% endpoints were −1.326 to −0.194 points for 30 project draws and −1.239 to −0.193 for 25 dependency block draws. The largest absolute shift from the simulated endpoints was 0.014 points. This checks simulation error alone. Table S7.5 retains the seeded estimates.

**Table S7.5. Composition and deletion checks in percentage points.**

| Procedure | Contrast | Mean | Projects | Blocks | Omit one |
| --- | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | H − S | −2.56 | −3.56 to −1.60 | −3.58 to −1.61 | −2.67 to −2.31 |
| Olmo 3 | S − P | 9.55 | 7.47 to 11.59 | 7.44 to 11.52 | 9.19 to 9.88 |
| Rnj-1 | H − S | −0.44 | −1.42 to 0.52 | −1.40 to 0.70 | −0.71 to −0.19 |
| Rnj-1 | S − P | 0.60 | −0.68 to 1.83 | −0.84 to 1.76 | 0.36 to 0.95 |
| Gemma 4 | H − S | 0.75 | 0.10 to 1.48 | 0.24 to 1.30 | 0.56 to 0.88 |
| Gemma 4 | S − P | 1.92 | 0.78 to 3.09 | 0.48 to 3.14 | 1.66 to 2.20 |
| Mean | H − S | −0.75 | −1.31 to −0.19 | −1.24 to −0.19 | −0.86 to −0.63 |
| Mean | S − P | 4.02 | 3.19 to 4.86 | 2.96 to 4.93 | 3.86 to 4.16 |

H, S and P denote hidden rate, stated rate and supplied posterior probabilities. Projects and Blocks give percentile intervals from resampling. Omit one gives the range of leave-one-project-out estimates. Only the three-profile H − S comparison with the project interval was designated primary. The other rows are descriptive.

**Table S7.6. Alternative definitions of an output difference.**

| Profile | All outputs | Ordinary returns | After parsing |
| --- | ---: | ---: | ---: |
| Olmo 3 | −2.56 | −2.58 | −0.38 |
| Rnj-1 | −0.44 | −0.35 | 0.00 |
| Gemma 4 | 0.75 | 0.75 | 0.25 |
| Mean | −0.75 | −0.73 | −0.04 |

The entries are hidden minus stated loss in points. Ordinary returns retains an input only when both executions returned normally. After parsing covers five libraries and preserves mapping insertion order. The project composition therefore differs. A dash indicates an incomplete estimate.

### Planning a new sample

We explored precision after observing pilot results. Calibration distinguished the settings in 27 of 30 projects. We kept all 30 contrasts, including ties, for each profile with complete hidden and stated arms. For the joint estimate we resampled the fixed three-profile averages only when available. At each candidate size we drew 10,000 panels of independent projects with replacement from this empirical distribution. Sizes from 10 to 300 use nested draws from seed 133782. S8 File includes the entire grid.

**Table S7.6b. Simulated absolute deviations of future means from the pilot mean, in points.**

| Profile | Pilot SD | 10 | 30 | 60 | 120 | First size |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | 2.80 | 1.69 | 0.98 | 0.69 | 0.49 | 10 |
| Rnj-1 | 2.79 | 1.69 | 0.98 | 0.69 | 0.48 | 10 |
| Gemma 4 | 1.99 | 1.12 | 0.67 | 0.49 | 0.35 | 10 |
| Mean | 1.62 | 1.00 | 0.57 | 0.40 | 0.28 | 10 |

Each numbered column gives the 95th percentile of the absolute deviation at that sample size. First size gives the smallest grid value within 2.5 points at this percentile, half the original design benchmark. A value of 10 is the lower limit of the grid. SD denotes the sample standard deviation across projects. These assumptions describe precision under a repeat of the pilot mix. They cannot justify the original sample size or rule out new sources of variation.

If independent project contrasts instead had standard deviations of 10, 20 or 30 points, the normal approximation for a 95% half-width of 2.5 points would require 62, 246 or 554 projects, respectively. These values round (1.96 × SD / 2.5) squared up to the next integer. Shared dependencies and nonrandom selection can further limit the precision of any future estimate.

## 5. Reversals, presentation and selected files

A rate pair holds the observation and layout fixed and changes r from 0.1 to 0.9. Repeating a file is necessarily wrong once on the 27 projects with distinct calibration outputs. On the three ambiguous projects the two actions remain equally likely. We retain them in expected loss and omit them from these correctness counts.

**Table S7.7. Informative rate pairs.**

| Profile | Evidence | Valid | Same | Both right | Both wrong | Missing | Invalid |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | Rate | 216 | 180 | 8 | 28 | 0 | 0 |
| Olmo 3 | Posterior | 432 | 312 | 120 | 0 | 0 | 0 |
| Rnj-1 | Rate | 216 | 191 | 11 | 14 | 0 | 0 |
| Rnj-1 | Posterior | 432 | 356 | 41 | 35 | 0 | 0 |
| Gemma 4 | Rate | 216 | 205 | 9 | 2 | 0 | 0 |
| Gemma 4 | Posterior | 432 | 371 | 57 | 4 | 0 | 0 |

Both right and Both wrong require a file switch. There are 216 rate pairs per profile and 432 posterior pairs per profile because the latter use both orders of the probability lines. Pairs involving an absent response take precedence over an invalid label in pair accounting.

**Table S7.8. Number of problems solved in all presentations out of 108.**

| Profile | Rate only | File 0 first | File 1 first | All eight |
| --- | ---: | ---: | ---: | ---: |
| Olmo 3 | 4 | 28 | 20 | 3 |
| Rnj-1 | 2 | 4 | 3 | 0 |
| Gemma 4 | 39 | 39 | 47 | 36 |

The first score requires four correct choices with the rate but no posterior lines. The next two require the same four layouts with the probability for the designated file given first. The final score requires both sets. Each problem fixes a project, one of two observations and one rate. Both letter assignments and both menu orders must succeed.

**Table S7.9. Changes in selected software by profile.**

| Profile | Evidence | Move | Pairs | Changed | Missed | Outputs | Missed % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | Rate | menu | 228 | 31 | 26 | 170 | 10.83 |
| Olmo 3 | Posterior | menu | 456 | 45 | 33 | 248 | 6.88 |
| Olmo 3 | Posterior | row | 456 | 125 | 75 | 708 | 15.62 |
| Rnj-1 | Rate | menu | 228 | 35 | 29 | 181 | 12.08 |
| Rnj-1 | Posterior | menu | 456 | 105 | 74 | 539 | 15.42 |
| Rnj-1 | Posterior | row | 456 | 103 | 80 | 539 | 16.67 |
| Gemma 4 | Rate | menu | 228 | 32 | 23 | 163 | 9.58 |
| Gemma 4 | Posterior | menu | 456 | 75 | 56 | 392 | 11.67 |
| Gemma 4 | Posterior | row | 456 | 43 | 36 | 220 | 7.50 |

Menu means swapping two lines in the menu. Row means swapping the two probability lines. Changed counts physical file changes. Missed counts switches where both pass and hidden output differs. Outputs counts changes among eight paired inputs per valid pair. Missed % gives equal weight to projects. Counts refer to observed pairs, without reweighting. Ambiguous items remain in these rows.

In the example shown in Fig 1, the two complete Olmo 3 user messages differ only on lines 16 and 17. The first replay returns character codes 97, 13, 10 and 98. The second returns 97, 10 and 98. The two strings agree after converting Windows line endings to Unix line endings. S8 includes the exact prompts, selectors, outputs and hashes in Diagnostics/toml_example.json. The five switches in 16 paired displays belong to one library and profile. They share the same two programs and the same set of inputs.

### Secondary checks after the primary estimate

**Table S7.9b. Sensitivity to the choice of profiles.**

| Profiles | H − S | Project interval | Pairs | Switched | Missed |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full panel | −0.75 | −1.31 to −0.19 | 1,368 | 271 | 191 |
| Drop Olmo 3 | 0.16 | −0.54 to 0.86 | 912 | 146 | 116 |
| Drop Rnj-1 | −0.91 | −1.51 to −0.34 | 912 | 168 | 111 |
| Drop Gemma 4 | −1.50 | −2.19 to −0.83 | 912 | 228 | 155 |
| Passed controls | −0.91 | −1.51 to −0.34 | 912 | 168 | 111 |

We kept the original project order and resampling rule. The contrast H − S uses hidden minus stated disagreement in percentage points. The remaining counts refer to paired posterior line exchanges. The two interfaces passing all six controls were Olmo 3 and Gemma 4. Their row repeats the comparison omitting Rnj-1. Limiting the set of models changes the estimand. Treating the unavailable default loader as missing in the original panel instead gives the bounds in section 3.

**Table S7.9c. Correct groups with and without displayed request probabilities.**

| Group | Rows | Groups | Rate | Posterior | Gained | Lost | Retained |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 0 first | 1,296 | 632 | 742 | 210 | 100 | 532 |
| 1 | 1 first | 1,296 | 632 | 733 | 193 | 92 | 540 |
| 1 | Both | 1,296 | 632 | 614 | 121 | 139 | 493 |
| 2 | 0 first | 648 | 272 | 319 | 102 | 55 | 217 |
| 2 | 1 first | 648 | 272 | 319 | 90 | 43 | 229 |
| 2 | Both | 648 | 272 | 265 | 61 | 68 | 204 |
| 4 | 0 first | 324 | 45 | 71 | 33 | 7 | 38 |
| 4 | 1 first | 324 | 45 | 70 | 32 | 7 | 38 |
| 4 | Both | 324 | 45 | 39 | 7 | 13 | 32 |

A single choice, a pair of menu orders with one assignment, or all four layouts make up the group. Counts cover 27 informative projects. The two fixed row orders compare groups of equal size. Both means that each member must succeed under both probability orders, a stricter requirement. Gained and Lost count transitions from failure to success and vice versa. The same original group appears in all three rows at a given size.

**Table S7.9d. Choices of A and correct choices by layout.**

| File A | Menu first | Row first | Olmo 3 | Rnj-1 | Gemma 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | A | Rate only | 36 / 44 | 16 / 54 | 77 / 57 |
| 0 | B | Rate only | 27 / 43 | 19 / 49 | 61 / 55 |
| 1 | A | Rate only | 4 / 54 | 16 / 58 | 59 / 55 |
| 1 | B | Rate only | 7 / 55 | 24 / 52 | 54 / 56 |
| 0 | A | 0 | 38 / 90 | 61 / 51 | 72 / 62 |
| 0 | B | 0 | 35 / 85 | 50 / 58 | 60 / 58 |
| 1 | A | 0 | 0 / 54 | 59 / 53 | 68 / 54 |
| 1 | B | 0 | 3 / 57 | 61 / 59 | 51 / 61 |
| 0 | A | 1 | 8 / 56 | 43 / 49 | 65 / 61 |
| 0 | B | 1 | 7 / 59 | 34 / 58 | 53 / 63 |
| 1 | A | 1 | 29 / 81 | 49 / 53 | 69 / 65 |
| 1 | B | 1 | 18 / 70 | 47 / 57 | 51 / 61 |

Each profile entry reports the number of A replies followed by the number of more probable files selected, out of 108. The more probable file was A in exactly 54 cases per cell. File A and Row first are physical file indices. The first four rows give the rate alone. The next eight cross assignment, menu order and probability order independently. The order in the calibration table and the response schema stay fixed.

**Table S7.9e. Project sensitivity for the posterior line exchange.**

| Outcome | Mean | By project | By dependency | Omit one project |
| --- | ---: | ---: | ---: | ---: |
| File switches | 20.49 | 17.85 to 23.12 | 17.83 to 22.99 | 19.90 to 20.98 |
| Missed switches | 13.26 | 9.72 to 16.74 | 9.42 to 16.31 | 12.57 to 13.72 |
| Output changes | 13.78 | 11.85 to 15.73 | 11.81 to 15.43 | 13.32 to 14.19 |
| Net false passes | 0.39 | −0.56 to 1.39 | −0.63 to 1.61 | 0.06 to 0.57 |

The first two rows give percentages of all paired decisions. Output changes gives the percentage of their withheld outputs that changed. Net false passes is the expected increase in percentage points when the probability for file 0 moves to the second line. Within each project we average over pairs and three profiles, retaining ambiguous observations. Projects with ambiguous examples have eight pairs per profile. Other projects have 16. Equal project weights therefore differ from simply dividing the totals in Table 3.

We used the primary resampling procedure for these exploratory intervals and also resampled the 25 dependency groups. Omit one project gives the range of the remaining means. No additional decision thresholds apply. For each switch, choosing file 0 then file 1 corresponds to selecting the setting in the first probability row both times. Choosing file 1 then file 0 corresponds to the second row both times. The respective counts were 122 and 3 for Olmo 3, 57 and 46 for Rnj-1, 31 and 12 for Gemma 4. A stable file occupies the first row once and the second row once.

## 6. Supplementary schedules

**Table S7.10. Matched comparisons with the original schedule.**

| Mode | Profile | Plan | Valid | Moves | Lost | Bad | Base % | New % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| table | Gemma 4 | 2,076 | 2,076 | 131 | 0 | 0 | 33.42 | 33.73 |
| table | Olmo 3 | 2,076 | 2,076 | 179 | 0 | 0 | 36.73 | 36.00 |
| table | Rnj-1 | 2,076 | 2,076 | 579 | 0 | 0 | 34.60 | 33.56 |
| repeat | Gemma 4 | 404 | 404 | 4 | 0 | 0 | 31.15 | 31.04 |
| repeat | Olmo 3 | 404 | 404 | 5 | 0 | 0 | 34.17 | 34.79 |
| repeat | Rnj-1 | 404 | 404 | 0 | 0 | 0 | 31.04 | 31.04 |
| value | Gemma 4 | 154 | 154 | 16 | 0 | 0 | 32.29 | 32.29 |
| value | Olmo 3 | 154 | 154 | 64 | 0 | 0 | 36.04 | 32.29 |
| value | Rnj-1 | 154 | 154 | 71 | 0 | 0 | 31.04 | 33.96 |
| reason | Olmo 3 Think | 404 | 10 | 1 | 0 | 394 | 34.17 | 100.00 |

Plan counts paired prompts. Valid counts pairs with two valid choices. Moves counts changes of the file among them. Lost and Bad count pairs containing a missing or invalid response, respectively, and can overlap. The last two columns give scored loss on the matched stated-rate items only. A valid choice receives its expected disagreement. An invalid reply receives unit loss. Neither percentage is calculated for an incomplete matched arm.

The table condition removes client code on all 30 projects. The repeat condition reuses the original prompts on P01, P05, P07, P17, P23 and P30. The value condition uses the same six projects, no direct controls, one mapping to the two Boolean settings and two possible orders of the settings. It returns a JSON Boolean. The original letter comparison is restricted to the same physical order and corresponding mapping. The reported labels in the value ledger are converted back to the matching file letters. Raw Boolean responses remain in S8.

The separate reasoning profile uses Olmo 3 Think and permits up to 768 generated tokens, with the same 4,096-token context. Only final text is retained and scored. We parse the final answer even at the length limit. An unparseable reply is invalid. No model rationale is treated as data. The comparator is Olmo 3 Instruct on exactly the same prompts. This is a comparison of interfaces, including their output budgets, on a small subset.

The supplementary runs cannot change the primary decision. Within an allocation, the code-removal, repeat and Boolean schedules share verified model files. Each starts a new service and has its own application-level launch and completion ledger. The reasoning schedule has its own allocation.

A second interruption affected monitoring of Olmo 3 Think. We recovered the original ledger with 404 launches and 404 terminal records. The run ended at 20:48:03 UTC, before the 21:30 cutoff. We did not rerun any of these prompts.

### Repeating the same paired comparison

For each pair of presentations, four selections are available when both answers in both runs are valid. We counted whether the file changed in neither run, one run or both. The extra classification in REPEATS.md was specified locally after seeing the first two profiles and before collecting repeats. The six projects themselves were registered.

**Table S7.10b. Reproducibility of a file switch under the same display change.**

| Arm | Move | Sets | None | First | Next | Same | Opp. | Missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hidden | Letters | 66 | 35 | 0 | 1 | 30 | 0 | 22 / 22 |
| Hidden | Assignment | 66 | 31 | 0 | 1 | 34 | 0 | 24 / 24 |
| Hidden | Menu | 66 | 59 | 0 | 1 | 6 | 0 | 4 / 4 |
| Posterior | Letters | 264 | 128 | 1 | 2 | 133 | 0 | 100 / 100 |
| Posterior | Assignment | 264 | 114 | 3 | 0 | 147 | 0 | 112 / 114 |
| Posterior | Menu | 264 | 210 | 3 | 0 | 51 | 0 | 34 / 36 |
| Posterior | Rows | 264 | 211 | 2 | 1 | 50 | 0 | 30 / 32 |
| Rate | Letters | 132 | 68 | 1 | 2 | 61 | 0 | 39 / 40 |
| Rate | Assignment | 132 | 60 | 1 | 2 | 69 | 0 | 45 / 46 |
| Rate | Menu | 132 | 107 | 2 | 1 | 22 | 0 | 18 / 20 |

First and Next are switches only in the main or repeat run. Same and Opp. count switches in both runs in the same or opposite direction. Missed gives the number of same-direction switches where both files pass and differ on a withheld input, divided by the number of original switches with that property among valid sets. Zero over zero is undefined. Rows overlap. The six projects and three profiles do not constitute independent replications of the full experiment.

In an exploratory breakdown by row position, 35 original switches on this subset selected the first probability row twice and 17 selected the second row twice. The repeat reproduced 34 and 16 of those patterns, respectively. Including switches seen only in the repeat or in the opposite direction, its totals were 35 first and 16 second.

### Decisions and the response budget

**Table S7.10c. Scored loss in the original and matched additional prompts.**

| Mode | Profile | H base | H new | S base | S new | P base | P new |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| table | Gemma 4 | 34.17 | 34.17 | 33.42 | 33.73 | 31.50 | 30.92 |
| table | Olmo 3 | 34.17 | 34.17 | 36.73 | 36.00 | 27.18 | 27.09 |
| table | Rnj-1 | 34.17 | 34.17 | 34.60 | 33.56 | 34.00 | 33.70 |
| repeat | Gemma 4 | 32.29 | 32.29 | 31.15 | 31.04 | 29.48 | 29.48 |
| repeat | Olmo 3 | 32.29 | 32.29 | 34.17 | 34.79 | 25.62 | 25.21 |
| repeat | Rnj-1 | 32.29 | 32.29 | 31.04 | 31.04 | 32.24 | 32.24 |
| value | Gemma 4 | 32.29 | 32.29 | 32.29 | 32.29 | 30.31 | 30.94 |
| value | Olmo 3 | 32.29 | 32.29 | 36.04 | 32.29 | 23.33 | 29.27 |
| value | Rnj-1 | 32.29 | 32.29 | 31.04 | 33.96 | 33.12 | 29.48 |
| reason | Olmo 3 Think | 32.29 | 100.00 | 34.17 | 100.00 | 25.62 | 99.49 |

The pairs of columns give percentages for the hidden rate (H), stated rate (S) and stated rate with posterior lines (P). The base comparison uses the identical design cells in the primary schedule. Within each arm, projects have equal weight. An invalid answer receives unit loss. A dash marks an unavailable estimate. The Think comparison uses the Instruct profile as its base.

**Table S7.10d. Response limits and matched valid selections for Olmo 3 Think.**

| Task | Plan | Limit | Both | Invalid | Lost | Kept % | Base % | Think % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Copy | 48 | 23 | 23 | 40 | 0 | 16.67 | 12.50 | 0.00 |
| Named | 48 | 44 | 44 | 47 | 0 | 2.08 | 0.00 | 0.00 |
| Hidden | 44 | 44 | 44 | 44 | 0 | 0.00 | — | — |
| Rate | 88 | 88 | 88 | 88 | 0 | 0.00 | — | — |
| Posterior | 176 | 175 | 175 | 175 | 0 | 0.52 | 1.25 | 1.25 |

Limit counts responses with a length finish code. Both counts those also invalid. Invalid includes any received final answer the parser rejected. Lost counts missing replies. Kept is the fraction of planned weight with valid selections from both Olmo profiles. We renormalized that weight to compute the last two percentages. They measure error for controls and expected mismatch for inference. A dash means no retained weight. The retained prompts can differ systematically from the others.

No choice was available on any of the 44 hidden or 88 stated-rate questions. A score of 100% in those conditions counts the unit penalty on every trial. The single usable posterior response was on P30. That one prompt represents 0.52% of the posterior weight. The two profiles chose the same file on it. Their only difference among the ten jointly valid pairs was on a letter-copy control.

The raw response audit in verify_counts.py found an empty final field on all 374 length stops. Each reported 768 generated tokens. Of 30 calls with a stop code, 20 also returned an empty field. Finish codes alone cannot identify the cause. We retained the original parsing rule and made no further attempts.

This exploratory check was specified locally during startup of the additional schedules, after the primary results. A second calculation used physical file indices and integer units of one eightieth. It reproduced the paired counts and complete project losses. Treating missing and invalid selections as unknown gives the following ranges for Think, in percent. Hidden 0.00 to 100.00, Rate 0.00 to 100.00, Posterior 0.01 to 99.49. These are arithmetic bounds, without resampling. They do not predict the effect of a longer response budget. S8 File contains the complete format_checks.csv table.

### Comparing changes across the same inference items

**Table S7.10e. File changes on the inference items common to four runs.**

| Profile | Plan | Valid | Repeat | No code | Boolean | Stable | No code* | Boolean* |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | 154 | 154 | 3 | 25 | 64 | 151 | 24 | 63 |
| Rnj-1 | 154 | 154 | 0 | 52 | 71 | 154 | 52 | 71 |
| Gemma 4 | 154 | 154 | 4 | 12 | 16 | 150 | 10 | 13 |
| All | 462 | 462 | 7 | 89 | 151 | 455 | 86 | 147 |

Each row uses a common set of inference prompts from the six repeat projects with file 0 assigned to A in the original. Valid requires four usable selections. Repeat, No code and Boolean count changes from the original. Stable counts unchanged repeats. The starred columns count changes in the two alternative formats among these stable cases. The additional Think profile is outside this comparison. This descriptive analysis followed inspection of the first two profiles. Differences in recording time or hardware may also contribute. FORMATS.md and format_overlap.csv give the matching rule and breakdown by task.

### Does the same probability swap matter without the client code?

**Table S7.10f. File switches when probability lines trade places, with and without client code.**

| Profile | Sets | Valid | Neither | With | Without | Same | Opp. | Missed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | 456 | 456 | 292 | 31 | 39 | 94 | 0 | 56 / 75 |
| Rnj-1 | 456 | 456 | 297 | 75 | 56 | 19 | 9 | 16 / 80 |
| Gemma 4 | 456 | 456 | 390 | 32 | 23 | 11 | 0 | 9 / 36 |
| All | 1368 | 1368 | 979 | 138 | 118 | 124 | 9 | 81 / 191 |

We matched the same two orders of the probability lines across two versions of the prompt. Each valid set contains four selections. With and Without count switches confined to that version. Same and Opp. count switches in both versions in the same or opposite direction. Missed gives same-direction switches over original switches when both files passed and differed on a withheld input. Each pair counts once. Removing code changes message length and leaves setting values and example outputs available. This exploratory comparison followed inspection of the first two profiles. SOURCE_CHECK.md describes the matching.

## 7. Output representation and test selection

We used an explicit client call as the oracle for each setting. We counted a value and an exception as different, and distinguished exception classes. Native comparisons preserve the specified output type and representation. They do not infer that every different byte or character matters to the recipient.

**Table S7.11. Withheld input pairs distinguishable after reading a serialized result.**

| Client | Inputs | Serialized | Parsed | Ignoring map order |
| --- | ---: | ---: | ---: | ---: |
| hjson | 8 | 5 | 1 | 0 |
| html5lib | 8 | 8 | 0 | 0 |
| json5 | 8 | 5 | 0 | 0 |
| tomli-w | 8 | 6 | 1 | 1 |
| tomlkit | 8 | 5 | 0 | 0 |

Serialized compares returned output text. Parsed compares typed values with order preserved or the chosen HTML tree representation. The final column repeats this comparison after disregarding mapping-key order recursively. This is a sensitivity analysis over different receivers. It provides no basis for dropping a primary outcome.

### Checking P03 against strings from a separate test suite

We took all 262 expected outputs under tests/valid in toml-test v2.2.0, including both specification versions. We extracted string values recursively, omitting key names. The 464 occurrences in 131 fixtures represented 237 distinct strings. Excluding the empty string left 457 occurrences of 236 strings in 127 fixtures. Each string became the sole value of a document written by our two P03 files. This check reuses test data. It does not evaluate the original documents for conformance.

**Table S7.11b. File choices and exact string preservation on the 236 additional strings.**

| Profile | Pairs | False | True | F to T | T to F | Losses | Restorations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | 16 | 17 | 15 | 5 | 0 | 15 | 0 |
| Rnj-1 | 16 | 9 | 23 | 4 | 1 | 12 | 3 |
| Gemma 4 | 16 | 16 | 16 | 0 | 0 | 0 | 0 |

False and True count choices across both presentations. The next columns count changes when the probability for False moves from first to second. Losses and restorations count changes in exact preservation among 16 pairs × 236 strings per profile. Three strings account for every change. The same choices recur across the strings. Neither these combinations nor the two readers supply independent observations.

The two writers produced different documents for 25 new strings. Both readers recovered each original under False. All 3 new strings with a carriage return immediately before a line feed lost that carriage return under True. The change affected 4 occurrences across 3 fixtures. No other value changed, no reader raised an exception and no type changed. Reversing the order reproduced all measurements. Results including the empty string were identical except for the denominator. S8 gives per-string digests, measurement times, four summaries and the link to all 48 pairs.

### Drawing alternative checks from the registered inputs

**Table S7.12. Fraction of alternative test sets that miss every difference.**

| Checks drawn | Projects | Miss all % | Detect at least one % |
| --- | ---: | ---: | ---: |
| 1 | 30 | 31.67 | 68.33 |
| 2 | 30 | 10.36 | 89.64 |
| 3 | 30 | 3.51 | 96.49 |
| 4 | 30 | 1.76 | 98.24 |
| 5 | 30 | 1.25 | 98.75 |
| 6 | 30 | 0.83 | 99.17 |
| 7 | 30 | 0.42 | 99.58 |

For each project and set size k we enumerated all k-element subsets of the eight withheld inputs. If d of the eight inputs distinguish the files, the miss fraction equals the number of ways to choose k from 8 − d divided by the number of ways to choose k from 8. We averaged the fractions equally across the 30 projects. No check was drawn from production or substituted for the fixed check.

### How often does a passing choice disagree on another call?

We asked this question after examining the main results. Let W denote disagreement on a randomly selected withheld input and C agreement on the fixed check. Both comparisons use the same request. For every project, conditional on an incorrect choice, the proportion of disagreements is the number of distinguishing inputs divided by eight. We multiplied this fraction by the false pass probability in that project. As a cross-check, the joint probability is zero if the separate check distinguishes the files and equals total disagreement otherwise.

**Table S7.12b. Disagreements on withheld calls, split by the fixed check.**

| Choice | All | Fail | Pass | W given C | 95% interval | C given W | 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Hidden | 34.17 | 11.67 | 22.50 | 26.47 | 21.47 to 30.79 | 65.85 | 47.62 to 83.53 |
| Rate | 34.92 | 11.86 | 23.06 | 27.20 | 22.00 to 31.76 | 66.03 | 47.80 to 83.75 |
| Posterior | 30.89 | 10.94 | 19.95 | 23.23 | 18.67 to 27.21 | 64.57 | 46.19 to 82.61 |
| Rate rule | 9.33 | 4.83 | 4.50 | 4.84 | 3.71 to 5.88 | 48.21 | 29.00 to 75.00 |

Entries are percentages. All is the probability of W. Fail and Pass split that probability over choices failing and passing the fixed check. W given C measures mismatch among calls on passing choices. C given W is the share of disagreements that passed the check. Each is a ratio after averaging across the workload. We resampled whole projects and recomputed both ratios in each of 10,000 draws. The first three rows average the three model profiles. The final row uses the simple rule with the rate stated.

**Table S7.12c. Change in the joint probability of passing and disagreeing after exchanging the posterior lines.**

| Profile | Pairs | Missed | Higher | Lower | Tied | Signed | Absolute |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Olmo 3 | 456 | 75 | 46 | 29 | 0 | 1.79 | 8.33 |
| Rnj-1 | 456 | 80 | 42 | 38 | 0 | 0.42 | 8.33 |
| Gemma 4 | 456 | 36 | 11 | 25 | 0 | −1.52 | 3.69 |
| All | 1,368 | 191 | 99 | 92 | 0 | 0.23 | 6.78 |

Moving the probability for file 0 from first to second raises, lowers or preserves expected disagreement in the indicated number of missed switches. The two final columns give the mean change and mean absolute change in the joint probability, in percentage points. They include all pairs, with zeros for unchanged choices or checks that distinguish the files. They weight projects and profiles equally. These outcomes measure the extent of a change across inputs. The directional counts in Table 3 of the article instead ask whether any output differs.

## 8. Matching decisions to earlier records

The retrospective extractor reconstructs the original prompt and joins it to a recorded request. It retains the original identifiers. A separate count uses the masked choice file. The two named Qwen2.5 profiles contributed two displays of 960 inference responses and two sets of 480 controls each. We counted only the 1,920 matched inference pairs for the comparison of gains. The 1,920 B-first answers count both members of 960 of those pairs.

**Table S7.13. Changes in individual decisions and in complete sets of four.**

| Profile | Rate | Post. | Four R | Four P | Gain | Loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| SmolLM2 360M | 480 | 480 | 0 | 0 | 0 | 0 |
| Granite 4.0 350M | 475 | 478 | 0 | 0 | 0 | 0 |
| Qwen2.5 Coder 1.5B | 480 | 480 | 0 | 0 | 0 | 0 |
| Qwen2.5 0.5B | 483 | 481 | 0 | 0 | 0 | 0 |
| Qwen2.5 Coder 0.5B | 480 | 480 | 0 | 0 | 0 | 0 |
| Qwen2.5 1.5B | 479 | 481 | 1 | 0 | 0 | 1 |
| Qwen2.5 7B | 488 | 528 | 0 | 0 | 0 | 0 |
| Qwen2.5 Coder 7B | 493 | 574 | 0 | 0 | 0 | 0 |
| Qwen2.5 14B | 493 | 603 | 104 | 96 | 5 | 13 |
| Qwen2.5 Coder 14B | 480 | 632 | 63 | 27 | 6 | 42 |
| Granite 3.3 2B | 482 | 570 | 58 | 38 | 10 | 30 |
| Granite 3.3 8B | 440 | 679 | 9 | 43 | 36 | 2 |
| Mistral 7B | 440 | 686 | 29 | 83 | 61 | 7 |
| Mistral NeMo 12B | 480 | 503 | 2 | 0 | 0 | 2 |
| Phi-4 14B | 518 | 596 | 23 | 1 | 0 | 22 |

Rate and Post. are correct decisions out of 960 before and after the probabilities were added. Four R and Four P give complete successes out of 240. Gain and Loss refer to entire groups. Qwen2.5 includes the general and Coder variants. The archived Mistral, Granite and other profiles retain their original settings. S4 File gives the full tags, quantization and hardware records.

**Table S7.13b. Changing the representation of the five model groups.**

| Tag prefix | N | Pass | Single | Four | Rest single | Rest four |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen2.5 | 8 | 2 | 4.99 | −2.34 | 10.07 | 2.62 |
| Granite | 3 | 0 | 11.46 | 1.94 | 6.34 | −0.52 |
| Mistral | 2 | 0 | 14.01 | 10.83 | 6.34 | −1.70 |
| Phi-4 | 1 | 0 | 8.12 | −9.17 | 7.31 | 0.62 |
| SmolLM2 | 1 | 0 | 0.00 | 0.00 | 7.89 | −0.03 |

N counts profiles. Pass counts those meeting the 75% copy and named control screen. Single and Four give the change in percentage points after adding posterior probabilities, first for individual decisions and then for decisions correct under all four presentations. The last two columns omit the listed group and give each remaining profile equal weight. We group tags by name, keeping the general and coding Qwen2.5 variants together, both Granite generations together, and Mistral and Mistral NeMo together.

Weighting each of the five groups equally gave a change of 7.72 points for single decisions (95% namespace interval 7.14 to 8.28) and 0.25 points for all four presentations (−0.81 to 1.35). Full results appear in profile_weights.csv. The identical endpoints for SmolLM2 reflect the observed data in that single profile. They do not bound variation on other projects. These retrospective groups serve to vary weights. They cannot establish that architectures are independent or explain the group differences.

**Table S7.14. Effect of displaying posterior probabilities by first menu letter.**

| Profile | First | Gain | 95% interval | Better | Tied | Worse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder 7B | A | 16.88 | 14.55 to 19.21 | 53 | 7 | 0 |
| Coder 7B | B | 0.00 | 0.00 to 0.00 | 0 | 60 | 0 |
| General 7B | A | 8.33 | 6.25 to 10.42 | 32 | 28 | 0 |
| General 7B | B | 0.00 | 0.00 to 0.00 | 0 | 60 | 0 |
| All 15 | A | 12.56 | 11.79 to 13.36 | 60 | 0 | 0 |
| All 15 | B | 2.17 | 1.58 to 2.73 | 49 | 5 | 6 |

Entries give the change in single-choice accuracy in percentage points across 60 installations. We resampled 54 repository namespaces. The last three columns count installations, carrying all profiles in a group together. The posterior lines followed the menu in this experiment, so the contrast cannot separate changes to their order.

The exploratory grouping motivated by the supplied script fixes the observation and the rate. With two letters and two possible menus, each single answer affects exactly one pair of menus and one group of four presentations. There is no reason for the count of switches to equal the count of new complete groups. In particular, an item gain can turn a group with no correct answers into one with one correct answer.

### Seven earlier installations with recorded executions

**Table S7.15. Matched changes in the independent row-order experiment.**

| Display | Move | Files | Any | Outputs | % | 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| literal prior | Menu | 184 | 166 | 488 | 7.26 | 4.38 to 9.70 |
| literal prior | Rows | 72 | 64 | 196 | 2.92 | 1.34 to 4.61 |
| literal posterior | Menu | 228 | 198 | 595 | 8.85 | 5.39 to 11.96 |
| literal posterior | Rows | 188 | 156 | 467 | 6.95 | 4.18 to 9.36 |
| symbol prior | Menu | 116 | 102 | 309 | 4.60 | 2.62 to 6.49 |
| symbol prior | Rows | 98 | 90 | 265 | 3.94 | 2.41 to 5.22 |
| symbol posterior | Menu | 174 | 145 | 451 | 6.71 | 3.71 to 9.57 |
| symbol posterior | Rows | 182 | 155 | 475 | 7.07 | 4.15 to 9.81 |

Each row includes 1,680 pairs and 6,720 input comparisons across the same seven installations. Files counts switches and Any counts pairs with a difference on at least one input. Percentages and intervals describe individual input comparisons. Literal and symbol identify the two representations in the original tasks. Prior and posterior identify which probabilities were displayed. Rows refers to exchanging the two probability statements. The four comparisons using each axis share observations.

We formed all 823,543 ordered samples of seven installations with replacement, keeping the original pairing and every profile in the same sample. We reported the empirical 2.5th and 97.5th percentiles. This calculation removes Monte Carlo variation from the resampling step. It cannot solve the problem of having only seven installations.

To test for a possible missed error we held the requested setting fixed and checked whether one input would pass under both candidates while another would pass under just one. The test is existential over ordered pairs of inputs. It differs from the single fixed check in the registered experiment. The MessagePack illustration applies the recorded choice to bytes from the candidates and decodes them again. S8 File also gives the original trace identifiers, observed bytes and decoded outcomes.

### A round-trip check from an existing client

We extracted literals from the serialization tests in Kombu 5.6.0 and verified that its stored message decoded to the expected object. Using msgpack 1.1.2 we encoded the object again with either setting, then compared the values recovered by Kombu with the one recovered from the stored message. For the remaining rows the target was the original typed input. We used no broker or external service.

**Table S7.15a. Encoded length and agreement after reading through Kombu.**

| Input | Bytes T | Bytes F | Read T | Read F |
| --- | ---: | ---: | ---: | ---: |
| Public object | 156 | 158 | Same | Same |
| Binary | 4 | 3 | Same | Error |
| Text | 34 | 35 | Same | Same |
| Mapping | 12 | 11 | Same | Changed |
| Integers | 8 | 8 | Same | Same |

T means use_bin_type=True, the explicit setting used by Kombu. F is a hypothetical substitution with False. Same means agreement at the receiver. Changed means a different type or value. Error denotes a DecodeError wrapping a UnicodeDecodeError. The first row tests the equality from the public test. The other four rows retain the inputs of the archived comparison in Fig 4. Both encodings reproduced every corresponding archived byte sequence on those four inputs. A second process reversing both input order and candidate order reproduced every measurement.

This example was selected after the earlier MessagePack results were known. It measures the reach of one assertion under a controlled substitution. The code for Kombu remained unchanged. S8 File includes fingerprints, the two receipts, the versions and instructions for repeating the calls in KOMBU.md.

## 9. Public test files and input sensitivity

### Separate receiver check on released HTTPX packages

We sent the two historical payloads and four constructed controls to a WSGI application written for this analysis. Each wheel ran the six inputs in forward and reverse order in fresh processes. The comparison concerns six inputs and two versions. Repetitions do not add cases. We verified the bodies against the saved assertions and checked decoded values separately. No live request left the process. This check followed inspection of the Starlette change and was outside the repository protocols.

**Table S7.15b. Request bodies received in the application.**

| Input | Assertions | 0.27.2 bytes | 0.28.0 bytes | Text differs | Value differs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct body | 1 | 16 | 15 | Yes | No |
| Nested string | 2 | 12 | 11 | Yes | No |
| Empty array | 0 | 2 | 2 | No | No |
| Two integers | 0 | 6 | 5 | Yes | No |
| One Greek letter | 0 | 10 | 6 | Yes | No |
| Letter and integer | 0 | 13 | 8 | Yes | No |

Assertions counts the edited checks associated with the input. Two checks share one request. All 12 combinations of input and version agreed across execution orders. Two initialization failures before any request required loading a standard Python module earlier and supplying certificate data as files. HTTPX.md in S8 File records the changes. The two released packages were used only in this retrospective example. The corpus measurements below use a static reconstruction of each encoding policy.

### Selection and timing

The first comparison used 14 release archives. We kept it separate after its predicted direction failed. The next search drew public snapshots from three frames, first R for topics, then E for JSON assertions and T for operation names. Projects retained their earliest assigned position. The roster was fixed before retrieving archives. Search results and source snapshots can refer to different revisions.

On 22 December (UTC), local records place the second plan at 07:01:35, the first stored search page at 07:02:21 and the first archive attempt at 07:44:22. The public GitHub commit is dated 12:33:52. By then 373 positions already had acquisition records. The initial cutoff was 12:45:50. Eligibility counts were known during collection. Local file metadata dates the saved interim summary to 12:47:12. We have no separate timestamp for first viewing the estimates.

We knew the interim results before recording the continuation at 13:20:50. The last attempt ended at 17:20:31. A total of 428 positions were handled locally and 272 on a remote CPU. We retained rank order, the archive and source limits, and the original static extraction rules. No project was replaced.

We read archives of at most 32 MiB. The source limit was 512 KiB per eligible file and 64 MiB for tests, with a separate 64 MiB for other Python source. A failed parse could exclude a file from a completed scan. We did not build, import or execute any target repository. S9 File identifies the search terms, eligibility checks, commits and contributing locations.

**Table S7.16. From repository positions to usable expectations.**

| Frame | Tried | Scans | Test errors | Other errors | Any | Eligible | Cases |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R | 120 | 120 | 42 | 144 | 16 | 9 | 30 |
| E | 420 | 286 | 222 | 1195 | 157 | 74 | 466 |
| T | 160 | 117 | 37 | 282 | 4 | 2 | 8 |

Errors counts files with a parse failure. Any counts projects with at least one expected byte string and Eligible requires two distinct normalized payloads. Cases counts distinct byte strings within eligible projects. Unavailable projects may have had different conventions.

### Holding out JSON payloads

For each fixture we remove every expectation with the same normalized payload, even if its spacing, escaping or file differs. On the remaining examples we compare legacy and compact encoding errors, breaking ties in favor of compact. We then score the held-out byte strings separately. Projects receive equal weight. The condition involves knowledge of the expected payload. It tests the representation of a supplied value.

**Table S7.17. Later E ranks 374–540 under additional exclusions.**

| Restriction | Projects | Cases | C % | Local % | Gain | 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 13 | 74 | 57.41 | 42.71 | 14.71 | −6.96 to 39.19 |
| New payload | 6 | 21 | 65.28 | 56.25 | 9.03 | −27.78 to 50.69 |
| New owner | 11 | 59 | 61.21 | 43.83 | 17.38 | −7.73 to 45.87 |
| Both | 6 | 21 | 65.28 | 56.25 | 9.03 | −27.78 to 50.69 |

New payload removes normalized values seen in the original releases or the first 373 positions. New owner removes projects with an owner in the first 373. We recompute eligibility and training sets after each filter. Dashes indicate unavailable estimates. As in the public plan, fewer than 20 eligible projects or fewer than ten changing projects makes a comparison sparse.

**Table S7.18. Alternative comparisons on available E projects.**

| Selection | Projects | Cases | C % | Local % | Gain | Best % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Five payload groups | 32 | 356 | 39.64 | 16.32 | 23.32 | 3.39 |
| No shared test blobs | 65 | 333 | 50.08 | 22.96 | 27.12 | 7.05 |
| File holdout | 56 | 477 | 44.27 | 31.60 | 12.67 | 2.77 |
| Linked assertions | 25 | 136 | 23.67 | 13.00 | 10.67 | 9.33 |
| Unseen payloads | 74 | 465 | 46.42 | 21.92 | 24.50 | 6.20 |

C is compact error and Local is error using other expectations. Gain is their difference in points. Best is the error if one could choose the better candidate for every individual fixture with knowledge of its expected bytes. It is a lower bound for these two choices. File holdout removes the evaluation path as well as its normalized payload. It counts distinct path–expectation pairs.

The equally weighted difference by owner was 26.28 points and the difference giving equal weight to fixtures was 25.11 points. Breaking ties in favor of legacy gave 27.38 points. Leaving out one eligible project at a time gave 23.47 to 25.52 points. Selecting the constant convention on all other projects instead of fixing compact gave a difference of 24.50 points in favor of the local rule when positive.

### Are the file comparisons independent?

The file holdout changes which projects and examples qualify. We therefore rescored exactly 477 path–fixture pairs in 56 projects using both rules. Removing the evaluated payload alone gave 19.78% error. Also removing the rest of the evaluated file gave 31.60%. The file holdout corrected one error and introduced 76. One group of 11 projects linked by identical tests contributed 66 of the new errors. This paired analysis followed inspection of both holdouts.

**Table S7.18b. Effect of counting shared test files together.**

| Files | Method vs reference | Projects | Groups | Cases | Gain | Group interval | Equal |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All | All vs compact | 74 | 63 | 466 | 24.50 | 13.46 to 38.05 | 27.19 |
| All | Payload vs compact | 56 | 45 | 477 | 24.49 | 11.90 to 40.97 | 28.25 |
| All | File vs compact | 56 | 45 | 477 | 12.67 | −8.95 to 37.89 | 23.79 |
| All | File vs payload | 56 | 45 | 477 | −11.81 | −23.54 to −0.35 | −4.46 |
| Unique | All vs compact | 65 | 65 | 333 | 27.12 | 15.89 to 39.08 | 27.12 |
| Unique | Payload vs compact | 47 | 47 | 332 | 28.11 | 15.11 to 41.23 | 28.11 |
| Unique | File vs compact | 47 | 47 | 332 | 23.41 | 9.30 to 37.39 | 23.41 |
| Unique | File vs payload | 47 | 47 | 332 | −4.71 | −10.38 to 0.00 | −4.71 |

All vs compact applies the original payload rule to all eligible projects for the stated file filter. The other three comparisons use identical path–fixture pairs. Payload removes all occurrences of the evaluated content. File also excludes the evaluated path from training. Positive gains in percentage points favor the first method named. Unique removes files whose full test digest also occurs in another sampled repository and repeats eligibility and scoring.

In this exploratory analysis, two contributing projects are connected when a byte-identical test file supplies an assertion to both. We retained transitive links, gave unconnected projects their own groups and drew whole groups with replacement. We used 10,000 draws in order of the first repository name in each group, using Python Random(20261222).choices and ranks 250 and 9,750. Within each draw we kept projects equally weighted. Equal gives each group mean equal weight instead. Related files with even a single byte changed can evade this check.

### Other repository measurements

**Table S7.19. Literal request bodies under two encodings.**

| Frame | Projects | Inputs | Bytes | Parsed | Bytes % | Parsed % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R | 30 | 358 | 350 | 0 | 93.41 | 0.00 |
| E | 135 | 11,246 | 11,117 | 0 | 93.64 | 0.00 |
| T | 13 | 897 | 889 | 0 | 90.26 | 0.00 |

We retained literal arrays and objects with a supported representation and compact encoding up to 4,096 bytes. The count columns report how many distinct request bodies within projects differ in bytes or in the decoded result. The two percentages average project fractions. S9 File separates escaping from separator spaces, and includes a rotating subsample of up to 200 examples per frame. Neither a wire difference nor the presence of an assertion proves a migration broke a test.

**Table S7.19b. Which public JSON expectations did the released HTTPX clients match?**

| Frame | Projects | Inputs | Both | Older | Newer | Neither | Paired | Requests |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| R | 9 / 9 | 30 / 30 | 2 | 13 | 14 | 1 | 2 | 8 / 8 |
| E | 74 / 74 | 466 / 466 | 35 | 183 | 232 | 16 | 28 | 67 / 71 |
| Later E | 13 / 13 | 74 / 74 | 7 | 34 | 29 | 4 | 5 | 2 / 2 |
| T | 2 / 2 | 8 / 8 | 0 | 4 | 3 | 1 | 0 | — |
| Total | 85 / 85 | 504 / 504 | 37 | 200 | 249 | 18 | 30 | 75 / 79 |

Projects gives complete over eligible projects. Inputs gives observed over planned expectations. Older and Newer count matches confined to HTTPX 0.27.2 and 0.28.0, respectively. Paired counts complete projects with one expectation met by both clients and another, with different normalized content, met by just one. Requests gives the number of actual request literals that produced different bytes over those measured in the same files. A dash means there were no eligible requests. Later E belongs to E and is counted once in the total.

We grouped 325 source locations by 249 file hashes, checked file bytes against the earlier extraction and recovered literals at the recorded syntax positions. Both clients posted each of 583 inputs to our local echo application in two orders, for 2,332 calls. Of these inputs, 0 produced bytes inconsistent with the predicted encodings, 0 had a different classification from S9, 0 failed to preserve the decoded value or key order and 0 gave a different measurement on repetition. This exploratory check followed inspection of S9. S8 retains the input identifiers, hashes, lengths and recovery procedure in HTTPX_PUBLIC.md. The request subset is restricted to the same files. Correspondence with a particular assertion is not assumed.

**Table S7.19c. Sensitivity of the paired HTTPX example to empty inputs and copied tests.**

| Filter | Projects | Inputs | Both | Empty | Paired | Same file |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All | 85 | 504 | 37 | 30 | 30 | 6 |
| Unshared | 76 | 371 | 20 | 19 | 19 | 6 |
| Nonempty | 77 | 466 | 7 | 0 | 7 | 1 |
| Both filters | 68 | 344 | 1 | 0 | 1 | 1 |

Unshared removes occurrences in files that contributed expectations to more than one project. Nonempty excludes empty arrays and objects. We retained projects with two or more distinct normalized payloads after filtering. Both counts expectations matched by both encoders. Empty counts the empty inputs among those matches. Paired has the meaning in Table S7.19b. Same file counts projects with such a pair in one source file. We chose these exclusions after inspecting the total paired count.

Of 16 expected values that were arrays of length one, seven matched both clients. The other nine did not. All four request literals giving identical bytes under both versions were empty containers. These additional descriptions use the outermost container only. Nested values can require further separators.

**Table S7.20. Predicting an explicit ensure_ascii setting across files.**

| Frame | Projects | Calls | True % | False % | Other % | Local % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| R | 9 | 128 | 100.00 | 0.00 | 0.00 | 0.00 |
| E | 136 | 7,512 | 90.04 | 9.96 | 9.96 | 8.54 |
| T | 39 | 2,312 | 88.64 | 11.36 | 11.36 | 4.08 |

We predict an explicit Boolean argument in a different source file of the same project. The columns give project-averaged error rates of the two constants, a majority from other projects and a majority of calls in the remaining files of that project. Ties favor True. S9 File also counts omitted arguments as the default in a separate analysis. Written settings need not match what a programmer wanted.

### Changing the input weights for archived choices

**Table S7.21. Which observed inputs distinguish two settings?**

| Operation | Projects | Inputs | Distinct | Equal project % | Pooled % | Previous % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| json.dumps | 35 | 968 | 37 | 6.69 | 3.82 | 50.00 |
| html.escape | 2 | 2 | 1 | 50.00 | 50.00 | 50.00 |
| base64.b64encode | 14 | 46 | 3 | 9.82 | 6.52 | 50.00 |
| shlex.split | 5 | 30 | 0 | 0.00 | 0.00 | 50.00 |
| urllib.parse.parse_qsl | 0 | 0 | 0 | — | — | 50.00 |
| io.StringIO | 13 | 50 | 0 | 0.00 | 0.00 | 50.00 |
| builtins.sorted | 4 | 9 | 9 | 100.00 | 100.00 | 50.00 |
| unicodedata.normalize | 0 | 0 | 0 | — | — | 50.00 |
| itertools.accumulate | 1 | 1 | 1 | 100.00 | 100.00 | 100.00 |
| statistics.quantiles | 0 | 0 | 0 | — | — | 50.00 |

Distinct counts inputs on which the outputs differ. Each percentage uses its own denominator. Project weighting first averages input indicators within project and operation. Pooled gives each input equal weight within its operation. Previous uses the original four constructed inputs for that operation. The static extractor omitted those four inputs and the calibration example. The main text also reports the raw proportion across all 1,106 project–operation–input combinations. Sorting and accumulation supply just ten combinations, all of which distinguish the settings. Giving their operations the same weight as JSON serialization increases the overall estimate.

We held the archived choices, evidence and rate fixed. On each distinguishing input, a choice of the more likely request costs 0.1 and a choice of its opposite costs 0.9. Otherwise both cost zero. Invalid answers cost one. These calculations ask what the same choices would cost on a different input distribution. S9 File reports all profile and operation results, including the sensitivity to deleting operations.
