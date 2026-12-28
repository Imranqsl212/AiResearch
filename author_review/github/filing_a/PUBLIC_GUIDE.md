# Registration A · choosing a Python revision against a maintainer requirement

**Scope.** This package specifies how a future evaluation will use pre-existing public changes. It supplies no new outcomes, access grants, identities of participants or proof of independent review. XQ6EU and the separate loader proposal do not supply any observations to this evaluation. Selection begins only after approved registration A, permission and staffing. Candidate execution and model decisions also require a distinct approved linked record B.

## Locating the material

Extract all six ZIP files into **one empty directory** preserving paths. From that root the study rules are in `author_review/github/accelerated/RULES.md` and the present guide is in `author_review/github/filing_a/`. The folder named registration holds only shared date-independent utilities, repository identity evidence and the historical OSF schema projection. The earlier schedule and the private evidence ledger are deliberately absent.

| OSF field | ZIP | Contents |
|---|---|---|
| 344-42 | A01_Design | Public index, six design fields, dates, responsibilities, B template and integrity checker |
| 344-49 | A02_Acquisition | Public history, clocks, file comparisons, exposure checks, request code and custody |
| 344-60 | A03_Displays | Layouts, exact user-message generator, masking and static token checks |
| 344-64 | A04_Measurement | Role instructions, four blank CSVs, participant protections, journal accounting and verdicts |
| 344-68 | A05_Indices | Gain equations, missing records and exact aggregation |
| 344-73 | A06_Analysis | Independent comparison functions, transition tables and synthetic validation entry point |

[Sampling rules](../accelerated/RULES.md) · [Prior use](PRIOR_USE.md) · [Acquisition](ACQUISITION.md) · [Historical evidence](ARCHIVE.md) · [Masks](MASKING.md) · [Independent assessment](PEOPLE.md) · [Endpoints](ENDPOINTS.md)

The form, its six attachments and the index jointly specify A. If a material inconsistency is found, stop the affected stage, disclose the discrepancy, knowledge available and disposition before any prospective correction. Never choose a version based on observed yield or outcomes. Record the time and scope of each permission in restricted storage.

## Independent checks

Use CPython 3.11. Design and verification scripts use the standard library. Run the following from the root of the extracted files. Supply the original directory of six ZIPs and copy the independent index digest from OSF field 344-86. Tests use invented records and temporary directories only.

```sh
python3.11 -ISB author_review/github/filing_a/check_public.py "$UPLOADS" "$INDEX_SHA256"
python3.11 -ISB author_review/github/filing_a/test_public.py -q
```

INDEX.json maps every unique logical attachment path to the lowercase SHA-256 of its exact bytes. Its own digest is computed on UTF-8 JSON with sorted keys, no extra whitespace, no ASCII escaping and no final newline. The form cites this digest and all six container digests. The index excludes itself and the form. The public manifest uses the same serialization with six fields only. The approval ledger, local working copies, human signatures, private source keys and information about a particular host are outside the public package. The check proves integrity relative to the separately supplied digest. It cannot attest to role, identity, eligibility, completeness of the historical record, ethical clearance or permission.

## Physical artifact verification before A

On the authorized offline Linux amd64 machine, the custodian stages a directory of ordinary files. Include the exact registry `manifest.json`, the four blobs named `sha256-HEX` from the public design's model_parts, the unmodified release archive named `ollama-linux-amd64.tar.zst` for this check, the extracted `ollama` binary, the raw reported placeholder `show-template.txt` and pinned `olmo3.go`. The placeholder is exactly the UTF-8 bytes of `{{ .Prompt }}` without a newline. A hand-written placeholder is insufficient evidence of what was installed. Verify provenance against the approved host separately. No code in those files is run.

```sh
python3.11 -ISB author_review/github/filing_a/artifacts.py --installation "$APPROVED_FILES" > installation-report.json
```

The separate `--prefix` option accepts a directory with `header` and `olmo3.go`. The header is exactly bytes 0 through 3939968 inclusive of the pinned OLMo model blob, with no tensors. The renderer is [Ollama's versioned source](https://github.com/ollama/ollama/blob/cc4069396f3ad2c370c53eed2e4a42ac13adab84/model/renderers/olmo3.go). The synthetic projection in A03 uses only this prefix and source with the historical placeholder. It establishes no runtime equivalence. No model, model weights, historical prompts, private data or third-party implementation are distributed. Entrust source acquisition and artifact staging only to authorized custodians.

## Study boundaries

The historical window reduces dependence on future events. It also favors observable, short-lived, single-file integrations. A model may know related code. Independence of test construction is procedural and cannot rule out recognition. The unit is a selected repository. The interventions vary the presentation of two offered revisions. Do not interpret the results as repair generation, prevalence of defects, user preferences or causal evidence about a model's internal reasoning.
