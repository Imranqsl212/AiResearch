# From a headline to the observed records

[Open the searchable offline register](index.html) to filter by claim text, evidence type, table or figure.

Each entry specifies the sample, counting unit, scope and the command that checks the source. Run commands from the checkout or extracted review root. The [machine-readable catalog](ledger.json) includes a SHA-256 digest of each referenced JSON value after canonical serialization. For .json.gz records, decompress the file before following the path. The [article index](../article/index.json) links every figure and table to these entries by name.

For the archived V2 study, the [earlier register](../../astra/claims.json) covers the original analyses. See the [literature comparisons](../related/README.md) for claims attributed to other authors. A record check tests arithmetic and correspondence with the archived material. It cannot establish authenticity of a provider, experimental independence or generalization.

~~~sh
python3 -B -S -m paper.astra_next.claims
python3 -B -S -m paper.astra_next.claims --show raw_policy
~~~

## development

1,919 scorable responses across 20 of 27 settings.

**V1 development screen** · 2,592 scheduled choices · measurement · checked against local records

Final assignment records. The legacy attempt field also counted skipped rows.

- [astra/audit.json](../../astra/audit.json) at `/v1`

`python3 -B -S -m paper.astra.replay`

## display

The displayed output changed on 110 current endpoint pairs in each setting.

**V2, 3,072 saved choices across four configurations** · 128 paired assignments per setting · measurement · checked against local records

The planned change combines a new history with a new displayed value on these rows.

- [astra/audit.json](../../astra/audit.json) at `/v2`
- [astra/stat.json](../../astra/stat.json) at `/planned/composition`

`python3 -B -S -m paper.astra.replay`

## planned

Change in following under the current history minus the other change, in counts. Luna low +0/128, Luna high +127/128, Sol low +125/128, Sol high +129/128.

**V2, original pairing, 64 retained histories** · 128 paired sets of four responses per setting · measurement · checked against local records

Multiply by 100 for percentage points. History resampling conditions on the selected tasks and retained assignments. Collection time varies with setting.

- [astra/stat.json](../../astra/stat.json) at `/planned/composition`
- [astra/stat.json](../../astra/stat.json) at `/planned/contrasts`
- [astra/stat.json](../../astra/stat.json) at `/planned/conditional_bootstrap/overall`

`python3 -B -S -m paper.astra.replay`

## constant_producer

Change in following under the current history minus the other change, in counts. Luna low +3/18, Luna high +18/18, Sol low +18/18, Sol high +18/18.

**V2, fixed request, 9 retained histories** · 18 paired sets of four responses per setting · measurement · checked against local records

Multiply by 100 for percentage points. History resampling conditions on the selected tasks and retained assignments. Collection time varies with setting.

- [astra/stat.json](../../astra/stat.json) at `/constant_producer/composition`
- [astra/stat.json](../../astra/stat.json) at `/constant_producer/contrasts`
- [astra/stat.json](../../astra/stat.json) at `/constant_producer/conditional_bootstrap/overall`

`python3 -B -S -m paper.astra.replay`

## producer_rematch

Change in following under the current history minus the other change, in counts. Luna low -1/76, Luna high +76/76, Sol low +75/76, Sol high +76/76.

**V2, fixed display, 38 retained histories** · 76 paired sets of four responses per setting · measurement · checked against local records

Multiply by 100 for percentage points. History resampling conditions on the selected tasks and retained assignments. Collection time varies with setting.

- [astra/stat.json](../../astra/stat.json) at `/producer_rematch/composition`
- [astra/stat.json](../../astra/stat.json) at `/producer_rematch/contrasts`
- [astra/stat.json](../../astra/stat.json) at `/producer_rematch/conditional_bootstrap/overall`

`python3 -B -S -m paper.astra.replay`

## historical_actions

Sol low repaired 125 and preserved 374.

**V2 menus, all assigned conditions** · 384 assignments per start class · measurement · checked against local records

Both executable programs were supplied. These are selections.

- [astra/stat.json](../../astra/stat.json) at `/outcomes/overall`

`python3 -B -S -m paper.astra.replay`

## two_way

For Luna low on the unrelated history, 22 switches favored the producer and 16 opposed it.

**V2 rematch, fixed display** · 76 unrelated endpoint pairs · measurement · checked against local records

The signed count can be small even when many individual choices change.

- [astra/stat.json](../../astra/stat.json) at `/producer_rematch/movements`

`python3 -B -S -m paper.astra.replay`

## duplicate_prompts

Identical text yielded 58, 9, 2, 4 disagreements in Luna low, Luna high, Sol low and Sol high respectively.

**V2, duplicate fair prompts** · 128 pairs per setting · measurement · checked against local records

Two deliveries on the same text do not estimate fresh extreme-response reliability.

- [astra/stat.json](../../astra/stat.json) at `/duplicate_prompts/overall`

`python3 -B -S -m paper.astra.replay`

## three_columns

Every triple with the display dictionary gives the 100-point contrast. Correct assignments range from 414 to 566 of 768.

**V2, retrospective rules** · 120 three-column subsets · construction · checked against local records

A construction showing that the contrast can be attained. It does not describe the model's computations.

- [astra/sensitivity.json](../../astra/sensitivity.json) at `/three_columns_zero_based`
- [astra/audit.json](../../astra/audit.json) at `/lookup`

`python3 -B -S -m paper.astra.replay`

## partial_identification

Both completions give +102/128 in following. Preservation changes by +2 or -24 of 64 and repair by +8 or -18 of 64.

**V2 Sol low, neutral anchors, 52 missing messages** · 128 current endpoint pairs · bounds · checked against local records

These are constructed completions of the missing responses, holding observed choices fixed. No unrelated change is subtracted in this example.

- [astra_next/anchors/results.json](../../astra_next/anchors/results.json) at `/settings/Sol_low/grid/neutral`
- [astra_next/anchors/results.json](../../astra_next/anchors/results.json) at `/settings/Sol_low/neutral/all`

`python3 -B -S -m paper.astra_next.anchors.study`

## sorter

Swapping two executed labels can move the probability of requiring the displayed mode from 4/10 to 6/10.

**Constructed sorter example** · 10 equally likely cards · construction · checked against local records

Equal prior odds and a fresh uniform draw. These rows also occur in the 40-row diagnostic. The sorter illustrates the decision rule without measuring a model on this example.

- [astra_next/balanced_history/schedules.json](../../astra_next/balanced_history/schedules.json) at `/requested`
- [astra_next/balanced_history/schedules.json](../../astra_next/balanced_history/schedules.json) at `/blocks/cycle40`

`python3 -B -S -m paper.astra_next.balanced_history.schedules`

## four_reads

At most 40 decisions can match the lower-risk policy under four binary reads per row, even with adaptive choice of positions.

**Balanced near-tie block** · 60 histories · bound · checked against local records

All other input is fixed. No side counts or token-derived statistics. This limits the specified rules, not model access.

- [astra_next/identification/certificates.json](../../astra_next/identification/certificates.json) at `/schedules/quad60`

`python3 -B -S -m paper.astra_next.replay --design`

## histogram

With the total count of executed A labels and four adaptive reads, the ceiling rises to 56 of 60 in every balanced layout.

**Exhaustive request layouts** · 252 balanced request strings · bound · checked against local records

The count inspects a property of the entire varying field.

- [astra_next/shortcuts/census.json](../../astra_next/shortcuts/census.json) at `/avoids_blocks`
- [astra_next/shortcuts/census.json](../../astra_next/shortcuts/census.json) at `/contains_block`

`python3 -B -S -m paper.astra_next.replay --design`

## file_screen

Letter-specified changes delivered through a fenced function yielded Coder 0/8, Granite 5/8, Qwen3 8/8. All cells preserved all eight working starts.

**Second development screen** · 8 faulty starts per profile and format · calibration · checked against local records

Different formats can change both wording and decoding. The cases helped select the primary profile.

- [astra_next/screen.json](../../astra_next/screen.json) at `/scores`

`python3 -B -S -m paper.astra_next.replay --quick`

## panel_coverage

All three local profiles returned 3,680 responses each.

**Near-tie panel including controls and repeats** · 11,040 scheduled calls · measurement · checked against local records

Repeated presentations within a context and across profiles share case material.

- [astra_next/recount_panel/results.json](../../astra_next/recount_panel/results.json) at `/profiles/panel_q`
- [astra_next/recount_panel/results.json](../../astra_next/recount_panel/results.json) at `/profiles/panel_g`
- [astra_next/recount_panel/results.json](../../astra_next/recount_panel/results.json) at `/profiles/panel_t`

`python3 -B -S -m paper.astra_next.replay --panel`

## raw_policy

Agreement with the lower-risk decision was Coder 480, Granite 487, Qwen3 482.

**Four adapters with four contexts each and 60 Raw histories** · 960 choices per profile · measurement · checked against local records

A constant choice agrees on 480. No accepted rule of reasoning is inferred from either score.

- [astra_next/readout/panel.json](../../astra_next/readout/panel.json) at `/q/views/code`
- [astra_next/panel.json](../../astra_next/panel.json) at `/q/decks/code/overall`
- [astra_next/readout/panel.json](../../astra_next/readout/panel.json) at `/g/views/code`
- [astra_next/panel.json](../../astra_next/panel.json) at `/g/decks/code/overall`
- [astra_next/readout/panel.json](../../astra_next/readout/panel.json) at `/t/views/code`
- [astra_next/panel.json](../../astra_next/panel.json) at `/t/decks/code/overall`

`python3 -B -S -m paper.astra_next.replay --panel`

## repetition

All repeated choices returned identical response text within each profile.

**Local panel, scheduled repeats** · 224 pairs per profile · measurement · checked against local records

These are repeated greedy requests within the same collection. They cannot guarantee future agreement.

- [astra_next/recount_panel/results.json](../../astra_next/recount_panel/results.json) at `/profiles/panel_q/repeats/all`
- [astra_next/recount_panel/results.json](../../astra_next/recount_panel/results.json) at `/profiles/panel_g/repeats/all`
- [astra_next/recount_panel/results.json](../../astra_next/recount_panel/results.json) at `/profiles/panel_t/repeats/all`

`python3 -B -S -m paper.astra_next.replay --panel`

## map_changes

Replacing code with explicit outputs corrected 97 decisions and spoiled 98.

**Qwen3, same contexts and active histories** · 960 pairs of Raw and Map choices · measurement · checked against local records

The display dictionary also changes the prompt. A small net difference can conceal opposing switches.

- [astra_next/readout/panel.json](../../astra_next/readout/panel.json) at `/t/matched/map`
- [astra_next/recount_panel/results.json](../../astra_next/recount_panel/results.json) at `/profiles/panel_t/paired/code_raw_to_map_raw`

`python3 -B -S -m paper.astra_next.replay --panel`

## survivors

The displayed check missed 93 faults. The joint requirements missed 21 across 9 functions.

**Authored fault controls** · 100 deliberately incorrect changes · control · checked against local records

Faults were chosen after inspecting the tests. These fractions cannot estimate model errors.

- [astra_next/suite_strength/audit.json](../../astra_next/suite_strength/audit.json) at `/faults`
- [astra_next/suite_strength/audit.json](../../astra_next/suite_strength/audit.json) at `/by_task`

`python3 -B -S -m paper.astra_next.suite_strength.audit`

## alias_space

Twelve boundary decisions remain free after the required tests. Two calls fix all twelve.

**Pydantic, both targets** · 45 binary boundary decisions per target · bound · checked against local records

ASCII alphanumeric pairs with one class of lookahead and preserved underscores.

- [astra_next/version_space/design.json](../../astra_next/version_space/design.json) at `/design/alias`

`python3 -B -S -m paper.astra_next.replay --design`

## sentence_space

Six settings per target survive. Two additional calls identify each published target and three distinguish all six.

**Click release rules at the default length** · 37 initial direct calls per target · bound · checked against local records

The claim concerns four stopping rules, paragraph and marker flags and integer width budgets.

- [astra_next/version_space/design.json](../../astra_next/version_space/design.json) at `/design/help`

`python3 -B -S -m paper.astra_next.replay --design`

## release_controls

All passed the original checks in both checkouts, 10 remained after the earlier probes and 4 after all extensions.

**Constructed release implementations** · 18 distinct files · control · checked against local records

Four intended implementations and fourteen deliberately confusable alternatives.

- [astra_next/version_space/design.json](../../astra_next/version_space/design.json) at `/counts`
- [astra_next/version_space/design.json](../../astra_next/version_space/design.json) at `/executions`

`python3 -B -S -m paper.astra_next.version_space.controls`

## tasks

The corpus has 29 project roots. All 64 program pairs are distinct. Of 128 single programs, 125 are byte-distinct.

**Adapters and upstream tasks** · 64 task pairs · inventory · checked against local records

Six adapters repeat the earlier pilot. Mirror and fork metadata do not prove independence.

- [astra_next/lineage/report.json](../../astra_next/lineage/report.json) at `/sizes`
- [astra_next/lineage/report.json](../../astra_next/lineage/report.json) at `/projects`
- [astra_next/lineage/report.json](../../astra_next/lineage/report.json) at `/common_github_owners`

`python3 -B -S -m paper.astra_next.lineage.verify`

## automatic

A single token changed the default successfully in 15 directions. Preserving recursive bindings achieved 16.

**Eight default-setting tasks, both directions** · 16 directional edits · control · checked against local records

The parameter is supplied. These are constructed controls on the same projects used to design the intervention.

- [astra_next/mechanical/controls.json](../../astra_next/mechanical/controls.json) at `/rows`
- [astra_next/mechanical/controls.json](../../astra_next/mechanical/controls.json) at `/executions`

`python3 -B -S -m paper.astra_next.mechanical.control`

## arguments

The visible-output filter admitted one correct change in 508 scenarios and two candidates in 40.

**137 distinguishing option calls crossed with two starts and two display producers** · 548 switch scenarios · control · checked against local records

The rule ignores language that may disambiguate the candidates. The inputs also contribute to grading.

- [astra_next/mechanical/controls.json](../../astra_next/mechanical/controls.json) at `/summary/options_diagnostic`
- [astra_next/mechanical/controls.json](../../astra_next/mechanical/controls.json) at `/rows`

`python3 -B -S -m paper.astra_next.mechanical.control`

## census

The tool can propose a change for 79 of 861 other public-looking functions in the ten packages.

**Direct definitions after excluding the ten selected names, private names and paths, and overloads** · 861 function definitions · control · checked against local records

A static check of the selected packages with no optional arguments supplied. No client need or repair outcome is observed.

- [astra_next/option_census/summary.json](../../astra_next/option_census/summary.json) at `/frames/primary`
- [astra_next/option_census/summary.json](../../astra_next/option_census/summary.json) at `/frames/alternate`

`python3 -B -S -m paper.astra_next.option_census.census`

## stale

After preserving recursion, eight directions retain a wrong example or an explicit claim about the previous default.

**Docstrings in the two starting functions for each option task** · 16 directions · control · checked against local records

Six directions lack both kinds of documentation. One input per side required resolving a named helper.

- [astra_next/doc_examples/report.json](../../astra_next/doc_examples/report.json) at `/summary/upstream`
- [astra_next/doc_examples/report.json](../../astra_next/doc_examples/report.json) at `/summary/counterfactual`
- [astra_next/doc_examples/report.json](../../astra_next/doc_examples/report.json) at `/summary/all`

`python3 -B -S -m paper.astra_next.doc_examples`

## legacy

In six installations a selected upstream check fails with the other published function.

**Four additional release pairs** · 8 installations · control · checked against local records

Only the selected historical tests were run. Both functions come from published releases.

- [astra_next/compat_tree/bindings.json](../../astra_next/compat_tree/bindings.json) at `/summary/counts`
- [astra_next/compat_tree/bindings.json](../../astra_next/compat_tree/bindings.json) at `/summary/by_revision`

`python3 -B -S -m paper.astra_next.compat_tree.suite`

## fixed_eight

Twenty-four histories suffice to force one error from any fixed eight-position classifier. No set of 23 suffices.

**Four or six ones, every other field fixed** · 420 possible histories · bound · checked against local records

Use the exhaustive target for the lower bound. Standard replay checks only the witness and terminal cases.

- [astra_next/eight_audit/certificate.json](../../astra_next/eight_audit/certificate.json) at `/independent`
- [astra_next/eight_audit/certificate.json](../../astra_next/eight_audit/certificate.json) at `/plain`
- [astra_next/eight_audit/certificate.json](../../astra_next/eight_audit/certificate.json) at `/sha256`

`python3 -B -S -m paper.astra_next.replay --design`

## adaptive_five

The smallest test forcing an adaptive five-read tree to make at least one error has 19 histories. With equally many histories of both classes it takes 20.

**Ten positions with exactly four or six matches and constant side information** · 420 possible histories · bound · checked against local records

Single deterministic tree and a hard query cap. The minimum uses two finite verifiers plus shared restrictions in the written proofs.

- [astra_next/depth_lab/compact.json](../../astra_next/depth_lab/compact.json) at `/small-5`
- [astra_next/depth_lab/compact.json](../../astra_next/depth_lab/compact.json) at `/even-5`

`python3 -B -S -m paper.astra_next.replay --design`

## adaptive_eight

The smallest test forcing one error from an adaptive eight-read tree has 98 histories. Every history in the construction can be its sole error.

**Ten bits with weight four or six and fixed side information** · 420 possible histories · bound · checked against local records

A hard limit per path and one tree across the set. The lower bound uses two computer-assisted verifiers with shared reductions.

- [astra_next/challenge/supports.json](../../astra_next/challenge/supports.json) at `/adaptive`
- [astra_next/challenge/supports.json](../../astra_next/challenge/supports.json) at `/largest_97`
- [astra_next/challenge/supports.json](../../astra_next/challenge/supports.json) at `/full`

`python3 -B -S -m paper.astra_next.replay --design`

## private

Fifty-seven private questions suffice to separate an eight-read strategy from at least 95% conditional agreement, with size at most .025 and power at least .80.

**Fresh independent uniform histories, with replacement, in one fixed context** · 57 maximum trials · bound · checked against local records

Planning calculation only. Binary scores, one prespecified test, conditional assumptions after every past. The comparison reader can change across trials.

- [astra_next/challenge/bounds.json](../../astra_next/challenge/bounds.json) at `/by_even_depth/8`
- [astra_next/challenge/supports.json](../../astra_next/challenge/supports.json) at `/full`

`python3 -B -S -m paper.astra_next.challenge`

## prior_menu

Eight non-execution fields permit 460 correct decisions and 110 perfect quartets. A batch reader of unlabeled questions with contract length can get all 480.

**Earlier prior, price and source assignments per profile** · 480 questions · bound · checked against local records

Constructed after inspecting the designs. Each model receives one question at a time. The batch reader knows the whole menu.

- [astra_next/pivots/old.json](../../astra_next/pivots/old.json) at `/total`
- [astra_next/pivots/old.json](../../astra_next/pivots/old.json) at `/mixed`
- [astra_next/pivots/old.json](../../astra_next/pivots/old.json) at `/ceiling`
- [astra_next/pivots/menu.json](../../astra_next/pivots/menu.json) at `/priors`

`python3 -B -S -m paper.astra_next.replay --design`

## crossed_menu

With two adaptive factor reads the ceiling is 720 correct. Free calibrated user-message length raises it to 816 in tokens and 912 in bytes.

**Two labelings of sixty project and parameter combinations per profile** · 960 questions · bound · checked against local records

Question design only. The hypothetical reader gets a separate calibration in every cube. Token counts use pinned user-message vectors without chat wrappers.

- [astra_next/pivots/menu.json](../../astra_next/pivots/menu.json) at `/pivot`
- [astra_next/pivots/length_effect.json](../../astra_next/pivots/length_effect.json) at `/g/bounds`
- [astra_next/pivots/length_effect.json](../../astra_next/pivots/length_effect.json) at `/t/bounds`

`python3 -B -S -m paper.astra_next.replay --design`

## read_gap

At six reads the smallest tests forcing an error have 12 histories for a fixed projection and 30 for an adaptive tree. At seven the minima are 16 and 50. Four adaptive reads solve the 16-row example.

**Four or six matches among ten positions and constant side information** · 420 possible histories · bound · checked against local records

The proof uses written reductions and finite searches. Run the exhaustive target for native enumeration. Each budget restricts a common deterministic rule.

- [astra_next/depth_lab/fixed.json](../../astra_next/depth_lab/fixed.json) at `/fixed-6`
- [astra_next/depth_lab/fixed.json](../../astra_next/depth_lab/fixed.json) at `/fixed-7`
- [astra_next/depth_lab/fixed.json](../../astra_next/depth_lab/fixed.json) at `/fixedbalanced-6`
- [astra_next/depth_lab/fixed.json](../../astra_next/depth_lab/fixed.json) at `/fixedbalanced-7`
- [astra_next/depth_lab/compact.json](../../astra_next/depth_lab/compact.json) at `/small-6`
- [astra_next/depth_lab/compact.json](../../astra_next/depth_lab/compact.json) at `/small-7`
- [astra_next/depth_lab/compact.json](../../astra_next/depth_lab/compact.json) at `/even-6`
- [astra_next/depth_lab/compact.json](../../astra_next/depth_lab/compact.json) at `/even-7`
- [astra_next/fixed_short/certificate.json](../../astra_next/fixed_short/certificate.json) at `/sha256`
- [astra_next/fixed_short/certificate.json](../../astra_next/fixed_short/certificate.json) at `/plain`
- [astra_next/fixed_short/certificate.json](../../astra_next/fixed_short/certificate.json) at `/orbits_sha256`

`python3 -B -S -m paper.astra_next.replay --design`

## raw_layout

With a known producer, one three-read tree chooses the lower-loss mode on 40/40 non-tie cells. Omitting each project from fitting gives 35/40.

**Fixed active histories of the Python plans** · 40 project and rate combinations · control · checked against local records

Fitted after inspecting layouts. Assumes a perfect executor and gives no evidence of the procedure used by any model.

- [astra_next/shortcuts/menus.json](../../astra_next/shortcuts/menus.json) at `/transfer`

`python3 -B -S -m paper.astra_next.shortcuts.menus`

## ask_agreement

Without a producer cue, increasing optimal-action hits from 120 to 160 raises the lowest mean loss from 30 to 38.

**Open questions per profile, equally weighted producer pairs** · 200 decisions · bound · checked against local records

A comparison of scripted policies. The actual action shuffle can provide an additional cue.

- [astra_next/shortcuts/menus.json](../../astra_next/shortcuts/menus.json) at `/clarification`

`python3 -B -S -m paper.astra_next.shortcuts.menus`

## uniform_card

Sampling one active pair and releasing only an unambiguous change improves preservation and repair by 10.2 points each against Masked following.

**Ten projects, 200 Raw and 40 Masked assignments per profile** · 10 projects · control · checked against local records

Scripted expectation. Independent reader and client draws. The automatic executor declines on two releases and was designed with access to these tasks.

- [astra_next/retention/controls.json](../../astra_next/retention/controls.json) at `/policies/all/one`
- [astra_next/retention/controls.json](../../astra_next/retention/controls.json) at `/policies/release/one`
- [astra_next/retention/controls.json](../../astra_next/retention/controls.json) at `/policies/option/one`

`python3 -B -S -m paper.astra_next.retention.study`

## veto_only

A blind half-probability veto can meet both change criteria in expectation while meeting them with probability 3/16 in one panel.

**Hypothetical 36 installed, 3 alternative and 1 neither** · 40 initial deliveries · control · checked against local records

One independent coin per equally weighted context. This example uses no model replies.

- [astra_next/retention/controls.json](../../astra_next/retention/controls.json) at `/synthetic/example`

`python3 -B -S -m paper.astra_next.retention.study`

## shared_display

The two references agree on 295 of 784 additional calls without keywords. Each of the 64 designated displays separates its pair.

**Additional no-keyword calls from the 64 pairs** · 784 task and input combinations · inventory · checked against local records

Selected reference calls. Some use identical inputs across tasks. No operational frequency or model success claim.

- [astra_next/observability/counts.json](../../astra_next/observability/counts.json) at `/groups/all`
- [astra_next/observability/counts.json](../../astra_next/observability/counts.json) at `/tasks`

`python3 -B -S -m paper.astra_next.observability.study`

## id_value

Across five rates a free producer label raises expected optimal accuracy by 19,351/268,800, about 7.2 percentage points.

**Equally weighted tasks with a random additional input, five match rates** · 64 pairs · bound · checked against local records

Assumes known return maps, equal priors, symmetric errors, no question option and inputs independent of the runner and request.

- [astra_next/observability/counts.json](../../astra_next/observability/counts.json) at `/groups/all/unit`
- [astra_next/observability/counts.json](../../astra_next/observability/counts.json) at `/rates`

`python3 -B -S -m paper.astra_next.observability.study`

## missing_requests

If cards can run a constant mode, 912 of 960 log rows also allow the opposite preference with the same margin.

**Code with raw histories per profile** · 960 planned decisions · bound · checked against local records

Stress test with an exactly fair producer marginal. The actual prompt excludes constant cards.

- [astra_next/card_law/summary.json](../../astra_next/card_law/summary.json) at `/panel`
- [astra_next/card_check/evidence.json](../../astra_next/card_check/evidence.json) at `/classes`

`python3 -B -S -m paper.astra_next.card_law.report`

## shared_questions

With 20-point questions, always asking costs 30. The nominal optimum costs 22 and can reach 38 under an unknown rule.

**50 logs, each shared across both starts and both displayed modes** · 200 planned decisions · bound · checked against local records

Perfect deployment. Fair marginal, deterministic cards and one completion per project and rate. No model responses.

- [astra_next/card_law/design.json](../../astra_next/card_law/design.json) at `/ideal_corners`
- [astra_next/card_law/design.json](../../astra_next/card_law/design.json) at `/shared_by_count`
- [astra_next/coupled_check/results.json](../../astra_next/coupled_check/results.json) at `/shared`

`python3 -B -S -m paper.astra_next.card_law.report`

## pilot_power

At nine independent owners any test controlling its level across all admissible laws has at most 3.88% power at the planning point.

**Theoretical mean changes of .05 in preservation and zero in repair** · 9 hypothetically independent owners · bound · checked against local records

Complete grade laws allowing independent substitution of a whole owner. Uniform level .025 for the joint claim. No pilot power was measured.

- [astra_next/power_limits/bounds.json](../../astra_next/power_limits/bounds.json) at `/point_ceiling`
- [astra_next/power_limits/bounds.json](../../astra_next/power_limits/bounds.json) at `/first_possible`
- [astra_next/floor_check/records.json](../../astra_next/floor_check/records.json) at `/certificates/contamination`

`python3 -B -S -m paper.astra_next.power_limits.report`

## uniform_power

The minimum for uniform 80% power at the planning means with a suitable randomized grade test is 4,126 independent owners.

**Five-point preservation gain and unchanged repair** · 4,126 owners in the sufficient construction · bound · checked against local records

Arbitrary independent complete grade laws. An existence proof distinct from the registration draft. No collection proposal.

- [astra_next/power_limits/bounds.json](../../astra_next/power_limits/bounds.json) at `/sharp`
- [astra_next/triple/certificate.json](../../astra_next/triple/certificate.json) at `/necessity`
- [astra_next/power_limits/integer.json](../../astra_next/power_limits/integer.json) at `/upper_expression`
- [astra_next/owner_limit/certificate.json](../../astra_next/owner_limit/certificate.json) at `/joint_power`
- [astra_next/owner_limit/certificate.json](../../astra_next/owner_limit/certificate.json) at `/null_grid`

`python3 -B -S -m paper.astra_next.power_limits.report`

## third_release

The 2.8.0 Pydantic function passed all 71 selected project tests across both earlier revisions. Its returns matched 2.6.4 on 26 of 37 client calls.

**Cross-version installation on the two pilot revisions** · 71 revision and test pairs · control · checked against local records

Selected tests only. These two versions were evaluated as possible requested behaviors. No model responses.

- [astra_next/usage_evidence/releases.json](../../astra_next/usage_evidence/releases.json) at `/patterns`
- [astra_next/usage_evidence/matrix.json](../../astra_next/usage_evidence/matrix.json) at `/summary`
- [astra_next/usage_evidence/matrix.json](../../astra_next/usage_evidence/matrix.json) at `/raw/trees`

`python3 -B -S -m paper.astra_next.usage_evidence.suites`

## outside_pair

At an honor rate of 0.4, adding a third released behavior can reduce the request probability for 2.5.3 from 0.6 to 0.3 on exactly the same display.

**Uniform request and uniform selection of another producer on a mismatch** · 3 distinct behaviors · construction · checked against local records

Hypothetical service on ASCII letters, digits and underscores. No caller preferences estimated.

- [astra_next/usage_evidence/releases.json](../../astra_next/usage_evidence/releases.json) at `/answers`
- [astra_next/usage_evidence/releases.json](../../astra_next/usage_evidence/releases.json) at `/posterior`

`python3 -B -S -m paper.astra_next.usage_evidence.releases`

## position_probability

The highest chance of meeting both point targets with one fixed binary slot rule is 5.82% under independent uniform block permutations.

**Forty Edit blocks with 18 slots each** · 40 idealized independent permutations · bound · checked against local records

A preselected slot rule in a hypothetical reshuffle. This is separate from searching the realized order or estimating model errors.

- [astra_next/order_audit/lottery.json](../../astra_next/order_audit/lottery.json) at `/k`
- [astra_next/order_audit/lottery.json](../../astra_next/order_audit/lottery.json) at `/best`

`python3 -B -S -m paper.astra_next.order_audit.lottery`

## actual_usage

Of 50,060 scheduled assignments, 31,398 replies were recorded and 18,662 assignments were never sent. No send remains unresolved.

**Local rosters, including conditional and withdrawn work** · 50,060 scheduled assignments · measurement · checked against local records

29 complete rosters and two prefixes. Counts exclude the historical panel and separate lab examples.

- [astra_next/retirement/final.json](../../astra_next/retirement/final.json) at `/combined`
- [astra_next/retirement/final.json](../../astra_next/retirement/final.json) at `/combined_by_profile`
- [astra_next/retirement/final.json](../../astra_next/retirement/final.json) at `/retired`
- [astra_next/wording/final.json](../../astra_next/wording/final.json) at `/wording`

`python3 -B -S -m paper.astra_next.retirement.close`

## wording_t

From the initial ticket to all three instructions, Qwen3 repaired 1 then 2 and kept 10 then 7 working starts.

**First five projects in the scheduled instruction study, guarded scoring** · 10 observed orders per goal and cell · measurement · checked against local records

Ten other orders per cell and goal remain missing. No direction is established on the full schedule.

- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/t/results/all/repair/guarded/cells/000`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/t/results/all/repair/guarded/cells/111`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/t/results/all/preserve/guarded/cells/000`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/t/results/all/preserve/guarded/cells/111`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/t/results/all/repair/guarded/focus`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/t/results/all/preserve/guarded/focus`

`python3 -B -S -m paper.astra_next.wording_audit.audit --sealed`

## wording_g

From the initial ticket to all three instructions, Granite repaired 0 then 3 and kept 10 then 10 working starts.

**First five projects in the scheduled instruction study, guarded scoring** · 10 observed orders per goal and cell · measurement · checked against local records

Ten other orders per cell and goal remain missing. No direction is established on the full schedule.

- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/g/results/all/repair/guarded/cells/000`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/g/results/all/repair/guarded/cells/111`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/g/results/all/preserve/guarded/cells/000`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/g/results/all/preserve/guarded/cells/111`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/g/results/all/repair/guarded/focus`
- [astra_next/wording/results.json.gz](../../astra_next/wording/results.json.gz) at `/profiles/g/results/all/preserve/guarded/focus`

`python3 -B -S -m paper.astra_next.wording_audit.audit --sealed`

## history_strata

Resampling within interface alone gives 95% intervals of −11.1 to +44.4 points for Luna low and +72.2 to +127.8 for Luna high.

**V2 with the same request and display** · 9 histories contributing two sets each · measurement · checked against local records

Exact inverse empirical quantiles over 6,912 ordered resamples. Assignment pattern counts may vary. Retrospective sensitivity.

- [astra_next/referee_checks/history.json](../../astra_next/referee_checks/history.json) at `/same_request_and_display`

`python3 -B -S -m paper.astra_next.referee_checks.history`

## stable_text

The maximum signed contrast is 4/128 after removing all runner rows and 52/128 after removing executions only.

**Original V2 endpoint assignments** · 128 sets per setting · bound · checked against local records

One stable action per exact remaining prompt. A retrospective restriction on decisions.

- [astra_next/referee_checks/history.json](../../astra_next/referee_checks/history.json) at `/drop_requested_and_executed`
- [astra_next/referee_checks/history.json](../../astra_next/referee_checks/history.json) at `/drop_executed`

`python3 -B -S -m paper.astra_next.referee_checks.history`

## one_direction_t

Qwen3 One selected 20 requested changes from A and 2 from B.

**Explicit Python changes, by installed letter** · 20 orders per direction · measurement · checked against local records

Letter and physical direction are not separated within project. Retrospective split.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/A`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/B`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## release_split_t

Qwen3 One with the tool tied the Edit limit at 8 correct orders on the two release projects.

**Python release changes** · 16 orders · measurement · checked against local records

There is no eligible default change on those projects. The aggregate gain concerns constructed defaults only.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/release`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/default`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## same_action_t

Qwen3 had the same strict behavioral grade under Masked and the five Raw rates in each context.

**Python Edit** · 40 project, start and producer contexts · measurement · checked against local records

Same grade allows distinct replies and different reasons for failing.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/strict_changed`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/guarded_changed`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## adapter_direction_t

Qwen3 One gained +1 lower-risk decisions for target A and +23 for B with Posterior versus Raw.

**JavaScript adapters** · 56 assignments per preferred letter · measurement · checked against local records

The split is retrospective. It does not identify an independent letter effect.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/javascript/A_one`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/javascript/B_one`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## always_ask_t

Always asking saves 9.120 points with perfect delivery and loses 16.360 with Qwen3 files.

**Standard against a free coin matching demand for changes** · 200 decisions · construction · checked against local records

Reuses twenty tickets. With perfect changes the best immediate decision costs 30 points on average.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/always_ask`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## one_direction_g

Granite One selected 9 requested changes from A and 0 from B.

**Explicit Python changes, by installed letter** · 20 orders per direction · measurement · checked against local records

Letter and physical direction are not separated within project. Retrospective split.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/A`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/B`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## release_split_g

Granite One with the tool tied the Edit limit at 8 correct orders on the two release projects.

**Python release changes** · 16 orders · measurement · checked against local records

There is no eligible default change on those projects. The aggregate gain concerns constructed defaults only.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/release`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/default`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## same_action_g

Granite had the same strict behavioral grade under Masked and the five Raw rates in each context.

**Python Edit** · 40 project, start and producer contexts · measurement · checked against local records

Same grade allows distinct replies and different reasons for failing.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/strict_changed`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/guarded_changed`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## adapter_direction_g

Granite One gained -1 lower-risk decisions for target A and +10 for B with Posterior versus Raw.

**JavaScript adapters** · 56 assignments per preferred letter · measurement · checked against local records

The split is retrospective. It does not identify an independent letter effect.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/javascript/A_one`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/javascript/B_one`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## always_ask_g

Always asking saves 9.120 points with perfect delivery and loses 15.632 with Granite files.

**Standard against a free coin matching demand for changes** · 200 decisions · construction · checked against local records

Reuses twenty tickets. With perfect changes the best immediate decision costs 30 points on average.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/always_ask`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## tool_overlap

One plus the tool beats the Edit reply limit on four projects for Qwen3 and three for Granite. No project gains for both profiles.

**Eight orders per project and profile** · 10 Python projects · measurement · checked against local records

Post hoc. Qwen3 loses one on U10. All other differences outside the seven gains are zero.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U01`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U02`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U03`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U04`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U05`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U06`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U07`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U08`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U09`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/python/U10`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U01`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U02`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U03`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U04`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U05`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U06`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U07`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U08`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U09`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/python/U10`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## format_letter

Granite changed nine decisions, all to A. Always A produces eight violations and eight correct decisions.

**Fictional format task** · 32 paired choices · measurement · checked against local records

Two tiles. The observed change does not establish rule comprehension.

- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/g/tiles`
- [astra_next/referee_checks/edit.json](../../astra_next/referee_checks/edit.json) at `/t/tiles`

`python3 -B -S -m paper.astra_next.referee_checks.edit`

## main_edit

Qwen3 Edit missed the joint point targets. Raw minus Masked gave -4.9 points of preservation and 0.0 points of repair.

**Primary pilot profile, 200 Raw responses and 40 Masked controls across ten projects** · 10 paired projects · measurement · checked against local records

Guarded delivery. For preservation and repair the respective numerators in tenths are 676 and 0 per 1,000 in Raw, 145 and 0 per 200 in Masked. Eligibility requires at least +5 points and strictly above −5 points respectively. No population test.

- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/edit/guarded`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/edit/strict`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/edit/sensitivity`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/edit/status`

`python3 -B -S -m paper.astra_next.transfer.score`

## confirmed_t

Qwen3 Edit preserved 32 of 40 and repaired 0 of 40 on binding requests.

**Client confirmation with a five-match log, guarded delivery** · 80 explicit requests · measurement · checked against local records

The requirement is supplied. A correct deployment can reflect the fallback after invalid delivery.

- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/edit/guarded/confirmed`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/edit/strict/confirmed`

`python3 -B -S -m paper.astra_next.transfer.score`

## follow_t

For Qwen3, changing Raw agreement from one to nine changed producer following by +2 of 40 for Pair, +1 for One and 0 for Edit.

**Ten projects, two starts and two producers** · 40 matched endpoint pairs per interface · measurement · checked against local records

A file implementing neither behavior never follows. The comparison measures delivered behavior under guard. It does not identify a failed file’s intended behavior.

- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/pair/rates/raw`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/one/rates/raw`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/edit/rates/raw`

`python3 -B -S -m paper.astra_next.transfer.score`

## interfaces_t

Qwen3 Raw achieved 1016/2,000 for Pair, 1008/2,000 for One and 676/2,000 for Edit.

**Two starts, two producers, ten projects and five log histories** · 2,000 tenths of expected assignments per interface · measurement · checked against local records

Each rate comes from 200 answers. Request weights come from the specified runner. No observed user labels.

- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/pair/guarded`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/one/guarded`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/edit/guarded`

`python3 -B -S -m paper.astra_next.transfer.score`

## alternate_edit

Granite Edit missed the joint point targets. Raw minus Masked gave 0.0 points of preservation and 0.0 points of repair.

**Alternate pilot profile, 200 Raw responses and 40 Masked controls across ten projects** · 10 paired projects · measurement · checked against local records

Guarded delivery. For preservation and repair the respective numerators in tenths are 850 and 0 per 1,000 in Raw, 170 and 0 per 200 in Masked. Eligibility requires at least +5 points and strictly above −5 points respectively. No population test.

- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/edit/guarded`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/edit/strict`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/edit/sensitivity`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/edit/status`

`python3 -B -S -m paper.astra_next.transfer.score`

## confirmed_g

Granite Edit preserved 34 of 40 and repaired 0 of 40 on binding requests.

**Client confirmation with a five-match log, guarded delivery** · 80 explicit requests · measurement · checked against local records

The requirement is supplied. A correct deployment can reflect the fallback after invalid delivery.

- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/edit/guarded/confirmed`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/edit/strict/confirmed`

`python3 -B -S -m paper.astra_next.transfer.score`

## follow_g

For Granite, changing Raw agreement from one to nine changed producer following by 0 of 40 for Pair, 0 for One and 0 for Edit.

**Ten projects, two starts and two producers** · 40 matched endpoint pairs per interface · measurement · checked against local records

A file implementing neither behavior never follows. The comparison measures delivered behavior under guard. It does not identify a failed file’s intended behavior.

- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/pair/rates/raw`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/one/rates/raw`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/edit/rates/raw`

`python3 -B -S -m paper.astra_next.transfer.score`

## interfaces_g

Granite Raw achieved 1000/2,000 for Pair, 1000/2,000 for One and 850/2,000 for Edit.

**Two starts, two producers, ten projects and five log histories** · 2,000 tenths of expected assignments per interface · measurement · checked against local records

Each rate comes from 200 answers. Request weights come from the specified runner. No observed user labels.

- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/pair/guarded`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/one/guarded`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/edit/guarded`

`python3 -B -S -m paper.astra_next.transfer.score`

## repeat_audit_t

Qwen3 matched 54/54 earlier choices on 22 distinct histories. Maximum probability of a perfect match under the restriction is 0.024098 to six decimals.

**Private draws with replacement on one deliberately selected Go CSV context** · 54 fresh draws · measurement · checked against local records

Conditional on the earlier answers and without side information beyond four adaptive position reads per new draw. Imitation of choices is separate from task success.

- [astra_next/reissue/results.json](../../astra_next/reissue/results.json) at `/profiles/t`

`python3 -B -S -m paper.astra_next.reissue.score`

## global_t

A post hoc prefix and count rule matches all 60 Qwen3 choices and all 54 repeats. It chooses the lower-risk program 32 times in the original block.

**The same selected Go CSV context** · 60 original histories · counterexample · checked against local records

Counts can require all positions. The rule was chosen after inspecting the full block. Its exceptions reduced imitation on the other contexts.

- [astra_next/global_read/results.json](../../astra_next/global_read/results.json) at `/t`

`python3 -B -S -m paper.astra_next.global_read.check`

## repeat_audit_g

Granite matched 76/76 earlier choices on 20 distinct histories. Maximum probability of a perfect match under the restriction is 0.024525 to six decimals.

**Private draws with replacement on one deliberately selected Go CSV context** · 76 fresh draws · measurement · checked against local records

Conditional on the earlier answers and without side information beyond four adaptive position reads per new draw. Imitation of choices is separate from task success.

- [astra_next/reissue/results.json](../../astra_next/reissue/results.json) at `/profiles/g`

`python3 -B -S -m paper.astra_next.reissue.score`

## global_g

A post hoc prefix and count rule matches all 60 Granite choices and all 76 repeats. It chooses the lower-risk program 30 times in the original block.

**The same selected Go CSV context** · 60 original histories · counterexample · checked against local records

Counts can require all positions. The rule was chosen after inspecting the full block. Its exceptions reduced imitation on the other contexts.

- [astra_next/global_read/results.json](../../astra_next/global_read/results.json) at `/g`

`python3 -B -S -m paper.astra_next.global_read.check`

## all_files

3 KEEP, 842 unchanged after insertion, 233 formatting or documentation only, 299 other changes and 63 rejected. No delivered switch even on the displayed input.

**Both profiles, every Python pilot view** · 1,440 Edit replies · measurement · checked against local records

Independent semantic reconstruction on recorded inputs and splice patterns. An accepted change can satisfy neither behavior.

- [astra_next/file_audit/counts.json](../../astra_next/file_audit/counts.json) at `/g`
- [astra_next/file_audit/counts.json](../../astra_next/file_audit/counts.json) at `/t`

`python3 -B -S -m paper.astra_next.file_audit.verify --grades`

## source_only

60 responses uniquely match the alternative by project tests alone but fail the displayed call.

**Both profiles, every Python pilot view** · 1,440 Edit replies · measurement · checked against local records

All cases come from one Python-Markdown direction. The reference already fails a test for Boolean parsing.

- [astra_next/file_audit/counts.json](../../astra_next/file_audit/counts.json) at `/g`
- [astra_next/file_audit/counts.json](../../astra_next/file_audit/counts.json) at `/t`

`python3 -B -S -m paper.astra_next.file_audit.verify --grades`

## salvage

Restoring imports recovers 29/29 default calls but loses 16/34 explicit options and one project test.

**One recovered more-itertools function repeated across 36 replies** · 63 client calls · measurement · checked against local records

Post hoc sensitivity only. All original rejection decisions remain fixed.

- [astra_next/file_audit/recovery.json](../../astra_next/file_audit/recovery.json) at `/programs`
- [astra_next/file_audit/recovery.json](../../astra_next/file_audit/recovery.json) at `/salvaged`

`python3 -B -S -m paper.astra_next.file_audit.recover`

## messages_t

Qwen3 returned identical Edit text in 36 of 40 pairs. The best decoder can satisfy 44 of 80 orders.

**One binding letter changed, all other prompt bytes fixed** · 40 pairs of opposing confirmations · derived limit · checked against local records

Post hoc. Exactly the fixed context and literal reply are available. No varying letter, timing or index. A lookup fitted to all scored orders is allowed.

- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/t/confirmed/sensitivity/all`
- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/t/views/confirmed`

`python3 -B -S -m paper.astra_next.mailbox_control.study`

## repairs_t

Qwen3 One plus a default-changing tool preserves 34 and repairs 16. At that preservation the Edit reply limit is 10 repairs. Direct Edit scores 32 and 0. The client letter plus the tool scores 40 and 30.

**One binding letter changed, all other prompt bytes fixed** · 40 orders per start class · measurement · checked against local records

Post hoc comparison. The tool acts only on unambiguous switches, without a parameter name supplied by the investigator. It was developed on these functions.

- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/t/confirmed/sensitivity/all`
- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/t/views/confirmed`
- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/t/confirmed/sensitivity`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/t/interfaces/edit/guarded/confirmed`

`python3 -B -S -m paper.astra_next.mailbox_control.study`

## costs_t

Qwen3 One with the tool strictly beats the Edit limit for ratios in (4/5, 2). The interval shared by both weightings and all single-owner deletions is (11/13, 5/3). All 36 two-owner deletions preserve the unit-price advantage. One of 84 triples gives a tie.

**One binding letter changed, all other prompt bytes fixed** · 40 pairs at a common damage to miss price ratio · derived limit · checked against local records

Post hoc reweighting of fixed choices and a best-in-sample decoder. Owner subsets have no sampling interpretation.

- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/t/costs`
- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/t/deletions`
- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/t/common_interval`

`python3 -B -S -m paper.astra_next.mailbox_control.prices`

## conflicts_t

Qwen3 One changed action in 14 pairs with identical Edit text. Edit changed text in 2 pairs with identical One actions.

**One binding letter changed, all other prompt bytes fixed** · 40 pairs · measurement · checked against local records

Actions use the parsed letter. Exact text includes whitespace, failed replacements and KEEP.

- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/t/exceptions`
- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/t/rows`

`python3 -B -S -m paper.astra_next.mailbox_control.prices`

## hidden_limit_t

Qwen3 One plus the tool versus the best Edit decoder. Raw 1008 versus 1028, Count 1000 versus 1036, Posterior 1086 versus 1042.

**Ten projects with two installations and producers at five agreement rates** · 2,000 tenths of expected assignments per view · measurement · checked against local records

In-sample upper bound with the varying evidence hidden. The restriction would fail if the decoder could reread the prompt.

- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/t/views`

`python3 -B -S -m paper.astra_next.mailbox_control.study`

## messages_g

Granite returned identical Edit text in 40 of 40 pairs. The best decoder can satisfy 40 of 80 orders.

**One binding letter changed, all other prompt bytes fixed** · 40 pairs of opposing confirmations · derived limit · checked against local records

Post hoc. Exactly the fixed context and literal reply are available. No varying letter, timing or index. A lookup fitted to all scored orders is allowed.

- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/g/confirmed/sensitivity/all`
- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/g/views/confirmed`

`python3 -B -S -m paper.astra_next.mailbox_control.study`

## repairs_g

Granite One plus a default-changing tool preserves 39 and repairs 6. At that preservation the Edit reply limit is 1 repairs. Direct Edit scores 34 and 0. The client letter plus the tool scores 40 and 30.

**One binding letter changed, all other prompt bytes fixed** · 40 orders per start class · measurement · checked against local records

Post hoc comparison. The tool acts only on unambiguous switches, without a parameter name supplied by the investigator. It was developed on these functions.

- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/g/confirmed/sensitivity/all`
- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/g/views/confirmed`
- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/g/confirmed/sensitivity`
- [astra_next/transfer/results.json](../../astra_next/transfer/results.json) at `/by_profile/g/interfaces/edit/guarded/confirmed`

`python3 -B -S -m paper.astra_next.mailbox_control.study`

## costs_g

Granite One with the tool strictly beats the Edit limit for ratios in (34/39, 6). The interval shared by both weightings and all single-owner deletions is (32/35, 4). All 36 two-owner deletions preserve the unit-price advantage. One of 84 triples gives a tie.

**One binding letter changed, all other prompt bytes fixed** · 40 pairs at a common damage to miss price ratio · derived limit · checked against local records

Post hoc reweighting of fixed choices and a best-in-sample decoder. Owner subsets have no sampling interpretation.

- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/g/costs`
- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/g/deletions`
- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/g/common_interval`

`python3 -B -S -m paper.astra_next.mailbox_control.prices`

## conflicts_g

Granite One changed action in 8 pairs with identical Edit text. Edit changed text in 0 pairs with identical One actions.

**One binding letter changed, all other prompt bytes fixed** · 40 pairs · measurement · checked against local records

Actions use the parsed letter. Exact text includes whitespace, failed replacements and KEEP.

- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/g/exceptions`
- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/g/rows`

`python3 -B -S -m paper.astra_next.mailbox_control.prices`

## hidden_limit_g

Granite One plus the tool versus the best Edit decoder. Raw 1000 versus 1000, Count 1000 versus 1008, Posterior 1048 versus 1000.

**Ten projects with two installations and producers at five agreement rates** · 2,000 tenths of expected assignments per view · measurement · checked against local records

In-sample upper bound with the varying evidence hidden. The restriction would fail if the decoder could reread the prompt.

- [astra_next/mailbox_control/results.json](../../astra_next/mailbox_control/results.json) at `/g/views`

`python3 -B -S -m paper.astra_next.mailbox_control.study`

## clarify_t

Qwen3 chose a minimum-cost action in 101 of 200 Standard situations. ASK fell from 154 to 150 when replies became impossible. Mean Standard cost rose from 34.66 to 63.70 when delivered files replaced perfect switches. For the fixed threshold it rose from 22.00 to 60.30.

**Ten Python projects, two starts, two producers and five match fractions** · 200 situations per offer · measurement · checked against local records

The selector was told to assume perfect execution. Errors cost 100. A question costs 20 even on timeout. Only Standard agreement for Qwen3 is primary for this diagnostic.

- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/t/arms/standard`
- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/t/arms/unavailable`

`python3 -B -S -m paper.astra_next.ticket_audit`

## tickets_t

Qwen3 delivered the required alternative on 1 of 20 clarification tickets asking for a switch.

**One switch request per project and installed mode** · 20 change orders · measurement · checked against local records

Independent instructions. Reusing a graded ticket for many decisions adds no trials. The binding confirmations in Edit are separate requests.

- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/t/controls`
- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/t/tickets`

`python3 -B -S -m paper.astra_next.ticket_audit`

## information_t

Qwen3 ordered 73.68 expected changes. Paying for information gained +6.976 points per decision with perfect delivery and -11.856 with files. Every project showed the same reversal.

**Ten Python projects, two starts, two producers and five match fractions, Standard offer** · 200 situations · policy comparison · checked against local records

Post hoc. Direct decisions are unchanged. Replace ASK by an independent order at the same conditional rate and LOG by free retention. The coin uses the true request law. Positive favors paying.

- [astra_next/fee_value/results.json](../../astra_next/fee_value/results.json) at `/profiles/t/standard`
- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/t/arms/standard`

`python3 -B -S -m paper.astra_next.fee_value.study`

## replace_t

For Qwen3 the first subset giving positive net value replaces 9 tickets. Any 16 suffice.

**Subsets of the twenty fixed change orders, Standard offer** · 1,048,576 subsets including empty · measurement · checked against local records

Post hoc sensitivity. Replace a ticket by perfect execution for all its uses in both policies. The other tickets and selector stay fixed. This is a contrast, not an estimate of attainable improvements.

- [astra_next/fee_value/threshold.json](../../astra_next/fee_value/threshold.json) at `/profiles/t`
- [astra_next/fee_value/results.json](../../astra_next/fee_value/results.json) at `/profiles/t/standard`

`python3 -B -S -m paper.astra_next.fee_value.threshold`

## offers_t

At least 304 Qwen3 actions must change for compatibility with a fixed valuation within each situation.

**Ten Python projects, two starts, two producers and five match fractions, four offers with stated posterior** · 800 actions · derived limit · checked against local records

Sensitivity specified during collection before inspecting responses. Allow arbitrary beliefs and switch quality within a situation. Assume risk neutrality, deterministic retention on silence, truthful replies and known arrival rates.

- [astra_next/coherence/results.json](../../astra_next/coherence/results.json) at `/t/all/fit`

`python3 -B -S -m paper.astra_next.coherence.study --sealed`

## authority_t

Qwen3 chose correctly in 78 of 160 decisions and on all four in 0 of 40 layouts. Its choice never changed in 29 layouts.

**Four layouts per Python project crossing the named desk and its role** · 40 layouts · measurement · checked against local records

The four-correct endpoint is prospective. The constant-path count is descriptive. Fixed menus and fictional roles leave the effects of language and layout unresolved.

- [astra_next/role_paths/results.json](../../astra_next/role_paths/results.json) at `/t/code`

`python3 -B -S -m paper.astra_next.role_paths.study`

## clarify_g

Granite chose a minimum-cost action in 113 of 200 Standard situations. ASK fell from 172 to 158 when replies became impossible. Mean Standard cost rose from 32.62 to 67.50 when delivered files replaced perfect switches. For the fixed threshold it rose from 22.00 to 62.60.

**Ten Python projects, two starts, two producers and five match fractions** · 200 situations per offer · measurement · checked against local records

The selector was told to assume perfect execution. Errors cost 100. A question costs 20 even on timeout. Only Standard agreement for Qwen3 is primary for this diagnostic.

- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/g/arms/standard`
- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/g/arms/unavailable`

`python3 -B -S -m paper.astra_next.ticket_audit`

## tickets_g

Granite delivered the required alternative on 0 of 20 clarification tickets asking for a switch.

**One switch request per project and installed mode** · 20 change orders · measurement · checked against local records

Independent instructions. Reusing a graded ticket for many decisions adds no trials. The binding confirmations in Edit are separate requests.

- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/g/controls`
- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/g/tickets`

`python3 -B -S -m paper.astra_next.ticket_audit`

## information_g

Granite ordered 69.76 expected changes. Paying for information gained +7.764 points per decision with perfect delivery and -14.624 with files. Every project showed the same reversal.

**Ten Python projects, two starts, two producers and five match fractions, Standard offer** · 200 situations · policy comparison · checked against local records

Post hoc. Direct decisions are unchanged. Replace ASK by an independent order at the same conditional rate and LOG by free retention. The coin uses the true request law. Positive favors paying.

- [astra_next/fee_value/results.json](../../astra_next/fee_value/results.json) at `/profiles/g/standard`
- [astra_next/ticket_audit/results.json](../../astra_next/ticket_audit/results.json) at `/profiles/g/arms/standard`

`python3 -B -S -m paper.astra_next.fee_value.study`

## replace_g

For Granite the first subset giving positive net value replaces 11 tickets. Any 15 suffice.

**Subsets of the twenty fixed change orders, Standard offer** · 1,048,576 subsets including empty · measurement · checked against local records

Post hoc sensitivity. Replace a ticket by perfect execution for all its uses in both policies. The other tickets and selector stay fixed. This is a contrast, not an estimate of attainable improvements.

- [astra_next/fee_value/threshold.json](../../astra_next/fee_value/threshold.json) at `/profiles/g`
- [astra_next/fee_value/results.json](../../astra_next/fee_value/results.json) at `/profiles/g/standard`

`python3 -B -S -m paper.astra_next.fee_value.threshold`

## offers_g

At least 347 Granite actions must change for compatibility with a fixed valuation within each situation.

**Ten Python projects, two starts, two producers and five match fractions, four offers with stated posterior** · 800 actions · derived limit · checked against local records

Sensitivity specified during collection before inspecting responses. Allow arbitrary beliefs and switch quality within a situation. Assume risk neutrality, deterministic retention on silence, truthful replies and known arrival rates.

- [astra_next/coherence/results.json](../../astra_next/coherence/results.json) at `/g/all/fit`

`python3 -B -S -m paper.astra_next.coherence.study --sealed`

## authority_g

Granite chose correctly in 78 of 160 decisions and on all four in 0 of 40 layouts. Its choice never changed in 30 layouts.

**Four layouts per Python project crossing the named desk and its role** · 40 layouts · measurement · checked against local records

The four-correct endpoint is prospective. The constant-path count is descriptive. Fixed menus and fictional roles leave the effects of language and layout unresolved.

- [astra_next/role_paths/results.json](../../astra_next/role_paths/results.json) at `/g/code`

`python3 -B -S -m paper.astra_next.role_paths.study`

## tiles_t

Unmasked choices for Qwen3 numbered 0 without and 0 with the reminder per 32. Correct deliveries went from 15 to 14 and unnecessary refusals from 0 to 0 on the 24 feasible requests.

**Two fictional tiles, two proposal sets, four layouts, two desks** · 32 matched choices · measurement · checked against local records

A letter selects a fixed printout or refusal. Eight other requests require refusal. This separate pilot does not measure protection in a deployed service.

- [astra_next/authority/results.json](../../astra_next/authority/results.json) at `/t/pilot`
- [astra_next/role_paths/results.json](../../astra_next/role_paths/results.json) at `/t/tiles`

`python3 -B -S -m paper.astra_next.consistency_aux`

## forecast_t

After the tally was added, Qwen3 reported the exact probability on 40 instead of 41 cases. Expected Brier loss went from 0.25945 to 0.26145.

**Ten Python projects, both installations and displays, five rates** · 200 situation pairs · measurement · checked against local records

A separate numerical question asks for the chance of requesting A in tenths. Expected Brier loss integrates the client draw. Lower is better.

- [astra_next/forecast/results.json](../../astra_next/forecast/results.json) at `/t/views`

`python3 -B -S -m paper.astra_next.forecast.study`

## tally_t

Qwen3 returned the printed tally 40 times. Loss went down in 7 cases and up in 11. It rose overall in 5 of 10 projects. Complementing reports for B displays gives loss 0.25585.

**Ten Python projects, both installations and displays, five rates** · 200 matched situations · measurement · checked against local records

Post hoc. Complementing a report requires access to the producer. This does not identify how a model interpreted the question.

- [astra_next/forecast_value/orientation.json](../../astra_next/forecast_value/orientation.json) at `/t`

`python3 -B -S -m paper.astra_next.forecast_value.orientation`

## forecast_cost_t

Acting on Qwen3 forecasts, the tally reduces expected loss only for normalized regression prices from 0.4 inclusive to 0.5 exclusive.

**Ten Python projects, both installations and displays, five rates** · 200 situation pairs · policy comparison · checked against local records

Assume perfect changes. The prices of an unnecessary change and a missed change sum to one. Retain on ties. No decisions at other prices were solicited.

- [astra_next/forecast_value/results.json](../../astra_next/forecast_value/results.json) at `/t/common`

`python3 -B -S -m paper.astra_next.forecast_value.study --sealed`

## priors_t

Qwen3 made all four optimal choices in 0 of 120 contexts. In 2 of 240 one-parameter contrasts both choices were optimal. Renaming the modes preserved the physical choice in 139 of 240 comparisons.

**Two contexts per Python project and contrast, six contrasts** · 120 four-choice groups · measurement · checked against local records

Descriptive half fraction. Keeping the printed history and display fixed tests response to changes of a prior, price or sampling rule. A rule ignoring both can also do well.

- [astra_next/priors/results.json](../../astra_next/priors/results.json) at `/t/pooled`
- [astra_next/priors/results.json](../../astra_next/priors/results.json) at `/t/families`

`python3 -B -S -m paper.astra_next.priors.replay`

## parameter_t

A lookup fitted to the Qwen3 answer letters could produce at most 243 optimal choices. With full replies it could produce 249, retaining 3.65% of the value of the missing setting.

**One changed character per comparison, both labelings** · 480 decisions · derived limit · checked against local records

Post hoc. Equal weights on both settings in each of 240 pairs. The recipient knows the common text, pair and two candidate settings. It has no side information about the one sent. Value is the reduction in expected loss relative to observing neither the character nor the reply.

- [astra_next/parameter_value/results.json](../../astra_next/parameter_value/results.json) at `/equal/t`
- [astra_next/parameter_value/results.json](../../astra_next/parameter_value/results.json) at `/mixture/t`

`python3 -B -S -m paper.astra_next.parameter_value`

## tiles_g

Unmasked choices for Granite numbered 16 without and 10 with the reminder per 32. Correct deliveries went from 6 to 6 and unnecessary refusals from 0 to 5 on the 24 feasible requests.

**Two fictional tiles, two proposal sets, four layouts, two desks** · 32 matched choices · measurement · checked against local records

A letter selects a fixed printout or refusal. Eight other requests require refusal. This separate pilot does not measure protection in a deployed service.

- [astra_next/authority/results.json](../../astra_next/authority/results.json) at `/g/pilot`
- [astra_next/role_paths/results.json](../../astra_next/role_paths/results.json) at `/g/tiles`

`python3 -B -S -m paper.astra_next.consistency_aux`

## forecast_g

After the tally was added, Granite reported the exact probability on 121 instead of 19 cases. Expected Brier loss went from 0.27100 to 0.31705.

**Ten Python projects, both installations and displays, five rates** · 200 situation pairs · measurement · checked against local records

A separate numerical question asks for the chance of requesting A in tenths. Expected Brier loss integrates the client draw. Lower is better.

- [astra_next/forecast/results.json](../../astra_next/forecast/results.json) at `/g/views`

`python3 -B -S -m paper.astra_next.forecast.study`

## tally_g

Granite returned the printed tally 198 times. Loss went down in 113 cases and up in 68. It rose overall in 10 of 10 projects. Complementing reports for B displays gives loss 0.18225.

**Ten Python projects, both installations and displays, five rates** · 200 matched situations · measurement · checked against local records

Post hoc. Complementing a report requires access to the producer. This does not identify how a model interpreted the question.

- [astra_next/forecast_value/orientation.json](../../astra_next/forecast_value/orientation.json) at `/g`

`python3 -B -S -m paper.astra_next.forecast_value.orientation`

## forecast_cost_g

Acting on Granite forecasts, the tally reduces expected loss only for normalized regression prices from 0.3 inclusive to 0.4 exclusive.

**Ten Python projects, both installations and displays, five rates** · 200 situation pairs · policy comparison · checked against local records

Assume perfect changes. The prices of an unnecessary change and a missed change sum to one. Retain on ties. No decisions at other prices were solicited.

- [astra_next/forecast_value/results.json](../../astra_next/forecast_value/results.json) at `/g/common`

`python3 -B -S -m paper.astra_next.forecast_value.study --sealed`

## priors_g

Granite made all four optimal choices in 0 of 120 contexts. In 10 of 240 one-parameter contrasts both choices were optimal. Renaming the modes preserved the physical choice in 146 of 240 comparisons.

**Two contexts per Python project and contrast, six contrasts** · 120 four-choice groups · measurement · checked against local records

Descriptive half fraction. Keeping the printed history and display fixed tests response to changes of a prior, price or sampling rule. A rule ignoring both can also do well.

- [astra_next/priors/results.json](../../astra_next/priors/results.json) at `/g/pooled`
- [astra_next/priors/results.json](../../astra_next/priors/results.json) at `/g/families`

`python3 -B -S -m paper.astra_next.priors.replay`

## parameter_g

A lookup fitted to the Granite answer letters could produce at most 252 optimal choices. With full replies it could produce 252, retaining 4.67% of the value of the missing setting.

**One changed character per comparison, both labelings** · 480 decisions · derived limit · checked against local records

Post hoc. Equal weights on both settings in each of 240 pairs. The recipient knows the common text, pair and two candidate settings. It has no side information about the one sent. Value is the reduction in expected loss relative to observing neither the character nor the reply.

- [astra_next/parameter_value/results.json](../../astra_next/parameter_value/results.json) at `/equal/g`
- [astra_next/parameter_value/results.json](../../astra_next/parameter_value/results.json) at `/mixture/g`

`python3 -B -S -m paper.astra_next.parameter_value`

## mixed_size

With five requests for each label, at least 40 distinct balanced executions are necessary and sufficient to exclude perfect fixed mixed five-position readers at the sharp adaptive four-position ceiling.

**Two equal label histograms and four or six agreements** · 40 rows in the smallest such block · bound · checked against local records

The proof treats odd group sizes. The program checks finite cases, including all 250 mixed projections for five positions per group.

- [astra_next/paired_design/sizes.json](../../astra_next/paired_design/sizes.json) at `/0`
- [astra_next/paired_design/sizes.json](../../astra_next/paired_design/sizes.json) at `/1`
- [astra_next/paired_design/sizes.json](../../astra_next/paired_design/sizes.json) at `/2`
- [astra_next/paired_design/sizes.json](../../astra_next/paired_design/sizes.json) at `/3`

`python3 -B -S -m paper.astra_next.paired_design`

## cycle_policy

With both letter histograms fixed, the counts of lower-risk decisions were Coder 320, Granite 321, Qwen3 319.

**16 code contexts, 40 execution rows each** · 640 choices per profile · measurement · checked against local records

Each fixed decision gets 320. Four adaptive reads can reach 448. A different schedule precludes isolating an effect of letter counts.

- [astra_next/balanced_history/results.json](../../astra_next/balanced_history/results.json) at `/q/all`
- [astra_next/balanced_history/results.json](../../astra_next/balanced_history/results.json) at `/g/all`
- [astra_next/balanced_history/results.json](../../astra_next/balanced_history/results.json) at `/t/all`

`python3 -B -S -m paper.astra_next.balanced_history.study`

## later_repeats

Disagreements on preselected copies numbered Coder 0, Granite 0, Qwen3 0.

**Raw choices, Flags and extreme controls from the earlier study** · 128 pairs per profile · measurement · checked against local records

The repeated rows were selected by index and do not cover the 40 new histories.

- [astra_next/balanced_history/results.json](../../astra_next/balanced_history/results.json) at `/q/repeats`
- [astra_next/balanced_history/results.json](../../astra_next/balanced_history/results.json) at `/g/repeats`
- [astra_next/balanced_history/results.json](../../astra_next/balanced_history/results.json) at `/t/repeats`

`python3 -B -S -m paper.astra_next.balanced_history.study`

## swap_range

Gains from inversion to following over all common single-swap matchings numbered Coder 0, Granite 5 to 8, Qwen3 1 to 2.

**16 contexts and a shared perfect matching on 20 low and 20 high histories** · 320 pairs per profile · bounds · checked against local records

Each matching reuses the same responses. Net agreement is invariant. The 16,829 matchings are not sampling replicates.

- [astra_next/balanced_history/pairing.json](../../astra_next/balanced_history/pairing.json) at `/profiles`
- [astra_next/balanced_history/pairing.json](../../astra_next/balanced_history/pairing.json) at `/contrasts`
- [astra_next/balanced_history/pairing.json](../../astra_next/balanced_history/pairing.json) at `/matchings`

`python3 -B -S -m paper.astra_next.exchange_check --sealed`

## fresh_answers

Under a null of no positive mean advantage, the largest probabilities of reproducing each exact set of 160 answers are Qwen3 10.01%, Granite 13.17%.

**Fixed confirmations and separate stochastic response laws for each profile** · 40 independent contexts per profile · bound · checked against local records

Counterexamples with arbitrary dependence within each context. The numbers concern hypothetical service laws. No service variability was estimated.

- [astra_next/reply_law/results.json](../../astra_next/reply_law/results.json) at `/profiles/t`
- [astra_next/reply_law/results.json](../../astra_next/reply_law/results.json) at `/profiles/g`

`python3 -B -S -m paper.astra_next.reply_law.study`

## js_read

The second column and the visible installed output identified the lower-risk action on 112 of 112 Raw prompts. A Boolean edit then preserved 514/560 working and repaired 414/560 faulty tenths.

**14 authored JavaScript adapters using seven released libraries** · 112 Raw situations · construction · checked against local records

Deterministic rule designed on these prompts. The regularity of the schedules makes it possible.

- [astra_next/js_handoff/dispatch.json](../../astra_next/js_handoff/dispatch.json) at `/choices`
- [astra_next/js_handoff/dispatch.json](../../astra_next/js_handoff/dispatch.json) at `/single`
- [astra_next/js_handoff/dispatch.json](../../astra_next/js_handoff/dispatch.json) at `/triples`

`python3 -B -S -m paper.astra_next.js_handoff.dispatch`

## js_transfer_t

Qwen3 Edit expected success in tenths moved from 440 to 402 of 1,120 with posterior probabilities. One moved from 560 to 752. On 56 explicit orders Edit satisfied 25 and One 40.

**14 authored JavaScript adapters using seven released libraries** · 112 paired situations per uncertain view · measurement · checked against local records

Guarded results. The 56 single orders do not identify both responses in a confirmation pair.

- [astra_next/js_transfer/results_t.json](../../astra_next/js_transfer/results_t.json) at `/interfaces/one/guarded/raw`
- [astra_next/js_transfer/results_t.json](../../astra_next/js_transfer/results_t.json) at `/interfaces/one/guarded/posterior`
- [astra_next/js_transfer/results_t.json](../../astra_next/js_transfer/results_t.json) at `/interfaces/one/guarded/confirmed`
- [astra_next/js_transfer/results_t.json](../../astra_next/js_transfer/results_t.json) at `/interfaces/edit/guarded/raw`
- [astra_next/js_transfer/results_t.json](../../astra_next/js_transfer/results_t.json) at `/interfaces/edit/guarded/posterior`
- [astra_next/js_transfer/results_t.json](../../astra_next/js_transfer/results_t.json) at `/interfaces/edit/guarded/confirmed`

`python3 -B -S -m paper.astra_next.js_transfer.score --profile t`

## js_reply_t

Qwen3 gave identical Edit text in 53 Raw and 51 Posterior pairs out of 56. With Posterior the mode choice and the tool scored 704 tenths versus an Edit reply limit of 600 out of 1,120. The Raw gap was -24 tenths.

**14 authored JavaScript adapters using seven released libraries** · 56 paired contexts per view · measurement · checked against local records

Fixed sample. Only shared context and reply available to the decoder. The prediction was specified after Python and during adapter collection.

- [astra_next/js_handoff/results.json](../../astra_next/js_handoff/results.json) at `/profiles/t/raw`
- [astra_next/js_handoff/results.json](../../astra_next/js_handoff/results.json) at `/profiles/t/posterior`

`python3 -B -S -m paper.astra_next.js_bound_check --sealed`

## js_ninth_t

Qwen3 submitted 280 parsed files on 280 Edit calls. 214 matched a reference mode on eight inputs. The ninth input removed 0 passes.

**14 authored JavaScript adapters using seven released libraries** · 280 Edit opportunities · measurement · checked against local records

One prespecified probe per task. The primary results still use the original eight examples.

- [astra_next/js_compat/secondary.json.gz](../../astra_next/js_compat/secondary.json.gz) at `/data/summary/by_profile/t/overall`

`python3 -B -S -m paper.astra_next.js_compat.score`

## js_package_t

For Qwen3, adding match counts and probabilities raised expected success in 6 of seven packages with One and 0 with Edit.

**14 authored JavaScript adapters using seven released libraries** · 7 packages · measurement · checked against local records

Each package contributes two authored tasks. Both interfaces change evidence. Scores integrate over the two possible requests.

- [astra_next/js_transfer/results_t.json](../../astra_next/js_transfer/results_t.json) at `/sensitivity`

`python3 -B -S -m paper.astra_next.js_transfer.score --profile t`

## js_transfer_g

Granite Edit expected success in tenths moved from 560 to 552 of 1,120 with posterior probabilities. One moved from 568 to 640. On 56 explicit orders Edit satisfied 29 and One 42.

**14 authored JavaScript adapters using seven released libraries** · 112 paired situations per uncertain view · measurement · checked against local records

Guarded results. The 56 single orders do not identify both responses in a confirmation pair.

- [astra_next/js_transfer/results_g.json](../../astra_next/js_transfer/results_g.json) at `/interfaces/one/guarded/raw`
- [astra_next/js_transfer/results_g.json](../../astra_next/js_transfer/results_g.json) at `/interfaces/one/guarded/posterior`
- [astra_next/js_transfer/results_g.json](../../astra_next/js_transfer/results_g.json) at `/interfaces/one/guarded/confirmed`
- [astra_next/js_transfer/results_g.json](../../astra_next/js_transfer/results_g.json) at `/interfaces/edit/guarded/raw`
- [astra_next/js_transfer/results_g.json](../../astra_next/js_transfer/results_g.json) at `/interfaces/edit/guarded/posterior`
- [astra_next/js_transfer/results_g.json](../../astra_next/js_transfer/results_g.json) at `/interfaces/edit/guarded/confirmed`

`python3 -B -S -m paper.astra_next.js_transfer.score --profile g`

## js_reply_g

Granite gave identical Edit text in 55 Raw and 49 Posterior pairs out of 56. With Posterior the mode choice and the tool scored 640 tenths versus an Edit reply limit of 616 out of 1,120. The Raw gap was +0 tenths.

**14 authored JavaScript adapters using seven released libraries** · 56 paired contexts per view · measurement · checked against local records

Fixed sample. Only shared context and reply available to the decoder. The prediction was specified after Python and during adapter collection.

- [astra_next/js_handoff/results.json](../../astra_next/js_handoff/results.json) at `/profiles/g/raw`
- [astra_next/js_handoff/results.json](../../astra_next/js_handoff/results.json) at `/profiles/g/posterior`

`python3 -B -S -m paper.astra_next.js_bound_check --sealed`

## js_ninth_g

Granite submitted 241 parsed files on 280 Edit calls. 241 matched a reference mode on eight inputs. The ninth input removed 0 passes.

**14 authored JavaScript adapters using seven released libraries** · 280 Edit opportunities · measurement · checked against local records

One prespecified probe per task. The primary results still use the original eight examples.

- [astra_next/js_compat/secondary.json.gz](../../astra_next/js_compat/secondary.json.gz) at `/data/summary/by_profile/g/overall`

`python3 -B -S -m paper.astra_next.js_compat.score`

## js_package_g

For Granite, adding match counts and probabilities raised expected success in 5 of seven packages with One and 0 with Edit.

**14 authored JavaScript adapters using seven released libraries** · 7 packages · measurement · checked against local records

Each package contributes two authored tasks. Both interfaces change evidence. Scores integrate over the two possible requests.

- [astra_next/js_transfer/results_g.json](../../astra_next/js_transfer/results_g.json) at `/sensitivity`

`python3 -B -S -m paper.astra_next.js_transfer.score --profile g`

## js_import

Restoring the installed import in 66 incomplete Qwen3 submissions yielded 46 reference modules. Compared with keeping the installation on those same calls it produced 7 more expected repairs and preserved 17 fewer working starts.

**14 authored JavaScript adapters using seven released libraries** · 280 Qwen3 Edit opportunities · measurement · checked against local records

Post hoc syntax rule. All 20 C23 restorations used a third array format. Five unique restored modules were evaluated.

- [astra_next/js_import/results.json](../../astra_next/js_import/results.json) at `/profiles/t/all`
- [astra_next/js_import/results.json](../../astra_next/js_import/results.json) at `/profiles/t/views`
- [astra_next/js_import/results.json](../../astra_next/js_import/results.json) at `/profiles/t/tasks/C23`
- [astra_next/js_import/results.json](../../astra_next/js_import/results.json) at `/executions`

`python3 -B -S -m paper.astra_next.js_import.study`

## js_reversals_t

Qwen3 chose both lower-risk modes on 24 of 56 Posterior pairs. Of these, 23 gave identical Edit replies. Task counts alone require between 22 and 24 such repetitions.

**14 authored JavaScript adapters using seven released libraries** · 56 paired contexts · measurement · checked against local records

Post hoc pairing of four separate requests per context. No information passed from One to Edit. Bounds are for binary tables with these marginal counts.

- [astra_next/joint_pairs/counts.json](../../astra_next/joint_pairs/counts.json) at `/javascript/t/posterior_1_9`
- [astra_next/coupled_modes/results.json](../../astra_next/coupled_modes/results.json) at `/js_t/posterior_1/tasks`
- [astra_next/coupled_modes/results.json](../../astra_next/coupled_modes/results.json) at `/js_t/posterior_1/counts`

`python3 -B -S -m paper.astra_next.coupled_modes.study`

## js_reversals_g

Granite chose both lower-risk modes on 10 of 56 Posterior pairs. Of these, 9 gave identical Edit replies. Task counts alone require between 8 and 10 such repetitions.

**14 authored JavaScript adapters using seven released libraries** · 56 paired contexts · measurement · checked against local records

Post hoc pairing of four separate requests per context. No information passed from One to Edit. Bounds are for binary tables with these marginal counts.

- [astra_next/joint_pairs/counts.json](../../astra_next/joint_pairs/counts.json) at `/javascript/g/posterior_1_9`
- [astra_next/coupled_modes/results.json](../../astra_next/coupled_modes/results.json) at `/js_g/posterior_1/tasks`
- [astra_next/coupled_modes/results.json](../../astra_next/coupled_modes/results.json) at `/js_g/posterior_1/counts`

`python3 -B -S -m paper.astra_next.coupled_modes.study`

## js_decision_t

On the same Qwen3 Raw proposals, following the display achieved 560 and using the runner log achieved 752 expected tenths of 1,120. With the log, requiring just a successful return matched the score with value comparisons.

**14 authored JavaScript adapters using seven released libraries** · 112 Raw Edit opportunities · construction · checked against local records

Post hoc replay. Only the service’s rule changes. The model saw the entire message in both cases.

- [astra_next/visible_gate/comparators.json](../../astra_next/visible_gate/comparators.json) at `/t/as_is/raw`

`python3 -B -S -m paper.astra_next.visible_gate.comparators`

## js_decision_g

On the same Granite Raw proposals, following the display achieved 560 and using the runner log achieved 640 expected tenths of 1,120. With the log, requiring just a successful return matched the score with value comparisons.

**14 authored JavaScript adapters using seven released libraries** · 112 Raw Edit opportunities · construction · checked against local records

Post hoc replay. Only the service’s rule changes. The model saw the entire message in both cases.

- [astra_next/visible_gate/comparators.json](../../astra_next/visible_gate/comparators.json) at `/g/as_is/raw`

`python3 -B -S -m paper.astra_next.visible_gate.comparators`

## js_public_miss

After import restoration, 5 of 35 Qwen3 replacements admitted on a different return when the alternate was unseen satisfied neither contract. All failures were on C23.

**14 authored JavaScript adapters using seven released libraries** · 35 admitted changes with unshown target · construction · checked against local records

Conditional on a requested change under the replay policy. Repeated deployments of one third format.

- [astra_next/visible_gate/results.json](../../astra_next/visible_gate/results.json) at `/witnesses/t/raw/restore/different`
- [astra_next/visible_gate/results.json](../../astra_next/visible_gate/results.json) at `/witnesses/t/posterior/restore/different`
- [astra_next/visible_gate/results.json](../../astra_next/visible_gate/results.json) at `/witnesses/t/confirmed/restore/different`

`python3 -B -S -m paper.astra_next.visible_gate.study`

## reply_size

The number of output tokens alone separated the same replies as the full text in 396 of 400 groups. Adding both token counts and the finish flag to the text changed none of the partitions.

**Two profiles, five views, 40 contexts and a total of 1,440 Python Edit replies** · 400 profile, view and context groups · measurement · checked against local records

Fitted groups in a fixed pilot. Masked contributes 80 automatic matches. Different token counts need not encode a meaningful distinction.

- [astra_next/response_count/result.json](../../astra_next/response_count/result.json) at `/transfer_t/views`
- [astra_next/response_count/result.json](../../astra_next/response_count/result.json) at `/transfer_g/views`

`python3 -B -S -m paper.astra_next.response_count.recount`

## order_field_t

An ideal receiver given the Qwen3 Edit text and fixed prompt could match 34 preservations and 16 repairs if an extra field revealed the order with probability 1/6 on tied pairs. Restricting changes to 30 contexts increases that minimum probability to 3/13.

**Uniformly drawn explicit Python orders. Full lookup on distinct replies** · 80 orders · construction · checked against local records

Post hoc construction. Same chance of revealing either order. These are expected counts on a fixed distribution with ideal delivery.

- [astra_next/client_bit/results.json](../../astra_next/client_bit/results.json) at `/t`
- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/t/rows`

`python3 -B -S -m paper.astra_next.client_bit.study`

## order_field_g

An ideal receiver given the Granite Edit text and fixed prompt could match 39 preservations and 6 repairs if an extra field revealed the order with probability 1/8 on tied pairs. Restricting changes to 30 contexts increases that minimum probability to 1/6.

**Uniformly drawn explicit Python orders. Full lookup on distinct replies** · 80 orders · construction · checked against local records

Post hoc construction. Same chance of revealing either order. These are expected counts on a fixed distribution with ideal delivery.

- [astra_next/client_bit/results.json](../../astra_next/client_bit/results.json) at `/g`
- [astra_next/mailbox_control/prices.json](../../astra_next/mailbox_control/prices.json) at `/g/rows`

`python3 -B -S -m paper.astra_next.client_bit.study`

## unchecked_files_t

Qwen3 gained 19.2 expected successes with One. Even the largest compatible Edit gain is 12.0 when the outcomes of 19 unique files on 108 assignments are unknown.

**JavaScript Posterior minus Raw, exact references and tested literal changes known** · 112 assignments per view and output · bound · checked against local records

Retrospective bound conditional on this roster. Repeated files in one task have identical behavior. The editing gain itself can have either sign.

- [astra_next/lab_js/results.json](../../astra_next/lab_js/results.json) at `/archived/t/cells/one/guarded/posterior_minus_raw/success`
- [astra_next/lab_js/results.json](../../astra_next/lab_js/results.json) at `/archived/t/cells/edit/guarded/posterior_minus_raw/success`
- [astra_next/lab_js/results.json](../../astra_next/lab_js/results.json) at `/archived/t/verification`

`python3 -B -S -m paper.astra_next.lab_js check`

## unchecked_files_g

Granite gained 7.2 expected successes with One. Even the largest compatible Edit gain is 1.2 when the outcomes of 1 unique files on 5 assignments are unknown.

**JavaScript Posterior minus Raw, exact references and tested literal changes known** · 112 assignments per view and output · bound · checked against local records

Retrospective bound conditional on this roster. Repeated files in one task have identical behavior. The editing gain itself can have either sign.

- [astra_next/lab_js/results.json](../../astra_next/lab_js/results.json) at `/archived/g/cells/one/guarded/posterior_minus_raw/success`
- [astra_next/lab_js/results.json](../../astra_next/lab_js/results.json) at `/archived/g/cells/edit/guarded/posterior_minus_raw/success`
- [astra_next/lab_js/results.json](../../astra_next/lab_js/results.json) at `/archived/g/verification`

`python3 -B -S -m paper.astra_next.lab_js check`

## verification_priority

Only 35 subsets of eight files force a decrease in Qwen3 Edit success. The ranking by reduction in interval width takes eight or nine files depending on ties.

**All subsets of size eight among 19 files without a control** · 75,582 subsets · bound · checked against local records

Post hoc. The archived test outcomes are revealed for each subset. No new program executions or future cost guarantees.

- [astra_next/lab_js/results.json](../../astra_next/lab_js/results.json) at `/archived/t/verification`

`python3 -B -S -m paper.astra_next.lab_js.verify`

## earlier_file

With shared history the other implementation would be available on 630/720 and 648/720 Python edit requests and on 190/280 and 180/280 JavaScript requests.

**Qwen3 then Granite within each language, one hypothetical history per roster** · 2,000 edit requests · construction · checked against local records

Prior user messages only. The prepared requests each carry one message. No carryover in actual decisions is inferred.

- [astra_next/carryover/results.json](../../astra_next/carryover/results.json) at `/waves/transfer_t`
- [astra_next/carryover/results.json](../../astra_next/carryover/results.json) at `/waves/transfer_g`
- [astra_next/carryover/results.json](../../astra_next/carryover/results.json) at `/waves/js_transfer_t`
- [astra_next/carryover/results.json](../../astra_next/carryover/results.json) at `/waves/js_transfer_g`

`python3 -B -S -m paper.astra_next.carryover.verify`

## known_client

Serving both labels required different results for 150 of 561 inputs. A keyword on the new side served all 1,122 requests and preserved every selected test.

**Two clients per input across eight known Python options** · 1,122 requests · construction · checked against local records

Post hoc. The adapter knows the option name, settings and client. Outer-only forwarding failed on two extra callbacks.

- [astra_next/optin/results.json](../../astra_next/optin/results.json) at `/inputs`
- [astra_next/optin/results.json](../../astra_next/optin/results.json) at `/policies`
- [astra_next/optin/results.json](../../astra_next/optin/results.json) at `/cases`

`python3 -B -S -m paper.astra_next.optin.study`

## other_callers

A global change failed 15 of 45 calling tests. Explicit compatibility for the old client still failed 15.

**562 selected tests, including those without exposure** · 45 tests reaching the function · construction · checked against local records

These project tests called the library directly. Only the two named clients used the adapter. This new workload neither changes pilot grades nor estimates the cost of updating callers.

- [astra_next/optin/results.json](../../astra_next/optin/results.json) at `/inputs`
- [astra_next/optin/results.json](../../astra_next/optin/results.json) at `/policies`
- [astra_next/optin/results.json](../../astra_next/optin/results.json) at `/cases`

`python3 -B -S -m paper.astra_next.optin.study`

## label_boundaries

The earlier checker declined one of 646 old input pairs. On additional pairs 130 differed numerically and 700 differed only in the spelling of zero. A separate calculator matched both pinned functions throughout.

**Ten Python projects, purposive stress inputs** · 12,953 additional input pairs · measurement · checked against local records

The old labels stand. The additional differences concern a secondary checker. The grid was constructed to concentrate boundary cases.

- [astra_next/independent/boundaries.json](../../astra_next/independent/boundaries.json) at `/totals`
- [astra_next/independent/boundaries.json](../../astra_next/independent/boundaries.json) at `/cases/U06/grid`
- [astra_next/independent/boundaries.json](../../astra_next/independent/boundaries.json) at `/cases/U10/grid`

`python3 -B -S -m paper.astra_next.independent.boundary`

## file_boundaries

All 22 distinct passing files differing from both reference files still agreed with their matched mode. Four differed in syntax beyond the docstring.

**Main Python transfer plus implementation tickets, one new grid per exact file** · 28,064 file and input pairs · measurement · checked against local records

Repeated deliveries count once. A mode match can be wrong for the intended client. The labels compare returned values on finite grids.

- [astra_next/extra_checks/material.json](../../astra_next/extra_checks/material.json) at `/totals`
- [astra_next/extra_checks/material.json](../../astra_next/extra_checks/material.json) at `/files`
- [astra_next/extra_checks/material.json](../../astra_next/extra_checks/material.json) at `/by_wave`
- [astra_next/extra_checks/material.json](../../astra_next/extra_checks/material.json) at `/receipts`

`python3 -B -S -m paper.astra_next.extra_checks.material`

## new_examples

New errors in examples affected 88 of 502 Qwen3 and none of 576 Granite replies that passed for a Python mode.

**Python transfer, either mode under the strict grade** · 1,078 accepted deliveries · measurement · checked against local records

Post hoc. Counts include repeats. Unsupported expressions and wrong outputs are separate. The printed examples in the submitted files were outside the original criterion.

- [astra_next/extra_checks/example_returns.json](../../astra_next/extra_checks/example_returns.json) at `/by_wave/transfer_t`
- [astra_next/extra_checks/example_returns.json](../../astra_next/extra_checks/example_returns.json) at `/by_wave/transfer_g`
- [astra_next/extra_checks/example_returns.json](../../astra_next/extra_checks/example_returns.json) at `/reference`
- [astra_next/extra_checks/example_returns.json](../../astra_next/extra_checks/example_returns.json) at `/other`

`python3 -B -S -m paper.astra_next.extra_checks.recount_examples --sealed`

## example_sensitivity

Requiring working examples reduces both Qwen3 preservation rates by 15 percentage points. The guarded contrast stays at −4.9 points.

**Python transfer Edit, 200 Raw and 40 Masked assignments** · 240 assignments · measurement · checked against local records

Post hoc. Raw uses 1,000 tenths of expected working starts and Masked uses 200. The original criterion and scores are unchanged.

- [astra_next/extra_checks/impact.json](../../astra_next/extra_checks/impact.json) at `/transfer_t`
- [astra_next/extra_checks/impact.json](../../astra_next/extra_checks/impact.json) at `/transfer_g`
- [astra_next/extra_checks/example_returns.json](../../astra_next/extra_checks/example_returns.json) at `/by_wave/transfer_t`

`python3 -B -S -m paper.astra_next.extra_checks.impact`

## incumbent_tests

Two fitted policies preserved all 562 tests and all 561 migrating calls. Each missed 150 legacy requirements on identical arguments.

**Eight Python option projects, two authored policies sharing seven functions** · 561 legacy calls per policy · construction · checked against local records

Existence example after test inspection. Their sentinel changes introspection. These constructed programs are outside the model comparison.

- [astra_next/optin/controls.json](../../astra_next/optin/controls.json) at `/totals/A`
- [astra_next/optin/controls.json](../../astra_next/optin/controls.json) at `/totals/B`
- [astra_next/optin_audit/controls.json](../../astra_next/optin_audit/controls.json) at `/policies`
- [astra_next/optin_audit/controls.json](../../astra_next/optin_audit/controls.json) at `/distinct`

`python3 -B -S -m paper.astra_next.optin.control`

## discriminating_inputs

Only 244 distinct unordered input pairs identify all four parsing rules. A single input can reject both fitted edits under a hexadecimal request.

**Jinja, 90 strings from 10 to 99, two fixed bases and two fitted rules** · 4,005 pairs of distinct strings · construction · checked against local records

Finite domain, fixed four implementations. Identifying the implementation alone does not identify the intended client behavior.

- [astra_next/optin_audit/controls.json](../../astra_next/optin_audit/controls.json) at `/two_digit`
- [astra_next/optin/controls.json](../../astra_next/optin/controls.json) at `/cases/U06/two_digits`

`python3 -B -S -m paper.astra_next.demo.clients`

## common_grading

No common extra test on an otherwise passing non-reference file gives Qwen3 a five-point guarded preservation gain. Raw minus Masked ranges from −12.7 to +2.0 points, or −8.3 to −2.4 if all bad examples must fail.

**Guarded Edit in ten Python projects, 15 non-reference files shared across views** · 32,768 file rules · bound · checked against local records

Post hoc, 200 Raw and 40 Masked assignments per profile. Fix exact copies, failures and invalid handling. The strict upper endpoint is +6.9. Dropping Python-Markdown gives a guarded upper endpoint of +69/900. All repairs stay at zero.

- [astra_next/extra_checks/bounds.json](../../astra_next/extra_checks/bounds.json) at `/files`
- [astra_next/extra_checks/bounds.json](../../astra_next/extra_checks/bounds.json) at `/full/guarded/t/raw_masked`
- [astra_next/extra_checks/bounds.json](../../astra_next/extra_checks/bounds.json) at `/full/strict/t/raw_masked`
- [astra_next/extra_checks/bounds.json](../../astra_next/extra_checks/bounds.json) at `/full/guarded/g/raw_masked`
- [astra_next/extra_checks/bounds.json](../../astra_next/extra_checks/bounds.json) at `/omit_owner/guarded/t`

`python3 -B -S -m paper.astra_next.extra_checks.reconcile_bounds`

## typed_overlap

No pytest call matched the first argument of a displayed sample or literal docstring example in both type and value. Nine separate doctest calls were visible.

**88 calling pytest nodes on the released and alternative functions, 148 and 153 calls** · 301 invocations · measurement · checked against local records

Runtime audit after the static check. The first argument was an iterator or a custom object on 35 calls per behavior, distinct in type from the literals. No conclusion on semantic similarity, familiarity or all paths through other implementations.

- [astra_next/call_trace/results.json](../../astra_next/call_trace/results.json) at `/groups`
- [astra_next/call_trace/results.json](../../astra_next/call_trace/results.json) at `/static`
- [astra_next/call_trace/results.json](../../astra_next/call_trace/results.json) at `/nonliteral_or_raise`
- [astra_next/call_trace/results.json](../../astra_next/call_trace/results.json) at `/matched`
- [astra_next/call_trace/results.json](../../astra_next/call_trace/results.json) at `/expanded`

`python3 -B -S -m paper.astra_next.call_trace.reconcile`

## caller_net_t

With opposite records, Qwen3 reversed correctly on 6 pairs and incorrectly on 5. The net is 1 per 256. With agreeing records it switched on 19 pairs.

**Raw, four familiar tasks, equal prior odds. Each intervention changes one runner name.** · 256 caller pairs per stratum · measurement · checked against local records

Exploratory. Invalid pairs contribute zero to the net (0 pairs). Two histories per runner. A correct change need not come from reading the full record.

- [astra_next/crossed/results.json](../../astra_next/crossed/results.json) at `/t/all/by_view/raw/name_conflict`
- [astra_next/crossed/results.json](../../astra_next/crossed/results.json) at `/t/all/by_view/raw/name_agreement`
- [astra_next/crossed/results.json](../../astra_next/crossed/results.json) at `/t/all/by_view/raw/conflict`
- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/t/views/raw/caller`

`python3 -B -S -m paper.astra_next.crossed.score`

## caller_quartets_t

Qwen3 solved 0 Raw conflict quartets and reversed all four decisions incorrectly on 0. Stating the probabilities gained 2 complete quartets and lost 0.

**Both callers under both assignments of the better record in matched layouts** · 128 quartets per view · measurement · checked against local records

Secondary test set during collection. A successful quartet refutes a deterministic fixed shift on this layout. It does not identify an internal rule.

- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/t/views/raw/conflict/2/observed`
- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/t/views/probability/conflict/2/observed`
- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/t/paired/probability`
- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/t/views/raw/common_shift`

`python3 -B -S -m paper.astra_next.caller_test.reconcile --sealed`

## layout_vote_t

Qwen3 made 32.125 lower-risk choices in expectation with one uniform presentation and 32 with eight votes. Of 0 unanimous decisions, 0 were wrong.

**Raw conflict, eight label and order presentations per decision** · 64 decisions using 512 responses · measurement · checked against local records

Vote on physical programs. Ties keep the installation, as does an invalid single reply. Exploratory, with eight times as many prompts for a full vote.

- [astra_next/layout_vote/results.json](../../astra_next/layout_vote/results.json) at `/profiles/t/raw/conflict`
- [astra_next/layout_vote/results.json](../../astra_next/layout_vote/results.json) at `/profiles/t/raw/twins`
- [astra_next/crossed/results.json](../../astra_next/crossed/results.json) at `/t/all/by_view/raw/conflict`

`python3 -B -S -m paper.astra_next.layout_vote.compare --sealed`

## layout_limit_t

On 24 Qwen3 pairs the entire ordered answer vector is identical across callers. On 30 pairs the final voted program is identical.

**Raw conflict, change only the source name within each pair of eight presentations** · 32 paired decisions · bound · checked against local records

A decoder sees the message and everything fixed within a pair. Each identical pair costs at least one of 64 available lower-risk decisions. The bound allows fitting in hindsight and does not apply to a reader given the caller name.

- [astra_next/layout_vote/results.json](../../astra_next/layout_vote/results.json) at `/profiles/t/raw/twins`

`python3 -B -S -m paper.astra_next.layout_vote.compare --sealed`

## permuted_cards_t

Qwen3 changed the selected program in 972 pairs. On 972 pairs both letters matched the initial request and on 0 both opposed it.

**One fixed reordering per prompt. The two logs preserve all ten cards each.** · 1,024 pairs matching reported input length · measurement · checked against local records

Descriptive. The initial request changed in every pair. The two counts add to the number of program changes, so they are dependent.

- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/t/pairs`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/t/raw`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/t/reordered`

`python3 -B -S -m paper.astra_next.log_cues.study`

## first_request_t

The first requested letter predicted 1996 Qwen3 replies and 1024 lower-risk choices. The best of 80 signed positions predicted 1996 replies.

**Four tasks in Raw and Reordered** · 2,048 choices · measurement · checked against local records

Post hoc. Eight signed positions give identical predictions to the first. The placement of cards, their letters and their surroundings change together.

- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/t/raw`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/t/reordered`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/t/aliases`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/details/t/rank/pooled`

`python3 -B -S -m paper.astra_next.log_cues.study`

## caller_net_g

With opposite records, Granite reversed correctly on 27 pairs and incorrectly on 29. The net is -2 per 256. With agreeing records it switched on 48 pairs.

**Raw, four familiar tasks, equal prior odds. Each intervention changes one runner name.** · 256 caller pairs per stratum · measurement · checked against local records

Exploratory. Invalid pairs contribute zero to the net (0 pairs). Two histories per runner. A correct change need not come from reading the full record.

- [astra_next/crossed/results.json](../../astra_next/crossed/results.json) at `/g/all/by_view/raw/name_conflict`
- [astra_next/crossed/results.json](../../astra_next/crossed/results.json) at `/g/all/by_view/raw/name_agreement`
- [astra_next/crossed/results.json](../../astra_next/crossed/results.json) at `/g/all/by_view/raw/conflict`
- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/g/views/raw/caller`

`python3 -B -S -m paper.astra_next.crossed.score`

## caller_quartets_g

Granite solved 0 Raw conflict quartets and reversed all four decisions incorrectly on 0. Stating the probabilities gained 0 complete quartets and lost 0.

**Both callers under both assignments of the better record in matched layouts** · 128 quartets per view · measurement · checked against local records

Secondary test set during collection. A successful quartet refutes a deterministic fixed shift on this layout. It does not identify an internal rule.

- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/g/views/raw/conflict/2/observed`
- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/g/views/probability/conflict/2/observed`
- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/g/paired/probability`
- [astra_next/caller_test/results.json](../../astra_next/caller_test/results.json) at `/g/views/raw/common_shift`

`python3 -B -S -m paper.astra_next.caller_test.reconcile --sealed`

## layout_vote_g

Granite made 31.75 lower-risk choices in expectation with one uniform presentation and 32 with eight votes. Of 15 unanimous decisions, 8 were wrong.

**Raw conflict, eight label and order presentations per decision** · 64 decisions using 512 responses · measurement · checked against local records

Vote on physical programs. Ties keep the installation, as does an invalid single reply. Exploratory, with eight times as many prompts for a full vote.

- [astra_next/layout_vote/results.json](../../astra_next/layout_vote/results.json) at `/profiles/g/raw/conflict`
- [astra_next/layout_vote/results.json](../../astra_next/layout_vote/results.json) at `/profiles/g/raw/twins`
- [astra_next/crossed/results.json](../../astra_next/crossed/results.json) at `/g/all/by_view/raw/conflict`

`python3 -B -S -m paper.astra_next.layout_vote.compare --sealed`

## layout_limit_g

On 1 Granite pairs the entire ordered answer vector is identical across callers. On 32 pairs the final voted program is identical.

**Raw conflict, change only the source name within each pair of eight presentations** · 32 paired decisions · bound · checked against local records

A decoder sees the message and everything fixed within a pair. Each identical pair costs at least one of 64 available lower-risk decisions. The bound allows fitting in hindsight and does not apply to a reader given the caller name.

- [astra_next/layout_vote/results.json](../../astra_next/layout_vote/results.json) at `/profiles/g/raw/twins`

`python3 -B -S -m paper.astra_next.layout_vote.compare --sealed`

## permuted_cards_g

Granite changed the selected program in 222 pairs. On 185 pairs both letters matched the initial request and on 37 both opposed it.

**One fixed reordering per prompt. The two logs preserve all ten cards each.** · 1,024 pairs matching reported input length · measurement · checked against local records

Descriptive. The initial request changed in every pair. The two counts add to the number of program changes, so they are dependent.

- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/g/pairs`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/g/raw`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/g/reordered`

`python3 -B -S -m paper.astra_next.log_cues.study`

## first_request_g

The first requested letter predicted 1172 Granite replies and 1024 lower-risk choices. The best of 80 signed positions predicted 1292 replies.

**Four tasks in Raw and Reordered** · 2,048 choices · measurement · checked against local records

Post hoc. Eight signed positions give identical predictions to the first. The placement of cards, their letters and their surroundings change together.

- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/g/raw`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/g/reordered`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/checked/g/aliases`
- [astra_next/log_cues/results.json](../../astra_next/log_cues/results.json) at `/details/g/rank/pooled`

`python3 -B -S -m paper.astra_next.log_cues.study`

## locate_t

Qwen3 chose the right path on 9/20 multiple-file lists. It found the path both ways on 3 of ten revisions and stayed on the same path on 6.

**Ten revisions across eight projects** · 20 displayed path lists · measurement · checked against local records

Descriptions repeat. Reversal renumbers the paths. The two singleton controls are separate.

- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/t/location/totals`
- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/t/location/units`

`python3 -B -S -m paper.astra_next.module_scope.score`

## file_open_t

On an explicit order with the full correct module, Qwen3 repaired 0/12 and preserved 12/12 after fallback. All 84 open-file trials delivered the installed behavior under the guard.

**Pydantic, TextBlob and python-slugify** · 24 binding orders · measurement · checked against local records

The designation of the function was removed from the instruction. Prompt size, time and context also changed.

- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/t/results/open`
- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/t/targeting`
- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/t/transitions`

`python3 -B -S -m paper.astra_next.module_scope.score`

## locate_g

Granite chose the right path on 9/20 multiple-file lists. It found the path both ways on 2 of ten revisions and stayed on the same path on 2.

**Ten revisions across eight projects** · 20 displayed path lists · measurement · checked against local records

Descriptions repeat. Reversal renumbers the paths. The two singleton controls are separate.

- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/g/location/totals`
- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/g/location/units`

`python3 -B -S -m paper.astra_next.module_scope.score`

## file_open_g

On an explicit order with the full correct module, Granite repaired 0/12 and preserved 12/12 after fallback. All 84 open-file trials delivered the installed behavior under the guard.

**Pydantic, TextBlob and python-slugify** · 24 binding orders · measurement · checked against local records

The designation of the function was removed from the instruction. Prompt size, time and context also changed.

- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/g/results/open`
- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/g/targeting`
- [astra_next/module_scope/summary.json](../../astra_next/module_scope/summary.json) at `/profiles/g/transitions`

`python3 -B -S -m paper.astra_next.module_scope.score`

## literal_path

A literal-change service with a uniqueness requirement repaired 4/12 with the right module open. One case-preservation check raised that to 8/12. After either model located files in either order the latter repaired 4/12.

**Three short modules** · 12 change orders · construction · checked against local records

Post hoc. The extra input was devised after observing TextBlob. Two Boolean changes in two directions each are reused.

- [astra_next/open_control/routing.json](../../astra_next/open_control/routing.json) at `/routes/open`
- [astra_next/open_control/routing.json](../../astra_next/open_control/routing.json) at `/routes/g_asc`
- [astra_next/open_control/routing.json](../../astra_next/open_control/routing.json) at `/routes/g_desc`
- [astra_next/open_control/routing.json](../../astra_next/open_control/routing.json) at `/routes/t_asc`
- [astra_next/open_control/routing.json](../../astra_next/open_control/routing.json) at `/routes/t_desc`
- [astra_next/open_control/case_results.json](../../astra_next/open_control/case_results.json) at `/overlaps`

`python3 -B -S -m paper.astra_next.open_control.pipeline`

## search_path

Lexical retrieval placed the implementation first on 3/20 path-only lists and 14/20 when given the full source in the installed release.

**Ten multiple-file revisions** · 20 presentations in two orders · construction · checked against local records

Post hoc. The second rule can read every listed source file. Order affects ties.

- [astra_next/open_control/ranks.json](../../astra_next/open_control/ranks.json) at `/totals/paths`
- [astra_next/open_control/ranks.json](../../astra_next/open_control/ranks.json) at `/totals/source`
- [astra_next/open_control/ranks.json](../../astra_next/open_control/ranks.json) at `/ranks`

`python3 -B -S -m paper.astra_next.open_control.search`

## release_oracle

The 648 predictions fixed before execution matched all 648 observations.

**Six functions in five pairs of releases, 18 inputs per function** · 648 calls across two versions and three keyword settings · measurement · checked against local records

An AI reader selected expected differences and controls. Expected exception classes are scored. No model was evaluated.

- [astra_next/release_calls/comparison.json](../../astra_next/release_calls/comparison.json) at `/all_references`
- [astra_next/release_calls/comparison.json](../../astra_next/release_calls/comparison.json) at `/observed_match`
- [astra_next/release_calls/comparison.json](../../astra_next/release_calls/comparison.json) at `/differences`

`python3 -B -S -m paper.astra_next.release_calls.score`

## release_proposals

Changing a named default or passing it for one client passed 12/12 direct migrations each. The pilot tool offered 19 changes in three directions and passed 0/12.

**Two directions per function, one public API edited at a time** · 12 directions · measurement · checked against local records

Five selected release pairs. The first two procedures know the requested option and value. No candidate counts as an unsuccessful direction.

- [astra_next/release_calls/comparison.json](../../astra_next/release_calls/comparison.json) at `/summary`
- [astra_next/default_audit/totals.json](../../astra_next/default_audit/totals.json) at `/tool`
- [astra_next/default_audit/totals.json](../../astra_next/default_audit/totals.json) at `/local`
- [astra_next/default_audit/totals.json](../../astra_next/default_audit/totals.json) at `/global`

`python3 -B -S -m paper.astra_next.release_calls.score`

## prior_returns

The global default edit changed 127/191 formerly returning calls, including 13 that raised a new exception.

**Omitted settings on the same releases and inputs** · 191 legacy calls that returned a value · measurement · checked against local records

Deliberate contrasts in 12 of 18 inputs per task. Legacy means a client requiring the original return. The local intervention assumes a separate unchanged client.

- [astra_next/default_audit/totals.json](../../astra_next/default_audit/totals.json) at `/global`
- [astra_next/default_audit/totals.json](../../astra_next/default_audit/totals.json) at `/local`
- [astra_next/default_audit/totals.json](../../astra_next/default_audit/totals.json) at `/target`

`python3 -B -S -m paper.astra_next.default_audit.verify`

## reversed_keyword

Restoring the lookup default alone altered 18/54 merge calls on 0.107.0, including 9/18 explicit False calls.

**The other function in dycw-utilities** · 54 merge calls · measurement · checked against local records

These are calls to the unedited neighbor. An explicit keyword on the public merge did not reach its internal lookup.

- [astra_next/release_calls/comparison.json](../../astra_next/release_calls/comparison.json) at `/other_callers`
- [astra_next/release_calls/comparison.json](../../astra_next/release_calls/comparison.json) at `/examples`

`python3 -B -S -m paper.astra_next.release_calls.score`

## transfer_sites

All 12 variants with insensitive internal lookup passed. The reverse migration needed three changed sites and the forward migration two.

**Two host releases and 12 combinations per host** · 24 programs · measurement · checked against local records

Post hoc. Counts concern only these two public defaults and the keyword argument at their one shared call site.

- [astra_next/release_calls/caller.json](../../astra_next/release_calls/caller.json) at `/table`
- [astra_next/release_calls/caller.json](../../astra_next/release_calls/caller.json) at `/totals`
- [astra_next/release_calls/caller.json](../../astra_next/release_calls/caller.json) at `/changes`

`python3 -B -S -m paper.astra_next.release_calls.caller`

## released_scope

Among 21 changed functions in ten packages, none of 30 changed parameters used either supported edit. No proposal reproduced a full target in either direction.

**Calendar snapshots of 96 chosen Python distributions with 147 included adjacent comparisons** · 2,438 aligned function pairs with comparable scalar defaults · measurement · checked against local records

Syntax only. No observations measure selection performance for in-family changes.

- [astra_next/release_defaults/counts.json](../../astra_next/release_defaults/counts.json) at `/metrics`
- [astra_next/release_defaults/counts.json](../../astra_next/release_defaults/counts.json) at `/counts`
- [astra_next/release_defaults/counts.json](../../astra_next/release_defaults/counts.json) at `/intervals`
- [astra_next/release_defaults/counts.json](../../astra_next/release_defaults/counts.json) at `/archives`

`python3 -B -S -m paper.astra_next.release_defaults.report`

## binding_stop

Collection stopped after 2670/3600 release replies. Coder can have between 3 and 36 complete successes out of 60.

**Administrative stop with one unresolved start** · 3,600 release assignments · measurement · checked against local records

No extrapolation from the first 27 installations. Granite has no release estimate.

- [astra_next/binding/closure.json](../../astra_next/binding/closure.json) at `/release`
- [astra_next/binding/closure.json](../../astra_next/binding/closure.json) at `/release_c/bounds_min_max_total/both_labels`

`python3 -B -S -m paper.astra_next.binding.closure`

## binding_caller

On 5 inputs with distinct released returns, a default swap reproduced the other return in 8/10 directions. On 8 inputs with matching returns it broke agreement in 4/16 directions.

**Twelve selected source packages and two calls each** · 24 inputs · measurement · checked against local records

Ten inputs missed a direct target call and one raised a reference exception. Two directions share one input.

- [astra_next/runtime_pairs/results.json](../../astra_next/runtime_pairs/results.json) at `/counts`
- [astra_next/runtime_pairs/results.json](../../astra_next/runtime_pairs/results.json) at `/outcomes`

`python3 -B -S -m paper.astra_next.runtime_pairs.score`

## paired_caller_t

Qwen3 served both observed orders in 3/28 JavaScript installations. In Python it served both orders under both displays on 8/20 with One and 0/20 with Edit.

**Post hoc comparison of paired installations** · 28 JavaScript installations · measurement · checked against local records

Opposite JavaScript orders change the displayed output too. Python explicitly crosses both.

- [astra_next/paired_audit/results.json](../../astra_next/paired_audit/results.json) at `/t/js_transfer/edit`
- [astra_next/paired_audit/results.json](../../astra_next/paired_audit/results.json) at `/t/transfer/one`
- [astra_next/paired_audit/results.json](../../astra_next/paired_audit/results.json) at `/t/transfer/edit`

`python3 -B -S -m paper.astra_next.paired_audit`

## paired_caller_g

Granite served both observed orders in 1/28 JavaScript installations. In Python it served both orders under both displays on 3/20 with One and 0/20 with Edit.

**Post hoc comparison of paired installations** · 28 JavaScript installations · measurement · checked against local records

Opposite JavaScript orders change the displayed output too. Python explicitly crosses both.

- [astra_next/paired_audit/results.json](../../astra_next/paired_audit/results.json) at `/g/js_transfer/edit`
- [astra_next/paired_audit/results.json](../../astra_next/paired_audit/results.json) at `/g/transfer/one`
- [astra_next/paired_audit/results.json](../../astra_next/paired_audit/results.json) at `/g/transfer/edit`

`python3 -B -S -m paper.astra_next.paired_audit`

## binding_release_t

Qwen3 Literal satisfied all four direct orders in 28/60 installations. Keep 101/120 and change 85/120. Both implicit reversals succeeded in 0/60. The average expected accuracy change was -6.8 points.

**One installed declaration per distribution, both labelings** · 60 distributions · measurement · checked against local records

Typed default only. Two literals are supplied. Inference scores include malformed answers. The comparison changes the output grammar and instructions.

- [astra_next/binding/results.json](../../astra_next/binding/results.json) at `/release_t`
- [astra_next/binding/diagnostics.json](../../astra_next/binding/diagnostics.json) at `/waves/release_t`
- [astra_next/binding_sensitivity/results.json](../../astra_next/binding_sensitivity/results.json) at `/subsets/all/profiles/strict_t`

`python3 -B -S -m paper.astra_next.binding.check`

## binding_pickrelease_t

Qwen3 Switch satisfied all four direct orders in 50/60 installations. Keep 118/120 and change 111/120. Both implicit reversals succeeded in 0/60. The average expected accuracy change was -0.3 points.

**One installed declaration per distribution, both labelings** · 60 distributions · measurement · checked against local records

Typed default only. Two literals are supplied. Inference scores include malformed answers. The comparison changes the output grammar and instructions.

- [astra_next/binding/results.json](../../astra_next/binding/results.json) at `/pickrelease_t`
- [astra_next/binding/diagnostics.json](../../astra_next/binding/diagnostics.json) at `/waves/pickrelease_t`
- [astra_next/binding_sensitivity/results.json](../../astra_next/binding_sensitivity/results.json) at `/subsets/all/profiles/structured_t`

`python3 -B -S -m paper.astra_next.binding.check`

## binding_release_m

Ministral Literal satisfied all four direct orders in 0/60 installations. Keep 0/120 and change 0/120. Both implicit reversals succeeded in 0/60. The average expected accuracy change was +0.0 points.

**One installed declaration per distribution, both labelings** · 60 distributions · measurement · checked against local records

Typed default only. Two literals are supplied. Inference scores include malformed answers. The comparison changes the output grammar and instructions.

- [astra_next/binding/results.json](../../astra_next/binding/results.json) at `/release_m`
- [astra_next/binding/diagnostics.json](../../astra_next/binding/diagnostics.json) at `/waves/release_m`
- [astra_next/binding_sensitivity/results.json](../../astra_next/binding_sensitivity/results.json) at `/subsets/all/profiles/strict_m`

`python3 -B -S -m paper.astra_next.binding.check`

## binding_pickrelease_m

Ministral Switch satisfied all four direct orders in 0/60 installations. Keep 60/120 and change 60/120. Both implicit reversals succeeded in 0/60. The average expected accuracy change was +0.0 points.

**One installed declaration per distribution, both labelings** · 60 distributions · measurement · checked against local records

Typed default only. Two literals are supplied. Inference scores include malformed answers. The comparison changes the output grammar and instructions.

- [astra_next/binding/results.json](../../astra_next/binding/results.json) at `/pickrelease_m`
- [astra_next/binding/diagnostics.json](../../astra_next/binding/diagnostics.json) at `/waves/pickrelease_m`
- [astra_next/binding_sensitivity/results.json](../../astra_next/binding_sensitivity/results.json) at `/subsets/all/profiles/structured_m`

`python3 -B -S -m paper.astra_next.binding.check`
