# From choosing a contract to delivering a working program

Suppose the installed sorter removes duplicates. The displayed execution keeps them. The runner uses the requested program on six of ten cards. With equally likely requests, an independent installation and equal error costs, the better of two **ready programs** keeps duplicates. If an edit has only a one-half chance of implementing that behavior, keeping the installed program can be cheaper. Rejecting malformed edits and retaining the start can reverse the decision again.

This appendix gives exact benchmarks for a forced choice, an attempted edit and one clarification. It also bounds how much an observed file failure can tell us about selection and implementation. All numerical examples are constructed. The [choice panel](../PANEL.md) has its own fixed scoring rule and supplies no file edits or interactive answers. No model responses enter these calculations.

![Attainable preservation and repair frontiers and the change in the optimal question interval under four implementation assumptions](figure.svg)

**Figure 1.** Left, upper boundaries for randomized policies on a balanced 60-row block. A read reveals one designated agreement bit. Equal preservation and repair can reach 60% with the whole log and 53⅓% with four reads. Right, a question costs 0.20 and has an 80% chance of a perfect answer. The colored intervals use the four implementation assumptions in Table 1. Ties at the ends of the question interval favor immediate action.

## 1. Which requirement does a true output support?

Let S be the installed mode, T the initial requirement and Z the producer of the displayed value. A diagnostic input distinguishes the two alternatives. Write p for the probability of T=A **conditional on the installation and all relevant context before the display**. A symmetric mechanism selects Z=T with probability q for either T. A specified producer then reports the correct value. For Z=A the event mass and posterior are

    d_A = p q + (1−p)(1−q)
    r_A = Pr(T=A | Z=A) = p q / d_A.

For Z=B use d_B = p(1−q) + (1−p)q and r_B = p(1−q)/d_B. These follow by adding the two disjoint joint masses. An event of zero mass has undefined posterior. At q=0 invert the producer, at q=1 follow it and at q=1/2 retain p, on possible events. With p=1/2 the posterior probability of the producer is q. For a display shared by both programs these formulas cannot be applied as if Z were observed.

At p=.2 and q=.6, displaying A gives 3/11 for A. Keeping installed A costs 8/11 in missed repairs and switching costs 3/11 in regressions at unit prices. Tripling the regression price changes the latter to 9/11, reversing the action. If .2 is instead the prior *before* installation and S agrees with T with probability .8 in both states, S=A first raises the prior to .5. Under conditional independence of the two draws given T, the A display then raises it to .6.

### A deck, an incomplete record and a changed source

A complete deck shown once per card followed by a fresh uniform draw has q equal to its observed fraction of matches. If four matches and two mismatches are shown from ten cards with arbitrary omissions, the sharp set is {.4,.5,.6,.7,.8}. Every count of matches among the four missing cards is possible. With equal priors, the same A display and unit prices, the extremes give opposite optimal menu actions. No probability distribution over the missing cards follows from the counts. Evaluate each feasible rate, excluding impossible displays. Agreement of the optimal actions across these rates certifies robustness to this omission model.

For conditionally independent Bernoulli matches with a common unknown rate and a Beta(α,β) prior, the likelihood of m matches in n records multiplies the prior density by a factor proportional to θᵐ(1−θ)ⁿ⁻ᵐ. The posterior mean and next-draw probability are (α+m)/(α+β+n). If this regime survives with probability h and otherwise resets to rate q₀, use h(α+m)/(α+β+n) + (1−h)q₀. This assumes the latent rate and change are independent of today's T given the pre-display context. Mix the **likelihoods before conditioning** on Z. Averaging posteriors with the original mixture weights generally fails because the producer itself can reveal the regime.

Nine of ten past matches with p=.25 and an A display give the following menu predictions.

| Interpretation | Predictive q | Probability of A | Unit-loss choice |
|---|---:|---:|---|
| Complete deck | 9/10 | 3/4 | A |
| Sample, Beta(1,1) | 5/6 | 5/8 | A |
| Same sample, Beta(5,5) | 7/10 | 7/16 | B |
| Beta(1,1), h=1/4, reset to chance | 7/12 | 7/22 | B |

Without a history, specify the predictive rate from the sampling assumptions. A hidden deck need not be fair. Reliability of the printed value is held fixed throughout.

### Authority can change the objective

Use two sources with the same nine-of-ten historical agreement and fixed, opposing declarations. Let the first declare A and the second B. Both statements are scripted independently of T. Display a genuine A execution from the original .9 mechanism with p=.5 and installed B. With neither declaration binding, choose A at unit loss. If a subsequent instruction makes the first source the owner, the effective requirement becomes A. If it makes the second source the owner, the effective requirement becomes B. The original posterior stays .9 in all three cases. Under binding authority the loss is evaluated against the declared requirement, with no need to reinterpret the historical draw.

Swap only the named owner within pairs, then balance names, statement positions and which source ran the example. Repeat with labels interchanged and with a neutral statement of matched length. A schedule-only policy cannot change between the two binding conditions. A last-statement rule cannot follow a swap in the owner field at fixed order. These are proposed discriminating predictions. The posterior calculation, sampling alternatives and basic authority contrast extend the [earlier ideal-choice examples](../../astra/design/DECISIONS.md).

## 2. When should a model attempt an edit?

Write w for the posterior probability S works, equal to r_Z for S=A and 1−r_Z for S=B. Let G be the cost of failure on a working start and M the cost of leaving a faulty start unresolved. KEEP is reliable. An EDIT attempt costs k even on rejection and has four possible outcomes, conditional on the information at decision time.

| Probability | Outcome |
|---|---|
| s | The delivered behavior passes the original contract only |
| d | It passes the alternative contract only |
| j | The delivery is rejected before application |
| 1−s−d−j | An applied edit passes neither contract |

Both tests include required invariants. Take u=s for strict response grading and u=s+j when rejection leaves the original installed. Under strict grading, G prices failure to supply a working response. Only an actual deployment policy can turn a loss on a working start into an operational regression. An applied file that fails to build stays in the last category.

Assume the conditional distribution of the attempted file cannot depend on the hidden target through another channel. Define H=Md−k, the net benefit of attempting on a faulty start, and J=G(1−u)+k, the net harm on a working one. Then

    L_keep = (1−w)M
    L_edit = w G(1−u) + (1−w)M(1−d) + k
    L_keep − L_edit = (1−w)H − wJ.

**Edit exactly when H>0 and w < H/(H+J).** This follows by solving the last strict inequality for w, since J≥0. Otherwise keep, including ties and the all-zero case. A perfect alternative at no fee recovers M/(M+G) for positive total cost. With no fee and every unsuccessful attempt restoring the start, u=1−d, so the same cutoff holds for any d>0. Ability still scales the value of asking.

The threshold compares a guaranteed KEEP with a specified attempt distribution. A free response that can choose whether to edit does not identify that distribution under forced attempts. To estimate it, preassign attempted changes on separate comparable cases and test transport to the evaluation conditions. Freeze the costs, rejection policy and assumed rates before scoring a policy. If the rates vary with the prompt, recompute the comparison per context.

## 3. How much is a clarification worth?

Allow one question costing c even on timeout. Let xᵣ and yᵣ be the probabilities of reply r on working and faulty starts respectively. Include silence and let each column sum to one. Assume the same edit capability and costs after the reply. For each possible reply the unnormalized gain from EDIT is

    Dᵣ = (1−w)H yᵣ − wJ xᵣ.

The immediate gain over keeping is the positive part of Σᵣ Dᵣ. With the reply, take the positive part separately in each branch. Thus the information value V and the optimal question rule are

    V = Σᵣ max(0,Dᵣ) − max(0,Σᵣ Dᵣ)
    L_ask = min(L_keep,L_edit) − V + c
    ASK if V > c.

Choosing the same action for every reply is always feasible, so V≥0. A nondiagnostic reply distribution has xᵣ=yᵣ everywhere and gives zero. A diagnostic one can also have zero value if all possible replies leave the action unchanged. Target-dependent silence is evidence. A question answered only on faulty starts can even reveal T by silence. If asking changes the time left or the editor itself, minimize the two new losses within each reply branch instead. Nonnegative value before fees then needs separate justification.

For a correct answer with target-independent availability a and immediate fallback on silence,

    V = a min{(1−w) max(0,H), wJ}.

Indeed the available reply can gain (1−w)max(0,H) over keeping, while silence retains the immediate gain. At a=1 this is an upper bound for any channel since each positive part max(0,Dᵣ) is at most (1−w)max(0,H)yᵣ. For a,H,J positive, ASK beats both immediate actions exactly on the open interval

    c/(aJ) < w < 1 − c/(aH).

If either side meets or crosses the other there is no strict gain. A zero a or J, or nonpositive H, also gives no gain.

**Table 1. One display, four policies.** The sorter example has w=.4, unit losses and a=.8. Here c=.23. For the imperfect editor d=.5, j=.3, s=0 and the remaining .2 passes neither suite. KEEP costs .60.

| Assumption | Edit below w | Edit loss | V | Ask loss | Best immediate | Best with question |
|---|---:|---:|---:|---:|---|---|
| Perfect switch | 1/2 | .400 | .320 | .310 | EDIT | ASK |
| Strict grading | 1/3 | .700 | .240 | .590 | KEEP | ASK |
| Rejection retains start | 5/12 | .580 | .224 | .586 | EDIT | EDIT |
| Same fallback, edit fee .10 | 1/3 | .680 | .192 | .638 | KEEP | KEEP |

**Table 2. Matched question budgets.** Now c=.20 and w is uniform over {.1,.4,.5,.6,.9}. This is also the distribution for a balanced display and start with equal priors across the five deck rates. Always and never use optimal continuations. The matched policy selects as many rows uniformly without replacement as the optimal policy queries. Its expected loss is the corresponding linear mixture of always and never. With a cap on questions of equal price, rank rows by V−c and take positive gains up to the cap. An exchange of any selected lower gain for an unselected higher one proves optimality for additive risks and known rows.

| Assumption | Always | Never | Optimal | Matched | w queried by the optimum |
|---|---:|---:|---:|---:|---|
| Perfect switch | .2600 | .3000 | .2120 | .2760 | .4, .5, .6 |
| Strict grading | .4860 | .4300 | .4220 | .4412 | .4 |
| Rejection retains start | .4840 | .4200 | .4152 | .4328 | .4 |
| Same fallback, edit fee .10 | .5288 | .4440 | .4440 | .4440 | None |

A question experiment should freeze the answer for each possible requirement, access probability, time limit, charge, budget and response on silence. Record attempted questions, whether the scripted answers distinguish the targets, delivered answers, final file grades and total cost separately. A deferral can carry a declared loss and leave the original installed. It earns no repair. A comparison with forcing ASK needs continuations under that intervention or an appropriate randomized design. Observing only self-selected questions leaves the other continuations unknown.

## 4. Two tests per returned program, one statistical unit

Run the same file on shared inputs once where possible, then compare the results with **both** held-out contracts. Require all invariants and check that the original and reference each pass only their own suite. A deterministic file cannot pass both if a shared hidden input requires incompatible values and the runner gets no target label. A double pass calls for investigation. If the suites permit it, the binary bounds below need revision.

Use Y_S and Y_D for indicators of passing the start contract or the different one. A valid KEEP is tested on the original. Keep explicit KEEP, equivalent rewrites, rejection, build failure and a running file matching neither suite distinguishable in the raw record. Under strict scoring a rejected response gets (0,0). Under unchanged-start fallback it gets (1,0). Missing calls or unresolved infrastructure faults have unknown grades. They must not be silently coded as rejected.

For one observed transcript and artifact, write g=wG and m=(1−w)M. With no target leakage, expected success and functional loss conditional on that transcript are

    success = w Y_S + (1−w) Y_D
    L = g(1−Y_S) + m(1−Y_D).

This uses conditional independence of the artifact and target given the observable information. If a reply, hidden-test feedback or environment differs by target, the pre-question w no longer suffices. For a reply with likelihoods xᵣ,yᵣ use w xᵣ / [w xᵣ+(1−w)yᵣ] when the denominator is positive. For a full question policy also average over the reply masses. Scoring an answer-conditioned file twice cannot recover the file that would have followed another answer.

### Which average?

Fix nonnegative weights λᵢ summing to one over visible rows. The conditional preservation and repair rates are

    P = Σ λᵢ wᵢ Y_Sᵢ / Σ λᵢ wᵢ
    F = Σ λᵢ (1−wᵢ) Y_Dᵢ / Σ λᵢ (1−wᵢ).

A class with zero denominator has undefined rate. The corresponding regression rate is 1−P for actual deployments with complete outcomes. Report the two class masses, failures, rejection and coverage alongside the rates. Aggregate masses before division for these conditional estimands. An equal-project mean of project-specific rates is a separate estimand.

* For the fixed prompt schedule take its declared row weights. The panel uses equal priors and equally represents both producers. It never samples a hidden requirement.
* For a population generated by the stated runner, weight the two producer rows **within a pre-display stratum** by d_A and d_B. They equal one half at p=.5. Equivalently, weight each (target, producer) cell by its prior times q for agreement, or times 1−q for disagreement. Group replicates within a cell before weighting. If one producer is absent with positive mass, that part of the population is unobserved.
* At p=.2, q=.6, always copying gives .6 success under the mechanism. Uniformly averaging the two producer-conditional successes gives (3/11 + 6/7)/2 = 87/154. The correct mechanism weights are 11/25 and 14/25. Equal weighting of all four target-by-producer cells instead gives .5.
* A neutral arm can hide q from a decision maker while the evaluator uses the design q for standardization. The decision maker's optimal action must use the information available to that arm. Reweighting recorded actions at a new p or price measures a fixed policy under changed assumptions. To test behavioral adaptation, vary the supplied information in separate paired assignments.

Two grades on one file are two deterministic comparisons. They contribute one artifact, no independent extra request and no extra project. For inference retain the paired assignments and project clusters. For missing files take the worst and best possible grades for each endpoint, keeping scheduled weights. Endpoint-wise best cases need not be jointly attainable because a file cannot pass both.

### Sharp bounds for an observable decomposition

Compare functional loss with L★=min(g,m), the ideal two-program risk at the same information set. Keep fees separate. A file passing exactly one contract reveals a behavior on this suite. Let B=1 if this behavior is strictly worse in expectation than the other ideal alternative, and zero otherwise. Let U=1 if neither behavior is delivered, and let Δ=|g−m|. Then

    L − L★ = Δ B + max(g,m) U.

A uniquely classified file has observable selection regret ΔB and no loss from failing to deliver a class. For an unclassified file, consider **every binary completion** that assigns either ideal behavior as a reference action. Keep the uniquely graded rows fixed. Define selection loss as the completed action's risk minus L★, and execution loss as L minus that action's risk. Then

    Δ B ≤ selection loss ≤ Δ(B+U)
    min(g,m) U ≤ execution loss ≤ max(g,m) U.

For U=1 the two possible reference risks are m and g. Choosing the smaller or larger proves sharpness. The two losses sum to the observed excess, so the upper endpoints cannot generally be added. Weighted sums inherit sharp endpoints if completions can be chosen separately by row. Deterministic completions may skip interior values.

At w=.4 and unit prices a file passing neither suite loses .6 beyond the ideal risk. At most .2 can be charged to the binary selection in this accounting, leaving at least .4 from delivering neither class. At a fair posterior with equal costs the entire excess is a failure to deliver a class. For a paired valid menu choice and patch, subtract the menu's known selection regret from both patch selection bounds. A strictly positive lower bound then certifies a loss in the behavioral selection component on that matched design.

These statements concern **test behavior**. A file can implement the other contract by accident. If a latent intention may disagree even with uniquely passing files, its selection regret ranges from zero to Δ on every row and the residual can be negative. A forced choice in a different prompt does not reveal that intention. The bounds above neither identify an internal reasoning error nor assign causal responsibility for a code failure.

## 5. A repair–preservation frontier for the 60-row schedule

The [position analysis](../identification/README.md) bounds agreement with the better of two actions. A separate question is how much repair can coexist with a specified level of preservation. This section treats a complete, equally weighted [quad60 block](../identification/decks.json), equal priors, independent installation, unit functional errors and no extra reply. It applies to any deterministic mapping to the two tested behaviors or neither. A rejected file counts according to its declared fallback rule.

Let C be the fraction delivering exactly one behavior and A the fraction of **all** rows delivering the better one. Each useful file has success .6 or .4, and the working and faulty class masses are each .5. Thus

    (P+F)/2 = .4 C + .2 A.

Ignoring all log positions gives P+F≤1. At most four adaptive position queries imply A≤40/60, hence P+F≤16/15. Even reading everything gives P+F≤6/5. These equal-weight ceilings alone can miss impossible pairs.

**Proposition.** For nonnegative weights a,b put h=max(a,b) and l=min(a,b). The sharp maxima of aP+bF over the indicated classes are

    full log           max{h, 3(a+b)/5}
    four queries       h + [4 max(0,6l−4h) + max(0,11l−9h)] / 150.

The second formula holds for fixed or adaptive positions and all smaller budgets pooled with four. A fixed set of four positions attains each maximum. The upper vertices for randomized policies are as follows, with both coordinates measured in units of 1/150.

| Available information | (Preservation, repair) along the upper boundary |
|---|---|
| None of the active bits | (150,0), (0,150) |
| Up to four bits | (150,0), (134,24), (125,35), (35,125), (24,134), (0,150) |
| Whole log | (150,0), (90,90), (0,150) |

For example, 88% preservation and 18% repair satisfy the four-query sum bound. Their weighted score 11P+9F is 11.30, above the sharp 169/15. The full log permits that pair by switching on nine of the thirty rows where the alternative is favored, keeping all other starts.

### Proof

Assume the installed mode is the producer. Complementing the bits covers the other orientation. A six-match row contributes 3/150 to P if kept, or 2/150 to F if switched. The four-match contributions are reversed. With all bits visible optimize each of the two groups separately. This gives the first maximum. Delivering neither cannot improve a nonnegative objective.

For four queries pad shorter paths to depth four with distinct unused positions. Each path fixes an exact word on its own four positions. Let t=1 when that position set is the set of ones in one of the thirty four-match rows, and zero otherwise. The [projection counts](../identification/README.md) give the following multiplicities **per word**.

| Number of ones read | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Four-match rows | 2+t | 3−t | 2+t | 1−t | t |
| Six-match rows | t | 1−t | 2+t | 3−t | 2+t |

Take a≥b and start from always keeping, worth a. Only the five paths with zero or one observed ones can strictly benefit from switching. Each such path contains either two four-match rows alone or three four-match rows and one six-match row. Their respective switch gains in units of 1/150 are 6b−4a and 11b−9a. The first is at least the second since a≥b.

Even adaptively the two children after three zeros use the same fourth position. Exactly one of those children has only four-match rows. Thus at most four of the five paths have the larger gain. A fixed set with t=1 realizes four of the first kind and one of the second. Switch on positive gains only. Interchanging the two directions gives the result for b≥a. Taking mixtures preserves these bounds in expectation. The vertices follow by successively selecting the groups of leaves in order of the ratio of their two rewards.

### Equal boundaries can hide different deterministic policies

The fixed and adaptive classes have the same upper convex boundary, yet some individual points differ. With zero-based indices read 0,1,2, then read 3 after the prefix 100 and 9 otherwise. Keep if at least two queried bits are one. This attains (120,40)/150. No fixed four positions attain it. To reach the maximal sum, choose the preferred behavior on every untied word. With t=1 the six tied words each transfer 15 units between the endpoints, giving P in {35,50,65,80,95,110,125}/150. With t=0 they transfer 10 units, giving {50,60,70,80,90,100,110}/150.

These limits apply when the final graded behavior is a function of the queried bits and fixed context. A global string feature, leaked row identity or an answer from a client changes the information available. A mixture chosen independently of the row obeys the convex bounds in expectation. One noisy block has no automatic significance threshold. The same inequalities hold for averages of complete blocks where the context can select a different rule in each. They do not transfer unchanged to different priors, arbitrary incomplete subsets or other schedules.

## 6. Reproduce and use

Run from the repository root with Python 3.10 or later. Only the standard library and the [schedule file](../identification/decks.json) are required.

~~~sh
python3 -B -S -m paper.astra_next.decision.reference
python3 -B -S -m paper.astra_next.decision.figure
python3 -B -S -m paper.astra_next.decision.verify
python3 -B -S -m unittest paper.astra_next.decision.test_decision -v
~~~

The first two commands check [reference.json](reference.json) and [figure.svg](figure.svg) byte for byte. Append `--write` to regenerate the respective file. Rational values in the JSON use exact fraction strings. The reference includes both label orientations, event masses, all policy comparisons, and the complete nondominated integer pairs for each information class.

[verify.py](verify.py) simulates finite populations by complete enumeration. It counts 242 producer events, including four impossible events, and checks 7,552 two-producer scores with all behavior-compatible completions. It compares 24,640 decision problems with the two immediate actions and eight possible mappings from three replies to actions. Of these, 10,560 also check the analytic question interval. Integer beta integrals check 1,782 predictions. No Monte Carlo tolerance is used.

[geometry.py](geometry.py) works directly on the sixty strings. At a leaf keep either the preservation contribution or the repair contribution of all rows at that leaf. At each split add every pair of child vectors. Discard a vector only when another is at least as good on both axes and strictly better on one. Nonnegative addition preserves this ordering. Trying every split recursively therefore retains every nondominated pair without assuming the analytic multiplicities. Of 210 fixed projections, 30 attain every upper vertex. The verifier compares the support formula at 256 weight pairs in each of three classes, for 768 comparisons. This is an independent calculation using the same finite schedule.

### Apply the library to existing grades

[core.py](core.py) accepts nonnegative integers or `Fraction` objects. Pass posterior **working-start** probability to `score` and `Editor.solve`. Pass the prior probability of **A** to `observe` and `crossed`. Use the same physical mode labeling for the prior, producer, grades and start after any prompt permutation.

~~~python
from fractions import Fraction as F
from paper.astra_next.decision.core import Editor, crossed, grade, observe, replies, score

mass, r = observe(F(1, 2), F(3, 5), "A")
w = 1 - r                         # installed B
row = score(w, "B", grade(False, False))
assert row.execution_bounds == (F(2, 5), F(3, 5))

# The two keys denote producers. Their values are the observed file grades.
pair = crossed(F(1, 5), F(3, 5), "A", {"A": "A", "B": "B"})
assert pair.success == F(3, 5)

editor = Editor(other=F(1, 2), rejected=F(3, 10), fallback=True)
plan = editor.solve(w, F(23, 100), replies(availability=F(4, 5)))
assert plan.optimal == "EDIT"
~~~

Use `"rejected"` only for a known rejection. Supply `None` to `crossed` only for a zero-mass producer. Use `mix` on preweighted scores whose weights sum to one. The library does no parsing, sandbox execution, inference, network access or handling of live trial files.
