# Reproducing the Python default study

The primary record is the raw ledger. The CSV and JSON tables are derived. This supplement uses a small subset of an earlier project and retains its directory names to allow byte-level checks. No language model, service account, API key, network or third-party library is needed to verify the reported calculations. Replies from the evaluated models are handled only as data. The NOTICE explains how artificial intelligence was used in developing the study itself.

## One command

Extract S1_File.zip to an empty directory and run this command in the directory containing this README. Use CPython 3.11 in a POSIX environment. CPython 3.11.18 on macOS with an Apple M1 ran the caller measurements and analysis. Two NVIDIA Tesla T4 GPUs on Kaggle ran the separate Linux replication. The verification path imports POSIX modules including fcntl and resource. It requires no GPU.

~~~sh
python3.11 -B -S -m paper.caller_study.verify
~~~

The verifier checks the file hashes in SHA256SUMS when present, runs independent contract tests, reconstructs the ordered schedule and verifies launch and response links. It recomputes the release results, stability, transfer and deployment summaries, including masked, missing and unusable choices. The verifier compares every derived file with the supplied data. It disables subprocess launches and network connections in its process. Like any local checksums, these checks detect disagreement with the supplied record. They cannot prove its origin, timing or authenticity. A checksum inside its own archive does not authenticate the archive.

Use the same command with --inputs for an input-only check that does not load any new response or test outcome. It tests the new design and calibration logic against known historical measurements and deliberately constructed fixtures. Its output alone cannot establish successful collection.

## Starting points

All paths below are relative to paper/caller_study unless otherwise stated.

| File | What it answers |
| --- | --- |
| PROTOCOL.md and lock.json | Which contrasts, thresholds, inputs, configurations and stopping rules were fixed locally? |
| OPERATIONS.md | When were short series and stricter memory limits introduced during the study? |
| design.py and endpoints.py | How are assignments, correct letters, losses and missing responses defined? |
| artifacts.json | Which exact weights, manifests and ancillary layers are named by the profiles? |
| kaggle/PROTOCOL.md | Why was a separate experiment conducted on Linux and how did it differ from the Mac run? |
| records/kaggle/{s,g,q}.jsonl.gz | When did each Linux request start, what did it return and which requests finished normally? |
| records/kaggle/{s,g,q}.json | Which fingerprints, options and technical test replies apply to each lane? |
| records/kaggle/machine.json and outcome.json | Which devices ran the job and do the raw ledgers agree with the run summary? |
| records/checkpoint_127.jsonl.gz and records/mac_health.json | Which requests were completed in the separate Mac study, and how many passed the monitored launch checks? |
| results/platform_overlap.csv | Do the CPU and GPU choices agree on the 127 common SmolLM2 assignments? |
| records/checkpoint_110.jsonl.gz | Did continuation after the requested pause leave the first 110 records untouched? This is a duplicate prefix for integrity checking only. |
| records/new_calls.jsonl.gz | Which package, file, hash, typed argument and result or exception were observed? |
| records/stdlib.json | Which held input and output strings were used for each operation? |
| records/source_index.json | Where does each literal occur in its source distribution, and which menu value does it match? |
| upstream/arguments.json | Which upstream literal expressions, file hashes and source locations supplied the exploratory data? |
| results/summary.json | What are the exact counts and rounded estimates for the manuscript? |
| results/coverage.csv | How many Linux assignments were valid, invalid, lost or not started for each stage and family? |
| results/decisions.csv.gz | How does each planned job map to a response, target and score? |
| results/release.csv | What does each installation contribute? Historical series have names beginning with pickrelease. |
| results/paired_checks.csv | How do opposite tasks and swapped letters behave in a separate recount from the message text? |
| results/bridge.csv | How does the selection on a pair of binding prompts translate to a change in the expected caller loss? |
| results/modules.csv | Does the answer and the loss depend on whether the prompt supplies posterior probabilities? |
| results/transitions.csv | Which of 384 matched pairs per profile become correct or incorrect with assistance? What is the paired cost difference? |
| results/deployment.csv | What changes by presentation, result stratum, package and diagnostic? |
| results/fresh_calls.csv and results/caller_consistency.csv | Do omitted and explicit bindings agree? Does the explicit response survive the edit? |
| results/caller_directions.csv and results/caller_individual.csv | Which directions and individual test inputs account for a difference? |
| results/caller_sensitivity.csv | What would the same fixed policies cost under altered true sampling rates? |
| results/attainable.csv | How many mismatches are unavoidable even if the selector knows the test outputs? |
| NOTICE.md | Which records are original, historical or derived from upstream material? |

The supplementary source-argument experiment in records/source_calls.jsonl.gz and results/source_calls.csv contains 300 isolated calls. In results/source_values.csv each row is the paired summary for one argument and one migration direction. The additional result has no effect on assignment order, eligibility or the primary prediction.

After observing the caller tables, we added a decomposition in attainable.py. Its CSV reports counts out of 40 for each input and direction. The selector knows all four test outputs. The blind minimum takes a single best action for this input. The signal minimum permits a different action for each displayed calibration result and reliability. The request minimum permits a different action for each actual request. For each information set we sum errors for each file within each allowed group of worlds, take the smaller sum in each group and add the minima. These hindsight bounds have access to the test input. The actual policies were selected using calibration data alone. The recount reads the calls by address and uses another implementation of the decision rules. The patterns in the CSV identify identical outputs, distinct aligned outputs, sensitivity in one release only and a residual category. Counts in summary.json are unweighted totals. The distinct and frequency results in the same file give packages equal weight before averaging across packages.

## Units and status

An additional descriptive check was specified during the Linux run, before viewing the answers. The script transitions.py matches each raw task to the assisted version that differs in just the probabilities line. A gain means only the assisted reply is correct. A loss means only the raw reply is correct. A pair with either answer unusable is separate. The script enumerates ten runner cards on each of four held inputs and checks the cost totals against the formula in endpoints.py. The number of mistakes prevented by assistance can be negative. These are within-panel descriptions and leave the pre-existing control thresholds unchanged.

The R panel uses a single installed side for each of 60 packages. C uses 24 separate standard-library operations. B uses 14 directions for seven packages. A repeated answer is assessed between two opposing rates under one label assignment. It differs from repeating the identical prompt on a later pass. The conditional labels X and Y in B denote the destination's original setting and the alternative, respectively.

The paired check identifies the installed setting from the literal in the signature, reads the letter mapping and enumerates all 20 request and card combinations from the message. It recomputes the four scored margins, opposing pairs and four-message successes from the raw replies. The check uses a second implementation within the same project. For every usable pair of opposite targets, the number correct equals the count of identical letters plus twice the count of pairs with both correct. Under reversed letter mappings, selecting the same setting requires different letters. The columns opposing_valid and relabel_valid count fully usable pairs for these two comparisons separately. There are two potential pairs per contrast per installation in each comparison.

An exploratory classification in paired_checks.csv groups four replies by their observable pattern. Read the mapping with installed value at A first, then the mapping with installed value at B. Within a mapping read retain before change, or high before low. The possible targets are ABBA and BAAB. A dash denotes a missing or invalid response. Among complete quartets, letter_A and letter_B repeat a single letter. A first_setting quartet always selects the installed setting for orders, or the displayed setting for evidence. A second_setting quartet always selects the other setting. An arm_only quartet reverses its letter when the arm changes and preserves it when the mapping changes. The remaining patterns are four successes, four failures, or a three-to-one split of letters. A pattern is a property of these four messages. Alternative explanations coexist because the displayed binding and installation stay fixed at a site.

In the decision table, sequence is the one-based position in the complete design. Each launched request has a start row and a terminal event linked by a SHA-256 digest of the canonical JSON. An invalid completion is a received response with no usable letter. A transport, resource or interrupted event means a launch has no result. Unstarted positions have no launch. Empty targets identify masks. A target containing more than one letter permits any of those letters on a tie. Repeated occurrences of a uid in different stages or families are planned. Only the full key (stage, family, uid) is unique.

A cost of 40 integer units represents one mismatch per input. The raw columns model, fixed, best, opposite in modules.csv are totals in fortieths. The columns loss, valid_loss, fixed_loss and best_loss there are normalized fractions. In deployment.csv the cost columns are already normalized, including the cost of asking where appropriate. A shared display contributes twice the weight of either of two distinct displays. A valid-only loss with zero valid choices is undefined. The release gap is a difference of counts out of 240. Fractions in generated tables are rounded to ten decimals. All main calculations start from integers or rational fractions.

The source-argument and altered-rate analyses are exploratory. In bridge.csv each fully usable opposing-rate pair contributes a mean loss equal to midpoint minus 0.8 times slope. Here midpoint averages both selected files under equal request probabilities. If H and L are the actions selected at high and low rates, X is the displayed setting and Y the opposite, the slope is one quarter of the sum of losses for (X,L) and (Y,H) minus one quarter of those for (X,H) and (Y,L). Equal choices give zero slope. For a fixed pair of actions and an altered true high rate r paired with 1-r, replace 0.8 by 2r-1. This changes the evaluator's mixture, without generating a new answer.

For the 28 release decisions with a measured caller, summary.json reports two additional, exploratory comparators under bridge. The blind rule minimizes the cost of the historical calibration examples with equal weights on the two requests. The calibrated rule uses their probabilities conditional on the displayed binding. Both keep the existing file on a tie. The release models had no access to these costs. All model and comparator losses refer to the same assigned directions. The full migration comparison instead uses both directions and displays a caller result that may be shared.

## Incomplete panels

Never read a score with zero receipts as an observed performance estimate. Check the coverage table and the completion flag first. The primary decision uses complete profiles. Its possibility check asks whether suitable replies at the missing positions could still satisfy all thresholds together. To maximize the gap, assign unobserved tickets correctly and unobserved inferences incorrectly. Requiring an additional repeated letter for a pair beyond those available at that maximum costs one correct evidence answer. A pair containing a received invalid response can never repeat. The check never alters received answers.

For loss, best_completion fills each unobserved choice at its cheapest test cost. It preserves unavoidable mismatches. A valid completion uses only permitted actions. Where an invalid completion is allowed, include the failure penalty as another candidate. For example, an unobserved transfer response has a minimum cost of one tenth on distinguishable held inputs and zero on the others. The highest cost allowing an invalid response is one. Values in possible_gain give lower and upper differences on the same tasks. In the code and table comparison a block of four cannot succeed if an observed answer is wrong. Agreement maxima are computed jointly within each three-pass observation. The upper and lower bounds are compatibility checks. They impose no probability model on the missing responses and do not count as measurements.

## Reconstructing the requests

The following command prints the CPU release requests for one configuration. It does not dispatch anything. The s, g and q profiles refer to SmolLM2, Granite and Qwen2.5-Coder. Omit the two filters to emit the complete schedule. For the GPU payload use the reported model tag and set options.num_gpu to 99. The audit rebuilds each payload and verifies its SHA-256 against a saved launch. Every receipt contains the index of its start in the original schedule and a within-family index. The three Linux ledgers are ordered within model, with different models permitted to run concurrently.

~~~sh
python3.11 -B -S -m paper.caller_study.inventory export --family s --stage release
~~~

The earlier releases and their hashes are listed in paper/astra_tse/distribution/archives.csv. To see the fourteen required archives and public download URLs run the following command.

~~~sh
python3.11 -B -S -m paper.caller_study.inventory sources
~~~

The fourteen distributions above cover the measured package calls. The source index covers all 120 distributions in archives.csv. It records the module, class or function, argument, literal type and line number of each default. Ordinary verification matches the index with the hash inventory and every release message. Recreating source locations requires a separate cache of the 120 original tarballs named by their SHA-256 with the .tar.gz suffix. The following optional command reads only the archive members needed for the index and does not import any package.

~~~sh
python3.11 -B -S -m paper.caller_study.source_index replay --cache SOURCE_CACHE
~~~

The manually selected Peewee example under manual_example records a source for the documented value in the same distribution as the declaration. Open docs/peewee/api.rst at line 4799 and peewee.py at line 6977 inside the [3.18.3 source distribution](https://pypi.org/project/peewee/3.18.3/#files). To compare with the experiment, filter results/fresh_calls.csv to project peewee, probe 3 and setting omit. The variants new and new_patch use different defaults with identical inputs. A changed dependency count does not in itself establish what a real caller wants.

## Fresh inference and execution

Recomputation and a new measurement are distinct. For an independent new experiment, first make a separate copy, assign a new protocol identifier and future collection window, choose a private destination for all new receipts, and publish or timestamp that study's plan before observations. Do not append to these records. The collector in the recorded study deliberately refuses runs past its original deadline or against an already sealed record. Its Mac-specific resource limits should not be relaxed. The plan export gives a portable input interface. Record your own model packaging, runtime and any changes and compare outcomes only after the new schedule closes.

The Mac runner used a localhost-only service with a pinned binary, CPU-only options and no conversational state. The 127 replies are retained under the local field of summary.json, including missing-data bounds for the unfinished CPU study. The profiles, primary, ledger, and per-job tables outside that field describe the independent Linux run. Neither of the two copies of the first 110 local replies contributes to the Linux scores.

To rebuild the Linux notebook without executing it, replace USERNAME with a valid Kaggle handle and use a new output directory. This command creates a private notebook specification locally. Opening the notebook and running its cells is a new experiment and consumes accelerator quota.

~~~sh
python3.11 -B -S -m paper.caller_study.kaggle.pack new-copy --user USERNAME
~~~

The packed input is a compressed JSON object containing the model catalogue, ordered assignments, preflight checks, message dictionary and settings. Its SHA-256 is 1ddadf3fb7dfdad15ccd39e3ec8122641ed6d87863c75ee1e4b9506138406f4e. The notebook verifies that the decoded addresses agree with the original order. It then downloads the versioned Linux release of Ollama and public model layers, verifies all digests, and performs the preflight. Weights and software binaries are excluded here. Concatenate the registry URL and manifest_path with a slash in artifacts.json to find the manifest. A tag can move. A different digest means a different configuration. We exclude private application logs, machine identifiers, cache files, credentials and service keys.

For a source-only reconstruction, use the files named by their SHA-256 plus .tar.gz and check the 28 variants with the following command, replacing SOURCE_CACHE with that private folder. The optional upstream extractor verifies arguments without executing test files.

~~~sh
python3.11 -B -S -m paper.caller_study.execute inventory --cache SOURCE_CACHE
python3.11 -B -S -m paper.caller_study.upstream.select --cache SOURCE_CACHE
~~~

The archived driver requires a local macOS sandbox and fresh temporary directories for any new execution. It is not invoked during offline verification. The earlier public edition is [available at its original revision](https://github.com/Imranqsl212/AiResearch/tree/8b1358ec0385cbb4c14917580d6ef56a5a478e24/paper/astra_tse).
