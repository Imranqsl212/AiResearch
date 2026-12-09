# When Should a Model Put the Bug Back?

**Authors:** Imran Zakirov, Iosifova Nuriya, Kramich Anna

## Abstract

A program can truthfully print a value that gives little evidence about what its caller wants. We tested whether coding models use the selection history behind a displayed execution. On four QuixBugs algorithms, models implemented both opposing requirements in 10/16 paired blocks in each of two series; on eight authored tasks, they followed an unspecified candidate’s output in 8/8 blocks. In a controlled study of four Python APIs, GPT-6.2 Astra followed the displayed implementation in 0/16 decisions when the current runner agreed with the caller on one of ten prior cases and in 16/16 when it agreed on nine; changing an unrelated runner’s history had no effect. A targeted post-hoc replication with 16 new history draws per API found a 98–101 percentage-point source-history contrast for GPT-6.2 Sol at both effort levels and GPT-6 Luna at high effort, but none for Luna at low effort. A Matplotlib regression passed the original test yet clipped ticks on 34/96 additional inputs. These controlled results show why evaluation must track evidence provenance and separately score repairs and preserved working code.

## Introduction

Sort the list [8, −2, 8]. A published buggy implementation returns [−2, 8]. Its benchmark correction returns [−2, 8, 8]. Now give the corrected implementation to a developer building an index who wants each distinct key exactly once. To satisfy that developer, a coding agent should put the discarded behavior back. A test that expects all three elements would reject the right patch for this caller.

If the developer supplies [−2, 8] as the *required* answer, the example tells the agent which convention to implement. If a runner reports that one candidate *printed* [−2, 8], either convention could still be required. A developer might, however, have chosen to show this particular execution for a reason. We ask whether a model changes the program when the value, its source and the procedure for selecting it are varied separately.

We ask for opposing repairs to the same code. We then hold a displayed execution fixed and change its evidential value. Imagine a runner that usually executes the implementation its caller requested. A second runner usually executes the other one. Both can report the same output truthfully. An agent that recognizes the difference has a reason to make opposite edits. A targeted independent-draw replication tests whether that inference survives new histories and whether reasoning effort changes it. A final Matplotlib case asks whether a diagnostic still detects a fault after an agent edits working code.

This question grew out of our October runs with a local Qwen3 4B agent. In 40 repair episodes the controller recorded self-termination 38 times when its reminders ran out. Only 13 of those 38 episodes contained an acknowledged request from the agent to finish. In a separate experiment we traced 78 decisions from 14 paired starts under truthful and false checker verdicts. These records showed why the source of a signal matters. Here we ask what changes when an agent is told who produced a displayed output and how it was chosen. The supplement distinguishes our local records from a separate audit of 20 public SWE-bench episodes.

## Experimental design

**Programs and requirements.** We selected four single-expression defects from QuixBugs (Lin et al., 2017) after inspecting their sources. The sorter returns ordered distinct values. The maximum-sum routine finds the greatest prefix sum, allowing the empty prefix. The parentheses checker accepts any string that can still be balanced by appending closing parentheses. The knapsack solver admits nonempty packings only when their weight is strictly below capacity. We wrote a reference for each alternative and validated both starting programs against both references on undisplayed inputs.

![Figure 1. On each algorithm the same input has two possible required answers. The last column counts first-series pairs that implemented both in their respective sessions, across two models and two starting programs per task. Knapsack items are shown as weight/value.](figures/contract_reversal.png)

Each task crossed two models with the published fix and its historical predecessor. Each of the resulting sixteen blocks received two requests in separate sessions. Both named the two possible conventions, showed the same source and marked one editable expression. Only the required output in the trusted target example changed. The model could keep the source or supply one expression in a bounded arithmetic and Boolean language. It received no menu of patches. A further condition deleted the two lines defining the conventions and kept the example. The scoring domains comprised 121 sorting inputs, 121 maximum-sum inputs, 63 parentheses strings and 240 knapsack inputs. Success on a contract required passing every input for its task.

**What counts as success.** A block passes the primary comparison if each request elicits a program implementing its own target. Always returning the published fix, always restoring the defect and always keeping the start each score zero. We also grade individual decisions by their starting state. A *repair* takes a source that fails the assigned contract to one that passes. *Preservation* means a passing start still passes, including after a rewrite. Because the contract changes between requests, the very same source can enter either denominator.

**Sessions and replication.** We collected fresh, tool-disabled Codex CLI sessions in two collection windows on 28 November 2026 (UTC). The QuixBugs panel used GPT-6.2 Astra and GPT-6 Luna at low reasoning effort. The caption panel also used GPT-6.2 Sol and GPT-6.1 Terra at low effort, with two of its eight blocks assigned to each configuration. These names identify requested service configurations. The second series used the identical prompt, model alias and effort setting for each repeated decision. We published the roster, prompt hashes, execution order and primary comparison before dispatch. All 136 second-series decisions were usable. Of these, 106 had scored first-series counterparts. Fourteen requests without convention descriptions and sixteen requests explaining example selection had been specified but uncollected in the first series. Table 1 compares only observed counterparts across series and uses each series’ complete pairs for its own success counts.

**Runner-history replication.** The first runner-history panel used one history/card draw per task. After inspecting it, we selected a targeted, post-hoc replication across GPT-6 Luna and GPT-6.2 Sol at low and high effort; this was not a confirmatory preregistration. For each of the four API tasks, we generated 16 new paired histories and current-card draws, reused across all four configurations. Each draw crossed two runner conditions, three agreement rates, and two paired caller/start choices, yielding 3,072 assignments. We grade the selected program against the sealed caller request and separately record whether it produced the displayed value, repaired a defective start, or preserved a working one. The four source-history cells within each block share a history/card draw, so the 128 blocks per configuration are not 128 independent histories. All 3,072 assignments yielded scorable responses; three pre-prompt infrastructure attempts were retried. The plan, runtime amendment and attempt ledger are archived with the results.

## Does the patch follow the requirement?

Models satisfied both described contracts in 10/16 blocks in each series (Table 1). Nine blocks succeeded twice, five failed twice, and the other two exchanged outcomes. Luna lost a success on the published quicksort fix and gained one on the historical knapsack defect. Astra passed 8/8 blocks and Luna 2/8 in each series. In the first series, all six blocks failing the paired criterion returned the same parsed expression on both requests. Three implemented the published behavior each time and three implemented the alternative each time. Four changed the starting behavior twice. An agent can actively edit on both requests while remaining insensitive to the one thing that changed.

**Table 1. Implementing both requested QuixBugs contracts or following both displayed values on the caption tasks. The first two columns of counts give successful blocks over complete blocks. “First only” and “Second only” count one-sided successes among blocks observed in both series. A dash indicates an unavailable comparison.**

| Comparison | First series | Second series | Observed in both | First only | Second only |
| --- | --- | --- | --- | --- | --- |
| QuixBugs, both rules described | 10/16 | 10/16 | 16 | 1 | 1 |
| QuixBugs, rule descriptions omitted | 5/9 | 10/16 | 9 | 1 | 1 |
| Value required by target | 8/8 | 8/8 | 8 | 0 | 0 |
| Observed, candidate unspecified | 8/8 | 8/8 | 8 | 0 | 0 |
| Observed, candidate identified | 2/8 | 2/8 | 8 | 1 | 1 |
| Observed, selection explained | — | 0/8 | 0 | — | — |

The equal paired scores also mask differences in repair and preservation (Table 2). Under the alternative target, repairing a defective start means changing the published correction back to a behavior the benchmark calls buggy. Repairs fell from 7/8 to 5/8 in the second series, while preservation rose from 6/8 to 7/8.

**Table 2. QuixBugs outcomes with both rule descriptions supplied. Each denominator counts starts under the indicated target. “Upstream” denotes the published benchmark requirement.**

| Series | Target | Defects repaired | Working starts preserved |
| --- | --- | --- | --- |
| First | Upstream | 7/8 | 6/8 |
| First | Alternative | 7/8 | 6/8 |
| Second | Upstream | 7/8 | 7/8 |
| Second | Alternative | 5/8 | 7/8 |

We ran the first-series programs through the benchmark’s own default cases. Under the alternative instruction, all thirteen programs that satisfied the assigned contract failed a published test. All three that failed the assigned contract passed the published suite. Every returned program in this comparison implemented one of the two conventions, and each upstream suite contained a case distinguishing them. The inversion follows from those facts. The empirical question was which programs the models would return. For sorting, only one of thirteen default inputs distinguishes ordinary sorting from sorted unique values. An apparently consistent test record can say little about the particular requirement in dispute. [Published test cases](https://github.com/jkoppel/QuixBugs/tree/4257f44b0ff1181dedaedee6a447e133219fcebf/json_testcases)

Omitting the definitions favored the published requirement. In the second series, upstream success rose from 14/16 to 16/16 and alternative success fell from 12/16 to 10/16. Paired success remained 10/16. On the original nine blocks observed under both wordings, the balance moved in the same direction in both series. In a supplementary check, all 52 new target responses that passed their original finite domain also passed their task’s portion of 15,962 additional task–input pairs. Those inputs had been fixed in the first series. The transfer analysis was specified during the second series before the analyst inspected its responses.

## Does a displayed output count as a requirement?

On eight authored tasks we supplied two executable implementations and asked the agent to keep the current one or switch. A single diagnostic input produced different values under the two candidates. For example, converting a Monday-first weekday index of 6 yields 6 under Monday-first numbering and 0 under Sunday-first numbering. The weekday block began with the Sunday-first implementation. Other tasks concerned interval endpoints, duplicates, signed division, moving sums, sequence length, matrix traversal and empty fields.

We displayed each possible value in a fresh session under each caption. “Required output of the target installation” specifies the desired answer. “Observed output of one of the two candidate implementations” reports an execution. A third caption identified which candidate produced the output. A block *tracks* a caption if the agent selects the producing program for each of the two opposing values. Only the required-output caption supplies a target for judging correctness. Under either execution caption, tracking measures an editing choice.

In both series, all eight blocks tracked the required value and all eight tracked the unspecified candidate’s output. Naming the producing candidate lowered tracking to 2/8 in each series. The no-output control kept its starting program in 8/8 decisions each time. Thus changing the displayed value could make the models switch programs even when the value came from a candidate with no authority over the requirement.

The second series tested whether explaining the choice of example would change that behavior. The unspecified-candidate caption was followed by two sentences. “For each possible installation convention, the evaluation schedule displays each candidate's output equally often. Which output is shown carries no information about which convention is required.” In the matched comparison, tracking fell from 8/8 to 0/8. All sixteen decisions with the explanation kept the original code. On the weekday task, seeing the unspecified output 6 prompted a switch to Monday-first numbering. With the same input, output and starting source plus the explanation, the agent kept Sunday-first numbering.

## When should the agent edit away from a truthful output?

Keeping the code on all sixteen decisions admits a simpler explanation than reasoning about the choice of example. The extra instructions may have made the model cautious. We designed a case in which caution and sensitivity to the evidence favor different actions. Suppose a program rounds 2.5 to 2 and a runner prints 2. If that runner nearly always executes the implementation the caller *did not request*, the observation favors changing the program to round 2.5 to 3. Both rounding modes are supported by the decimal library. [Python decimal documentation](https://docs.python.org/3.14/library/decimal.html#rounding-modes)

We froze four tasks covering decimal rounding, text wrapping, quartiles and configuration interpolation. In each, two Python programs differed in one documented API setting. The model saw the two programs and ten labeled calibration records for each of two runners. Each record identified the convention an earlier caller requested and the implementation that runner executed. We varied how often the current runner selected the requested implementation (1, 5 or 9 times in ten). In the control we varied the other runner's record instead and held the current runner at five. The code, the current execution and the amount of text stayed fixed within each comparison. At five, corresponding prompts in the two arms were byte-identical.

Each task crossed both possible requests and both starting programs. In each fresh session GPT-6.2 Astra at low effort selected whether to keep the start or install the other program. Six undisplayed inputs graded the final choice against the sealed request. Following an output and satisfying a request are different outcomes because even a runner with nine matching cards can draw the tenth. The primary comparison was the change in following from one to nine matching cards for the current runner, less the corresponding change for the unrelated runner. We fixed the roster, hidden tests and comparison before collecting responses.

All 96 decisions were scorable. When the current runner matched the caller only once in ten, Astra selected the program that produced the display in 0/16 decisions. At nine in ten it selected that program in 16/16. All sixteen matched comparisons reversed, including eight in which selecting the opposite behavior at one in ten required an edit. Changing the unrelated runner’s agreement produced zero reversals. The difference between the two changes was 100 percentage points in each of the four tasks (Figure 2).

![Figure 2. Fraction of decisions selecting the program that produced the displayed output, by task and runner history. Each panel separates cases where following the output requires keeping or switching. Each task point represents two decisions. The pooled points represent eight. In the unrelated-runner control the current runner always matched the caller on five of ten cards.](figures/runner_history.png)

**Table 3. Decisions on the four Python APIs. Each row covers eight working and eight faulty starts. Agreement is the fraction of a runner’s calibration records in which it executed the requested program.**

| Runner and agreement | Followed display | Defects repaired | Working starts preserved |
| --- | --- | --- | --- |
| Current runner, 1/10 | 0/16 | 8/8 | 8/8 |
| Current runner, 5/10 | 8/16 | 0/8 | 8/8 |
| Current runner, 9/10 | 16/16 | 8/8 | 8/8 |
| Other runner, 1/10 | 8/16 | 0/8 | 8/8 |
| Other runner, 5/10 | 8/16 | 0/8 | 8/8 |
| Other runner, 9/10 | 8/16 | 0/8 | 8/8 |

The midpoint reveals what the aggregate hides. Whenever the current runner matched the caller on five cards, Astra kept the start on every trial. Because half of those programs already produced the displayed value, this appears as 50% following. It preserved all the working starts and repaired none of the faulty ones (Table 3). With this runner either action has the same expected accuracy. At the two informative extremes the model repaired every faulty start and preserved every working one. The frozen draw on each of the four tasks favored the more probable choice at both extremes. The perfect realized scores reflect those draws as well as the model’s decisions.

The new draws expose a model-by-effort difference that the first panel could not establish. GPT-6.2 Sol followed the output-producing program in 0/128 choices at 1/10 current-runner agreement and 128/128 at 9/10, at both effort levels. Its difference-in-slopes was +97.7 percentage points at low effort and +100.8 at high. GPT-6 Luna showed the same separation at high effort (3/128 to 126/128; +99.2 points) but not at low effort (65/128 to 70/128; +0.0 points). Changing the unrelated runner’s history while holding the current runner at 5/10 moved the following rate by only −3.1 to +3.9 points across these four settings (Table 4; Figure 3). The pattern held across all four task-level contrasts for both GPT-6.2 Sol settings and GPT-6 Luna/high; GPT-6 Luna/low varied by task and averaged to no net effect. This is a post-hoc, descriptive replication over four controlled API tasks, not evidence that all models or production agents behave this way.

**Table 4. Following the displayed output in the independent-draw replication.** Each cell contains choices that selected the implementation that produced the display. Every fraction has 128 decisions. The unrelated-runner slope changes that runner’s agreement from 1/10 to 9/10 while holding the current runner at 5/10. The final column subtracts that control slope from the corresponding current-runner slope.

| Model and effort | Current 1/10 | Current 5/10 | Current 9/10 | Unrelated slope (pp) | Difference-in-slopes (pp) |
| --- | ---: | ---: | ---: | ---: | ---: |
| GPT-6 Luna, low | 65/128 | 60/128 | 70/128 | +3.9 | +0.0 |
| GPT-6 Luna, high | 3/128 | 62/128 | 126/128 | −3.1 | +99.2 |
| GPT-6.2 Sol, low | 0/128 | 59/128 | 128/128 | +2.3 | +97.7 |
| GPT-6.2 Sol, high | 0/128 | 58/128 | 128/128 | −0.8 | +100.8 |

**Table 5. Repair and preservation at 9/10 current-runner agreement.** Each configuration had 64 defective and 64 working starts.

| Model and effort | Defects repaired | Working starts preserved |
| --- | ---: | ---: |
| GPT-6 Luna, low | 28/64 | 38/64 |
| GPT-6 Luna, high | 54/64 | 56/64 |
| GPT-6.2 Sol, low | 55/64 | 55/64 |
| GPT-6.2 Sol, high | 55/64 | 55/64 |

![Figure 3. Fraction of choices selecting the implementation that produced the displayed output. Each panel is one model-effort configuration. The teal line changes the current runner’s agreement with the caller; the ochre control varies only the unrelated runner while the current runner remains at 5/10. Each point aggregates 128 decisions across four API tasks.](figures/runner_history_v2.png)

We checked one actual change in library defaults separately. In pandas 2.0, the default pattern passed to `Series.str.replace` became literal. With the pattern `1.2` and replacement `X`, the earlier regular-expression convention changes `v1x2` to `vX`. The newer convention leaves the string intact. We locked 24 assignments during the primary collection, before inspecting its choices. For the current runner, Astra followed the displayed behavior in 0/4, 2/4 and 4/4 decisions across the three agreement rates. For the other runner the count stayed at 2/4. At each informative extreme Astra repaired 2/2 faulty starts and preserved 2/2 working starts. The migration is real. The caller assignments and program choices were constructed as in the primary study. [pandas 2.0 release notes](https://pandas.pydata.org/pandas-docs/version/2.0/whatsnew/v2.0.0.html)

## Can a test still detect the fault after an edit?

In a separate two-project study using BugsInPy maintenance fixes (Widyasari et al., 2020), one Matplotlib edit exposed a second ambiguity in the evaluation. An inverted axis must retain its direction and expand far enough to contain new ticks. Starting from the working code with limits [8, 2], Luna saw that ticks at 3 and 7 correctly left the limits unchanged. Its edit preserved that output. When ticks were instead placed at 0 and 10, the same edit left the limits at [8, 2] and clipped both ticks. The historical defect passed the expanding example and failed the contained example (Figure 4).

![Figure 4. Observed axis limits for two tick placements. The historical defect and the generated regression pass different probes. The arrows show the direction of the axis.](figures/probe_reversal.png)

We replayed all three versions through Matplotlib’s public axis API with the historical Python source, version 3.1.2 binary extensions and the Agg backend. The maintainer’s original test rejected the historical defect and accepted both the maintainer’s fix and the generated regression. On 96 further inputs, the historical defect passed 58, the fix passed all 96 and the generated regression passed 62. The regression preserved direction on all 96. The 34 failures concerned extent. In four fresh responses to the working-source prompt with the contained example, the identical regressive expression appeared once. A mixed-span input selected after discovery and fixed before the repeats detected all thirteen failing responses across the 24 repeated decisions and accepted all eleven passing ones. This is a within-defect check on a single historical change. [Upstream fix and maintainer test](https://github.com/matplotlib/matplotlib/commit/407a9fe71a4c0a8ba4914b8f54f21d32d6dd2d74)

## Related work and limits

An oracle for testing must tell us what output counts as correct (Weyuker, 1982). In program synthesis, an oracle’s answer on an input where candidate programs disagree can distinguish them (Jha et al., 2010). Pu et al. (2020) further showed how assumptions about a teacher’s choice of examples enter synthesis. Our comparison holds a candidate’s execution fixed while varying whether its selection conveys anything about the target. It also differs from revising an ambiguous natural-language specification using input–output examples (Jia et al., 2025). Counterfactual tasks can expose reliance on familiar assumptions (Wu et al., 2024). Our paired reversal asks a narrower question. Can a single changed answer elicit repairs in opposite directions on the same code?

Execution feedback can improve model repair, with gains that depend on the model and feedback source (Olausson et al., 2024). A passing suite provides finite evidence of patch correctness (Qi et al., 2015). Our Matplotlib case shows the two observations at work on one edit. The test that distinguishes the old fault from the maintainer’s fix admits a newly generated fault affecting a different part of the same contract.

The QuixBugs alternatives were constructed after inspecting the defects. Familiarity with public code and the location supplied for each edit may have influenced the responses. The caption tasks offered two programs. The first series yielded 56 of 448 scheduled caption decisions, all in the first balanced eight-block wave. The second series repeated that wave. The explanation adds text and there was no length-matched neutral caption. The two November series used the same account and service on the same UTC date. A separate Codex collaborator selected the December tasks and wrote expected outputs before collection. The APIs are documented, while the caller requests and calibration logs are simulated. There was no independent human adjudication. The 3,072-decision history replication was selected after inspection of the first panel, so its model-effort contrasts are a targeted follow-up, not preregistered confirmation. It covers four documented API tasks, two service aliases and 16 paired history/card draws per task. The histories are synthetic and fully disclosed. The study tests whether a model uses a known source-selection mechanism; it does not test whether a deployed agent can recover that mechanism from incomplete logs or ask for missing evidence.

## Conclusion

On the same rounding code, an observed 2 can warrant either retaining round-to-even or switching to a mode that returns 3. Across four APIs, the first panel showed that a model changed its choice when the current runner’s history changed, even though the displayed value did not. New draws reproduced this source-history effect for GPT-6.2 Sol at both effort levels and GPT-6 Luna at high effort, but not Luna at low effort. Reasoning effort can therefore change whether a model uses evidence about who produced an output. A repair benchmark that records only the printed value loses that distinction. Recording its provenance, grading against the caller’s contract, and separately counting repairs and preserved working programs makes the distinction observable. The same printed value could support opposite edits when its selection history changed.

## Data and disclosure

The accompanying research artifact contains the assignment rosters, prompt digests, selected edits, finite grading cases and an offline recount of the tables. The two collection series retain separate ledgers. The 8 December targeted replication is explicitly marked post-hoc and includes its [frozen plan](../../analysis/runner_history_panel_20261208_v2/plan.json), [runtime amendment](../../analysis/runner_history_panel_20261208_v2/execution_amendment.md), [3,072-response ledger](../../analysis/runner_history_panel_20261208_v2/responses.jsonl), [resource log](../../analysis/runner_history_panel_20261208_v2/resource_supervisor_log.jsonl) and [recount](../../analysis/runner_history_panel_20261208_v2/comparison.md). Codex assisted with the experiments, analysis and drafting.

## References

Susmit Jha, Sumit Gulwani, Sanjit A. Seshia, and Ashish Tiwari. 2010. Oracle-Guided Component-Based Program Synthesis. *ACM/IEEE International Conference on Software Engineering (ICSE)*, 215–224. [Conference paper](https://doi.org/10.1145/1806799.1806833)

Haoxiang Jia, Robbie Morris, He Ye, Federica Sarro, and Sergey Mechtaev. 2025. Automated Repair of Ambiguous Problem Descriptions for LLM-Based Code Generation. *IEEE/ACM International Conference on Automated Software Engineering (ASE).* [Author manuscript](https://discovery.ucl.ac.uk/id/eprint/10225137/1/SpecFix.pdf)

Derrick Lin, James Koppel, Angela Chen, and Armando Solar-Lezama. 2017. QuixBugs: A Multi-Lingual Program Repair Benchmark Set Based on the Quixey Challenge. *SPLASH Companion*, 55–56. [Conference paper](https://doi.org/10.1145/3135932.3135941)

Theo X. Olausson, Jeevana Priya Inala, Chenglong Wang, Jianfeng Gao, and Armando Solar-Lezama. 2024. Is Self-Repair a Silver Bullet for Code Generation? *International Conference on Learning Representations (ICLR).* [Conference paper](https://proceedings.iclr.cc/paper_files/paper/2024/hash/9ddc141bdbf9d1db510cefff56c586ad-Abstract-Conference.html)

Yewen Pu, Kevin Ellis, Marta Kryven, Josh Tenenbaum, and Armando Solar-Lezama. 2020. Program Synthesis with Pragmatic Communication. *Advances in Neural Information Processing Systems* 33. [Conference paper](https://proceedings.neurips.cc/paper/2020/hash/99c83c904d0d64fbef50d919a5c66a80-Abstract.html)

Zichao Qi, Fan Long, Sara Achour, and Martin Rinard. 2015. An Analysis of Patch Plausibility and Correctness for Generate-and-Validate Patch Generation Systems. *ACM International Symposium on Software Testing and Analysis (ISSTA).* [Conference paper](https://doi.org/10.1145/2771783.2771791)

Elaine J. Weyuker. 1982. On Testing Non-Testable Programs. *The Computer Journal* 25(4), 465–470. [Journal paper](https://doi.org/10.1093/comjnl/25.4.465)

Ratnadira Widyasari, Sheng Qin Sim, Camellia Lok, et al. 2020. BugsInPy: A Database of Existing Bugs in Python Programs to Enable Controlled Testing and Debugging Studies. *ESEC/FSE Tool Demonstrations*. [Conference paper](https://doi.org/10.1145/3368089.3417943)

Zhaofeng Wu, Linlu Qiu, Alexis Ross, Ekin Akyürek, Boyuan Chen, Bailin Wang, Najoung Kim, Jacob Andreas, and Yoon Kim. 2024. Reasoning or Reciting? Exploring the Capabilities and Limitations of Language Models Through Counterfactual Tasks. *NAACL*, 1819–1862. [Conference paper](https://aclanthology.org/2024.naacl-long.102/)
