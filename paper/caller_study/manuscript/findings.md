## Results

### Following a ticket and inferring a request

All 15,384 Linux requests returned a usable choice. Each model answered 600 release prompts, 600 repeat prompts, 960 standard-library prompts and 2,968 file selection or diagnostic prompts. Only SmolLM2 satisfied all three criteria for the release comparison. The prediction required at least two of the three profiles and was therefore not met. The individual criteria are shown in Table 1.

**Table 1. Direct choices, inferred choices and repeated letters at 60 Python installations.**

{{release}}

Each profile has 600 prompts. Retain and change give correct answers out of 120 each. Inferred gives correct answers out of 240 evidence prompts. Repeated gives pairs with the same valid letter at opposite rates out of 120. The other 120 prompts hide the card distribution. The two earlier profiles are historical comparisons.

SmolLM2 answered all 240 explicit tickets correctly. Yet on the 240 evidence prompts and 120 masked prompts it always chose A. It therefore repeated the same answer on all 120 rate reversals, on which the correct answer changed. Granite also always chose A when the ticket was absent. Qwen2.5-Coder always chose B. All three answered precisely 120 of 240 evidence prompts correctly. Granite and Qwen2.5-Coder correctly followed only 134 and 133 tickets, respectively, and both fell short of 90 on each of the two order margins. Fig 2 compares direct and inferred choices on equal denominators.

**Fig 2. Correct choices under explicit orders and noisy observations.** Each symbol gives the fraction of 240 prompts answered correctly. Counts appear on the right. The explicit ticket can be copied directly. In the evidence condition the requested setting must be inferred from the displayed binding and the reliability of the example. Using the same letter on every prompt gives 50% in either condition by design.

Choosing one letter regardless of the question has different consequences from choosing one physical setting. Each time we exchanged the letters, all three new profiles changed the physical setting they selected on the evidence prompts. None selected the correct setting under both reliability rules even once within a fixed mapping. The earlier Qwen3 profile showed a mixture of behaviors. At 28 of 60 installations it consistently chose the displayed setting across both rates and mappings. At another 20 it consistently chose B. Its 119 correct inferences therefore concealed a different pattern from the 120 recorded for each new profile.

The advantage of explicit orders over inference was 50.0 percentage points for SmolLM2, 5.8 for Granite and 5.4 for Qwen2.5-Coder. Equal weighting of repository namespaces gave 50.0, 6.3 and 5.6 points. On deleting one namespace at a time, the differences ranged from 5.1 to 6.4 points for Granite and 4.7 to 5.6 for Qwen2.5-Coder. Across the 10,000 namespace resamples, the corresponding central 95% ranges were 2.2 to 10.3 and 2.1 to 9.3 points. The SmolLM2 difference was 50.0 points at every installation.

In the incomplete Mac run, SmolLM2 got 51 of 51 explicit tickets and 26 of 50 evidence questions right. The other 26 questions had masked decks. All 127 letters matched the Linux replies to the same prompts. This comparison covers one model and the earliest part of its schedule.

{{execution}}

{{binding}}

Each new model produced 39.3% mismatch on this seven-installation panel. A constant letter selected each physical setting once across the two mappings, so its loss was the average of always retaining and always switching. The rule that used the binding and calibration data gave 10.0% here. It had a different signal and a different set of directions from the seven-package analysis in Table 2.

### Repeating identical prompts

On the 120 repeated prompts, each model gave the same greedy letter on all three passes for at least 119 prompts. Even with sampling, agreement remained high. Every profile scored exactly 24 of 48 on the inference items on every pass. High agreement thus coexisted with 50% inference accuracy. We compared the three greedy passes with three passes using different sampling seeds (Table 4).

**Table 4. Reproducibility of the letter and accuracy on the 12-installation subset.**

{{stability}}

The column “All three” gives the number of prompts with three identical usable replies out of 120. “Pairs” gives matching replies out of 360 pairwise comparisons across the three passes. Orders and inferred give the minimum and maximum numbers correct over the three passes, each out of 48. The 24 masked prompts count only toward agreement.

### Providing probabilities for standard-library choices

The two settings gave different results on 53 of 96 new inputs across 24 standard-library operations. Always selecting the first setting gave 27.6% expected mismatch. Selecting the more probable setting gave 5.5%, and selecting its opposite gave 49.7%. On the 53 distinguishable inputs alone these rates were 50%, 10% and 90%. The remaining 43 inputs could not reveal a wrong choice. We compared the original evidence with a version that supplied the probabilities of both answers (Table 5).

**Table 5. Decisions on 24 standard-library operations with and without the answer probabilities.**

{{transfer}}

“Orders” gives correct choices out of 192. Raw and assisted give correct choices out of 384 each. The last two columns give expected mismatch percentages over four held inputs per operation. Assistance supplies the posterior probability of each letter. The raw prompt supplies the prior instead.

No model met the required 72 correct controls out of 96 for each setting. For the first and second setting, respectively, the counts were 48 and 48 for SmolLM2, 49 and 52 for Granite and 50 and 49 for Qwen2.5-Coder. The first half of the panel also yielded no qualifying profile. These data cannot establish whether supplying probabilities helps a model that can reliably follow the direct control in this task.

Across all 384 matched pairs, SmolLM2 always chose A and Qwen2.5-Coder always chose B. For Granite, stating the posterior changed 23 wrong answers to correct ones and 26 correct answers to wrong ones. Expected mismatch fell for two operations, rose for four and stayed the same for 18. The aggregate increase was 0.42 percentage points. The central 95% of the resampled changes ranged from a decrease of 0.21 points to an increase of 1.15 points.

### Translating a choice into a file

None of the profiles met the minimum of 84 correct orders in each of the four control conditions. Among the 64 blocks in which the two reliability rules favored opposite files, no profile made four correct choices within a block under either presentation. The controls therefore precluded an inference about a uniform table advantage. Table 6 distinguishes cases solved under both presentations, one presentation or neither.

**Table 6. Four correct decisions under two deployments and two rates for each presentation.**

{{routing}}

The minimum control is the smallest of four counts out of 112 explicit orders, split by file and presentation. The remaining columns partition the same 64 matched blocks. Each block contributes four decisions with code and four with a table. Complete success requires all four decisions under that presentation to minimize expected calibration loss.

Ties can obscure this difficulty. In each presentation, 288 of 672 evidence trials awarded credit for either file. On the 384 trials with a unique best answer, the models made between 189 and 194 correct choices. On the fresh program inputs, expected mismatch ranged from 38.6% to 39.7% across the six model and presentation combinations. For comparison, the calibration rule with both probes weighted equally gave 18.9%.

In a diagnostic condition the model could pay a fee to learn the true request. Each fee appeared on 252 prompts. Granite asked every time and SmolLM2 never asked. Qwen2.5-Coder asked 190, 197 and 194 times at fees of 0.025, 0.2 and 0.6 mismatch units per input, respectively. Asking was uniquely optimal on 120, 56 and zero prompts at those fees. At the highest fee, Granite incurred 0.725 units per input including the fee. These counts describe the three configurations under the observed control failures.

## Discussion

The earlier separation between ticket following and inference recurred under one new configuration. Its pattern admits a simple description. Copy the requested letter when it is present and otherwise answer A. That rule reproduces all 600 SmolLM2 responses on the release panel, including masked items. It also explains why the perfect ticket score offers little reassurance for deployment. When a different prompt expressed an order through a desired output or a file mapping, the same model failed the direct controls.

The consequence of a wrong choice depended on two further conditions. The input had to distinguish the files, and the available files had to span the relevant reference behaviors. The example-based rule made 256 fewer errors than the fixed rule in the 2,240 equally weighted cases. Of its remaining 344 errors, 280 reflected an unattainable reference output. Even an ideal inference procedure would need a wider menu of edits to address those cases.

{{interpretation}}

## Conclusion

A model can copy every explicit ticket yet return a constant letter when asked to interpret evidence. Only one of three new profiles met the prespecified joint criterion. In the program measurements, using reliability helped in three packages, and the estimated benefit depended strongly on the inputs. Evaluations of default changes should include direct controls, show which inputs distinguish the options and report when no available edit can reproduce the requested result.

## Data and code availability

S1 File contains the ordered assignments or their generators, raw response records, execution results, source identifiers and analysis programs. It includes an offline procedure to reproduce all numerical summaries. The catalogue identifies model artifacts and upstream source distributions by location, version and digest. The original project is available at the cited revision [10].

## Funding

The project received no external funding. The Linux experiment used the standard free computing allocation on Kaggle.

## Author contributions and competing interests

Author review copy. The byline, contributions and competing interest declarations await confirmation by the contributors.
