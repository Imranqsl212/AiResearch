# When should a model put the bug back?

A run can show the true result of the wrong program. Should an assistant follow it, change working code or ask the client?

In a controlled test on four programming tasks, three local model profiles chose the lower-risk program **480, 487 and 482 times out of 960**. A choice that ignores the changing history scores 480. Those similar totals can hide opposite changes on individual prompts. Replacing Qwen3's code with explicit input–output pairs improved 97 of 960 decisions and spoiled 98.

![A sorter can preserve or remove the second 8. An exchange of two log entries changes the preferred answer.](article/figures/decision.png)

[Paper](output/pdf/blind.pdf) · [Technical supplement](output/pdf/supplement.pdf) · [One page for developers](fieldguide/developer.pdf) · [Offline demonstration](demo/index.html) · [Pydantic example](demo/versions.html) · [Search the evidence](claims/index.html)

From the repository root or a clean extracted review copy with Python 3.11 or newer, run

~~~sh
python3 -B -S -m paper.astra_next.replay --quick
~~~

This checks the two interface screens and regenerates the article and supplement content in memory. It opens no network connection and launches no model. It does not replay every recorded decision.

## Choose a route

The [index of all planned collections](disposition/series.md) distinguishes a scheduled assignment from a measured response. The [producer identity study](identity/README.md) tests when a version label adds information to a displayed result.

| Goal | Where to start | What to check |
|---|---|---|
| Decide whether to trust an example | [Worked costs](fieldguide/developer.md) and [demo](demo/README.md) | Leave the sorter and display alone. Try four matches, six matches and a cheap question. |
| Recalculate a paper result | [Claim register](claims/README.md), [display index](article/index.json) and [data dictionary](DATA.md) | Each registered measurement names the unit, denominator, source records and verification command. |
| Understand the original comparison | [Historical review](../astra/REVIEW.md), [rematching](anchors/README.md), [audit from the prompts](anchor_audit/README.md) and [joint bounds](slot_audit/README.md) | Holding the request fixed can change what is printed. Holding the display fixed can change the request. |
| Reproduce the local decisions | [Panel design](PANEL.md), [results](readout/panel.md) and [independent reconstruction](recount_panel/README.md) | The headline uses one of three test views. Each profile supplied 3,680 responses including diagnostic and repeat questions. |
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
| What changes when only the source changes? | [Runner and layout crossing](crossed/PROTOCOL.md), [mandatory fictional constraints](authority/PROTOCOL.md), [historical format comparison](bridge/README.md) |
| Do probabilities help? | [Forecasts](forecast/README.md), [cost thresholds](forecast_value/README.md), [priors, losses and missing history](priors/PROTOCOL.md) |
| Does a change order work? | [Decomposition](attribution/README.md), [placement of correct deliveries](alignment/README.md), [public checks](deploy/README.md), [veto limits](policy_frontier/README.md), [project reweighting](sensitivity/README.md) |
| What does asking buy? | [Clarification](clarify/README.md), [answer verification](ticket_audit/README.md), [question value with imperfect edits](query_value/README.md) |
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
