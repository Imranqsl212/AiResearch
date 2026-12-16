# When should a model put the bug back?

**Release comparison.** On 60 Python distributions Qwen3 passed all four direct orders on 50 with the constrained switch and 28 with literal output. Ministral passed on none with either interface. Even for Qwen3 with the switch, no installation passed the complete hidden-order reversal test. See the [paired counts](binding/results.md), [alternative scoring](binding_sensitivity/results.md), [caller observations](runtime_pairs/README.md) and [collection boundary](binding/README.md#collection-boundary). The earlier counts below exclude this extension.

A run can show the true result of the wrong program. Should an assistant follow it, change working code or ask the client?

In a ten-project Python pilot, the simulated client explicitly requested a change on 40 starts per profile. Given the installed function and both requirements (**One**), Qwen3 chose the requested behavior on **22/40** starts and Granite on **9/40**. Asked to deliver a function (**Edit**), both repaired **0/40** under the client and project checks. These are one-turn results with the original wording. In a [different study of short JavaScript adapters](js_transfer/RESULTS.md), both models made working changes.

![A sorter can preserve or remove the second 8. An exchange of two log entries changes the preferred answer.](article/figures/decision.png)

[Paper](output/pdf/blind.pdf) · [Technical supplement](output/pdf/supplement.pdf) · [One page for developers](fieldguide/developer.pdf) · [Offline demonstration](demo/index.html) · [Search the evidence](claims/index.html)

## Start with one change

Open the [Pydantic request](explorer/index.html#388878d6900f9457e4e5c1de) locally. The client wants B, which splits an acronym from the word that follows. Both selection calls chose B. The editing call returned A unchanged. Compare the [Click request](explorer/index.html#dd421aa948da41954afc6f21), where a changed function failed both contracts. Keep the original client instruction available to the program applying the change.

**Check the headline.** From the checkout or an extracted review copy with the two sealed transfer profiles, use Python 3.11 or later and writable temporary space. The [independent reader](table_check/README.md) reconstructs all six rows of Table 6 from 4,320 responses and their saved execution records. No account, network, model or execution of submitted programs is required.

~~~sh
python3 -I -B -S paper/astra_next/table_check/verify.py
~~~

Read **Told R** in the One and Edit rows. Pair also shows the alternative file and scores 23/40 and 5/40. On the 40 opposite orders per profile, Edit preserved 32 and 34 with the guard (Told P). Rejecting a submission leaves the installed function in place. Counting those rejections as failures gives 28/40 and 32/40 instead. [Try both rules](explorer/index.html#0b627e2167f59e197314d7a7).

**Check the research question.** The prespecified exploratory comparison was Qwen3 editing with visible versus hidden history (Raw and Masked). It missed its preservation target. The 4.9-point loss comes entirely from fallback in Python-Markdown. Without that project, both profiles tied across views and repaired nothing. The explicit orders above are a separate diagnostic. Trace [the units](supplement/notes.md#s-mass), [the two-part criterion](supplement/notes.md#s-primary-pilot), [the limit from repeated replies](supplement/notes.md#s-reply-limit) and [the main claim](claims/README.md#main_edit).

**Could inadequate tests hide the gain?** [Every common rule on the 15 passing non-reference files](extra_checks/BOUNDS.md) gives at most a two-point Qwen3 gain with the guard. The upper bound rises to 6.9 points if every invalid reply fails. Repair stays at zero. This post hoc sensitivity holds the exact references and all original failures fixed.

For a short check of controls and document composition, run the following. The [complete replay](#offline-checks) also verifies the measurement records.

~~~sh
python3 -B -S -m paper.astra_next.replay --quick
~~~

## Choose a route

The [earlier collection ledger](retirement/README.md) records **31,398 replies** across 29 complete and two partial schedules, with no unresolved sends. An external request ended data collection after five projects in the [instruction comparison](wording/README.md). On those projects, spelling out the target, requiring replacement and permitting default changes yielded 2/10 repairs for Qwen3 and 3/10 for Granite. The missing projects preclude a full comparison.

The [study schedule](disposition/series.md) separates planned work from measured responses. The [decision experiment](readout/panel.md) compares three profiles on a different question. Each made 960 choices on near-tie code histories. Coder, Granite and Qwen3 chose the lower-risk program 480, 487 and 482 times. A fixed answer scores 480. Qwen3 improved on 97 assignments and lost on 98 when shown explicit input–output pairs in place of the programs.

[Fixing both letter counts](balanced_history/RESULTS.md) gave 320, 321 and 319 agreements out of 640. All 384 copies of selected earlier prompts repeated exactly. A [one-column rule](paired_design/README.md) can make all its switches in the correct direction while missing 16 of the 20 switches it should make.

### Would a different runner change the decision?

[Compare two otherwise identical requests](demo/callers.html). When the logs imply opposite actions, switching to the more reliable runner should change the decision from inverting to following its output. In 256 Raw pairs per profile, Qwen3 made 6 forward and 5 reverse changes. Granite made 27 and 29. [All eight presentations voted](layout_vote/RESULTS.md) for each of 64 conflict decisions. Each profile got 32 right. The [paired report](readout/crossing.md) and [four-way check](caller_test/RESULTS.md) use the same replies.

Reordering the same ten records per runner changed **972/1,024** Qwen3 choices. [Reading only the first requested letter](log_cues/README.md) predicts 1,996/2,048 replies across those two presentations but only half the lower-risk choices. Seven more rules give exactly the same predictions. This pattern was identified after seeing the choices.

### Where did the client order go?

The two explicit orders differed in one character. In 36/40 Qwen3 pairs and 40/40 Granite pairs the full-function reply repeated exactly. An implementer given the fixed prompt context and reply alone can get at most 44/80 and 40/80 right on these texts. The [reply analysis](mailbox_control/README.md) compares this ceiling with a separate decision passed to an unambiguous default change. On the two release projects both profiles with the tool tied the reply limit at 8/16. On explicit A to B changes, One chose correctly in 20/20 and 9/20 cases. In the reverse direction the counts were 2/20 and 0/20. Letters and operations vary together. [Inspect the partitions and historical uncertainty](referee_checks/README.md). The [interactive comparison](demo/orders.html) links both orders to each Edit reply and mode choice. The [price analysis](mailbox_control/PRICES.md) shows when the comparison reverses.

![Preservations, repairs and the in-sample limit from identical answers. Giving the original order to the tool directly bypasses this limit.](article/figures/handoff.png)

A [separate check on reply length](response_count/README.md) finds the same grouping as exact text for every explicit pair. [Passing the client letter](client_bit/README.md) even some of the time changes the attainable limit. A [repeated-service counterexample](reply_law/README.md) shows why the comparison on the recorded answers cannot establish a higher mean score on reruns. A [JavaScript control](js_handoff/README.md) tests what can be achieved on 14 small adapters with no model at all.

### Did the tests repeat a visible example?

Nine documentation calls were visible. [Runtime tracing](call_trace/README.md) recovered all 65 previously reconstructed pytest calls and checked the remaining paths. The 88 pytest nodes reaching the function made 148 calls with the released function and 153 with the alternative. None matched the first argument of a displayed example in both type and value.

### Does every caller need the change?

A [two-client comparison](optin/README.md) tests the eight Python options with known client labels. Passing a keyword to the new client alone satisfied both clients on all 561 input pairs and kept all 562 selected project tests passing. Changing the global default broke 15 tests. Two deliberately constructed callbacks show how a local setting can be lost.

**Check the caller too.** In a [released Python package](release_calls/README.md), restoring one lookup default passed all 54 direct checks and changed 18/54 calls to a neighboring merge function. The [comparison of 234 source archives](release_defaults/README.md) shows why the pilot editor cannot cover arbitrary changes to defaults.

[Pick two tests](demo/clients.html) to identify a conversion rule. Then change the client. Two [deliberately fitted rules](optin/CONTROL-RESULTS.md) passed all selected tests and all calls for the migrating client while breaking 150 of 561 legacy calls. In [model submissions](extra_checks/READERS.md), an edit can retain the old behavior and still damage an example in the documentation.

### What is the cost of opening the wrong file?

With the complete [correct module](module_scope/RESULTS.md) open, both models preserved 12/12 correct installations and repaired 0/12 faulty ones. In a [post hoc control](open_control/README.md) we derived one additional example from an explicit requirement to preserve letter case. That let a literal editor repair 8/12. Using either model's recorded path choices reduced that to 4/12. With the original editors no such cost could be seen.

### Can these editors ever repair a file?

On [14 JavaScript adapters](js_transfer/RESULTS.md), Qwen3 repaired 13 of 28 explicitly requested changes and Granite repaired six. Stating request probabilities helped select ready implementations but did not improve editing on any of the seven packages. A [matched analysis](coupled_modes/README.md) shows what comparing the same contexts can establish. The [import experiment](js_import/README.md) tests why a program can start running and still miss both contracts.

[When should the service apply a proposed file?](visible_gate/README.md) Holding proposals fixed, a controller that used the active log raised expected success from 56 to 75.2 of 112 Qwen3 assignments compared with following the displayed result. Simply checking for an exception sufficed on the original proposals. In a deliberately constructed control, all 28 public matches failed on hidden inputs.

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
| Try another model | [Choice adapter](lab/README.md), [Python edits](lab_edit/README.md), [JavaScript edits](lab_js/README.md) and [forecasts and questions](lab_more/README.md) | Start with the scripted responder. Use only the current message and settings. [Shared histories](carryover/README.md) reveal alternate files. |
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
| How far do the cases travel? | [Python releases](upstream/README.md), [locating and editing complete modules](module_scope/RESULTS.md), [four migration pairs](migrations/PROTOCOL.md), [independent migration examples](compat_checks/README.md), [JavaScript edits](js_transfer/README.md), [Go and Java adapters](cases/go_java/README.md) |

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

The paper and both review editions are research drafts. Public source history can identify the authors of the byline-free copy. Human validation, rights review, authorship declarations and external registration require separate decisions.
