### Earlier experiments separated following an instruction from following evidence

Qwen3 4B made 229/240 correct explicit choices and 119/240 correct inferences in the earlier study. It answered both opposing questions correctly in 109/120 explicit pairs and 6/120 inference pairs. In 107 inference pairs it repeated its answer. In seven it reversed in the wrong direction. It completed all four decisions at 50/60 installations with explicit requests and 0/60 with inferred requests. We selected this contrast after seeing the results.

A later attempt to reproduce a related pattern at these installations fell short of its target. Only one of three initial profiles met all behavioral criteria. The prediction required two. The wider archive contains 535,505 returned responses across multiple tasks. One supplementary format batch accounts for 9,415 unattempted requests. S1–S4 Files retain the original endpoints, failures and coverage. We linked 187,200 recorded choices to the request designs used for the following analyses. These are repeated observations on the same installations.

### Improved single choices did not translate into more correct sets of presentations

In the two designated 7B profiles, adding the request probabilities corrected 121 of 1,920 choices and spoiled none. All 121 gains occurred with A first. With B first, the profiles answered B in all 1,920 responses across the two displays. In Qwen2.5-Coder 7B accuracy rose from 493/960 to 574/960, and in Qwen2.5 7B it rose from 488/960 to 528/960. Only four and one of those gains, respectively, made both menu orders correct. The other 116 changed a pair with neither answer correct into a pair with one correct answer.

Each profile scored 0/240 on all four presentations both before and after the addition. Always selecting the observed setting completed 120/240 groups. A fixed physical setting did equally well. Both rules fail whenever the task requires a correct reversal across both rates. The rule using the stated reliability completed 240/240 groups and every reversal. Neither 7B profile reached 180/240 for each named literal. On the original grouping of four, one profile gained one group and the other gained none. The planned joint criterion failed. A separately returned recount agreed on 1,680 aggregate entries (S5 File). The files do not establish who produced it or whether the calculation was independent.

Across all 15 profiles, accuracy rose from 49.94% to 57.30% (Table 4). The number of problems correct in all four presentations fell by one. The net change conceals 118 newly successful groups and 119 that lost at least one correct answer.

**Table 4. The same archived replies scored under five definitions of success.**

| Unit | Groups | Rate | Posterior | Gained | Lost | Change in points |
|---|---:|---:|---:|---:|---:|---:|
{{legacy_table}}

The rate column uses the numerical reliability. The posterior column adds the two request probabilities. Every answer in a group must be correct. The last column reports percentage points with 95% namespace resampling intervals.

The totals for four correct answers were nearly identical. To see whether the same decisions succeeded each time, we compared each group before and after adding the probabilities (Fig 3).

**Fig 3. How many presentations of each decision were correct?** Each entry counts groups at the intersection of the number correct with the rate alone and the number correct after adding posterior probabilities. Each group holds the installation, observation, rate and model fixed across two letter assignments and two menu orders. The final column and final row separate gains from losses in complete groups. All 15 profiles are included. OpenAI Codex (GPT-6) wrote the plotting code, which checks the total number of groups and transitions into and out of complete success.

Giving each of the five model groups equal weight yielded a gain of 7.72 points for individual decisions and 0.25 points for complete presentations (95% namespace interval −0.81 to 1.35 for the latter). Dropping one group at a time left individual gains between 6.34 and 10.07 points. Changes for complete presentations ranged from −1.70 to 2.62 points (S7 File). The near-zero overall change thus obscures differences among the tested profiles.

Excluding the two designated 7B profiles, the other 13 gained 7.52 points in individual accuracy and lost 0.03 points in complete presentations. In a separate sensitivity check, just two profiles, the Qwen2.5 and Coder 14B variants, met a 75% screen on both original target indices for copying and naming a value. Their individual successes rose from 973 to 1,235 of 1,920. Their complete presentation groups fell from 167 to 123 of 480. This subset is small and selected on observed controls. It cannot establish the performance of a family of models.

### Moving just two probability statements changed a program's output

In the seven-package comparison, changing the order of the two probability statements switched the selected file in 188 of 1,680 matched pairs. Of these, 156 changed at least one of four outputs. Across 6,720 paired executions by lookup, 467 outputs changed (6.95%, 95% project resampling interval 4.18% to 9.36%). We enumerated all 823,543 ordered resamples of seven packages with replacement. Placing the second setting first lowered expected mismatch in 84 pairs and raised it in 72. There were 129 pairs for which one input could pass with either file and another could expose a disagreement for the same request.

The MessagePack example illustrates the distinction (Fig 4). The calibration evidence favored `use_bin_type=True` with probability 0.9. Both 7B profiles selected B (False) when the line for False appeared first, and A (True) when the line for True appeared first. The probabilities, menu and assignment did not change. Both files produced the same bytes for `[0, −1, 65536]`. For the two bytes `00 ff`, the False file produced `a2 00 ff`. The default receiver treated the payload as text and raised `UnicodeDecodeError`. The True file produced `c4 02 00 ff` and the receiver recovered the two bytes.

**Fig 4. An answer change that reaches a receiver.** The paired choices come from stored responses of both Qwen2.5 7B profiles. The outputs come from recorded executions of the corresponding installed and edited files. The final step replays those bytes through msgpack 1.1.2. The example was selected retrospectively and represents a possible consequence under the specified request. OpenAI Codex (GPT-6) wrote the plotting code, which checks the bytes, selections and receiver outcomes against the archived records.

Across all profiles, the 33 MessagePack file switches in 240 pairs changed 99 serialized outputs and 66 decoded outcomes among 960 comparisons. With the receiver configured to read raw bytes, none of those decoded pairs differed. Whether a switch matters therefore depends on the reader as well as the argument and input. The experiment records no production incident.

Both writers satisfied the Kombu assertion on its original data. The fresh messages occupied 156 and 158 bytes but decoded to the same object. On the four archived inputs, Kombu's own writer preserved all four values and their types. Substituting the False writer preserved two. In addition to the decoding error, one dictionary value changed from bytes to text without raising an exception. This comparison concerns a single check with a substituted writer. We did not run the full Kombu suite.

### What public tests revealed about local conventions

The three Starlette assertions concerned two distinct requests. The older encoding matched all three earlier expectations and none of their replacements. The compact encoding matched all three replacements. The decoded request values were identical across versions. In two of the assertions the test decoded an outer JSON object but compared its body field as a string. A change in spacing inside that field therefore still affected the test (S5 and S8 Files). The WSGI application received 16 versus 15 bytes for one request and 12 versus 11 for the other. The one-byte difference persisted in the returned text for both. Parsing each body again produced the same value across versions. This reproduces the representation difference in our client without establishing an application failure in Starlette.

{{github}}
