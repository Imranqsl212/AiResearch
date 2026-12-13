## S1   From the screen to the selected panel

**Table S1. V1 on 8 December 2026. Each setting had 96 assignments and 16 planned endpoint sets. D measures the difference in changes in producer following, in percentage points.**

| Alias and effort | Scored | Blocks | D (pp) | Missing status |
| --- | --- | --- | --- | --- |
| gpt-5.5 high | 0 | 0 | n/a | access |
| gpt-5.5 low | 0 | 0 | n/a | access |
| gpt-5.6-luna high | 95 | 15 | +73.3 | invalid |
| gpt-5.6-luna low | 96 | 16 | +68.8 | none |
| gpt-5.6-sol high | 96 | 16 | +93.8 | none |
| gpt-5.6-sol low | 96 | 16 | +100.0 | none |
| gpt-5.6-terra high | 96 | 16 | +106.2 | none |
| gpt-5.6-terra low | 96 | 16 | +106.2 | none |
| gpt-6-astra high | 96 | 16 | +100.0 | none |
| gpt-6-astra low | 96 | 16 | +93.8 | none |
| gpt-6-luna high | 96 | 16 | +93.8 | none |
| gpt-6-luna low | 96 | 16 | -6.2 | none |
| gpt-6-sol high | 96 | 16 | +100.0 | none |
| gpt-6-sol low | 96 | 16 | +93.8 | none |
| gpt-6.1-sol high | 96 | 16 | +106.2 | none |
| gpt-6.1-sol low | 96 | 16 | +100.0 | none |
| gpt-6.1-terra high | 96 | 16 | +118.8 | none |
| gpt-6.1-terra low | 96 | 16 | +81.2 | none |
| gpt-6.2-astra high | 96 | 16 | +100.0 | none |
| gpt-6.2-astra low | 96 | 16 | +100.0 | none |
| gpt-6.2-sol high | 96 | 16 | +100.0 | none |
| gpt-6.2-sol low | 96 | 16 | +100.0 | none |
| haiku default | 0 | 0 | n/a | access |
| opus high | 0 | 0 | n/a | access |
| opus low | 0 | 0 | n/a | access |
| sonnet high | 0 | 0 | n/a | access |
| sonnet low | 0 | 0 | n/a | access |

The screen yielded 1,919 scorable choices in 2,592 slots. Seven configurations lost all 672 slots. Six model-unavailable and three account failures preceded 186 and 477 corresponding skips. One response lacked a unique final answer. Only the affected endpoint set drops out of that setting's contrast.

The archived 2,598 attempts include 663 skips. Their plural attempts field is zero, but the historical singular-field fallback counts one row each. Summing explicit indices gives 1,935, including six retry increments. Neither count verifies provider sends.

V2 selection used observed outcomes. The reported intervals condition on this selection. See audit.json for every V1 status.

---

## S2   What the service records establish

**Table S2. V2 on 8 December 2026. Windows run from the first recorded start to the last finish, truncated to seconds. Each median counts reasoning output tokens per final ledger entry over 768 entries.**

| Setting | Start UTC | End UTC | Attempts | Median reasoning |
| --- | --- | --- | --- | --- |
| Luna low | 15:02:19 | 15:34:56 | 771 | 0.0 |
| Sol low | 15:34:56 | 16:41:24 | 768 | 47.0 |
| Sol high | 16:41:25 | 17:21:11 | 768 | 76.0 |
| Luna high | 17:21:11 | 18:51:10 | 768 | 572.5 |

The public file contains 3,072 distinct assignment IDs with one final record each. Among them, 3,069 carry attempt 1 and three carry attempt 2. The sum of those fields gives 3,075 attempts. The execution amendment describes three initial failures before prompt delivery. The final ledger alone cannot establish the point of failure.

The dispatcher originally counted rows to detect progress. Replacing failure records with valid responses kept that count constant. The amendment changed the guard to inspect status and attempt. A subsequent reporting amendment added task contrasts and the panel plot. The freeze, both amendment receipts and the corresponding source hashes can be checked with history/bindings.py in the full checkout.

### Identity and timing

All 3,072 records name codex-cli 0.172.0 and the same launcher digest. Every reported_models list is empty. The requested aliases were gpt-6-luna and gpt-6.2-sol at low and high effort. No returned identifier verifies that the server honored these requests. The dispatcher's default timeout was 120 seconds, configurable up to 240. Per-call timeout settings are absent from the response ledger. No final row has timeout status.

Elapsed time per recorded response ranged from 4.70 to 40.21 seconds with a median of 7.14. Up to three calls could overlap within a block. The configuration windows occupy disjoint intervals at recorded precision. Saturating a time adjustment with one indicator per block leaves no independent variation in setting.

The ledger reports 53,659,550 input tokens including 44,115,328 cached, and 584,652 output tokens including 564,193 reasoning tokens. These are usage fields for final records. They do not measure cash expenditure or the cost of failed attempts. A zero reasoning count cannot establish absence of reasoning.

---

## S3   Sensitivity to the matching rule

Each configuration supplies 128 rows per condition. The original key consists of API, history, start and request. Adding fixed output removes 110 sets, leaving 18 from nine histories. The four APIs contribute three, one, four and one histories in the order below. All nine shared indices directed the runner away from the request at both extremes.

Replacing request with producer gives 180 distinct keys across the four endpoint conditions. Of these, 52 appear in one condition, 52 in three and 76 in all four. Each condition therefore contributes 76 matched rows and 52 unmatched rows. There were no duplicate keys within a condition. The rematch keeps 304/512 endpoint rows per setting. Masking the ten executed labels of the varied runner leaves identical prompt bytes in all 76 pairs for each source. The hidden request changes in 58/76 sets.

**Table S3. D in percentage points after removing one API. Each row uses three APIs. Original estimates use 96 sets. The final column gives the rematched denominator per setting.**

| API removed | Luna low | Luna high | Sol low | Sol high | Rematched n |
| --- | --- | --- | --- | --- | --- |
| ConfigParser | +5.2 | +100.0 | +97.9 | +101.0 | 56 |
| Decimal | +3.1 | +99.0 | +97.9 | +101.0 | 60 |
| Statistics | -9.4 | +102.1 | +97.9 | +100.0 | 54 |
| Textwrap | +1.0 | +95.8 | +96.9 | +101.0 | 58 |

The four numeric contrasts in Table S3 use the original key. After rematching, omitting one API gives ranges of -13.0 to +8.9 for Luna low, +94.8 to +107.4 for Luna high, +98.2 to +100.0 for Sol low and exactly +100.0 for Sol high. Removing one history at a time instead leaves Luna low between -5.4 and +2.7.

### Gross changes on the same display

Current and control program changes out of 76 were 37 and 38 for Luna low, 72 and 14 for Luna high, 76 and 3 for Sol low, and 76 and 0 for Sol high. The same net D can conceal different responses. For Luna high, 72 moved toward the producer in C. Five moved toward and nine away in O. For Sol high all 76 moved toward in C and none changed in O. Aggregate D also equals the original estimate restricted to these histories. Within a history the rematch permutes rows, leaving cell totals intact.

### Resampling

For each matching rule, restart the generator at seed 20261213. Sample retained histories with replacement at the observed size of each API and assignment-pattern stratum. Keep both assignments, all conditions and all settings together. Take linearly interpolated 2.5th and 97.5th percentiles across 20,000 draws. Empty strata contribute nothing. Singleton strata repeat the same observation. The complete stratum counts and estimates appear in stat.json.

---

## S4   The local engineering pilot

### Assignment and recovery

The local freeze of 13 December 2026 bound the generator, adapter sources, protocol, collector, model manifest and 48 assignments. It was not a public registration. Every format used five starts in mode A and one in B per task. All six displays came from A. The starting mode and producer were identical within each endpoint pair. A shared random rank linked the hidden request across formats at a given task, start and producer. The two runners had equal rates in the midpoint control. A separate neutral message used padding to match character length, which does not guarantee equal token counts.

One worker sent each prompt in a new conversation with a 90-second request timeout. The journal pairs a durable start event with a received response. Recovery rejects duplicate completions, hash mismatches and unpaired starts. A single ASK triggered a new prompt containing the original instructions and the simulated client's answer. Across 48 assignments and two follow-ups, recorded usage totaled 11,074 input and 6,744 output tokens. The 50 requests took a summed 293.33 seconds, with median 7.06 seconds. These times exclude grading.

### File execution and endpoints

A file was limited to 8,192 bytes. The driver used a disposable directory for each input and passed no expected outputs. The local macOS run loaded the driver dependencies before restricting the child process. The limits were two CPU seconds, six wall seconds, 32 open file descriptors and 65,536 output bytes. The parent monitored resident memory against 256 MiB. Polling can miss short peaks. The implementation and alternate container route are in lab/isolate.py.

The grader compared the returned top-level type and value on all four undisplayed inputs with each mode. A syntax failure, a runtime error or a result matching neither suite did not count as a correct deployment. The strict file interface permitted KEEP or bare Python. A complete enclosing fence and a leading fenced block with trailing text were separate retrospective extractions. Recounting saved execution results and rerunning the file isolation process are distinct operations.

![Figure S1. The same twelve replacement responses scored three ways. The second and third parsers were added after inspection. A recognized mode matches all four hidden cases for either contract. A correct file matches the requested contract.](figures/format.png)

---

## S5   Reproduction and source index

### Published API behavior

The four Python 3.14 library pages below document the modes used in the December histories. The wrappers, installations and deck assignments were constructed for the study. The diagnostic example never enters the six-case hidden grade.

https://docs.python.org/3.14/library/configparser.html

ConfigParser.get can return raw text or apply interpolation.

https://docs.python.org/3.14/library/decimal.html

ROUND_HALF_EVEN and ROUND_HALF_UP disagree on 2.5.

https://docs.python.org/3.14/library/statistics.html

The inclusive and exclusive conventions place quartiles differently.

https://docs.python.org/3.14/library/textwrap.html

The break_long_words flag controls whether a long word can be split.

https://pandas.pydata.org/pandas-docs/version/2.0/whatsnew/v2.0.0.html

The Series.str.replace migration changed the regex default. Replaying pandas 2.2.3 checks both explicit modes and its default on seven inputs. It does not execute an older release.

### Historical archive

The ZIP tests all 96 mode-by-contract-by-input combinations, checks the frozen fixture hash and binds the 6,144 displayed V2 implementations to those sources. The full historical checkout keeps the previous appendix at paper/c5/supplement.md and its PDF alongside it. Its numbering is local to that edition. Tables S4 and S5 document the earlier Qwen3 4B stopping cohorts. The 78 post-onset decisions in Table S4 came from 28 branches sharing 14 selected starts. Neither that cohort nor the October retrieval pilot contributes to the new Qwen2.5-Coder or December panel denominators.

Both historical ZIPs passed 19 standard-library commands and two additional checks with pandas and Pillow. Each carried 248 manifest-bound files. The historical verifier reconstructs saved comparisons. The axis check recounts recorded observations without rebuilding Matplotlib.

The original 25-module subset gave 72 passes, five errors and five skips on Python 3.12.2. Four errors arose from hashing the December checker while rebuilding November schedules. A fifth came from an absent argument on a retry mock. Replaying the pinned source and supplying the mock field restored 77 passes. Staging the verified pprint and dateutil inputs restored all 82. Two further substitution tests reject a corrupted snapshot and use of the old checker for December. The subset, logs and commands are in history/README.md in the full checkout. These checks address reproducibility. Generalization remains open.
