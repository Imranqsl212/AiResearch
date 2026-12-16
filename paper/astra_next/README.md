# When should a model put the bug back?

A run can show the true result of the wrong program. Should an assistant follow it, change working code or ask the client?

In a ten-project Python pilot, Qwen3 selected the requested change on 22 of 40 explicit orders from a simulated client. Granite did so on 9 of 40. Asked for a full replacement function, **both delivered 0 of 40 repairs** under paired client and project tests. Strict preservation on 40 opposite orders was 28 for Qwen3 and 32 for Granite. This concerns two local profiles and one set of instructions. [Check every answer](explorer/index.html) and the [independent grades](file_audit/README.md).

![A sorter can preserve or remove the second 8. An exchange of two log entries changes the preferred answer.](article/figures/decision.png)

[Paper](output/pdf/blind.pdf) · [Technical supplement](output/pdf/supplement.pdf) · [One page for developers](fieldguide/developer.pdf) · [Offline demonstration](demo/index.html) · [Value of an answer](demo/ask.html) · [Pydantic example](demo/versions.html) · [Search the evidence](claims/index.html)

From the repository root or a clean extracted review copy with Python 3.11 or newer, run

~~~sh
python3 -B -S -m paper.astra_next.replay --quick
~~~

This checks the two interface screens and regenerates the article and supplement content in memory. It opens no network connection and launches no model. To reconstruct the six rows of the delivery table from 4,320 responses and their saved test records, use the [independent reader](table_check/README.md).

~~~sh
python3 -I -B -S paper/astra_next/table_check/verify.py
~~~

## Choose a route

The [study schedule](disposition/series.md) separates planned work from measured responses. The [decision experiment](readout/panel.md) compares three profiles on a different question. Each made 960 choices on near-tie code histories. Coder, Granite and Qwen3 chose the lower-risk program 480, 487 and 482 times. A fixed answer scores 480. Qwen3 improved on 97 assignments and lost on 98 when shown explicit input–output pairs in place of the programs.

[Fixing both letter counts](balanced_history/RESULTS.md) gave 320, 321 and 319 agreements out of 640. All 384 copies of selected earlier prompts repeated exactly. A [one-column rule](paired_design/README.md) can make all its switches in the correct direction while missing 16 of the 20 switches it should make.

### Where did the client order go?

The two explicit orders differed in one character. In 36/40 Qwen3 pairs and 40/40 Granite pairs the full-function reply repeated exactly. An implementer given the fixed prompt context and reply alone can get at most 44/80 and 40/80 right on these texts. The [reply analysis](mailbox_control/README.md) compares this ceiling with a separate decision passed to an unambiguous default change. The [interactive comparison](demo/orders.html) links both orders to each Edit reply and mode choice. The [price analysis](mailbox_control/PRICES.md) shows when the comparison reverses.

![Preservations, repairs and the in-sample limit from identical answers. Giving the original order to the tool directly bypasses this limit.](article/figures/handoff.png)

A [separate check on reply length](response_count/README.md) finds the same grouping as exact text for every explicit pair. [Passing the client letter](client_bit/README.md) even some of the time changes the attainable limit. A [repeated-service counterexample](reply_law/README.md) shows why the comparison on the recorded answers cannot establish a higher mean score on reruns. A [JavaScript control](js_handoff/README.md) tests what can be achieved on 14 small adapters with no model at all.

### Can these editors ever repair a file?

On [14 JavaScript adapters](js_transfer/RESULTS.md), Qwen3 repaired 13 of 28 explicitly requested changes and Granite repaired six. Stating request probabilities helped select ready implementations but did not improve editing on any of the seven packages. A [matched analysis](coupled_modes/README.md) shows what comparing the same contexts can establish. The [import experiment](js_import/README.md) tests why a program can start running and still miss both contracts.

### Routes through the evidence

| Goal | Where to start | What to check |
|---|---|---|
| Decide whether to trust an example | [Worked costs](fieldguide/developer.md) and [demo](demo/README.md) | Leave the sorter and display alone. Try four matches, six matches and a cheap question. |
| Recalculate a paper result | [Claim register](claims/README.md), [display index](article/index.json) and [data dictionary](DATA.md) | Each registered measurement names the unit, denominator, source records and verification command. |
| Understand the original comparison | [Historical review](../astra/REVIEW.md), [rematching](anchors/README.md), [audit from the prompts](anchor_audit/README.md) and [joint bounds](slot_audit/README.md) | Holding the request fixed can change what is printed. Holding the display fixed can change the request. |
| Reproduce the local decisions | [Panel design](PANEL.md), [results](readout/panel.md) and [independent reconstruction](recount_panel/README.md) | The 960 near-tie decisions use one of three test views. Each profile supplied 3,680 responses including diagnostic and repeat questions. |
| Check if a trace can settle the decision | [Opposite requests](card_law/README.md), [card checks](card_check/README.md) and [shared clarification costs](coupled_check/README.md) | Allow a card to execute a constant version and keep the exact producer marginal fair. See which counterfactual tests can restore a strict preference. |
| Evaluate returned code | [Transfer protocol](transfer/README.md), [hidden calls](independent/README.md), [test sources](trees/README.md) and [independent grading](recount_transfer/README.md) | The [trial viewer](explorer/README.md) links an answer to the exact question and test outcomes. A submitted function can satisfy neither behavior. |
| Ask which failures a test misses | [Option changes](mechanical/README.md), [other functions](option_census/README.md), [documentation](doc_examples/README.md) and [version discrimination](version_space/README.md) | A literal change can pass a behavior test but leave a stale example or break a recursive call. |
| Try another model | [Choice adapter](lab/README.md), [Python edits](lab_edit/README.md) and [forecasts and questions](lab_more/README.md) | Start with the scripted local responder. Give a real model only the three public request fields. Keep the grading key separate. |
| Build a test of partial reading | [Large error rates](depth_lab/README.md), [one error](depth_lab/compact.md), [adaptive and fixed minima](depth_lab/fixed.md), [fixed eight positions](eight_min/README.md), [adaptive eight reads](adaptive_verify/README.md) and [private draws](challenge/README.md) | One guaranteed mistake, the largest error rate and a statistical test on fresh draws require different designs. |
| Plan independent confirmation | [Source overlap](lineage/README.md), [two-reader packet](human/README.md), [power](planning/README.md), [independent power audit](planning_audit/README.md), [uniform bounds](power_limits/README.md) and [registration draft](registration/README.md) | New owners and independently validated tasks are scarce. More calls in one project do not solve that problem. |

## What a number counts

**Check the input before vetoing an edit.** The [trace calculator](observability/README.md) compares asking the customer, looking up the version that ran and replaying that version. The [reference audit](display_audit/README.md) identifies 295 out of 784 additional examples where changing to the right program can leave the displayed value unchanged.

A match is one historical execution of the requested program. A forecast is a stated probability. Agreement counts whether the action fits the minimum-risk rule. Expected success averages over unobserved client requirements. A repair requires the changed program to pass the alternative behavior when the installation was faulty. Preservation measures success when it was working. A forced choice between correct reference programs does not test whether a model can write either one.

The [decision derivations](decision/README.md) specify priors, asymmetric costs, selection, delayed replies and deployment risk. The [model screens](CALIBRATION.md) and [second screen](SCREEN.md) are development checks. The [transfer design](transfer/README.md) is an exploratory pilot on deliberately selected projects. The [related work](related/README.md) and [search record](related/search.md) distinguish known methods from the specific contrasts here.

## Additional experiments and controls

| Question | Protocols and analyses |
|---|---|
| Can a history be read through a shortcut? | [Position limits](identification/README.md), [average length](stopping/README.md), [global features](shortcuts/README.md), [constant histograms](balanced_history/README.md), [two-letter exchanges](transpositions/README.md), [repeat limitations](noise_floor/README.md), [private repeat test](reissue/PROTOCOL.md) |
| What changes when only the source changes? | [Runner and layout crossing](crossed/PROTOCOL.md), [mandatory fictional constraints](authority/PROTOCOL.md), [paired outcomes and refusals](role_paths/README.md), [historical format comparison](bridge/README.md) |
| Do probabilities help? | [Forecasts](forecast/README.md), [the requested letter](forecast_value/ORIENTATION.md), [cost thresholds](forecast_value/README.md), [complementary questions](dual_tally/PROTOCOL.md) |
| What happens when one digit changes? | [Priors and wrong-action costs](priors/PROTOCOL.md), [value recovered from the reply](parameter_value/README.md), [independent check](parameter_check/README.md), [sensitivity to additional factors](pivots/PROTOCOL.md) |
| Does a change order work? | [Decomposition](attribution/README.md), [placement of correct deliveries](alignment/README.md), [public checks](deploy/README.md), [veto limits](policy_frontier/README.md), [project reweighting](sensitivity/README.md) |
| Does wording or patch size matter? | [Editing instructions](wording/PROTOCOL.md), [minimal literal edits](compact_design/README.md), [compact response plans](compact/README.md) and [independent check](compact_check/README.md) |
| Does a rule predict new histories? | [Two fitted rules](global_read/README.md), [complete histories](full_rows/README.md) and [independent reader](rows_check/README.md) |
| What does asking buy? | [Clarification](clarify/README.md), [answer verification](ticket_audit/README.md), [question value with imperfect edits](query_value/README.md), [control policies](query_recount/README.md) |
| Do the same change orders help more when informed? | [Matched demand](fee_value/README.md), [independent clients](shadow_audit/README.md), [guaranteed savings](fee_audit/README.md) |
| Does the selector respond to the offer? | [Four-offer consistency](coherence/PROTOCOL.md), [independent proof](coherence_audit/README.md), [action order protocol](menu_order/PROTOCOL.md) |
| What can a passing JavaScript change still break? | [Other library options](js_evidence/README.md), [extra examples](js_compat/README.md), [independent replay](ninth_check/README.md), [two-reader kit](js_review/README.md), [related work](related/compatibility.md) |
| How far do the cases travel? | [Python releases](upstream/README.md), [complete modules](module_scope/README.md), [four migration pairs](migrations/PROTOCOL.md), [independent migration examples](compat_checks/README.md), [JavaScript edits](js_transfer/README.md), [Go and Java adapters](cases/go_java/README.md) |

These links include protocols, theoretical work and controls. The existence of a plan alone does not establish any outcome. The [base inventory](usage/plans.md), [additional assignments](disposition/README.md) and [migration accounting](migration_usage/README.md) distinguish prespecified calls and conditional work. Only verified receipts enter measurement claims.

## Offline checks

Use one of these commands from the root. The complete replay requires the full data edition. A development packet may omit later events.

~~~sh
python3 -B -S -m paper.astra_next.replay --panel
python3 -B -S -m paper.astra_next.replay --design
python3 -B -S -m paper.astra_next.replay --tests
python3 -B -S -m paper.astra_next.replay
python3 -B -S -m paper.astra_next.replay --full
~~~

The panel command rebuilds local history results from the closed responses. The design command checks assignments, reference outcomes and mathematical certificates. Tests include deliberate corruptions. Default replay checks recorded results, cross-implementation agreement and paper sources. Full replay adds the earlier study, designs, regression tests and power calculations. The much longer [fixed-position exclusion](eight_audit/README.md) is a separate C++17 calculation.

Use a working checkout for rebuilding. Do not generate files inside an extracted packet that verifies every file. The [Makefile](Makefile) separates computation from publication builds. See [PDF resources](article/README.md), [distribution notes](distribution/README.md) and [integrity checks](integrity/README.md). Complete source trees, model weights, private paths and Git history are excluded from the review packages. Replaying recorded execution outcomes verifies their relation to the answers. It does not rerun untrusted files or establish the identity of an external provider.

The paper and both review editions are local drafts. Human validation, rights review, authorship declarations and external registration require separate decisions.
