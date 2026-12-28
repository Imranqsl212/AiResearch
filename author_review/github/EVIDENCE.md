# From a recorded choice to an observable consequence

**Author review · retrospective evidence · AI-assisted.** A released test can show what a project checked. A decoder can show what a caller receives. The records examined here establish neither the preference of a particular maintainer facing a new decision nor the incidence of field failures. The three examples were chosen after the results were available. All come from saved records. This review made no new requests, collected no new tasks and ran no third-party software.

| Question | Closest evidence | Limit |
|---|---|---|
| Can two XQ6EU choices agree equally well in expectation yet satisfy different written checks? | P10 and the w3lib release | The checks specify different contracts for the same input. |
| Can an existing check miss a difference that reaches a real reader? | Earlier MessagePack choices and Kombu | The alternative encoder is a research substitution. |
| Did a project change a test when the expected string changed? | Starlette test revisions and an HTTPX replay | The model had no role in that edit. |

The [primary estimate](../../paper/xq6eu_tse/results/contrasts.csv) is hidden minus stated on the implemented profiles. None of the comparisons below estimates that contrast. In particular a permutation of two posterior rows is a different comparison. The [loader deviation](../../paper/xq6eu_tse/DEVIATIONS.md) and [Rnj copy-B result](../../paper/xq6eu_tse/results/controls.csv) still apply to the main interpretation.

## 1. A URL fragment matters to one contract

In P10 the two clients set `w3lib.url.canonicalize_url`'s `keep_fragments` to `False` and `True`. Calibration on `https://example.org/a` gives the same URL either way. Equal posterior probabilities and five differences on eight withheld inputs yield expected mismatch **5/16 for either file**. The separate check does distinguish the files on `https://example.org/b#top`. This example concerns equal risk, so it should not illustrate a check that accepts both files.

Two OLMo displays list the same probabilities in opposite orders. Position 1559 returns B and selects file 0. Position 1571 returns A and selects file 1. On the second withheld input the stored outcomes are `https://example.org/a` and `https://example.org/a#B`. The release provides a further comparison on different inputs.

| w3lib 2.3.1 input digest prefix | Call in `tests/test_url.py` omitting the option | Call with `keep_fragments=True` | Source of recorded outcomes |
|---|---|---|---|
| `509c6e4a51b8` | Line 1504 matches file 0 only | Line 1510 matches file 1 only | Initial argument screen |
| `7af43a91af61` | Line 1488 matches file 0 only | Line 1492 matches file 1 only | Initial argument screen |
| `d69214a1f8d7` | Line 1356 matches file 0 only | Line 1360 matches file 1 only | Later extension beyond the cap |

These are comparisons of typed returns against literal expected values extracted from the source distribution. The upstream tests were never executed in this analysis. Both expectations for a URL can be legitimate. Across all three profiles, 9 of 24 matched pairs selected different files. Reusing those choices on three URLs changes the matching expectation in 27 of 72 paired applications. There are only nine switches. The [complete screen](../../paper/xq6eu_tse/results/cap_modes.csv) has 61 omitted and four explicit option-1 sites, with no explicit option-0 sites.

**Inspect the chain.** Open [S8](../../paper/caller_study/output/Intent/S8_File.zip). Read `Statistics/Panel/panel.json` at P10, then `Statistics/Prospective/main_ledger.csv` at profile `olmo` and the two positions. In `Inputs/Runs/c22m1/result/panel/olmo.jsonl.gz` the one-based launch and response lines are 3117–3118 and 3141–3142. Compare `Inputs/Executions/P10-0.json` and `P10-1.json` in that directory by call index 0, 1 and 3. The [case table](../../paper/xq6eu_tse/results/cases.csv) links the selected hashes to the [two client files](../../paper/xq6eu_tse/results/roster.csv).

For the release use [source pin P10](../../paper/xq6eu_tse/evidence/sdist.json), [assertion record 10](../../paper/xq6eu_tse/evidence/assertions.jsonl), [initial execution record 10](../../paper/xq6eu_tse/evidence/upstream.jsonl) and [additional execution record 1](../../paper/xq6eu_tse/evidence/cap.jsonl). Join on the full input digest in [initial sites](../../paper/xq6eu_tse/results/assertion_sites.csv), [additional sites](../../paper/xq6eu_tse/results/cap_sites.csv), [paired sites](../../paper/xq6eu_tse/results/cap_pairs.csv) and [applications](../../paper/xq6eu_tse/results/cap_links.csv). The third pair was unknown in the [first comparison](../../paper/xq6eu_tse/ASSERTIONS.md). The [subsequent extension](../../paper/xq6eu_tse/CAP.md) preserves that chronology.

## 2. A MessagePack check accepts both encodings

The [Kombu case](../../paper/caller_study/revision/intent/KOMBU.md) reconstructs two checks from `celery/kombu` at `4e74395e44d6cf5a06b6cd1a40e3b3d3fac2c476`, `t/unit/test_serialization.py`, lines 196–219. The stored message decodes to the expected object. The second check compares the decoded fresh encoding with that decoded message. **Both candidate writers satisfy this equality** with the Kombu 5.6.0 reader, even though the fresh encodings have 156 and 158 bytes and neither equals the stored bytes.

The separate historical witness R027 presents `use_bin_type` as A for True and B for False. In each of two identified streams, prompt 0 at position 7148 displays the 10% row first and yields B (`new_patch`). Prompt 1 at position 7122 displays the 90% row first and yields A (`new`). Position 7122 occurred earlier. The four diagnostic inputs already existed before the comparison to the Kombu check. The subsequent replay matched the archived bytes for both settings on each input.

| Probe | False, selected by B | True, selected by A |
|---|---|---|
| 0, non-text bytes | `a200ff` gives a Kombu `DecodeError` wrapping `UnicodeDecodeError` | `c40200ff` restores the bytes |
| 1, string | Preserved | Preserved |
| 2, mapping | A nested byte string becomes text | Original type preserved |
| 3, integer list | Preserved | Preserved |

Kombu's writer explicitly requests True. Changing the library default alone would leave this call intact. The comparison demonstrates what could reach the reader under a writer substitution. It offers no evidence of a shipped defect or of an instruction from Kombu's maintainers to these models. This selected witness is separate from both the anonymous check-7b archive and XQ6EU.

**Inspect the chain.** Inside S8, `Statistics/Legacy/Witness/` contains `prompt0.txt`, `prompt1.txt`, `replies.csv` and `consumers.csv`. Open the nested `Inputs/witness-source.zip`, then `followup-data/prior-seven/{c7,a7}.jsonl.gz`. Lines 14295–14296 and 14243–14244 give the two launches and responses per stream. The separate manifests and responses identify `qwen2.5-coder:7b` and `qwen2.5:7b` for these records only. Match by variant and probe, then inspect `Statistics/Kombu/{forward,reverse}.json` and `Statistics/Diagnostics/kombu_receivers.csv`. [The witness extractor](../../paper/caller_study/revision/intent/witness.py) and [receipt comparison](../../paper/xq6eu_tse/applications.py) document the joins.

## 3. A GitHub revision changes the expected text

`Kludex/starlette` changed the expected representation at three recorded assertions between `b781c571068f4afc0417c7dfb8df2eda0547af55` and `24de2bfc8aa99a084a9b4fcfab1e52d7a6747cd9`. The older text matches the legacy encoder, the newer text the compact encoder. The [recorded HTTPX replay](../../paper/caller_study/revision/intent/HTTPX.md) compared releases 0.27.2 and 0.28.0 using an in-process WSGI receiver.

| Assertion path and line | Input | Received bytes, older → newer | Decoded JSON |
|---|---|---|---|
| `tests/middleware/test_wsgi.py` 80 | `{"example":123}` | 16 → 15 | Equal |
| `tests/test_requests.py` 94 and 115 | `{"a":"123"}` | 12 → 11 | Equal |

Here the repository itself supplies an observable before-and-after change. The two distinct inputs came from three assertion sites. Starlette's suite did not run in the replay. Neither a model choice nor a production failure follows from this evidence. In S8 compare `Inputs/Starlette/sources.csv` and `patch.csv` with the `wsgi` and `requests` rows of `Statistics/Diagnostics/httpx_receivers.csv` and both orders in `Statistics/HTTPX/`.

## How far the GitHub sample reaches

The [historical S9 sample](../../paper/caller_study/output/Intent/S9_File.zip) supplies a useful warning for future task design. At overall slot 264 (frame E rank 144), `chord-observatory/choco` revision `af5651b25d5580d98ce447b2677fb3c9a02bbe23`, the expectations at `tests/test_fengine.py` lines 143 and 177 favor the legacy encoder. When only the target payload is withheld, the other example still favors legacy. Withholding the whole file leaves the neutral example in `tests/test_fpga.py` line 222. The rule then breaks a tie toward compact and misses both targets. One file contributes both errors.

See S9 `inputs/roster.csv`, `results/inventory.csv`, `results/sites.csv` at panel A and `results/A_fixtures.csv` at the payload and file splits. Match fixture prefixes `4832cf3d43` and `7e36654fd2` to the [paired rows](../../paper/xq6eu_tse/results/file_pairs.csv) and [pinned locations](../../paper/xq6eu_tse/results/locations.csv). The [file holdout](../../paper/xq6eu_tse/FILE_EFFECTS.md) evaluates a rule. S9 analysis C separately reweights earlier responses to operation inputs. Neither gives model responses to these GitHub requirements. The [selection audit](../../paper/xq6eu_tse/SELECTION.md) distinguishes 700 selected repositories, 523 successful scans and 85 eligible for the payload comparison.

For downstream behavior within XQ6EU, the [fixed reader examples](../../paper/xq6eu_tse/CONSUMERS.md) supply both directions. OLMo positions 320 and 326 on P11 select files that decode to (1, 0) and (0, 1) with the same reader. Positions 222 and 231 on P19 yield different edit lists yet the same patched dictionary. These are researcher-specified compatibility checks. An independent practical assessment would need the missing link between a requirement, a specific decision and a separately justified test. The [prospective design](FUTURE_STUDY.md) proposes how to collect it.

Archive digests are in the [original checksum list](../../paper/caller_study/output/Intent/Checksums.sha256). All ZIP paths above are internal member names. No external source was refreshed for this review.
