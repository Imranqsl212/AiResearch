# Ten questions for the discussion

[Study](../text/article.md) · [Full supplement](../supplement/guide.md) · [Three-minute talk](talk.md)

## 1. Could someone pass without reading a single line of code?

Yes. In a direct prompt a reader can match the requested choice to the menu. For inference a reader can count how often the runner takes the requested setting, then select either the displayed binding or the other one. The result measures a particular choice under controlled information. It does not show that a model understands an implementation. The [separate caller experiment](../holdout/README.md) asks what the decision would change in software.

## 2. Did changing the displayed value make the model switch?

Within each opposing pair the displayed value, installed release and labeling stay fixed. The description of how the runner selects a setting changes. In the [MessagePack records](../results/matched.csv), case R027 with A denoting the old value always displays False. The optimal answer moves from A to B. Qwen3 chose B twice. Relabeling is a second, distinct manipulation.

## 3. Does the all-four criterion manufacture a zero?

It makes success harder and explains why one should examine the components. Six completely correct inference pairs could cover zero to three complete installations, depending on where they occur. Even for the single matched decision where B is on display and A is optimal, Qwen3 chose A on 50/60 direct requests and 0/60 inference prompts. That cell was identified after collection. The [whole matrix](../results/matched.json) includes the other three cells. The model still made 119/240 individual optimal inferences.

## 4. Is this just a bias toward the letter B?

A constant B rule makes no correct reversals. It exactly describes the recorded letter choices of Ministral 3 3B. Qwen3 makes 6 correct and 7 incorrect reversals in the inference pairs. Its 109 correct reversals in direct pairs rule out one constant answer across tasks. Several simple rules can still agree on many observed cases. The data do not identify an internal mechanism. See the [menu comparisons](../analysis/menus.md).

## 5. Could a decoder undo the failure?

Give it both the common context and a reply. If the same string occurs twice when the required answer changes, every fixed map of those inputs returns the same decision. For Qwen3, 107 repeats block at least one correct answer apiece. Even a fitted map chosen separately at each site and labeling could recover only 1 complete installation out of 60. A [joint map of replies under two labelings](../analysis/two_replies.md) could reach 12/60. Seeing the sampling law directly would change the problem.

## 6. Were the model, response format and collection time confounded?

The archive cannot isolate the effect of any one of them. Letter and literal prompts differ in wording and response constraints. The collection order and coverage also differ. We compare opposite requests within a series and preserve failed controls. Only Qwen3 4B with letters passed both direct margins in the complete primary series. Removing it leaves no qualified example. The [model record](../reference/MODELS.md) and [collection boundary](../../astra_next/binding/README.md#collection-boundary) include incomplete profiles.

## 7. How many independent examples support the result?

There are 60 selected installations and 54 repository namespaces. The two labelings of a program share code, and a four-prompt site score is a single observation. The [sensitivity analysis](../analysis/paired.md) groups sites by namespace and reports different weighting rules. In the migration panel 336 executions cover seven packages, with only three contributing to the gain. The 2,240 weighted cases describe a finite calculation. They do not represent 2,240 independently sampled clients.

## 8. What is wrong with using an upstream test as the judge?

A test may check a different property. In MessagePack the original test compares two ways of packing integers with an explicit flag. Both settings can satisfy it. For a byte string, comparing one implicit default with an independently fixed reference can expose the change. Letting both operands inherit the modified default conceals it. The [72 operands](../witness/README.md) use adapted calls in the Python implementation. The study makes no claim of a defect in the upstream test.

## 9. Would a safe policy of keeping the current file do just as well?

In the migration study the baseline already chooses a file after calibration. On 42 of the 56 comparisons its expected loss equals that of the rule with the extra observation. On the other 14, correctly interpreting the sampling rule cuts expected mismatch from 50% to 10%. Reversing the interpretation raises it to 90%. The [sensitivity calculation](../analysis/reliability.md) shows how skewed client demand can also turn the original gain into harm. Actual deployment frequencies remain unknown.

## 10. What evidence would change the recommendation?

Give multiple families the actual caller observation and a matched abstract alternative. Require each interface to pass keep and switch controls before judging inference. Grade the selected files on new inputs, allow a separately priced clarification and report results by package. The [proposed pilot](../future/PROTOCOL.md) has no responses and too few informative projects for confirmation. A stronger claim would need independently selected projects, fresh inputs and blind checks of what the requests mean. Choosing between supplied files leaves unconstrained edits open.
