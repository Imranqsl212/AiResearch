# Transparent Changes for XQ6EU

**Does knowing how an example was selected help language models choose a Python default?**

OSF registration XQ6EU · DOI 10.17605/OSF.IO/XQ6EU

Retrospective disclosure prepared 27 December 2026 for author review. This copy has not been filed with OSF. The original registration stands. The collection window is closed.

**What changes the interpretation?** Three client tasks needed compatibility work. Rnj required a loader override before it could return study answers. With those changes, the observed hidden minus stated contrast was **−0.7500 percentage points**. Its paired 95% interval **[−1.3125, −0.1944]** favors hiding reliability for the implemented interfaces. H1 predicted the opposite. The outcome under the unmodified Rnj loader is unknown. A failed Rnj control further limits the interpretation.

## Evidence and timing

Field numbers below refer to the [registered answers](../caller_study/revision/intent/osf_answers.json). See the [submission record](../caller_study/revision/intent/publication.json), [archived registration comparison](evidence/registration.json), [field index](results/protocol_fields.csv) and [time ledger](results/timeline.csv). Times are UTC on 22 December 2026 unless stated otherwise. Worker clocks, writable local timestamps and statements in notes have different evidential weight. They cannot establish exactly when someone inspected a result or exclude unlogged activity.

The [S8 archive](../caller_study/output/Intent/S8_File.zip) contains the original records. For each job below, inspect `Inputs/Runs/<job>/result/panel/outcome.json`, the available profile JSON files and the compressed event streams in that directory. A job submission, an equipment check, a study request and a terminal answer are separate events.

## Changes made during collection

### 1. Client execution and representation on P01, P15 and P23

**Plan.** Fields 344-47, 344-62, 344-79 and 344-86 require deterministic outcomes, agreement with the explicit setting before inference, fixed representations and no project replacement. The five SHA-256 commitments cover the panel, generators and manifests. The execution driver falls outside those commitments.

**Discovery and response.** S8 `Inputs/Executions/attempts.json` retains the three initial failures. Each prevented a usable first execution record. The [compatibility code](../caller_study/revision/intent/compat.py) checks the digest of the [initial driver](../caller_study/revision/intent/isolated.py) and applies each change only to its named project.

| Project and time of failure | Cause recorded by the project | Action and times of the two successful runs |
|---|---|---|
| P01 natsort, 14:25:30 | `PermissionError` on a confined platform query | Check the Darwin host and supply the platform name directly. Runs began 14:34:59 and 14:35:06. |
| P15 pyfiglet, 14:30:25 | `ValueError` while recording a string subclass | Extend the representation to retain the `FigletString` tag and its text. Runs began 14:35:13 and 14:35:21. |
| P23 pypinyin, 14:32:34 | `NotADirectoryError` on a package data path | Extract the pinned package data and code to a temporary directory for path access. Runs began 14:35:28 and 14:35:36. |

**Data available.** The adapter's local modification time is 14:33:57. Earlier studies, the failure records and successful runs of other clients could inform the repairs. In particular the P15 change followed discovery of the returned type. The record places all repairs before the first study prompt. There is no independently timestamped record of each coding decision.

**Consequence and uncertainty.** Both execution orders finished by 14:35:36. All 30 projects passed the repeat and explicit-reference checks across 2,400 recorded calls. See S8 `Inputs/Executions/P01-0.json` and its counterparts for each project and order, and the [roster](results/roster.csv). All three projects remain in H1. The representation extension was chosen after observing a serialization problem. Agreement in this environment cannot establish equivalence under every platform or rule for comparing return values.

### 2. Rnj initialization and separate dispatch

**Plan.** Fields 344-55, 344-79 and 344-86 fix `rnj-1:8b`, Ollama 0.35.0, the inference interface and a single main schedule. A load check may use unrelated text. Only verified unlaunched work may proceed. The registration specifies no metadata override. We classify its use as a material runtime deviation.

**Discovery and rationale.** The equipment job `c22h3` ended at 15:14:06.218 with an Rnj `RuntimeError`. The [local loading decision](../caller_study/revision/intent/LOADER.md) attributes initialization failure to a declared window of 32,768 with no enabled window bits across 32 layers. The short error record alone cannot prove this diagnosis. The note proposed setting `--override-kv gemma3.attention.sliding_window=int:0` only for the verified Rnj artifact, conditional on a successful unrelated probe and verification of unlaunched work.

**Decision, implementation and access.**

| Time | Record and possible access |
|---|---|
| 14:39:30 | The first main job `c22m1` was already submitted with the ordinary loader. The client outputs were available. |
| 15:15–15:17 | The note reports no new model results at 15:15. Its local modification time is 15:16:02. The adapted equipment job `c22h4` was submitted at 15:17:32. The first retained main request was at 15:20:12.343. The note is outside OSF. |
| 15:45:44.880 | `c22m1` ended with 2,076 terminals each for Gemma and OLMo, an Rnj `RuntimeError` and no recorded Rnj study launch. These first two profiles' results could have been inspected before the separate dispatch. |
| 15:55:15.047–15:56:08 | `c22h4` finished successfully with zero study launches. The Rnj-only main job `c22m2` was then submitted at offset zero. |
| 16:22–16:43 | The local repeat note reports Gemma and OLMo outcomes known by 16:22. Rnj's first study launch was 16:35:04.993 and its last terminal was 16:43:08.897. |

**Consequence and uncertainty.** The adapted loader served all 2,076 Rnj main requests once and the separate Rnj supplementary schedules. The [runtime audit](MODEL_AUDIT.md) and S8 `c22m2` profile record support continuity of the model artifact and specified prompt and decoding settings. They cannot show that a working default loader would have produced the same choices. We retain the implemented profile at one third weight and show the strict missing-profile analysis below. No substitution, repeated unknown request or later replacement of a response is supported by the records.

## Observations under the registered rules

* **Prior knowledge and start.** Fields 344-4, 344-14 and 344-32 disclose prior evidence and lack of blinding. Earlier package and repository results informed the design. All five file hashes match the registered commitments. The [chronology](CHRONOLOGY.md) dates the local copies to 13:46–13:48 and the first Git addition to 23 December. The `c22h1` and `c22h2` equipment markers at 14:02 contain empty study schedules. Their acceptance and outcomes are unknown. OSF recorded submission at 14:24:45.901938. A 14:25:14 check still showed approval pending. The first client attempt at 14:25:30 preceded the retained public verification at 14:30. Field 344-55 uses timestamped submission as the start condition for new inference. The precise approval instant is unknown.
* **Prompt construction.** In field 344-38 the opaque identifiers are implicit list positions within each run, mode and profile. The scorer joins these to full task identifiers. There was no separate identifier column in the message list. The [exposure audit](EXPOSURE.md) reconstructed the messages without the evaluation lists, labeled references, scores or feedback. Some allowed values overlap held-out values. Training exposure remains unknown.
* **Completion and stopping.** The [coverage ledger](results/coverage.csv) shows 6,228 valid main terminals including 1,440 controls. All supplementary launches followed main completion. The [local receipt](evidence/collection.json) records a concurrent-session rejection for `c22u2` at 16:58:54 with zero study starts. The same payload was requested as `c22u3` at 18:01:10. The final supplementary terminal was at 20:48:02.107, before 21:30. The earlier resource limit and one-hour reserve also applied. The full historical quota record is unavailable.
* **Control and scoring.** Under fields 344-77 and 344-79 each target margin requires 90/120. Rnj copied B correctly in 81/120 cases (67.5%). Gemma and OLMo met every threshold. See [all control margins](results/controls.csv). Retaining Rnj limits the pooled interpretation to interface behavior. The separate reasoning configuration had 394 invalid terminals out of 404. None enters H1.

## Effect on the primary conclusion

Fields 344-66, 344-71, 344-75 and 344-77 retain the same request weights, equal profiles within project, equal projects, paired project bootstrap and five-point benchmark. The [primary estimate](results/contrasts.csv) has seven positive, nine zero and fourteen negative project contrasts. Neither directional support for H1 nor its benchmark was attained.

The following [sensitivity calculations](results/harness_bounds.csv) apply the loss limits of field 344-81 to additional restrictions. The loading note anticipated the strict Rnj check after registration. The driver restrictions were added during retrospective review with results available. Ranges are deterministic limits on the full-panel mean in percentage points. They measure uncertainty about unavailable evidence separately from bootstrap uncertainty.

| Evidence required | Known project × profile cells | Complete projects | Unknown hidden / stated requests | Possible mean |
|---|---:|---:|---:|---:|
| Implemented configuration | 90/90 | 30/30 | 0 / 0 | −0.7500 |
| Original Rnj loader | 60/90 | 0/30 | 228 / 456 | −33.9375 to +32.7292 |
| Initial client driver | 81/90 | 27/30 | 72 / 144 | −10.7917 to +9.2083 |
| Both original components | 54/90 | 0/30 | 276 / 552 | −40.6042 to +39.3958 |

All three stricter readings leave the sign unresolved. The original-loader configuration has no complete three-profile project. It permits no confirmatory decision. The [protocol audit](PROTOCOL_MATRIX.md) gives the arithmetic and overlap of the restrictions.

## Exploratory additions and closure

Fields 344-83 and 344-86 already specified the repeat, Boolean, reasoning and code-removal schedules. Additional analyses of those records were selected during collection. Local notes in S8 under `paper/caller_study/revision/intent/` document their timing.

* At 15:41 `CONSEQUENCES.md` expanded the paired comparisons to trace changed choices through to outputs and readers. Client outcomes were known. The note reports no local scoring of the new replies yet. At 16:22 `REPEATS.md` added switch-direction comparisons after two profiles were known.
* At 17:37 `FORMATS.md` proposed diagnostics for incomplete or malformed decisions with main outcomes known. At 18:03 it added a common comparison after inspecting two profiles' supplementary results. At 18:48 `SOURCE_CHECK.md` added a paired analysis of row switches with and without code. The case studies in `KOMBU.md`, `HTTPX_PUBLIC.md` and `TOML_FIXTURES.md` used prior observations to select examples.
* On 26–27 December, the [retrospective log](DEVIATIONS.md) records arithmetic verification, restrictions on admissible evidence, client replays, sensitivity analyses and external test comparisons. These analyses had access to the original results. The historical repository sample, additional examples and any future human assessments supply no new primary observations.

* On 27 December, with the primary results already known, we matched H and S within observation and latent rate, separated helpful, harmful and tied switches, evaluated available information, explored operation groups, reweighting and deletion, and reconstructed [joint false-pass transitions](PRESENTATION.md). The [analysis note](H1_MECHANISM_ANALYSIS.md) gives exact assumptions and limits. These comparisons were selected after observing outcomes. They did not change the registered endpoint, observations or profile weights. The [historical cases](MAINTENANCE_CASES.md) supply interpretation and are outside H1. The separate proposal concerning future GitHub issues has no observations here.

The follow-up Rnj proposal requires a separate registration and authorized resources before measurement. This disclosure authorizes no collection and makes no extension to XQ6EU.
