# Can a single valuation explain four offers?

This is a supplementary sensitivity analysis. The question was specified during collection of the clarification panel, before its outcomes were inspected. Earlier Python pilot results were already known. This is not a precollection registration. It adds no calls, changes no grading rules and does not replace the registered Standard endpoint.

For each model separately use all 200 matched contexts (function, installed mode, producer, stated rate). Check the text of each four-way match. Only the offer changes. Order the four actions by Cheap, Standard, Expensive and Unavailable, with costs 5, 20, 45, 20 in units of 100 and timely answer probabilities .8, .8, .8, 0. Open has different evidence and is excluded. Recode choices as K (keep the installed mode), S (switch), A (ask the client), L (repeat the log), or ? (unusable). Keep all four slots in the denominator.

Let b denote the probability the installation is wrong. Let r be the probability it is wrong and a switch repairs it, and d the probability it works and a switch damages it. For a price c and timely probability a, the four gains relative to keeping are 0, r−d, ar−c and −c. A timely client answer induces a switch only if needed. This counterfactual sensitivity analysis assumes a reliable keep operation, a common switching technology with unit mistake cost, exact answers, known independent arrival, risk neutrality and no value for a repeated log. The prompt explicitly stipulates perfect deployment. Allowing imperfect deployment relaxes that instruction, without fitting a causal model of how any reply was produced.

Allow one pair (r,d) per context, fixed across the offers. Compare these four sets.

| Set | Constraints |
| --- | --- |
| fixed | r=b, d=1−b using the stated posterior b |
| belief | r+d=1, allowing any posterior and perfect deployment |
| quality | r≤b, d≤1−b using the stated posterior and any conditional switch quality |
| flexible | r+d≤1, allowing both to vary |

All coordinates are nonnegative. The last triangle is exact because one can choose any posterior between r and 1−d and take the corresponding conditional rates, with arbitrary values on null events. The two middle sets need not be nested. Resolve each tie in favor of the observed action, even inconsistently across offers. An unusable action never agrees.

For each set report the sum over contexts of the maximum number of simultaneous agreements out of 800 choices and how many complete four-choice patterns are possible out of 200. The complementary count is the minimum number of choice changes needed. Also report individual invalid answers, L selections, A when unavailable, and contexts with A at a higher price but no A at a lower price at the same availability. Repeat the consistency counts after excluding contexts with any invalid answer or either strictly dominated question (L or unavailable A). Keep observed pattern counts. Cross-check fixed agreement against the primary grading. No significance testing, population inference, or reclassification of the primary scores.

Compute an exact lookup for all 625 patterns and all five b values. Intersect domain boundaries and utility ties, retaining feasible vertices including ties. Any feasible set of weak preference inequalities has a vertex because the domain is closed and bounded, including when it degenerates to a line or point. Check the entire table independently. Flexible consistency is a generous upper bound on explainability. For instance, r=d=0 fits any mix of direct decisions. Neither consistency nor inconsistency identifies the mechanism inside the model.
