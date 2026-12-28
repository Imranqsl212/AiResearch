# AiResearch · Choosing Python defaults from noisy examples

**Does stating how reliably an example reflects a request help language models choose a Python default?** On this panel the answer was negative. Each reply selected one of two client files. The outcome was expected disagreement with an explicit call on eight withheld inputs, with equal weights for projects and model profiles.

[Journal draft](paper/xq6eu_tse/output/pdf/manuscript.pdf) · [Technical appendix](paper/xq6eu_tse/output/pdf/appendix.pdf) · [Research status](RESEARCH_STATUS.md) · [Current review in Russian](FINAL_TSE_REVIEW.md) · [Scientific audit](ELITE_RESEARCH_AUDIT.md) · [Reproduction guide](paper/xq6eu_tse/REPRODUCE.md) · [Claims and sources](paper/xq6eu_tse/CLAIMS.md) · [Differences from the earlier draft](paper/xq6eu_tse/VERSIONS.md)

| Implemented condition | Decisions excluding direct controls | Expected mismatch |
|---|---:|---:|
| Reliability hidden | 684 | 34.17% |
| Reliability stated | 1,368 | 34.92% |
| Reliability and posterior stated | 2,736 | 30.89% |

The [prespecified contrast](paper/xq6eu_tse/results/contrasts.csv) is hidden minus stated, **−0.75 percentage points**. The 95% paired project bootstrap interval is −1.3125 to −0.1944 points. The entire interval favors hiding the rate for the implemented configurations. Disclosure helped on 7 projects, hurt on 14 and tied on 9. H1 lacks support. The posterior condition is secondary. The [registered plan](https://doi.org/10.17605/OSF.IO/XQ6EU) covers this single experiment. Its collection window closed on 22 December 2026. All five [file commitments](paper/xq6eu_tse/evidence/registration.json) match. The new draft uses the same model replies as the earlier author edition.

**What accounts for the sign?** In a [retrospective analysis](paper/xq6eu_tse/H1_MECHANISM_ANALYSIS.md) the same 684 hidden choices supply 1,368 matched comparisons. Files changed 158 times. The 66 improvements changed 341 withheld calls, the 82 deteriorations changed 449 and the ten ties changed 50. The imbalance between 341 and 449 recovers the entire contrast. All primary answers were valid. A [rule using only displayed evidence](paper/xq6eu_tse/results/theoretical_headroom.csv) could attain 9.33% mismatch under the constructed request distribution. The available 24.83-point reduction is a decision-theoretic bound. It is not an observed model gain.

**Important qualification.** Each profile returned 2,076 valid replies including 480 controls. Rnj required a loader adjustment and copied B on 81/120 trials against a 90/120 minimum. Its weight remains one third. Omitting OLMo changes the sign of the descriptive average. Even retaining every block, the [exploratory weighting check](paper/xq6eu_tse/results/sensitivity_results.csv) permits a small positive value (+0.0288 pp) if project weights and profile weights can each differ twofold at the same time. For the original loader, 60 of 90 project–profile blocks are observed. The [conservative bounds](paper/xq6eu_tse/PROTOCOL_MATRIX.md) allow either sign. The results describe a purposive simulation. They cannot measure real-world bug rates, user preferences, or internal model reasoning.

**Could the missing Rnj comparison matter?** In a [post hoc calculation](paper/xq6eu_tse/LOADER.md), three targeted switches among 684 valid Rnj decisions suffice to raise the upper endpoint to zero or above. Reversing the sign of the mean takes at least 14. These limits describe what is possible. They give no estimate of how the unmodified loader would answer.

**How sensitive is the interval to the sampling unit?** The registered interval resamples projects. Resampling five intact operation families gives a [post hoc percentile range](paper/xq6eu_tse/H1_MECHANISM_ANALYSIS.md) of −1.71 to +0.21 points. All 483 nonnegative draws out of 3,125 omit encoding. Five groups defined after seeing the results cannot support population inference. A separate [exact calculation](reproduction/XQ6EU_DEPENDENCE.md) checks all partitions obtained by up to three additional mergers among recorded project groups.

**What changed for programs?** In 21 of 30 projects both alternatives passed a separate check but disagreed elsewhere. The [case index](paper/xq6eu_tse/results/cases.csv) traces answers to selected files. A [separate execution check](paper/xq6eu_tse/DISPATCH.md) reproduced all 43,092 selected-file calls from 4,788 main decisions outside the controls. In the TOML example the two files both pass, yet one loses a carriage return on readback. In a separate [three-project analysis](paper/xq6eu_tse/CONSUMERS.md) 84 of 116 changed producer outputs remained different for a fixed reader. These are repeated observations under specific consumer conventions.

**Which evidence should the caller trust?** On sqlglot, adding the posterior to the stated rate lowered expected mismatch on withheld calls by 7.50 points. Agreement with 12 strings in the release fell by 1.91 points. This [post hoc comparison](paper/xq6eu_tse/CAP.md) uses two different input sets. The [paired traces](reproduction/XQ6EU_RELEASE_CALLS.md) preserve explicit keywords and distinguish reference strings from actual database behavior.

**What happens when the code is restored?** In a [six-project retrospective comparison](reproduction/XQ6EU_BRACKETS.md), the choice changed only during code omission in 172 of 924 inference triplets. Both files passed the separate check in 133 of those cases. They disagreed on 644 of 1,064 withheld calls, counting reuse. All profiles saw the same condition order, so a change in runtime state can also explain the pattern.

**Can a fixed letter error explain the result?** [An exploratory check](paper/xq6eu_tse/RESPONSE_MAPS.md) paired different calibration evidence giving exactly the same request probabilities at a fixed layout. Choices differed in 270 of 648 stated pairs and 507 of 1,296 posterior pairs. With the rate stated, both files passed a separate check in 220 split pairs but disagreed on 1,138 withheld calls counting reuse. The splits cancel in the signed mean. A fixed response to the more probable file cannot explain them. Variable copying errors and run state remain possible.

**How much can the display change the comparison?** The two [probability orders](paper/xq6eu_tse/DISPLAY_ORDER.md) yielded 28.30% mismatch with the larger number first and 33.49% with the smaller first, averaging over rows with equal probabilities. These are post hoc summaries of stored replies. In [P09](paper/xq6eu_tse/CONVENTIONS.md), giving both orders equal weight within each layout yielded 29.17% versus 31.25% with the rate alone. Listing B's probability first yielded 32.29%, even though the larger probability still came first half the time. The [timing check](paper/xq6eu_tse/SEQUENCE.md) cannot rule out all order and drift effects. The [reader analysis](paper/xq6eu_tse/OBSERVERS.md) states exactly when an output comparison survives decoding.

**Which passing choices deserve review?** In a [retrospective comparison](paper/xq6eu_tse/REVIEW_BUDGET.md) we held the referral volume equal within every project and profile. Referring choices of the less probable file first left 17.96% expected mismatch per accepted call. Referring choices that switched under row reversal left 22.76%. Both rules accepted 69.01% of starts. The ranking advantage follows from the constructed request probabilities. Its magnitude depends on the recorded selections. No review outcome or human time was observed. A separate [analysis of hypothetical review outcomes](reproduction/XQ6EU_HANDOFF.md) shows when the advantage can disappear after referred choices are released.

**What can source tests establish?** The [uncapped release check](paper/xq6eu_tse/CAP.md) reports all 195 eligible arguments separately from the first 134. In a different [historical GitHub sample](paper/xq6eu_tse/BODY_CONTRACTS.md), only seven of 738 eligible assertions could be linked syntactically to a qualifying literal JSON input. None reproduced the exact reconstructed compact argument. A replay based on the expected response cannot by itself identify the request that the project actually sent.

**Can a second example resolve the choice?** In [four of the 21 projects](paper/xq6eu_tse/results/cap_probes.csv) where both files passed, a release argument gives distinct return values. Even if a caller could always identify the desired return, a screen restricted to those examples could catch [at most 19.68% of expected false passes](reproduction/XQ6EU_PROBES.md) in the posterior condition while keeping every correct choice. This is a retrospective bound. No callers were surveyed.

**Who should inherit a change?** Five projects have release examples with mapped expectations. In the posterior condition, applying the chosen option as a shared default disagreed with [9.73% of mapped expectations](paper/xq6eu_tse/results/cap_policy.csv), averaging projects equally. Giving that option to the new caller alone preserved the target results and the prior level of agreement, [which depends on the initial default](reproduction/XQ6EU_RELEASE_CALLS.md). This is a post hoc projection. It does not measure live regressions.

**From a selection to a maintenance decision.** In [the w3lib example](author_review/github/EVIDENCE.md) a row reversal switches the selected file in 9 of 24 pairs. Both choices have the same expected loss, but they meet different test expectations for the same URL. The [independent trace check](author_review/github/check_evidence.py) also covers historical Kombu, Starlette and GitHub records. The [maintenance cases](paper/xq6eu_tse/MAINTENANCE_CASES.md) distinguish downstream reports, explicit contracts and hypothetical edits. No developer judgment is inferred.

[Author review guide](paper/xq6eu_tse/AUTHOR_REVIEW.md) · [Transparent Changes](paper/xq6eu_tse/TRANSPARENT_CHANGES.md) · [Unfiled Rnj registration](author_review/rnj/REGISTRATION.txt) · [Selected GitHub draft A-KG](research_review/kg/READINESS_RU.md) · [Independent assessment templates](author_review/experts/README.md)

**GitHub study without expert ratings, OSF A-KG.** The investigator selected KG on December 27, 2026. The saved OSF draft matches all 29 answers and the six planned attachments at the level of their visible inventories. It remains unsubmitted. **Hold filing pending the [synthetic test-selection audit](research_review/scope_proposal/README_RU.md) and the author's decision.** See the [draft check and outstanding decisions](research_review/kg/READINESS_RU.md) and [conditions for access](research_review/kg/CONDITIONS.md). The study asks whether showing a pre-change issue alters decision loss when a model selects between two Python revisions. A project check scores both original files. The fixed frame allows zero to 30 selected repositories. [Synthetic design analysis](research_review/POWER_ANALYSIS.md) illustrates the limited precision. Run `python3.11 -ISB research_review/kg/check_saved_review.py --from-source` in a clean checkout for an offline comparison against the dated Review observations. Without the flag, the checker inspects the existing local kits. These checks cannot establish the current server state. No submission, acquisition or measurement is authorized.

**Before signing A-KG**, review the [proposed Python scope correction](research_review/scope_proposal/README_RU.md). Synthetic examples change which test is selected even if the same task is retained. The separate proposal changes two uploads and one text field. It has no author signatures and has not been applied to the saved draft.

<details>
<summary>Earlier GitHub proposals and their offline checks (superseded by A-KG)</summary>

The following materials preserve design history. They cannot be substituted if A-KG stops.

**Earlier OSF A without expert ratings, version 1.** The [proposed study](author_review/github/no_experts/STUDY.md) pairs an available issue with the same prompt withholding it. Both arms present the same files in four layouts. Test agreement, including a separate unchanged check where available, cannot establish intent or severity. The [Russian author guide](author_review/github/no_experts/README.md) and [builder](author_review/github/no_experts/build.py) cover a separate unfiled kit under `output/review/OSF-A-Executable/`.

**OSF A, local preparation only.** The [author checklist in Russian](author_review/github/filing_a/README.md) and [evidence register](author_review/github/filing_a/EVIDENCE_RU.md) distinguish the six reproducible public attachments from restricted decisions. The [offline builder](author_review/github/filing_a/build.py) produces the matching English form and ZIPs under `output/review/OSF-A/`. No registration, recruitment, acquisition or measurement is authorized.

**Earlier analysis using archived changes.** The [accelerated GitHub protocol in Russian](author_review/github/accelerated/README.md), [English registration A](author_review/github/accelerated/REGISTRATION.txt) and [linked B template](author_review/github/accelerated/COMMITMENT_B.md) propose a 12 April 2027 analysis opening. The historical issue window covers January through November 2026. Requirements must predate implementation. Selection, masked test construction, judgments, model calls and candidate executions remain prospective. This archival design and the earlier future-event proposal are both unfiled.

**Separate GitHub study for author review.** The draft requires an issue-specific maintainer statement before implementation, an intact change to one Python file, an independent test writer and verifier, and a sealed commitment before any model or test run. Report gains against keeping the base file and against uniform selection. A better offered revision can benefit even a constant-letter policy. No task search, human judgment or new model output is included. All proposal checks report blocked collection even on success. The original XQ6EU window remains closed.

```sh
python3.11 -ISB author_review/github/check_evidence.py
python3.11 -ISB author_review/github/test_design.py
python3.11 -ISB author_review/github/accelerated/verify.py
python3.11 -ISB author_review/github/accelerated/test_accelerated.py -q
python3.11 -ISB author_review/github/registration/verify.py
python3.11 -ISB -m unittest discover -s author_review/github/registration -p "test_*.py" -q
python3.11 -ISB author_review/rnj/verify.py
python3.11 -ISB author_review/rnj/test_verify.py
```

</details>

## Additional repository checks

The [voting replay](reproduction/XQ6EU_VOTES.md) combines physical choices across equivalent displays within each profile. A fair four-layout vote leaves stated risk unchanged because improvements and deteriorations cancel. A fixed file preference at ties can reverse the comparison. The [calibration list](paper/xq6eu_tse/EXPOSURE.md) always showed the files in the same order, even when the menu changed. The [cost check](reproduction/XQ6EU_COSTS.md) varies the relative penalty of opposite mistakes. Both analyses are retrospective and separate from the article and its reviewer ZIP. [Commands and test scope](reproduction/README.md).

The [mixture analysis](reproduction/XQ6EU_MIX.md) holds archived choices fixed and changes how often each kind of case occurs. Hiding the rate still has lower expected mismatch at any common high-rate share above 1/56. Opposing shifts across projects can erase that difference while preserving all four aggregate cell shares. The [Rnj design check](research_review/RNJ_FEASIBILITY.md) uses synthetic examples and schedule identifiers only. It shows why an incomplete loader comparison can remain inconclusive even after three full passes. Neither check changes XQ6EU.

## Reproduce locally

**Smallest standalone check.** With Node.js, run `node reproduction/xq6eu_replay.mjs`. It only needs the [script](reproduction/xq6eu_replay.mjs) and [S8 archive](paper/caller_study/output/Intent/S8_File.zip). It [reconstructs the primary analysis](reproduction/README.md#check-the-primary-result-with-two-files) without extracting data or installing packages.

Use CPython 3.11 at the repository root. The Python calculations run offline without inference, a GPU or additional packages. Viewer tests with `--viewer` also require Node.js.

```sh
python3.11 -ISB paper/xq6eu_tse/recount.py --primary-only
python3.11 -ISB paper/xq6eu_tse/verify.py --rebuild --ledger
python3.11 -ISB paper/xq6eu_tse/check_mechanism.py
python3.11 -ISB paper/xq6eu_tse/check_display.py
python3.11 -ISB paper/xq6eu_tse/check_conventions.py
python3.11 -ISB paper/xq6eu_tse/check_observers.py
python3.11 -ISB paper/xq6eu_tse/check_bodies.py
python3.11 -ISB paper/xq6eu_tse/check_budget.py
python3.11 -ISB paper/xq6eu_tse/recount.py --trace olmo 1686
python3.11 -ISB paper/xq6eu_tse/recount.py --trace olmo 1689
python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace olmo 1686
python3.11 -ISB paper/xq6eu_tse/reviewer.py --write
```

The last command builds `paper/xq6eu_tse/output/review/Decisions.html` for offline inspection. In **Projects**, open **What if the larger probability appears first?** and select **Check P09 · idna** to see the contrast above and follow a switch to all three original responses. The [guide](paper/xq6eu_tse/REPRODUCE.md) separates archive verification, optional client re-execution and packaging. The original samples below retain their own measurements. None of them enters H1.

On macOS the optional [clean Git check](reproduction/verify_xq6eu_release.py) builds the reviewer ZIP from the files committed at `HEAD`. It checks the digest and discards the build directory before extraction. The replay runs after the temporary ZIP is gone. It verifies the extracted files against Git and the packet's own checksums before and after analysis. The sandbox denies network and read access to this checkout. The free-space check reserves a margin by requiring 2 GiB available outside the project. The check uses `sandbox-exec`. The optional `--viewer` and `--extensions` flags require Node.js. The latter adds the [separate repository tests](reproduction/README.md#check-the-paper-and-the-additional-analyses-in-isolation) from the same Git commit after the packet has passed on its own.

```sh
python3.11 -ISB reproduction/test_xq6eu_release.py -q
python3.11 -ISB reproduction/verify_xq6eu_release.py --expected 5f9f5915ffa0d771c11ff71c4332cf018db9bd4938e0d1fd1821972649b44c31 --viewer --extensions
```

An additional [author-side check](reproduction/xq6eu_messages.py) reads the two original main uploads as data. It parses each displayed menu against the saved Python signatures, matches the journal request hashes, and computes losses and paired intervals before consulting either result table. It uses only the standard library. The raw notebooks stay private. Its [synthetic tests](reproduction/test_xq6eu_messages.py) run in a public checkout.

```sh
python3.11 -ISB reproduction/test_xq6eu_messages.py -q
# Only in the author workspace containing the retained notebooks and clients
python3.11 -ISB reproduction/xq6eu_messages.py --author-records .research-state/intent-20261222
```

**Status · READY FOR AUTHOR REVIEW.** The author reports conceiving the study and writing the original manuscript. OpenAI Codex (GPT-6) contributed draft text throughout the revision and appendix, wrote analysis and verification code and produced figures and the [internal critique](paper/xq6eu_tse/INTERNAL_REVIEW.md). The manuscript also records its role in the earlier study. [Human review and authorship decisions](paper/xq6eu_tse/AUTHOR_REVIEW.md) are pending. The work has not been submitted or published by this audit.

## What a passing test can miss when language models choose Python defaults

**Author edition · 22 December 2026.** [Illustrated article](paper/caller_study/output/Intent/Study.pdf) · [Read as text](paper/caller_study/revision/intent/article.md) · [Explore the measured choices](paper/caller_study/output/Intent/Explorer.html) · [Technical appendix](paper/caller_study/output/Intent/S7_File.pdf) · [Replication guide](paper/caller_study/revision/intent/README.md) · [Результаты на русском](paper/caller_study/output/Intent/README.md)

The [OSF registration](https://doi.org/10.17605/OSF.IO/XQ6EU) covers a controlled experiment on 30 Python libraries. Three profiles returned 6,228 primary responses, including controls. Telling the models how reliably an example represented a request increased expected disagreement from 34.17% to 34.92%. A simple rule given the same rate achieved 9.33%. One profile required a loader adjustment and missed one control threshold. The planned improvement did not occur.

In a separate comparison, swapping two probability lines changed the chosen file in 271 of 1,368 pairs. In 191 of those switches both files passed a fixed test but differed on other inputs. In a six-library repeat, 50 of 52 switches recurred in the same direction. On 236 additional strings from toml-test, the two TOML writers disagreed in the characters recovered from three strings. This was an exploratory check. The [repository study](paper/caller_study/output/Intent/Statistics/Repositories/FINDINGS.md) now accounts for all 700 selected positions. It completed 523 scans, of which 74 projects in the assertion-enriched group provided 466 eligible JSON expectations. These are tests of local conventions. No sampled repository was edited.

Download [S8 with the experiment and replay code](paper/caller_study/output/Intent/S8_File.zip), [S9 with the repository study](paper/caller_study/output/Intent/S9_File.zip) or the [standalone benchmark](paper/caller_study/output/Intent/Benchmark.zip). Check the files against the [public SHA-256 list](paper/caller_study/output/Intent/Public.sha256). The DOI identifies the plan only. The manuscripts for [PLOS ONE](paper/caller_study/output/Intent/PLOS_ONE/Manuscript.docx) and [Vector](paper/caller_study/output/Intent/Vector/Manuscript_Vector.docx) require [author approval and release checks](paper/caller_study/revision/intent/AUTHOR_CHECKS_RU.md). Earlier editions below preserve their original evidence and stopping points.

## Interim GitHub study on 373 positions

**Expanded GitHub study, author review.** [Illustrated paper](paper/caller_study/output/Expanded/Study.pdf) · [PLOS ONE](paper/caller_study/output/Expanded/PLOS_ONE/Manuscript.docx) · [Vector](paper/caller_study/output/Expanded/Vector/Manuscript_Vector.docx) · [Analysis](paper/caller_study/output/Expanded/Statistics/FINDINGS.md) · [S6](paper/caller_study/output/Expanded/S6_File.zip) · [Guide](paper/caller_study/revision/github_sample/README.md)

We scanned 302 additional repositories. Of these, 61 in the assertion sample supplied 392 eligible JSON expectations. Local selection reduced mean mismatch from 44.08% to 17.49%. Collection stopped after 373 of 700 planned attempts. The observed projects form a selected subset. The [protocol](https://github.com/Imranqsl212/AiResearch/blob/b8ad3d1191c6d64736d56aad60cfa73fb192c6ce/paper/caller_study/revision/github_sample/PROTOCOL.md) became public during collection, after those 373 records were saved.

## Earlier extended edition

**Extended author review.** [Illustrated manuscript](paper/caller_study/output/Extended/Study.pdf) · [Source text](paper/caller_study/revision/extension/article.md) · [S5 data and code](paper/caller_study/output/Extended/S5_File.zip) · [Author guide](paper/caller_study/revision/extension/README.md)

On seven executable packages no profile improved on choosing the more likely request. A [separate public protocol](https://github.com/Imranqsl212/AiResearch/blob/6226ccc06ffdd97dc2cae9f2222056385eee4631/paper/caller_study/revision/extension/PROTOCOL.md) specified a JSON formatting comparison before collection. Only 17 expectations from seven projects qualified. Learning from other fixtures introduced one error and fixed none. A separate recount of 5,760 saved 7B responses matched all 1,680 summary counts.

## Previous combined edition

**Combined author review, 22 December 2026.** [Illustrated paper](paper/caller_study/output/Combined/Study.pdf) · [Text](paper/caller_study/revision/article.md) · [Analysis tables](paper/caller_study/output/Combined/Statistics) · [Review guide](paper/caller_study/revision/README.md)

The study records 535,505 GPU responses across 15 profiles. Neither planned model comparison met its criterion. In the two designated 7B profiles, explicit probabilities corrected 40 and 81 decisions out of 960 without new errors. The gains amounted to zero and one completely correct four-choice blocks out of 240. All 9,415 unattempted requests were confined to a supplementary response-format experiment.

## Initial three-profile study

**Author review draft, 20 December 2026.** [Illustrated article](paper/caller_study/output/pdf/Study.pdf) · [Data and code](paper/caller_study/output/S1_File.zip) · [Study guide and editable manuscripts](paper/caller_study/README.md)

All 15,384 GPU assignments returned valid replies. Only one of the three model profiles met the joint criterion, short of the two required. All three picked a constant letter on the release evidence prompts. In a separate experiment using seven Python packages, a calibrated decision rule reduced expected mismatch from 26.8% to 15.4% on new inputs. Three packages accounted for the improvement.

## Earlier draft — Can a Model Infer a Requested Default?

**Paired tests on 60 Python packages** · [Manuscript](paper/astra_tse/output/article.pdf) · [Supplement](paper/astra_tse/output/supplement.pdf) · [Reproduction guide](paper/astra_tse/README.md) · [Evidence ZIP](paper/astra_tse/output/study.zip)

A maintainer sees the old encoding of a byte string. Should an assistant preserve that behavior for a legacy reader, or change it so the reader can distinguish bytes from text?

Qwen3 4B with letter replies followed four explicit orders at **50 of 60** installations. It chose the more likely request on all four inference prompts at **0 of 60**. The displayed value stayed fixed while the sampling rule changed. The comparison is retrospective. It concerns one interface choosing between supplied defaults. In 107 of 120 inference pairs the model repeated its reply.

![The MessagePack example. With False displayed, nine chances in ten of following the client favor a switch. One chance in ten favors keeping True. The recorded letter is B both times.](paper/astra_tse/text/figures/decision.png)

Reconstruct the two complete letter series from the original prompts and replies with CPython 3.11 and its standard library. No account, network, model or installed project is needed.

~~~sh
python3.11 -I -B -S paper/astra_tse/output/headline.zip
~~~

[Inspect individual prompts and replies](paper/astra_tse/demo/decisions.html) · [Try the offline exercise](paper/astra_tse/demo/index.html) · [Trace a number](paper/astra_tse/text/claims.json) · [Read the article in Markdown](paper/astra_tse/text/article.md) · [See what remains open](paper/astra_tse/author/DECISION.md)

**Research draft, 17 December 2026.** The article separates recorded choices from the additional caller experiments. A deterministic rule saw the new caller observations. No evaluated model saw them. The [proposed model study](paper/astra_tse/future/PROTOCOL.md) has no collected responses. The [citation for this edition](paper/astra_tse/CITATION.cff) is separate from the repository's earlier record.

---

## Archive of the broader study

### When Should a Model Put the Bug Back?

**Final local revision, 16 December 2026.** [Paper](paper/astra_next/output/pdf/study.pdf) · [Supplement](paper/astra_next/output/pdf/supplement.pdf) · [Release results](paper/astra_next/binding/results.md) · [Collection boundary](paper/astra_next/binding/README.md#collection-boundary)

Across 60 installed Python defaults, Qwen3 served both explicit orders under both labelings on 50 projects with a constrained choice and 28 with literal output. For the same 60 installations, the constrained choice never tracked both changes in the evidence under both labelings. We report four complete series. An interrupted fifth series is accounted for separately. Human judgments remain unavailable.

A run drops the second copy of 8. The installed sorter keeps both. Should a code assistant change it? A truthful example can come from a program the client never asked for.

In a pilot on ten Python projects, a simulated client explicitly requested a change in 40 cases per profile. Given the installed function and two contracts, Qwen3 selected the requested change in **22/40** cases and Granite in **9/40**. Asked instead to return a replacement function, each delivered **0/40** repairs that passed the client and project checks. These counts concern one-turn requests with the original editing instructions. [Inspect the assignments](paper/astra_next/explorer/index.html) or [check the grades](paper/astra_next/file_audit/README.md). On a separate set of [JavaScript adapters](paper/astra_next/js_transfer/RESULTS.md), the same profiles repaired 13 and 6 of 28 faulty starts.

![A sorter keeps two copies of 8 or just one. Changing two letters in the log while keeping the output fixed reverses the preferred decision.](paper/astra_next/article/figures/decision.png)

Imran Zakirov, Nuriya Iosifova, Anna Kramich

[Paper](paper/astra_next/output/pdf/study.pdf) · [Technical supplement](paper/astra_next/output/pdf/supplement.pdf) · [Read in Markdown](paper/astra_next/article/study.md) · [Search the evidence](paper/astra_next/claims/index.html) · [One page for developers](paper/astra_next/fieldguide/developer.pdf)

With Python 3.11 or newer, run the short, offline check from the checkout root.

~~~sh
python3 -B -S -m paper.astra_next.replay --quick
~~~

The quick check exercises the controls and regenerates the manuscript data in memory. To reconstruct the main Python table directly from the 4,320 responses and their saved test records, run the [independent reader](paper/astra_next/table_check/README.md).

~~~sh
python3 -I -B -S paper/astra_next/table_check/verify.py
~~~

For arithmetic on the grades alone, download the [small ZIP](paper/astra_next/output/replication/table.zip) and run `python3 -I -B -S table.zip --all --projects` from its folder. The [full replay](paper/astra_next/README.md#offline-checks) covers the other experiments as well. All three checks work without accounts or model access.

The [primary comparison](paper/astra_next/supplement/notes.md#s-primary-pilot) found no preservation benefit from showing the history. A 4.9-point Qwen3 loss came entirely from fallback on one project. With explicit changes, the 22 and nine correct selections above split **20/20 and 9/20** from A to B versus **2/20 and 0/20** from B to A. Letters and physical changes vary together. [See the checks](paper/astra_next/referee_checks/README.md).

The [collection ledger](paper/astra_next/retirement/README.md) accounts for 31,398 local replies. In a separate [five-project comparison](paper/astra_next/wording/README.md), revised instructions yielded 2/10 repairs for Qwen3 and 3/10 for Granite. Five other projects were left untested in that comparison. In a [published library](paper/astra_next/release_calls/README.md), a one-line change passing all 54 direct checks still changed 18 of 54 calls to a neighboring function.

## When does a question pay for itself?

A selector could ask a simulated client for 20 points. A reply arrived in time with probability 0.8. An error cost 100. We compared paying for the answer with placing the same expected number of change orders independently of the actual client. With perfect execution the paid policy saved 6.976 points per decision for Qwen3 and 7.764 for Granite. Using the actual files it cost 11.856 and 14.624 points extra. Each estimate covers 200 decisions per profile and reuses 20 change tickets. [Try making any subset of the files perfect](paper/astra_next/demo/ask.html). Always asking gives the same reversal. Acting directly at minimum risk with perfect execution costs 30 points, less than either observed selector. The [calculation](paper/astra_next/fee_value/README.md) is exploratory. It does not price a real person's time.

## What happens between the request and the code?

Each of 40 pairs changes just one character of a binding client order. The complete replacement reply was identical in 36 Qwen3 pairs and all 40 Granite pairs. A downstream service seeing only the reply and fixed context cannot satisfy both orders in an identical pair. Even an ideal implementation is limited to **44/80** and **40/80** successes on these texts. Passing the separately solicited choice to a default-changing tool achieved **50/80** and **45/80**. Both gains came entirely from the eight constructed defaults. [No project gained for both profiles](paper/astra_next/claims/README.md#tool_overlap). On the two release projects each profile with the tool tied the bound at 8/16. Passing the original letter directly achieved **70/80**. In the [interactive comparison](paper/astra_next/demo/orders.html), change the cost of breaking working code or omit a project owner. This [post hoc comparison](paper/astra_next/mailbox_control/README.md) depends on [costs and project mix](paper/astra_next/mailbox_control/PRICES.md).

![Preservation and repair counts on explicit orders. The shaded region bounds what can be recovered from the original Edit replies and fixed context.](paper/astra_next/article/figures/handoff.png)

With the request hidden, the tool with a separate choice ties or falls short of that reply bound on raw logs. A [four-task experiment](paper/astra_next/readout/panel.md) tests selection close to a tie. Coder, Granite and Qwen3 chose the lower-risk program on 480, 487 and 482 of 960 decisions. Ignoring the changing history scores 480. Replacing code by the corresponding outputs corrected 97 Qwen3 decisions and spoiled 98.

## Try it or check a result

* Extract either the [named review ZIP](paper/astra_next/output/bundles/authors.zip) or the [byline-free ZIP](paper/astra_next/output/bundles/anonymous.zip) in an empty folder. Both contain the evidence for offline replay. See the [checksums](paper/astra_next/output/bundles/SHA256SUMS). Public source history can still identify authors.
* Read the [journal checklist](paper/astra_next/submission/README.md) and [internal AI reviews](paper/astra_next/review/README.md) for the issues still requiring human judgment or new evidence.
* Download the [sorter](paper/astra_next/demo/index.html) or the [Pydantic release example](paper/astra_next/demo/versions.html) and open the HTML file locally. The pages separate measured results from illustrative decisions.
* Start at the [study guide](paper/astra_next/README.md) for methods, data, limits and offline commands. See the [claim register](paper/astra_next/claims/README.md) for exact sources and denominators or inspect the [tables](paper/astra_next/article/index.json).
* See how [to evaluate another model](paper/astra_next/lab/README.md) or try [a function replacement](paper/astra_next/lab_edit/README.md). No model call is needed for the worked examples.
* The [three-minute talk](paper/astra_next/talk/README.md), [visual abstract](paper/astra_next/pitch/README.md) and [ten questions](paper/astra_next/press/questions.md) cover the central argument. The [source inventory](paper/astra_next/distribution/README.md) and [release worksheet](paper/astra_next/release/README.md) describe the limits on redistribution. This is a working research revision.

## Earlier work

### Selection study

The [earlier paper](paper/astra/manuscript.pdf) and [supplement](paper/astra/supplement.pdf) are preserved with their own [named](paper/astra/dist/authors.zip) and [anonymous](paper/astra/dist/anonymous.zip) copies. Its [historical audit](paper/astra/discrepancies.md) separates the initial study, development screen and selected follow-up. With Python 3.12 or 3.14, use the original command for that study.

~~~sh
python3 -B -S -m paper.astra.replay
~~~

### Historical edition

The [December 9 manuscript](submission/when-should-a-model-put-the-bug-back.pdf) and [c5 verifier](paper/c5/README.md) retain their original numbering and data bindings at commit `ca29be66cf3802ceb87cb189f480e16bf27c57e9`. Earlier agent-stopping, retrieval and other project records do not contribute to the new denominators.

### November 2026 research materials

* The [literature review](review_2026-11-16/README.txt) covers 150 publications and the November manuscript. [Download the searchable offline report and bibliography](research_review_2026-11-16.zip).
* The [evidence-sensitive repair protocol](docs/EVIDENCE_SENSITIVE_REPAIR_20261116.md) records how the evaluator handled 64 scripted cases. These checks are excluded from the model results.
* The [research showcase](showcase/2026-11-08/README.md) includes the poster, slides and speaking notes for the earlier checker study.
