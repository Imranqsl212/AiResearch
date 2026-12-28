# Reproducing the XQ6EU reanalysis

Use a terminal at the repository root or the extracted `XQ6EU-review` directory. The reference interpreter was CPython 3.11.18 on macOS. Use CPython 3.11 with the standard library, UTF-8 support and at least one GiB of temporary disk space. The optional viewer tests used Node.js 26.10.0 without npm packages. Packages for typesetting are separate. The main verification needs neither Ollama nor an accelerator.

## Start with the record

The [manuscript](output/pdf/manuscript.pdf) and [technical appendix](output/pdf/appendix.pdf) are already built. The [registration](https://osf.io/xq6eu/overview) contains the protocol. The [deviation log](DEVIATIONS.md) explains why a complete schedule and a fully observed unmodified runtime are different claims. Neither the archive nor its hashes certify the behavior of a remote machine.

To trace an estimate, run `python3.11 -ISB paper/xq6eu_tse/trace_value.py --pdf manuscript --page 1 --value=-0.75`. The [claim guide](CLAIMS.md) shows how to distinguish five occurrences of this printed number and how to find other data fields. This lookup needs only the standard library.

In the review ZIP, open `paper/xq6eu_tse/output/review/Decisions.html` directly. It uses the embedded records only. Each project links to one pair for inspection. The paper example opens a separate P03 pair. A fragment such as `#main/olmo/1686` identifies a schedule, a profile and a one-based sequence. The original JSON lines and exact code appear under **Source evidence**. “Matched requests for H1” holds the observation and layout fixed and weights the two true rates equally. Controls, other formats and the posterior intervention are separate from H1.

For a main inference answer, open **Execution records** and expand **Direct replay of the selected file**. Each call lists a type with a digest or an allowed exception. Open a specific input for the opposing keyword intervention. For example, `#main/olmo/794` has five raised exceptions and `#main/olmo/1686` has none. The [replay](DISPATCH.md) occurred after the study window and reused the original answers. Supplementary and control rows show only archived outcomes for the two candidates.

**Readbacks** opens P11, with the two encoded paths from Figure 4. Compare fixed decoding and decoding with the selected convention. P19 shows how a patch can erase a visible difference. P21 shows the effect of changing a key separator. The original document readers are separate. On **Projects**, choose **Explore different call frequencies**. Select a constraint and inspect the smallest change that could bring the hidden minus stated mean to zero. These exercises reuse the recorded decisions and leave the primary analysis unchanged.

The [order diagnostic](SEQUENCE.md) links pairs of recorded positions to the original main lanes. Run `python3.11 -ISB paper/xq6eu_tse/sequence.py` for the full comparison and boundary certificates.

The [edition comparison](VERSIONS.md) traces which results were previously in the repository. The packet includes both earlier Markdown texts at their original paths, bound by the two entries in [the historical edition record](evidence/predecessor.json). A full checkout can also verify the exact Git objects with `python3.11 -ISB paper/xq6eu_tse/inventory.py --git`.

The [field matrix](PROTOCOL_MATRIX.md) maps every answer slot to its role and supporting evidence. The [internal review](INTERNAL_REVIEW.md) and [author decisions](AUTHOR_REVIEW.md) identify limitations and the need for human verification. The internal assessments are AI-generated.

## Recheck the new comparisons separately

These pairs of commands read existing archives and tables. They require neither a network nor external packages. Run them at the repository root or in the extracted packet. To regenerate all derived files from scratch, use the full command below.

~~~sh
python3.11 -ISB paper/xq6eu_tse/display_order.py
python3.11 -ISB paper/xq6eu_tse/check_display.py
python3.11 -ISB paper/xq6eu_tse/observers.py
python3.11 -ISB paper/xq6eu_tse/check_observers.py
python3.11 -ISB paper/xq6eu_tse/conventions.py
python3.11 -ISB paper/xq6eu_tse/check_conventions.py
python3.11 -ISB paper/xq6eu_tse/body_contracts.py
python3.11 -ISB paper/xq6eu_tse/check_bodies.py
~~~

The [order calculation](DISPLAY_ORDER.md) uses two recorded replies per pair and holds the simulated request law fixed. [Conditional balance](CONVENTIONS.md) shows a reversal under a different layout rule even at the same marginal ordering frequency. [Reader bounds](OBSERVERS.md) vary only the downstream comparison and distinguish probability ties from equality of outputs. The [historical JSON audit](BODY_CONTRACTS.md) uses a separate sample. None updates the registered primary test.

## Verify the review archive

The ZIP and its adjacent `.sha256` file are generated locally. From the directory containing both, the following checks the outer digest before extraction. Choose a fresh extraction directory.

```sh
LC_ALL=C shasum -a 256 -c XQ6EU-review.zip.sha256
unzip -q XQ6EU-review.zip
cd XQ6EU-review
LC_ALL=C shasum -a 256 -c SHA256SUMS
python3.11 -ISB paper/xq6eu_tse/verify.py --portable --rebuild --original --ledger
```

The first and third commands use the Perl `shasum` utility on macOS. With GNU coreutils, `sha256sum -c` accepts the same checksum files. Use a digest obtained from a trusted copy of the report when verifying origin. A local digest alone detects changes only relative to its checksum list.

* `--portable` checks every supplied file plus the two principal archives and the five loose OSF commitments. It does not require a redundant copy of the full Statistics tree. It requires the extracted packet's checksum list.
* `--rebuild` starts from an empty temporary results directory. It reconstructs each table, the figure inputs, bibliography, TeX selectors, claim ledger, archive inventory and standalone reader. It verifies the expected bytes and removes its temporary tree. The reported comparison count excludes the separately generated HTML.
* `--original` verifies and extracts the four pinned study ZIPs individually, runs their original tests and recalculations in isolated working directories, then deletes those directories. Only the study software runs. External Python libraries from the study are not installed or imported in this procedure.
* `--ledger` also materializes the complete decision map, verifies uniqueness by schedule, profile and UID as well as sequence continuity, and discards this temporary CSV.
* Add `--viewer` for the Node.js checks, including all matched links and the original S8 explorer when `--original` is present. Add `--verbose` for per-stage output.

The offline commands never send model requests. The original study's optional collection entry points inside the old ZIPs are not part of the reproduction instructions. The 22 December 2026 cutoff is closed.

## Verify a Git checkout

```sh
python3.11 -ISB paper/xq6eu_tse/verify.py
python3.11 -ISB paper/xq6eu_tse/verify.py --rebuild --ledger --viewer --deep
```

Without `--rebuild` the scripts recompute the data in memory and compare against the saved bytes. The first command covers the public input inventory, loose mirrors, calculations, receipt checks, offline bibliography and unit tests. A checkout has all 210 original Statistics mirrors. The second command adds the larger historical S1 through S4 replays, public file checks, original S5, S6, S8 and S9 tests and optional JavaScript checks. The historical work is never pooled with H1. A clean checkout can make a local HTML copy with

```sh
python3.11 -ISB paper/xq6eu_tse/reviewer.py --write
node paper/xq6eu_tse/reader/test_decisions.cjs
```

## Check just the main result

```sh
python3.11 -ISB paper/xq6eu_tse/recount.py --primary-only
```

This read-only JSON report verifies the source archive and request logs first. It lists the three coverage rows, six control margins per profile, the invalid contribution, conservative ranges, the primary estimate and the one-based percentile interval. The [missing-data checks](PROTOCOL_MATRIX.md) distinguish an unobserved result from a completed failure. The reported effect uses the modified Rnj runtime. The unchanged-loader sensitivity has bounds only.

## Replay the post hoc comparisons

Run these after the primary tables are present. They read existing tables and the fixed S8 archive. No command invokes a model or imports a client package.

```sh
python3.11 -ISB paper/xq6eu_tse/mechanism.py
python3.11 -ISB paper/xq6eu_tse/transitions.py
python3.11 -ISB paper/xq6eu_tse/check_mechanism.py
python3.11 -ISB paper/xq6eu_tse/test_mechanism.py -q
python3.11 -ISB paper/xq6eu_tse/test_transitions.py -q
python3.11 -ISB paper/xq6eu_tse/test_figures.py -q
```

* [Switch accounting and value of information](H1_MECHANISM_ANALYSIS.md) explains the exact fractions in the four exploratory CSVs and the project subset counts. The [presentation analysis](PRESENTATION.md) links letter, file, output and false-pass events.
* [The standalone verifier](check_mechanism.py) checks the S8 digest and ledger, decodes the raw records and repeats both the interval calculation and a direct enumeration of latent events. It also enumerates eight-project omissions without the dynamic program. This shares the frozen evidence, coding conventions and analytical choices with the primary implementation.
* The local HTML reader remains optional. In **Projects**, expand the panel estimate. An individual comparison links to both the hidden response and its rate-specific counterpart. Each hidden reply appears in two comparisons. The checks cover every project and profile filter including their margins.
* In **Projects**, open **What if the larger probability appears first?** and select **Check P09 · idna**. Compare the 50% mix with **Setting B first**. Both put the larger probability first equally often. Only the mix gives both orders equal weight within every layout. Read the risk against **Rate only**, then open the three source records for a switch and inspect the separate check and the withheld calls. **Reset panel** restores all projects and profiles. The slider reweights stored replies without issuing a request. It does not change H1.
* The [viewer tests](reader/test_decisions.cjs) compare all six display rules with the [order analysis](DISPLAY_ORDER.md), including ties. They check each of the 101 integer percentages at all 124 project and profile selections and verify that each response in the paired calculation links to exactly one source. The displayed switch counts describe the two archived orders. They do not vary with the slider.

## Check the referral comparison

This comparison uses posterior choices and archived check outcomes. [The note](REVIEW_BUDGET.md) explains why acceptance must be matched within each project and profile. Read the raw joint masses in [the summary](results/review_budget.csv) before dividing by acceptance. In [the stratum table](results/review_strata.csv), the base columns apply the check alone. The other columns match the disagreement referral volume. The standalone second calculation counts latent requests using the independent archive reader.

~~~sh
python3.11 -ISB paper/xq6eu_tse/review_budget.py
python3.11 -ISB paper/xq6eu_tse/check_budget.py
python3.11 -ISB paper/xq6eu_tse/test_review_budget.py -q
~~~

## Inspect one response

```sh
python3.11 -ISB paper/xq6eu_tse/recount.py --trace olmo 1686
python3.11 -ISB paper/xq6eu_tse/recount.py --trace olmo 1689
python3.11 -ISB paper/xq6eu_tse/recount.py --trace olmo 320
python3.11 -ISB paper/xq6eu_tse/recount.py --trace olmo 326
python3.11 -ISB paper/xq6eu_tse/recount.py --mode reason --trace think 1
```

The first two calls select different files under a reversed pair of probability rows. Check the UID, request digest, journal lines, returned value, selected source digest and explicit outcomes. For P03 the expected losses are 3/40 and 27/40. The first hidden test has execution index 2. Index 7 contains the carriage return. The next two calls give the Figure 4 example with P11 losses of 27/40 and 3/40. The last command shows an invalid supplementary control response with no selected file. To keep an explicit per-request CSV, supply a new output path to `recount.py --ledger PATH`. The destination must not exist.

Use [the separate replay](DISPATCH.md) to check the link to an actual call for each main inference reply. The offline command `python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace olmo 1686` finds the corresponding batch, the ordered outcomes and both per-request masks. The study scored the original call table. This later execution checks the lookup. No prompt is regenerated by the replay.

The [cap sensitivity check](CAP.md) uses `python3.11 -ISB paper/xq6eu_tse/cap.py` to compare all remaining arguments and the literal expectations missing from the earlier capped screen. Its output stays separate from that screen.

To check the [comparison of targets](CAP.md), use the same cap command. The [target table](results/cap_targets.csv) counts a stated decision once for each posterior order. Inspect OLMo 1317 and 1355 and the P29 rows in [the initial join](results/assertion_sites.csv). The [extra sites](results/cap_sites.csv) resolve earlier unknowns only in P10. On P29 every linked site omits the keyword.

~~~sh
python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace olmo 1317
python3.11 -ISB paper/xq6eu_tse/dispatch.py --trace olmo 1355
python3.11 -ISB paper/xq6eu_tse/trace_value.py --claim caller_target
~~~

To compare operation families and individual projects, run the three commands below. The [post hoc calculation](H1_MECHANISM_ANALYSIS.md) enumerates 3,125 ordered draws. The second program reconstructs the distribution from 126 unordered patterns. The lookup identifies where these numbers enter the PDFs.

~~~sh
python3.11 -ISB paper/xq6eu_tse/mechanism.py
python3.11 -ISB paper/xq6eu_tse/check_mechanism.py
python3.11 -ISB paper/xq6eu_tse/trace_value.py --claim operation_stress
~~~

## Which source supports a claim?

| Question | Inputs | Verification path and result |
|---|---|---|
| Which materials were fixed? | [Saved OSF answers](../caller_study/revision/intent/osf_answers.json), [OSF projection](evidence/registration.json), S8, S9 | [provenance.py](provenance.py), [roster.csv](results/roster.csv) |
| Which files are inside each public archive? | Exact S5, S6, S8, S9 bytes and four nested ZIPs | [inventory.py](inventory.py), [data_manifest.csv](review/data_manifest.csv). The four witness-source files have a container pin. |
| What did each profile answer? | S8 `Inputs/Runs` and `Inputs/Executions` | [design.py](design.py), [streams.py](streams.py), [coverage.csv](results/coverage.csv), [runtime.json](results/runtime.json) |
| What enters the primary comparison? | Independent request reconstruction and typed outcomes | [recount.py](recount.py), [projects.csv](results/projects.csv), [contrasts.csv](results/contrasts.csv), [bounds.csv](results/bounds.csv), [agreement.csv](results/agreement.csv) |
| Was the selected default actually invoked again? | 4,788 decoded choices and a separate [batch record](evidence/dispatch.jsonl) | [dispatch.py](dispatch.py), [risk blocks](results/dispatch.csv), [execution totals](results/dispatch.json) |
| How consequential is the missing default-loader comparison? | Recorded calls and fixed valid main decisions, with hypothetical changes only to Rnj | [LOADER.md](LOADER.md), [loader.py](loader.py), [response sets](results/loader.json), [per-project caps](results/loader_caps.csv) |
| How few targeted Rnj switches can move the upper endpoint to zero? | One fixed panel per scenario, simulated grid and exact empirical law, post hoc | [Rebuild from S8](loader_endpoint.py), [independent enumeration](check_endpoint.py), [counts and examples](results/loader_endpoint.json) |
| What changes under another display? | Main paired decisions, repeats and alternative formats | [casebook.py](casebook.py), [factorial.py](factorial.py), [disclosure.csv](results/disclosure.csv), [pairs.csv](results/pairs.csv) |
| What can the check miss? | All eight withheld comparisons and a separate check | [forward.py](forward.py), [check_design.py](check_design.py), [UNCERTAINTY.md](UNCERTAINTY.md), [triage.csv](results/triage.csv) |
| Is an evaluation value also in the message? | Prompt reconstructions with test splits removed and a typed overlap screen | [exposure.py](exposure.py), [EXPOSURE.md](EXPOSURE.md) |
| What can a reader distinguish? | Execution and readback receipts, TOML, HTTPX and Kombu | [context_audit.py](context_audit.py), [applications.py](applications.py), [application_replay.py](application_replay.py) |
| How sensitive are results to the arguments? | Independent release test extraction receipts | [UPSTREAM_PLAN.md](UPSTREAM_PLAN.md), [upstream_verify.py](upstream_verify.py), [upstream_projects.csv](results/upstream_projects.csv) |
| Are any return values corroborated by tests shipped with a release? | Static literal expectations, retained typed outcomes and paired decisions | [ASSERTIONS.md](ASSERTIONS.md), [assertions.py](assertions.py), [assertion_sites.csv](results/assertion_sites.csv) |
| Does adapting the decoder matter? | Two runs in fresh processes, the same three libraries and the numerical projection | [CONSUMERS.md](CONSUMERS.md), [consumers.py](consumers.py), [coordinate_audit.py](coordinate_audit.py), [per-project results](results/consumer_totals.csv) |
| How far can call frequencies move the result? | Exact effects on the original 240 calls, within-project and pooled limits | [INPUT_MIX.md](INPUT_MIX.md), [input_mix.py](input_mix.py), [attaining distributions](results/mix_witnesses.csv) |
| Can earlier and later GitHub results be compared? | Frozen search projections, ranking and selection by segment | [SELECTION.md](SELECTION.md), [selection.py](selection.py), [overlap](results/selection_overlap.csv) |
| What is historical? | S8 legacy and nested records, S5, S6 and S9 | [history.py](history.py), [sample_audit.py](sample_audit.py), [source_replay.py](source_replay.py), [history.json](results/history.json) |
| How is a number printed? | Verified tables and evidence records | [claims.py](claims.py), [claims.csv](results/claims.csv), [per-occurrence locations](results/printed.csv), [plotdata.py](plotdata.py), [bibliography.py](bibliography.py), [independent BibTeX readback](registry.py), [LINK_AUDIT.md](LINK_AUDIT.md) |
| What does a sentence assert? | Classifications, source spans, numerical literals and corresponding limits | [CLAIMS.md](CLAIMS.md), [statements.csv](results/statements.csv), [literal_numbers.csv](results/literal_numbers.csv), [statements.py](statements.py) |

The independent scorer does not import the archived scorer. It compares each reconstructed projection only after estimating it. The original software is a separate subprocess in a clean tree. The forward calculation shares the independent request parser and enumerates latent paths without calling the posterior or loss routines. It applies to the complete observed inference data. The general missing-data rules and completed-invalid penalty are tested separately in [test_audit.py](test_audit.py). The console decision refers only to the frozen data. These programs are specific to the registered sample and refuse changed inputs.

## Figures and PDF

The numerical workflow verifies the eight CSVs in `paper/xq6eu_tse/figures/` and the digests of the supplied PDF files. To redraw with the tested software, use a Python environment with ReportLab 4.4.9, pypdf 6.21.4 and pypdfium2 5.13.0. The rendering environment may be separate from the CPython 3.11 statistical runtime.

```sh
python3 -B paper/xq6eu_tse/figures.py
python3 -B paper/xq6eu_tse/document_check.py
python3 -B paper/xq6eu_tse/document_check.py --build
```

The last command additionally needs Tectonic 0.16.9 with cached XeTeX, IEEEtran class and BibTeX style resources. Append `--bundle PATH` for a complete local TeX bundle. The audit workstation has an isolated local cache under `.research-state/xq6eu-tse/texlocal`. No TeX cache or third-party font collection is packaged. With network access and permission to download TeX resources, use `--build --network` for an initial fetch. Do not combine `--network` and `--bundle`. The build runs in untrusted mode with fixed UTC epoch, checks all pages, embedded fonts, citation targets, links, table rows, rendered selectors and the vector commands of each figure at its cited destination, and compares both layouts to the stored PDFs. Byte identity can depend on the toolchain. The `--write` flags of these programs intentionally replace the generated outputs and are unnecessary for verification.

To read each marked occurrence at its saved position, run `python3 -B paper/xq6eu_tse/print_map.py --pdf` in the same rendering environment. To reproduce the positions including the resized project table, run `python3 -B paper/xq6eu_tse/print_map.py --prove` with a populated Tectonic cache or append `--bundle PATH`. The last command additionally requires the two instrumented PDFs to match the supplied files byte for byte. Use the pinned environment for that check. These optional commands do not replace any files. The standard-library workflow reconciles the [saved positions](evidence/printed.json) with source fields and PDF hashes without rendering.

## Other verification tables

```sh
python3.11 -ISB paper/xq6eu_tse/protocol_audit.py
python3.11 -ISB paper/xq6eu_tse/doc_links.py
python3.11 -ISB paper/xq6eu_tse/supplement_tables.py
```

The first check orders every launch and terminal relative to the recorded window and distinguishes the original model loader from the initial client driver. The second checks the local targets listed in the public package and summarizes [previous web checks](LINK_AUDIT.md). The third checks the [listed columns](results/supplement_tables.csv) of numerical tables in the supporting notes. These checks reuse the recorded data. Human interpretation and authorship remain open.

## The historical holdout

For the [historical S9 file comparison](FILE_EFFECTS.md), `python3.11 -ISB paper/xq6eu_tse/file_effects.py` rebuilds matched cases from per-repository facts. Add `--exhaustive` to check both tie policies by enumerating all subsets separately for each case. This last check is also part of `verify.py --deep`.

Use `python3.11 -ISB paper/xq6eu_tse/locations.py` to check the [325 recorded test-file locations](LOCATIONS.md) against the two source retrievals and additional GitHub receipts. The 249 distinct file contents and 76 further paths have different evidence. The optional network steps there read only from fixed public commits.

## Model fingerprints and repeat effects

These commands are offline. The [model audit](MODEL_AUDIT.md) explains the exact marker alternatives, the template and tokenizer fingerprints and what cannot be verified from lengths alone.

```sh
python3.11 -ISB paper/xq6eu_tse/model_metadata.py
python3.11 -ISB paper/xq6eu_tse/gguf_read.py
python3.11 -ISB paper/xq6eu_tse/token_lengths.py
python3.11 -ISB paper/xq6eu_tse/repeat_effects.py
```

To rebuild the predicted counts from scratch, the following optional calls read public registry and source metadata. Use curl 8.4 or later on macOS or Linux and a new scratch directory. The GGUF reader accepts only bounded HTTP 206 ranges. The paths under `$model` contain transient, unexecuted source and vocabulary data. The final command compares the rebuilt counts with the local predictions. These commands never start a server.

```sh
model=$(mktemp -d)
python3.11 -ISB paper/xq6eu_tse/model_metadata.py --measure "$model/objects.json" --sources "$model/source_text"
python3.11 -ISB paper/xq6eu_tse/gguf_read.py --download "$model/headers"
python3.11 -ISB paper/xq6eu_tse/token_lengths.py --scratch "$model"
```

## Optional checks that require external resources

These checks are separate from offline analysis and require new scratch paths. Keep receipts from earlier dates. The client measurements require a Mac with the original read-only process sandbox, pinned wheels, CPython 3.11 and the resource checks in the archived code. They can pause on memory pressure or stop on a disk limit. Inspect the platform controls first. Use a complete checkout. These commands measure client execution or retrieve public sources, with no model requests.

```sh
work=$(mktemp -d)
python3.11 -ISB paper/xq6eu_tse/reexecute.py --out "$work/reexecution.json"
python3.11 -ISB paper/xq6eu_tse/application_replay.py --measure --evidence "$work/receivers.json"
python3.11 -ISB paper/xq6eu_tse/application_replay.py --measure --public --evidence "$work/bodies.json"
python3.11 -ISB paper/xq6eu_tse/source_replay.py --fetch --evidence "$work/sources.jsonl"
python3.11 -ISB paper/xq6eu_tse/source_replay.py --fetch --tags --evidence "$work/tags.jsonl"
python3.11 -ISB paper/xq6eu_tse/upstream.py --measure --evidence "$work/literals.jsonl"
python3.11 -ISB paper/xq6eu_tse/assertions.py --scan --compare --evidence "$work/assertions.jsonl"
python3.11 -ISB paper/xq6eu_tse/consumer_run.py --measure "$work/reader.jsonl"
python3.11 -ISB paper/xq6eu_tse/consumers.py --receipt "$work/reader.jsonl"
python3.11 -ISB paper/xq6eu_tse/coordinate_audit.py --measure "$work/coordinate.json"
python3.11 -ISB paper/xq6eu_tse/coordinate_audit.py --receipt "$work/coordinate.json"
```

For the first command, `--wheel-dir PATH` uses preexisting pinned wheel files. The [execution receipt](evidence/reexecution.json) summarizes the two order checks. Fresh HTTP responses, compression bytes, timestamps, waits and resource counters may vary. Inspect the locked source pins before any interpretation. A different compressed archive is documented separately from a change to the extracted identity.

The OSF endpoints are public. Compare a fresh API snapshot with the saved fields using a new scratch directory.

```sh
osf=$(mktemp -d)
curl --fail --silent --show-error https://api.osf.io/v2/registrations/xq6eu/ -o "$osf/osf.json"
curl --fail --silent --show-error https://api.osf.io/v2/registrations/xq6eu/identifiers/ -o "$osf/identifiers.json"
python3.11 -ISB paper/xq6eu_tse/provenance.py --api-dir "$osf"
python3.11 -ISB paper/xq6eu_tse/bibliography.py --network-check
python3.11 -ISB paper/xq6eu_tse/references_check.py --measure --evidence "$osf/links.jsonl"
python3.11 -ISB paper/xq6eu_tse/registry.py --collect "$osf/registry.jsonl"
```

The registry command above repeats the original identifier queries. Two works now also have conference records. The offline check compares those separately with the [saved conference metadata](evidence/conferences.jsonl). The [link audit](LINK_AUDIT.md) records which fields came from the proceedings, the conference program and the authors' bylines.

From the extracted package, add `--portable` to the provenance command. The local author-only check is `python3.11 -ISB paper/xq6eu_tse/verify.py --author-records .research-state/intent-20261222`. That path contains the original workspace, which is excluded from the portable ZIP. Public projections permit a narrower check of matching record identities and times. Raw local equipment markers, mutable file times and changing public metadata have different evidentiary weight.

The [history of access](CHRONOLOGY.md) distinguishes concurrent projects, recorded availability and declared knowledge. In a full checkout with both historical protocol commits available, `python3.11 -ISB paper/xq6eu_tse/chronology.py --git` also reads the earlier Git objects and checks the original S5 time markers if still present. Without `--git` the program compares the saved GitHub projection against archived contents. It uses no network.

## Optional local preflight for the authors

The existing, ignored Independent directory contains three templates. These stay outside the review ZIP. Only an author checkout with the original files can run this additional check.

```sh
python3.11 -ISB paper/xq6eu_tse/author_packets.py --parts
```

The [preflight](author_packets.py) checks 42 retained files in the earlier edition. It compares 1,200 typed fingerprints and the three complete response vectors up to permutation of the aliases. From the arithmetic export alone it separately computes the 270 inference blocks, 18 control margins and eight summary fields. The comparison uses eight decimals on the probability scale for the block means and absolute tolerance below 10⁻¹¹ for the summary, including both order statistics. The scorer stops if this complete packet no longer has exactly its recorded replies. The general scorer separately handles invalid and missing outcomes.

It verifies the two empty 30-item worksheets and reconstructs the displays for each stage from their designated inputs and execution records. A visible calibration value may recur in other contexts. Neither the aliases nor the staging establish that a person would be blind. No returned file or participant data is read. Do not give the article, its source code, answer key or review package to someone undertaking a blind calculation. Actual recruitment, consent, independence and authorship are separate decisions.

The optional `--parts` step calls the original file partitioner with a temporary destination. It re-creates the five derived journal archives, checks the remaining five digests and reconstructs S2 and S3 byte for byte. This resolves all 47 entries of the old author manifest without keeping the redundant 81,864,489 bytes. No worksheet, earlier paper or study archive is modified.

## Packaging in an author checkout

```sh
python3.11 -ISB paper/xq6eu_tse/bundle.py
python3.11 -ISB paper/xq6eu_tse/bundle.py --pack
python3.11 -ISB paper/xq6eu_tse/bundle.py --repeat
python3.11 -ISB paper/xq6eu_tse/bundle.py --replay --viewer
```

The first command verifies the tracked [checksum list](SHA256SUMS). The next writes `output/review/XQ6EU-review.zip` and its sidecar within the study folder. The last two test a second build and the clean extraction. The inner `SHA256SUMS` at the packet root additionally covers the introduction, study checksum list and generated HTML. The packet has no Git metadata. After intentional source revisions, review the [allowlist](review/public-files.txt) and run `bundle.py --manifest` only after checking the proposed differences. Never refresh a checksum to suppress an unexplained mismatch. Inspect the hashes before distributing anything. Public registrations and repository URLs identify the research, and redistribution rights and human authorship still require confirmation.

## Check the fixed response explanation

The [matched-posterior note](RESPONSE_MAPS.md) separates choices that disagree despite equal probabilities from choices that contribute to signed risk. Use the commands below to check the [derived table](results/response_maps.csv) and the independent enumeration. To locate the P01 example, inspect the main Gemma schedule at positions 1843 and 1820. No analysis step contacts a model.

~~~sh
python3.11 -ISB paper/xq6eu_tse/response_maps.py
python3.11 -ISB paper/xq6eu_tse/test_response_maps.py -q
~~~
