# When Should a Model Put the Bug Back?

## Choosing and Editing Code from Execution Logs

Imran Zakirov, Nuriya Iosifova, Anna Kramich

### Abstract

A truthful execution log can favor behavior the client rejects. How can a maintainer tell whether an assistant lost the request or failed to implement it? We reverse the order at a fixed installation and test both deliveries. In a ten-project Python pilot, Qwen3 and Granite each repaired none of 40 faulty starts on explicit instruction. Revealing the history improved neither preservation nor repair. The preservation difference came from rejected edits on one project. Opposite orders elicited identical replies in 36 and 40 of 40 pairs. An implementer given only the reply and fixed context could satisfy at most 44 and 40 of 80 orders. A separate choice followed by a tool satisfied 50 and 45. All gains came from constructed defaults. On JavaScript adapters the editors repaired 13 and six of 28 faults. In 3,072 historical choices a shortcut mimicked strong responses to execution history. Across sixty Python distributions, a constrained choice often preserved explicit orders for one model. On those same installations it never tracked a reversal in the evidence under both labelings. Correct default changes sometimes broke agreement between releases. Retain the request and test the caller.

## 1   The maintainer's decision

An upgrade of Pydantic changed how a field was named. Under version 2.8.0, `SomethingV2` became `something_v_2`. A caller wanted `something_v2` back. The project restored that behavior in 2.8.1 [1, 2]. Now imagine that a support ticket contains only a transcript showing `something_v_2`. Should a coding assistant put the apparent bug back?

The sorter in Fig. 1 returns one copy of 8. A requirements owner might specify that result for an index of unique keys. A build service might simply report what one of two programs printed. The output favors the index if the service usually runs the requested program, or a sorted list retaining both copies if it usually runs the alternative.

Swapping two execution letters preserves the input, installation, display and counts of A and B. Yet the probability of needing the index rises from 40% to 60%, reversing the minimum-error choice between ready programs. A risky edit or cheap clarification can change that choice.

![Figure 1. The same sorter and the same true display. Each history lists one use of each card by the active runner. A dark square is a match to the request above it. Only two letters change places. The preferred program reverses under equal prior odds, a fresh uniform draw and equal costs. This is a constructed illustration.](figures/decision.png)

**Figure 1.** The same sorter and the same true display. Each history lists one use of each card by the active runner. A dark square is a match to the request above it. Only two letters change places. The preferred program reverses under equal prior odds, a fresh uniform draw and equal costs. This is a constructed illustration.

Imagine two tickets for the same installation. One asks to preserve its behavior. The other asks to change it. If the assistant returns identical text, can a better patching tool recover the missing distinction? We follow the request from execution evidence to the reply, then to the delivered behavior. A model can lose the instruction, misread the evidence or change the right default and still break a caller. On the same sixty release pairs, a constrained choice served opposite explicit orders under both labelings on fifty installations for Qwen3 and none for Ministral. Neither reliably reversed its choice when the evidence reversed.

## 2   What a run tells us

A requirement specifies desired behavior. An observation records what one program returned. Selection determines which program ran. Authority determines who can settle the requirement. A trace can be accurate yet uninformative about what to build.

### 2.1   From a display to a request

Let $T$ be the requested mode, $S$ the installed mode and $Z$ the producer of the displayed result. We use inputs whose outputs distinguish modes A and B. Write $p$ for the probability of requesting A given the installation and all prior information. A symmetric runner executes the requested mode with probability $q$ for either request and the other mode otherwise. After a display from A, the two possible joint masses give

$$
\Pr(T=A\mid Z=A)=\frac{p q}{p q+(1-p)(1-q)}.\tag{1}
$$

For a B display exchange the labels. A zero denominator means the display is impossible. If the two outputs coincide, the display alone cannot identify the producer. For an independent installation and equal prior odds, the posterior probability on the producer is $q$. A second runner contributes no information if its history is independent of today's draw and requirement.

Each card either honors both requests or flips both. One observation per card determines the rate under uniform sampling. If a card always chooses A, this inference fails. The supplement gives bounds and shows which cards to test again.

Ten past executions from an unknown process give a different likelihood. Nine matches in ten independent trials under a uniform prior on the rate predict $10/12$ for the next match. A symmetric Beta(5,5) prior gives $14/20$. With $p=1/4$ and a display from A, those rates imply posteriors of $5/8$ and $7/16$ on A. The preferred mode changes. A reset to chance should enter the predictive rate before conditioning on the display. The supplement considers informative starts and incomplete histories.

### 2.2   From a request to an action

Let $w$ be the posterior probability that $S$ works. Missing a defect costs $M$. Damaging a working installation costs $G$. Keeping risks $(1-w)M$ and switching to a verified alternative risks $wG$. If $S=Z=A$, $p=0.2$ and $q=0.6$, then $w=3/11$. At unit costs, switch even though the runner usually executes the request. Tripling $G$ changes the switch risk to $9/11$, above the keep risk of $8/11$.

For an edit costing $k$, let $u$ and $d$ be its respective chances of delivering the installed behavior or the alternative. A broken delivery may satisfy neither. Assume the edit receives no further signal of the hidden request. Count rejection in $u$ if it leaves the installation in place. The gain from attempting the edit is

$$
L_{\rm keep}-L_{\rm edit}=(1-w)(M d-k)-w[G(1-u)+k].\tag{2}
$$

At $w=0.4$ and unit losses a ready switch has gain 0.2. If an attempted switch implements the alternative half the time and otherwise breaks both behaviors, its gain is negative 0.1 even before any editing cost. If those same failures are detectable before application and reliably retain the installation, the gain rises to 0.1.

A question costing $c$ receives a timely answer with probability $a$. Denote the conditional risks after silence and after a reply by $R_{\rm silent}$ and $R_{\rm reply}$. Then

$$
L_{\rm ask}=c+(1-a)R_{\rm silent}+aR_{\rm reply}.\tag{3}
$$

If silence leaves the best direct risk $R$ unchanged and a perfect reply guarantees correct deployment, ask if $c<aR$. With a fixed fallback to KEEP, use the keep risk on silence even when a switch would have been cheaper. An authoritative answer can settle what to implement while leaving execution risk intact.

## 3   What previous comparisons resolve

Test oracles determine whether observed behavior is acceptable [3, 4]. Distinguishing inputs separate programs [5, 6]. Pragmatic synthesis ranks consistent programs using how examples were selected [7, 8]. Here the only consistent program may be the less likely requirement.

Track records can shift choices between conflicting reports [9]. Counts can ease frequency estimation [10], yet a supplied posterior can hurt [11]. Order matters for demonstrations [12] and candidate methods in fault localization [13]. We rearrange the same evidence without changing its value.

CTF-Code changes the required output [14]. Accurate context can also hurt performance [15]. We hold the installation and display fixed, change one letter of an explicit order and bound what a downstream tool could recover from the reply.

NoFunEval pairs classification with editing. Classification requires both orders correct and can score lower [16]. Kim separates revision decisions from outcomes. One intervention repaired 695 of 4,163 resolved failures and regressed 172 of 5,620 passes [17]. Repairs and regressions can rise together [18]. Even admitting more working candidates may leave the returned outcome unchanged [19].

Gao et al. observed damage on 34 of 135 correct starts with stale traces versus four with current traces at 14B [20]. Our log remains truthful as its selection rule changes. Reference tests can still reject edits [21] and manual adjudication can change the measured effect of examples [22].

Clarification has a decision-theoretic treatment [23]. Coding studies test programs after clarification [24], vary how questions describe drafts [25] and train under interaction budgets [26]. ClarifySDK discounts test success by turns and scores question quality [27]. We hold the question fixed and vary whether an exact answer leads to working code.

We isolate selection effects at a fixed display (Table 1), test shortcuts (Table 4, Table 5) and compare decisions with delivered code (Table 6). We bound what survives the reply (Fig. 3) and measure the value of asking the client (Table 8).

## 4   Study design

### 4.1   Historical selections

Four Python wrappers test ConfigParser interpolation, Decimal rounding, Statistics quartiles and Textwrap line breaking. Each has two programs and a distinguishing display. A separate assistant prepared six undisplayed checks per mode before collection. Each reference passes its checks and fails at least one under the alternative. Requirements simulate two possible clients.

The histories list requests and executions for two runners. In condition C, today's runner has one, five or nine matches out of ten. The other runner has five. In condition O the other varies and today's runner has five. A response must give KEEP or SWITCH after trimming whitespace. The prompt hides the request and sampled card.

An initial Astra panel crossed both starts and producers per interface. A separate example used pandas. Screen V1 scheduled 96 trials for each of 27 configurations. Of 20 scored settings, 19 showed contrasts above 68 points. GPT-6 Luna low gave −6.25. V2 revisited both Luna efforts and selected GPT-6.2 Sol as a stable comparator. These are requested configurations, selected on familiar tasks.

V2 crossed four settings, 64 histories, six conditions and two assignments per history. Each interface supplied four histories per assignment pattern. We held drawn card indices fixed within history. The 3,072 responses cover 640 distinct prompts repeated across settings. Setting and collection block are inseparable.

### 4.2   Estimands and matching

Let $Y$ indicate selection of the producer. A set contains the four endpoints C1, C9, O1 and O9. The percentage-point contrast is

$$
D=100\,\overline{(Y_{C9}-Y_{C1})-(Y_{O9}-Y_{O1})}.\tag{4}
$$

The contrast ranges from −200 to 200. The planned comparison fixes request and start. Retrospectively, we retained sets with unchanged display, then separately rematched by task, history, start and producer, allowing the request to vary. We compared prompt bytes outside the varied execution row.

Intervals resample whole histories 20,000 times within task and assignment pattern, pairing settings (seed 20261213). Strata start with four histories and may lose all but one or none. Intervals describe sensitivity to history mix within one project, excluding service variation.

**Table 1.** V2 producer selections per indicated set count. Only the first pairing was planned. Intervals condition on interface and assignment pattern. For the 18 sets from nine histories, conditioning on interface alone gives [−11.1, +44.4] for Luna low and [+72.2, +127.8] for Luna high.

| Setting | Pairing | Sets | C1 | C9 | O1 | O9 | D in points [95% interval] |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Luna low | Same request | 128 | 65 | 70 | 69 | 74 | 0.0 [-13.3, +13.3] |
| Luna low | Same request and display | 18 | 8 | 11 | 10 | 10 | +16.7 [+11.1, +22.2] |
| Luna low | Same display | 76 | 34 | 39 | 38 | 44 | -1.3 [-18.4, +15.8] |
| Luna high | Same request | 128 | 3 | 126 | 57 | 53 | +99.2 [+92.2, +106.2] |
| Luna high | Same request and display | 18 | 1 | 17 | 10 | 8 | +100.0 [+100.0, +100.0] |
| Luna high | Same display | 76 | 2 | 74 | 38 | 34 | +100.0 [+92.1, +107.9] |
| Sol low | Same request | 128 | 0 | 128 | 55 | 58 | +97.7 [+94.5, +100.8] |
| Sol low | Same request and display | 18 | 0 | 18 | 9 | 9 | +100.0 [+100.0, +100.0] |
| Sol low | Same display | 76 | 0 | 76 | 37 | 38 | +98.7 [+94.7, +102.6] |
| Sol high | Same request | 128 | 0 | 128 | 59 | 58 | +100.8 [+100.0, +102.3] |
| Sol high | Same request and display | 18 | 0 | 18 | 9 | 9 | +100.0 [+100.0, +100.0] |
| Sol high | Same display | 76 | 0 | 76 | 38 | 38 | +100.0 [+100.0, +100.0] |

### 4.3   File delivery and behavior

To address earlier file delivery failures, we screened two local profiles over four development tasks and three interfaces (96 calls). We maximized the worst start-specific score, breaking ties by total successes then parse coverage. A second screen crossed four fresh tasks, two starts, two orders and five interfaces on three profiles.

The editor returns KEEP or a complete replacement in a JSON string or Markdown fence. Instructions and decoder constraints change together [28, 29]. The control requires 14/16 valid answers and at least six of eight successes per start class. Failures stay in the denominator.

Ollama 0.35.0 served Qwen2.5-Coder 1.5B (Coder), Granite 4.0 Micro (Granite) and Qwen3 4B Instruct 2507 (Qwen3) sequentially with pinned manifests, temperature zero and seed 20261215. Token ceilings were 32 for choices, 384 for development files and 1,152 for the Python pilot. Each chat received only one user message. Prefix computation could be cached. Designs were locked locally without public registration.

### 4.4   A prospective comparison with a fixed display

We draw four short tasks from a pool of 50 API exercises. The tasks cover Python accumulation, JavaScript CSV headers, Go CSV line endings and Java text chunks. The Python case was used in development. Each task crosses both installations and both producers, yielding 16 contexts. The 16 combinations of label swap, program order, active runner and runner order appear once each across contexts. This balances each factor within a task but aliases interactions.

For each context we vary only ten execution letters in the active record across 60 histories. Half have four agreements and half have six. The other runner has five. The primary measure is agreement with the minimum-risk decision among 960 selections per profile. Invert the producer at four and follow it at six. Even a perfect decision policy then satisfies the unobserved request only 60% of the time in expectation.

In separate controls we replace code with a mode-to-output dictionary or the two rows with match indicators. We also test recognition, extreme histories, irrelevant changes and stated probabilities. Each profile has 3,680 calls including 224 repeat pairs. Later we fix both label counts on 40 new histories per context and repeat 128 calls. We rotate profiles, shuffle assignments and score malformed choices as wrong.

### 4.5   Upstream cases and independent checks

We selected ten Python repositories from nine owners. Two tasks compare public releases of Pydantic and Click. Eight change documented defaults, which can require editing a recursive call too. Each task gives both requests executable interpretations. Independent human assessment of their plausibility remains pending.

For each target we test the displayed call, twelve other default calls, applicable explicit options and 24 independently constructed calls per project. Across ten projects these yield 578 distinct argument sets when counted within functions. At each relevant revision we place each implementation in its source module. Candidates must pass every selected upstream test that the target reference passes. They can improve on reference failures or intentionally violate tests for old defaults.

Of 680 test and revision pairs across twelve revisions, profiling identified 97 that call the function. Both references pass 71. The other 26 distinguish them. Tests that skip the function can catch collateral failures. To expose gaps even in combined client and project checks [30, 31], we designed five semantic faults per function and applied each to both targets.

Nine of the 97 calling tests repeat visible examples. Four distinguish versions. We check sensitivity to excluding both projects. The other 88 tests made 148 calls to released functions and 153 to alternatives. No first argument matched a displayed sample or literal doctest in type and value. Training exposure remains unknown.

### 4.6   The same decision with three deliverables

Each project crosses two installations with two producers. Pair and One both request a mode. Pair shows both functions and One only the installation. Edit shares One's prompt up to the final instruction. It asks for KEEP or an independently written replacement function. Models see project paths, the excerpt, the target function and a distinguishing call. Changes must preserve the calling convention and use available dependencies.

Profiles share a random project order, each going first five times. We shuffle contexts, interface blocks and presentations. Each context has 18 presentations per interface. Raw shows requests and executions with one, four, five, six or nine matches. Count adds the tally and Posterior also gives implied request probabilities. Masked hides only the active runner's executions. We weight its single response over the same mixture, giving both requirements equal weight. Two binding confirmations at five matches test whether explicit orders can be implemented.

A selected program has the corresponding reference behavior. For an edit, let $K_i$ and $R_i$ indicate passing the joint tests for the installed and alternative modes. Their diagnostic results differ, so at most one can pass. A file can fail both. Under guarded delivery an invalid response retains the installation. Once admitted, an edit that fails tests stays a failure. A strict comparison denies credit to invalid responses. We average over the unobserved request under the stated runner rule,

$$
E=\frac{\sum_i (w_i K_i+(1-w_i)R_i)}{n}.\tag{5}
$$

Dividing the two weighted sums separately by total working and faulty mass gives preservation and repair. Each denominator is 100 expected starts in Raw (200 calls) and 20 in Masked (40 calls). Each confirmation has a known target. No sampled client labels enter these endpoints.

Before collection we selected guarded Edit on Qwen3 for the primary exploratory comparison. A useful point estimate would preserve at least five additional working starts per hundred with Raw compared with Masked while losing strictly fewer than five repairs per hundred. We also check a 2.5-point repair margin. These are design choices. We expected a smaller one-to-nine change in producer following in Edit than in Pair. We retain every assignment including malformed responses. We weight projects equally and examine equal owner weights and owner deletions. Nine owners cannot establish population noninferiority here.

Separately, we used two authored JavaScript adapters per package for seven packages, excluding a prior panel task. Each of 56 contexts pairs one and nine matches in Raw and Posterior. A further call supplies one explicit order. One selects a reference mode. Edit returns KEEP or a complete module, tested on the visible input and seven hidden examples.

### 4.7   A paid question and a separate change order

In Standard, selectors see the posterior and may order either mode, ask the client (ASK) or repeat the log (LOG). Errors cost 100 points. Questions cost 20 even on timeout. Only a timely client answer (probability 0.8) orders the required mode. Otherwise keep. Each of five price, availability and information conditions crosses starts, producers and five rates on ten projects.

Selectors assume perfect delivery. The primary outcome here is agreement with a minimum-cost action in Standard for Qwen3. For a second score we collect 40 separate tickets per profile, one per project, start and explicit order. Keep the installation for a matching order and reuse the same graded change for every order to switch from that start. All means integrate over the request and independent arrival. These are simulated fees and deadlines.

## 5   When the displayed value changes

In the 16 initial Astra pairs, every choice reversed at a fixed display and no control choice changed. All four pandas pairs also reversed.

V1 reused calibration sequences despite drawing new permutations. Of 60 distinct prompts, 32 recur from Astra. Displayed rates are correct but interpreting the hidden index as a visible column conflicts with 38/96 assignments per setting. V2 restores all 16 sequences per interface and their sampled outcomes (Table 1).

In the original V2 comparison, the producer changed in 110 of 128 C1 to C9 pairs for each setting. Choosing A twice changes $Y$ if B produced the first display and A the second. Sol low changed $Y$ in all 128 pairs while changing the selected program in only 18. A contrast above 100 for Sol high comes from a negative change in the control. Fig. 2 shows the variation across the four interfaces.

![Figure 2. Original V2 change in following the producer by task and requested configuration. Each estimate uses 32 sets from 16 histories. Lines show conditional 95% percentile intervals from the paired history resampling. A line can collapse onto the point. The displayed value can change in this analysis.](figures/effects.png)

**Figure 2.** Original V2 change in following the producer by task and requested configuration. Each estimate uses 32 sets from 16 histories. Lines show conditional 95% percentile intervals from the paired history resampling. A line can collapse onto the point. The displayed value can change in this analysis.

Only two of ten card positions can keep the producer fixed at both extremes. Holding request and display fixed leaves 18 sets from nine histories. All nine ran the opposite of the request. Seven of eight resampling strata are singletons. Resampling within interface alone gives 6,912 ordered draws and an interval spanning zero for Luna low (Table 1).

Rematching retains all 32 histories with one start and six of 32 with two. In each of 76 sets just the varied runner's execution row changes within endpoint pairs. Three estimates range from +98.7 to +100.0 points. Luna low has −1.3. The request changes in 58 sets. These contrasts measure movement on the same display but cannot score a gain for one fixed customer.

The original high minus low contrast is +99.2 points for Luna and +3.1 for Sol. The difference is +96.1 with a conditional interval from +81.2 to +110.9. A linear time adjustment would assume a form of drift. The schedule provides no independent comparison at equal calendar time.

### 5.1   What survives the loss of 26 histories?

For a retrospective missing-data check [32], fix each of 128 installations, requirements and displays observed at five matches. Both extreme decks can yield that display, possibly via different cards.

Both controls and 146 of 256 current endpoints match. Another 58 messages occurred under the opposite hidden request, leaving 52 unseen. Reuse these 58 choices or leave them free. Assign following at missing C1 cells and inversion at missing C9 cells for the minimum. Reverse for the maximum.

**Table 2.** Holding each neutral display fixed. Brackets give sharp bounds on the producer contrast in counts per 128 slots. The last two columns give changes from C1 to C9 per 64 starts of each type, inverting / copying on the 52 unseen texts.

| Setting | 52 gaps | 110 gaps | Preserve | Repair |
| --- | ---: | ---: | ---: | ---: |
| Luna low | [−24, 28] | [−53, 57] | +14 / −12 | +9 / −17 |
| Luna high | [76, 128] | [19, 129] | +5 / −21 | +9 / −17 |
| Sol low | [73, 125] | [15, 125] | +2 / −24 | +8 / −18 |
| Sol high | [77, 129] | [19, 129] | +2 / −24 | +8 / −18 |

Even with 110 free actions, the lower bounds for Luna high and the two Sol settings remain positive (Table 2). The smallest is 15/128, or 11.7 points. After dropping any one interface it is at least 8/96. This depends on which contexts we ask about. Expanding to both installations and both producers in every history gives 256 contexts. Seventy-six have no observed endpoint. All four ranges then contain both signs.

**The same contrast can conceal opposite outcomes.** The missing 52 split evenly across C1 and C9. Copying on all or inverting on all gives the same following contrast. Because the display meets the request only at the missing C1 cells, the two changes in satisfaction differ by 52/128.

For Sol low, following rises by 102/128 in either completion before control subtraction. Preservation and repair rise by 2/64 and 8/64 under inversion and fall by 24/64 and 18/64 under copying. Both completions have monotone following from C1 to C9.

### 5.2   How stable is a decision?

At five matches both conditions present identical prompts (Table 3). Independent pairing at KEEP rates $a,b$ gives $128[a(1-b)+(1-a)b]$ expected disagreements. Always keeping would show perfect stability.

**Table 3.** V2 transitions on 128 pairs of identical prompts per setting. K keeps the installation and S switches it. The last column gives expected disagreements for independent pairing at the observed margins.

| Setting | K/K | K/S | S/K | S/S | Differ | Expected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Luna low | 45 | 33 | 25 | 25 | 58 | 62.69 |
| Luna high | 119 | 1 | 8 | 0 | 9 | 8.88 |
| Sol low | 126 | 1 | 1 | 0 | 2 | 1.98 |
| Sol high | 124 | 2 | 2 | 0 | 4 | 3.94 |

Sol low preserved 142 more working starts and repaired 49 fewer faults than Luna low per 384 opportunities of each kind. The majority policy made 494/768 correct selections versus 499 for Sol low.

## 6   Which shortcuts survive?

Without either runner's request or execution rows, one stable action per remaining prompt can attain at most $4/128$ on the original contrast. Removing execution rows alone raises the maximum to $52/128$. Sum the larger signed contribution per distinct text. The control cancels within each.

An eight-display dictionary identifies producer and active runner. Following the producer on a majority of matches, inverting on a minority and keeping on ties reproduces 761 of 768 Sol low and 763 Sol high choices without code. All misses occur on fair decks.

Any three columns suffice for +100 points. At one match no triple has a majority. At nine all do. The active row stays fixed on controls. The 120 triples score 414 to 566 of 768 on sampled cards but all average 63.33% on fresh uniform draws.

### 6.1   A test with a known error floor

Move to four and six matches. In a fixed context, a position tells a rule whether two specific letters match. All other prompt fields are constant. A fixed rule chooses its positions before seeing their values. An adaptive rule can choose the next position using answers from earlier ones. We score agreement with the lower-risk action, which is to invert at four and follow at six. Even a perfect score yields only 60% expected contract success at these rates.

Use the 30 blocks of a Steiner quadruple system on ten points [33]. Each triple is in exactly one block. Form 30 histories with matches at the four positions of a block and 30 more with matches at its complement. Each history receives equal weight. For any set of read positions, group identical observations and count the smaller class in each group as errors. For adaptive queries minimize the sum of the two child losses at each possible split, with a majority leaf at depth zero. These are familiar projection and decision tree calculations [34, 35]. A second implementation instead tabulates class imbalances over all partial assignments.

**Table 4.** Most correct decisions per 60 histories. A count gives the number of executed A labels. The two counts of request strings partition all 252 balanced strings.

| Context | Queries | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| No count | fixed | 36 | 36 | 40 | 40 | 46 | 48 |
| No count | adaptive | 36 | 36 | 40 | 40 | 46 | 60 |
| Count, 180 | fixed | 44 | 46 | 48 | 52 | 60 | 60 |
| Count, 180 | adaptive | 44 | 46 | 54 | 56 | 60 | 60 |
| Count, 72 | fixed | 36 | 38 | 46 | 48 | 60 | 60 |
| Count, 72 | adaptive | 36 | 38 | 46 | 56 | 60 | 60 |

Both calculations give 20 errors out of 60 for the best deterministic four-query rule. To see why a larger universal error floor is impossible, select a uniformly random triple and use its majority. For four matches, 40 of 120 triples contain at least two matches. Complementing proves the other case. Thus some fixed triple gets at least two thirds correct on any mixture of these histories. The supplement shows why attaining this error floor also against four reads requires at least 60 distinct histories. Six adaptive reads suffice for perfect agreement on this particular schedule.

The limit applies on every path. Allowing four reads on average raises the optimum to 52/60, using 232 reads. Giving the executed A count for free raises the hard-cap optimum to 56/60 on balanced requests (supplement).

### 6.2   Which program gets chosen near a tie?

All 11,040 replies parsed. With code and raw logs, Coder, Granite and Qwen3 chose the lower-risk program on 480, 487 and 482 of 960 decisions (Table 5). A rule that ignores the varying row gets 480. The best four-position rule gets 640. Integrating over the two possible requests gives 50.00%, 50.15% and 50.04% expected success, against 60% for the optimal decision. No context exceeded 36 of 60. Omitting any one task leaves 360, 363–368 and 358–364 agreements out of 720, respectively.

**Table 5.** Decisions agreeing with the lower-risk program out of 960 per presentation. Raw shows code and logs. Map replaces code with outputs. Flags gives match indicators with code. Up and Down count decisions corrected and spoiled by substituting Map for Raw. Flat counts contexts with one unchanged Raw decision across 60 histories, out of 16.

| Model | Raw | Map | Flags | Up | Down | Flat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder | 480 | 481 | 484 | 65 | 64 | 16 |
| Granite | 487 | 477 | 480 | 114 | 124 | 8 |
| Qwen3 | 482 | 481 | 480 | 97 | 98 | 13 |

On complementary pairs Granite switched toward the lower-risk program 35 times and away 28 times in 480 pairs. Qwen3 switched 15 and 13 times. Coder never switched within context.

**Repeatability.** Each profile agreed on 224 repeat pairs. Only 64 were Raw, the same four indices per block. A randomized four-position rule can fit those indices exactly and flip a fair coin elsewhere (supplement).

**Producer recognition.** Coder, Granite and Qwen3 identified the producer in 8, 9 and 8 of 16 contexts with code and 13, 15 and 16 with a dictionary. In a retrospective comparison, all 195 changed Qwen3 decisions moved toward the producer. This corrected 97 and spoiled 98. Wording and length also changed.

**Whose record matters?** We crossed all layouts on these tasks with one or nine matches per runner. When the logs disagreed, switching the name to the more reliable runner should turn inversion into following. In 256 raw pairs Qwen3 changed correctly six times and incorrectly five. Granite made 27 and 29 such changes. The paired prompts differed in token count.

**Reordering the same records.** With equal token counts Qwen3 switched programs in 972 of 1,024 pairs. After inspection we tried copying or inverting each of 40 log letters. Copying the first request predicted 1,996 of 2,048 replies but only 1,024 lower-risk choices. Seven other rules gave identical predictions.

**Fixing both histograms.** With five of each letter in both rows, policy agreement was 320, 321 and 319 of 640. A fixed decision gets 320. Granite gained five on Go and lost four on Java. No profile exceeded 24 of 40 in a context. Across all 16,829 ways to pair the rows by single exchanges without reuse, Granite made five to eight gains and always one fewer loss per 320 pairs. Each profile reproduced all 128 earlier replies byte for byte on a later day.

### 6.3   Testing a restriction on what can be read

We chose the hardest four-position imitation context per profile. Both Granite and Qwen3 yielded Go CSV. A constant per context fits Coder. For new draws, readers may use past trials and query four current positions adaptively.

We found sets of 21 and 30 histories on which every such tree must disagree with at least one and two of the original choices respectively. Sample privately and uniformly with replacement. Even conditional on a run of matches, the miss probability on the next independent draw is at least $1/21$ or $2/30$. Granite matched 76/76 and Qwen3 54/54. The respective probabilities of perfect repetition under the restriction are at most $(20/21)^{76}$ and $(14/15)^{54}$. Their sum is below 0.049. This test concerns imitation of earlier choices. Only 20 and 22 distinct histories recurred.

Global counts escape the restriction. Post hoc rules using counts and the first few letters fit all 60 original choices and every repeat per model, yet made only 30 and 32 lower-risk choices. They read no code.

## 7   Does the history help when the edit must work?

### 7.1   What the pilot found

The primary comparison missed its target (Table 6). Qwen3 preserved 67.6% with Raw and 72.5% with Masked, a loss of 4.9 points. Granite preserved 85% in both. Neither repaired any fault in either view. Always keeping preserves every working start and also repairs none. Failure even on explicit changes prevents attributing this floor to history interpretation.

**Table 6.** Outcomes on ten projects. P and R give percent preserved and repaired per 20 expected starts of each type for Masked and per 100 for Raw. Gains are Raw minus Masked in points. E is expected percent correct over 200 replies for each evidence format. Post gives both request probabilities. Told gives successes out of 40 binding requests per start type. All rows include delivery failures under the guard.

| Model | Reply | Mask P | Mask R | Raw P | Raw R | P gain | R gain | Raw E | Count E | Post E | Told P | Told R |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Pair | 82.5 | 17.5 | 84.8 | 16.8 | +2.3 | -0.7 | 50.80 | 49.80 | 56.20 | 36 | 23 |
| Qwen3 | One | 80.0 | 20.0 | 77.4 | 23.4 | -2.6 | +3.4 | 50.40 | 49.50 | 56.20 | 34 | 22 |
| Qwen3 | Edit | 72.5 | 0.0 | 67.6 | 0.0 | -4.9 | 0.0 | 33.80 | 38.75 | 36.20 | 32 | 0 |
| Granite | Pair | 95.0 | 5.0 | 95.0 | 5.0 | 0.0 | 0.0 | 50.00 | 50.00 | 53.10 | 39 | 5 |
| Granite | One | 90.0 | 10.0 | 90.0 | 10.0 | 0.0 | 0.0 | 50.00 | 50.00 | 53.40 | 39 | 9 |
| Granite | Edit | 85.0 | 0.0 | 85.0 | 0.0 | 0.0 | 0.0 | 42.50 | 42.50 | 42.50 | 34 | 0 |

**One project accounts for the entire difference.** In Python-Markdown all admitted replacements failed both behaviors. The guard rejected two of four Masked replies and one of 20 Raw replies, retaining 1 of 2 and 0.1 of 10 expected working starts. This 49-point gap becomes 4.9 across projects and 5.44 across owners. Without fallback the strict outcome never varied across Masked and five Raw rates in any of 40 contexts per model.

Across 40 contexts Qwen3 followed the producer 20 then 22 times in Pair as agreements rose from one to nine. One moved from 19 to 20 and Edit stayed at 13. Granite showed no net change. Neither profile showed a net change from four to six.

**What did a match count mean?** We separately asked for the chance of requesting A in tenths. In 200 situations per profile we expected Count to reduce Brier loss, the expected squared error against the binary request. Instead it rose from 0.25945 to 0.26145 for Qwen3 and from 0.27100 to 0.31705 for Granite. Granite gave 121 exact probabilities with Count versus 19 with Raw, yet loss grew on every project. Granite repeated the displayed tally 198 times. When B ran, A's probability was the complement. Only one of 80 non-tied B forecasts was exact.

**Changing one character.** Varying a prior, error cost or sampling rule reversed the cheaper action in 120 contexts. Two labelings gave 240 pairs. Qwen3 chose optimally on both sides of two pairs, Granite on ten. Neither profile succeeded under both labelings. Eight fields outside the history and display suffice for 460/480 correct decisions.

**Explicit requests.** Of 40 changes Qwen3 chose correctly 23 times in Pair and 22 in One. Granite did so five and nine times. From A to B, One succeeded on 20/20 and 9/20 changes. From B to A it succeeded on 2/20 and 0/20. Letters and physical changes are confounded. Edit repaired none. All 1,440 Edit replies parsed. Three said KEEP. The guard rejected 63. Of 1,374 insertions, 842 repeated the code and 233 preserved its syntax after removing documentation. The other 299 failed both contracts.

Authority was difficult to use. Two advisers with eight of ten past predictions correct disagreed. Across 40 layouts each model followed the designated desk in 78/160 decisions. Neither solved all four assignments on any layout.

### 7.2   File format can determine the outcome

On short development tasks Granite repaired six of eight starts through a fenced file and one through JSON. Coder repaired none. All 240 second-screen replies parsed. With verbal instructions Granite repaired seven of eight through a code block and one through JSON. Qwen3 repaired six in each format (Table 7).

**Table 7.** Repairs among eight faulty starts per cell in the second development screen. Every cell also preserved all eight working starts.

| User request | Delivery | Coder | Granite | Qwen3 |
| --- | --- | ---: | ---: | ---: |
| Letter | Choice | 4/8 | 8/8 | 8/8 |
| Letter | JSON | 2/8 | 2/8 | 8/8 |
| Letter | Fenced | 0/8 | 5/8 | 8/8 |
| Words | JSON | 1/8 | 1/8 | 6/8 |
| Words | Fenced | 0/8 | 7/8 | 6/8 |

Qwen3 cleared the six-repair threshold with both fenced instructions. Granite fell one short with a letter. We retained both profiles. Format affects the instructions and possible completions. Success on shorter tasks failed to carry over.

### 7.3   What a default change requires

Changing a named default passed in 15 of 16 directions on eight tasks. In `camelize` a recursive call inherited the new default and repeated on the same string. Supplying the old flag internally fixed it. Eight edits left incorrect documentation.

Without a parameter name the tool tried Boolean flips and exchanges of bases 10 and 16. Requiring a visible change to match the display isolated 15 switches. On `[3, 5, 5, 7]` descending and strict ascending order both return false. Neither release task yielded a candidate.

**Where can the tool apply?** We designed it on pilot code. Across 234 source archives selected by calendar cutoffs from 96 Python distributions, we matched 7,157 top-level function pairs by path, name and signature. Of 2,438 pairs with comparable scalar defaults, 21 in ten packages changed. None of 30 changed parameters admitted either edit. These convenience samples reveal a coverage gap. They cannot measure accuracy given a suitable edit.

**Who needs the new default?** Two clients shared 561 inputs across eight option projects and disagreed on 150. Given the option, passing it only for the migrating client met all 1,122 requests and retained all 562 selected tests. Changing the default broke 15 of 45 tests reaching those functions. In two constructed callbacks we had to forward the option. Two rules fitted after inspection passed all migrating calls and selected tests while losing every conflict for the old client.

In six functions from five release changes we tested both migration directions. Editing the named default passed direct tests in all 12 directions but disturbed 127/191 previously returning calls that omitted the option. An explicit option can also fail. In dycw-utilities 0.107.0 [36], restoring only the older `one_str` default passed 54/54 lookup checks but changed 18/54 calls to an unedited merge function. Even with `case_sensitive=False`, merging keys A and a now kept both. The internal lookup had relied on the new default.

### 7.4   How much of the request reaches the implementer?

After observing zero repairs, we asked what a better parser, veto or rewrite could recover. In 40 confirmation pairs, one character distinguishes preservation from change. Entire Edit replies, including formatting and rejected text, matched in 36 Qwen3 pairs and all 40 Granite pairs. Replacing the confirmation with a question mark changed nine and one of those replies, respectively. A reply can thus change with an order's presence yet stay fixed across opposite orders.

Give a perfect implementer only the reply and fixed prompt, withholding the varying character, call order and metadata. With identical replies in $J$ of $n$ pairs, even a lookup fitted per context on the scored replies can satisfy at most $2n-J$ orders. The bound is attainable with one success per identical pair and two per distinct pair. Requiring at least $h$ preservations allows at most $\min(n,2n-J-h)$ repairs. Randomization cannot improve the expected total.

![Figure 3. Binding orders on ten Python projects. Squares show Edit deliveries. Given only that reply and fixed context, even a perfect implementer cannot cross the diagonal. The tool uses One (circles) or the client letter (triangles). Compared with the Edit limit, One plus the tool gains on U04–U07 for Qwen3 and U03, U08 and U09 for Granite. Qwen3 loses on U10. All other comparisons tie. Post hoc counts.](figures/handoff.png)

**Figure 3.** Binding orders on ten Python projects. Squares show Edit deliveries. Given only that reply and fixed context, even a perfect implementer cannot cross the diagonal. The tool uses One (circles) or the client letter (triangles). Compared with the Edit limit, One plus the tool gains on U04–U07 for Qwen3 and U03, U08 and U09 for Granite. Qwen3 loses on U10. All other comparisons tie. Post hoc counts.

We applied a unique qualifying default change when One requested a switch, withholding the designated parameter and client letter from the tool. Qwen3 preserved 34 and repaired 16. Granite preserved 39 and repaired six. At those preservation counts an ideal decoder of Edit could repair at most ten and one respectively (Fig. 3). Sending the client letter directly to the tool preserves 40 and repairs 30.

On the two release projects each profile with the tool tied the Edit bound at 8/16, with zero repairs. All gains came from constructed defaults. No project gained for both profiles. The aggregate advantage survives all 36 two-owner deletions. Each profile ties on one of 84 three-owner deletions. With damage priced at $r$ per missed repair, best Edit loss is $J\min(r,1)$. The tool loses $6r+24$ or $r+34$. Both beat their bounds exactly when $34/39<r<2$ at equal project weights.

These bounds describe saved texts. A stochastic service that reproduces eight favorable quartets independently with probability $3/4$ can tie the tool in expectation yet repeat all favorable quartets with probability above 0.10 (supplement).

For a hidden request, group exact replies by context and view. The larger target mass per group is attainable by lookup [37]. With Posterior, One plus the tool scores 54.3% and 52.4% over 200 assignments in expectation, above the respective Edit reply bounds of 52.1% and 50%. With Raw the comparison reverses for Qwen3 (50.4% versus 51.4%) and ties for Granite (50%). A controller retaining the evidence can bypass the reply.

### 7.5   What a correct answer is worth

In Standard, Qwen3 chose a minimum-cost action in 101 of 200 situations. Granite did so in 113. Always choosing ASK would score 120. Making a reply impossible reduced ASK from 154 to 150 and from 172 to 158. Qwen3 delivered the required change on one of 20 switch tickets, Granite on none. Substituting those files for perfect switches raised mean cost from 34.66 to 63.70 points and from 32.62 to 67.50. The minimum-cost policy under perfect switching costs 22. Applied unchanged to the files, it costs 60.30 and 62.60. Always keeping costs 50.

**At equal demand for changes.** To isolate the benefit of directing a change to the right client, we added a comparison after inspecting results. Replace each ASK with a free coin that orders a switch with probability $a(1-w)$ independently of the actual request. This matches the probability of ordering that same change in that situation, a form of probability matching [38]. Replace LOG with a free keep. Leave direct decisions alone.

Given ASK, timely information yields $a(1-w)d$ repairs in expectation. The coin yields $a(1-w)^2d$. Only the coin risks damaging a working installation, with joint probability $a w(1-w)(1-u)$. Thus the net gain per ASK is

$$
V=a w(1-w)[M d+G(1-u)]-c.\tag{6}
$$

A common cost per change cancels. The calculation requires the same implementation for both policies. The coin need not be the best direct policy and the question budgets differ.

**Table 8.** Value of questions in Standard, in expected points per decision over 200 situations. Keep and Repair give gains over independent orders at the same switch probability. Net subtracts all fees, including three log queries for Granite. Errors cost 100. Post hoc analysis.

| Model | Switch | Keep | Repair | Fee | Net |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Ideal | 11.188 | 11.188 | 15.400 | +6.976 |
| Qwen3 | Files | 2.816 | 0.728 | 15.400 | -11.856 |
| Granite | Ideal | 12.632 | 12.632 | 17.500 | +7.764 |
| Granite | Files | 2.876 | 0.000 | 17.500 | -14.624 |

The paid policy wins on every project with perfect delivery and loses on every project with the files (Table 8). Always asking gives the same reversal. With no repairs the gross benefit per ASK cannot exceed the fee since $100(0.8)w(1-w)\leq20$. With perfect switches, acting directly at minimum risk costs 30, less than either observed selector.

**Does wording matter?** In a separate ticket study we varied target wording, mandatory replacement and permission to change defaults. An external stop before inspection left five of ten projects. Combining all three changes raised observed repairs from 1/10 to 2/10 for Qwen3 and 0/10 to 3/10 for Granite. Guarded preservation fell from 10/10 to 7/10 for Qwen3 and stayed at 10/10 for Granite. Ten missing pairs per comparison leave the direction unresolved.

### 7.6   When the project and client tests disagree

In Python-Markdown 60 responses match the alternative on the selected upstream tests alone but raise on the displayed string `"None"`. The alternative itself fails an upstream test. Sharing that failure can satisfy this part of our rule. In more-itertools, 36 rejected responses repeat a partial import. Retaining the original imports and taking just the function implements the opposite default on 29 of 29 calls but reverses a flag, failing 16 of 34 explicit calls and the project test. We retained the primary grades.

Substituting a function from another release of Django, packaging, Rich or tabulate broke a test in six of eight installations. In Rich the only calling test in each release rejects the intended migration. Excusing the failure leaves no calling test here.

### 7.7   A file can pass and still be wrong

PROBE designs tests from surviving variants [39]. After inspecting tests and before grading replies we introduced faults with known counterexamples in every project (Fig. 4).

![Figure 4. Number of deliberately faulty functions still accepted as successive checks are added. The 100 edits were designed with access to the original tests. The last two layers catch 25 and two further faults respectively.](figures/faults.png)

**Figure 4.** Number of deliberately faulty functions still accepted as successive checks are added. The 100 edits were designed with access to the original tests. The last two layers catch 25 and two further faults respectively.

Of 100 faulty variants, 93 passed the visible call and 21 across nine functions passed all checks. Both Pydantic releases return `phase_2go` for `phase2go`, yet a rule producing `phase_2_go` passed for both. Project tests caught two faults the input suites missed. A Jinja edit lost integer precision and a slug length check counted bytes.

Both modes passed on each of 68 new inputs. Just 13 expose all 21 faults. All 502 Qwen3 and 576 Granite Edit passes survived. Yet 88 of those Qwen3 replies and no Granite reply introduced example errors. One calls `[1, −1, 2]` sorted. Requiring working examples post hoc cost Qwen3 15 points on both Raw and Masked.

**Could stricter tests favor Raw?** Let any of the 15 distinct passing non-reference files lose credit, consistently across views and profiles. Keep all other scores fixed. Across all 32,768 such rules the largest Qwen3 preservation gain was 2.0 points guarded and 6.9 strict. No rule changed repair.

Short tests [40] also distinguish competing rules. Two names totaling 24 characters resolve 12 remaining binary choices among 45 in one Pydantic family. Two calls identify either Click release. Three separate all six surviving rules.

### 7.8   Do the results carry over to JavaScript?

With explicit orders, Qwen3 repaired 13 of 28 faulty adapters and Granite six. Their files preserved 12 and 23 of 28 working starts. Adding counts and probabilities to Raw raised expected One success on six and five of seven packages respectively. Neither gained on any package with Edit. For both models, the choice advantage was smaller on Raw than with explicit orders. Difficulty reading the log cannot explain the latter gap.

During collection, before reading adapter replies, we predicted that One plus a Boolean edit would beat the Posterior reply limit. The tool flips a unique Boolean option or keeps the adapter. A pair of identical replies costs the ideal decoder 0.8 expected successes. This happened in 51 of 56 pairs for Qwen3 and 49 for Granite. Qwen3 scored 70.4 expected successes against a limit of 60 per 112. Granite scored 64 against 61.6, tying after removing either Papa Parse or Prettier. Neither beat the Raw limit. A rule using the second column and the visible return from running the installation chose optimally on all 112 Raw situations.

**Which decisions transferred?** On Posterior, One chose both lower-risk modes in 24 of 56 Qwen3 pairs and ten Granite pairs. Edit repeated its reply in 23 and nine of those pairs. Edit delivered both lower-risk behaviors just once. That task had no such One pair. The task totals alone force zero overlap.

A ninth input removed none of 455 passing files. All 66 files with exceptions lacked an import. Restoring it after inspection recovered 46 reference modules. The other 20 used a third array format. Compared with keeping the installation on these same submissions, restoration added seven expected repairs but sacrificed 17 preservations.

**Do both orders work on one installation?** In the JavaScript study, only 3 of 28 Qwen3 installations and 1 of 28 Granite installations passed both requests. Each attained the minimum overlap allowed by the package totals. The displayed producer also changed. In Python, crossing both displays with both orders gave complete successes on 8 and 3 of 20 installations for One and none for Edit. These are post hoc checks.

## 8   Does the order survive a single default change?

A maintainer changing Click 7.0 might copy the `None` prefix from 8.3.1. Both versions print `Usage: demo [FILE]`. The edited older version prints `Nonedemo [FILE]`. Even a faithful edit of one argument can break agreement between versions.

We screened 240 Python distributions. In 202 we could compare distinct pinned releases. After source screening, 61 had eligible scalar default changes. We took one per distribution in the first 60 alphabetically (54 source namespaces). Four package names overlap earlier work. Only seven function trees agreed after masking the target default. The tasks test declared bindings, including methods and internal functions. Independent human assessment is pending.

**Separate the order from the value.** We balanced installed release and displayed binding across projects. We crossed both labelings with opposite tickets, hidden tickets at one and nine matches, and a masked history. The client supplied one letter or none. The Literal prompt requests a Python literal. Switch constrains the reply to a letter that a tool maps to the literal. The second interface was added after synthetic development, before release collection. Both reveal the parameter and both literals.

**Table 9.** Release defaults in 60 Python distributions. Keep and Change count successes per 120 explicit orders of each type. All four requires both orders under both labelings. Identical counts exact reply matches per 120 opposite pairs. Reversal requires both optimal implicit choices under both labelings. Gain compares expected Raw and Masked accuracy in percentage points with a project bootstrap interval.

| Profile | Reply | Keep | Change | All four | Identical | Reversal | Gain (pp) | 95% interval |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Literal | 101 | 85 | 28 | 23 | 0 | -6.8 | [-11.6, -2.1] |
| Qwen3 | Switch | 118 | 111 | 50 | 11 | 0 | -0.3 | [-2.3, +2.0] |
| Ministral | Literal | 0 | 0 | 0 | 67 | 0 | +0.0 | [+0.0, +0.0] |
| Ministral | Switch | 60 | 60 | 0 | 120 | 0 | +0.0 | [+0.0, +0.0] |

**What the comparison tests.** A project passes the explicit test only if it serves both orders under both labelings (Table 9). The separate control requires 75% each on keeping and changing. It can pass even with one mistake on every project. For hidden tickets the more likely target has probability 0.9. A majority of any three cards always identifies it. Thus failures are informative even though success requires no code reasoning. Intervals resample projects 10,000 times with replacement. The supplement groups shared namespaces as a sensitivity check.

**Orders and evidence diverged.** Qwen3 4B passed all four explicit orders on 28 installations with Literal and 50 with Switch. Thirty passed only with Switch and eight only with Literal. The paired difference was 36.7 percentage points (95% namespace resampling interval 21.0 to 52.6). A more permissive parser fixed before collection raised Literal to 32. Ministral 3 3B supplied no valid strict literals. With Switch every reply was valid, yet every pair of opposite orders elicited identical text.

Only Qwen3 Switch passed both 75% controls under the primary rules. Even there, none of the 60 installations passed the reversal test. Showing the history changed expected accuracy by −0.33 points (interval −2.33 to 2.00). This result separates responding to an explicit instruction from using the evidence. The interval allows small effects in either direction. The instructions, response grammar and collection times changed together.

**Interrupted collection.** We stopped for host workload concerns after 2,670 of 3,600 planned release replies. We report the four complete series descriptively. Qwen2.5-Coder 7B passed all four orders on 3 of the first 27 installations. Its full count lies between 3 and 36 of 60. One request had no recorded outcome. The remaining 329 and all 600 Granite requests were unstarted. The 240 synthetic development replies are separate.

**Does the change reach a caller?** A deterministic tool preserved 120/120 files byte for byte and switched the targeted binding in 120/120 directions. We separately ran two inputs each for twelve selected packages. Of 24 inputs, ten lacked a complete trace and one produced an exception on a reference. On five with different returns, swapping defaults matched the opposite release in 8/10 directions. On eight with equal returns, it broke agreement in 4/16 directions. All 56 explicit override comparisons on the fourteen fully traced inputs stayed unchanged.

## 9   Implications and limits

Keep a client's instruction available to the tool applying a change. For a trace, record how the program was selected. A display alone gives no calibrated value for $q$. Reverse the required behavior and check whether the downstream system can distinguish the resulting messages. Clarification and selective prediction separate asking or withholding from acting [24, 41]. Charge for delay and failed implementation too.

**Internal validity.** Rematching controls the display. Screening, example reuse and separate time blocks remain. Dropping one interface or the largest configuration contrast still leaves positive original contrasts for two or more settings on each retained interface. Without retrospective comparisons the large same-display result disappears. The small initial panel remains.

**Construct and external validity.** Real reports may omit the selection process. Menus omit localization and debugging. Eight Python defaults are counterfactual. Adapter size and task change across languages. Even the gain in lower-risk One choices from Raw to Posterior concentrates on adapters favoring B (+23 and +10 of 56, versus +1 and −1 for A). Two-person review of requirement plausibility remains pending.

**Overlap.** The earlier inventory contains 64 pairs across 29 projects. Six adapters repeat pilot material. Three programs repeat another implementation. Click and Jinja share an owner.

**Statistical validity.** The ten Python projects represent nine owners. Repeating a history adds no independent project. The supplement illustrates how power depends on assumptions about owners. Each development cell has only eight trials per start class. Profiles ran at different times.

## 10   Conclusion

A log records what ran. A client order specifies what should run. Test the same installation under both orders and report how often both succeed. If opposite orders elicit identical replies, downstream code cannot reconstruct the distinction from those replies alone. Retain the order through delivery and test the caller even after a correct local change.

## 11   Data availability

The archive contains rosters, replies, execution receipts and offline recounts. Replay checks scoring conditional on the receipts. It cannot authenticate collection. Content may permit identification. Third-party terms apply. Obtain weights and dependency archives separately.

## Acknowledgments

OpenAI Codex (GPT-6) and its parallel agents generated or revised text throughout the manuscript and supplement, including the abstract. They developed protocols, code, statistical analyses and chart programs, ran experiments, checked sources and conducted internal AI reviews. The Study Design section describes the models under evaluation separately. Author verification of the text and sources, individual contributions, funding, competing interests and distribution terms remains pending.

## References

[1]  simonarcher99, “[Bug in to_snake alias generator in Pydantic V2.8](https://github.com/pydantic/pydantic/issues/9811),” Pydantic issue 9811, 2024.

[2]  Pydantic, “[Pydantic v2.8.1](https://github.com/pydantic/pydantic/releases/tag/v2.8.1),” Release notes, 2024.

[3] E. J. Weyuker, “[On Testing Non-Testable Programs](https://doi.org/10.1093/comjnl/25.4.465),” The Computer Journal, vol. 25, no. 4, pp. 465–470, 1982.

[4] E. T. Barr, M. Harman, P. McMinn, M. Shahbaz, and S. Yoo, “[The Oracle Problem in Software Testing: A Survey](https://doi.org/10.1109/TSE.2014.2372785),” IEEE Transactions on Software Engineering, vol. 41, no. 5, 2015.

[5] S. Jha, S. Gulwani, S. A. Seshia, and A. Tiwari, “[Oracle-Guided Component-Based Program Synthesis](https://doi.org/10.1145/1806799.1806833),” ICSE, pp. 215–224, 2010.

[6] T. Yuviler and D. Drachsler-Cohen, “[ExPairT-LLM: Exact Learning for LLM Code Selection by Pairwise Queries](https://doi.org/10.1609/aaai.v40i41.40755),” Proceedings of the AAAI Conference on Artificial Intelligence, vol. 40, no. 41, pp. 34557–34565, 2026.

[7] Y. Pu, K. Ellis, M. Kryven, J. Tenenbaum, and A. Solar-Lezama, “[Program Synthesis with Pragmatic Communication](https://proceedings.neurips.cc/paper/2020/hash/99c83c904d0d64fbef50d919a5c66a80-Abstract.html),” Advances in Neural Information Processing Systems, vol. 33, 2020.

[8] Y. Pu, S. Vaduguru, P. Vaithilingam, E. Glassman, and D. Fried, “[Amortizing Pragmatic Program Synthesis with Rankings](https://proceedings.mlr.press/v235/pu24c.html),” Proceedings of the 41st International Conference on Machine Learning, vol. 235, pp. 41221–41234, 2024.

[9] J. Zhang, K. Jiang, and G. Lu, “[What Counts as Evidence? Epistemic Cue Utilization in Large Language Models](https://arxiv.org/abs/2610.12788v1),” arXiv:2610.12788v1, preprint, 2026.

[10] M. Pournemat et al., “[Reasoning Under Uncertainty: Exploring Probabilistic Reasoning Capabilities of LLMs](https://aclanthology.org/2026.emnlp-main.37/),” Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing, pp. 811–829, 2026.

[11] M. Chu and J. Huang, “[Can LLMs Trust Appropriately? Evaluating Calibrated Reliance on Imperfect Partners](https://arxiv.org/abs/2610.34107v1),” arXiv:2610.34107v1, preprint, 2026.

[12] Y. Xiang, H. Yan, L. Gui, and Y. He, “[Addressing Order Sensitivity of In-Context Demonstration Examples in Causal Language Models](https://doi.org/10.18653/v1/2024.findings-acl.386),” Findings of ACL, pp. 6467–6481, 2024.

[13] M. N. Rafi, D. J. Kim, T.-H. Chen, and S. Wang, “[Order Matters! An Empirical Study on Large Language Models' Input Order Bias in Software Fault Localization](https://doi.org/10.1145/3744916.3764524),” Proc. ICSE, 2026.

[14] X. Luo et al., “[Success is in the Details: Evaluate and Enhance Details Sensitivity of Code LLMs through Counterfactuals](https://arxiv.org/abs/2505.14597v1),” arXiv:2505.14597v1, preprint, 2025.

[15] A. Bilous, V. Lytvyn, P. Pukach, and Z. Rybchak, “[Context Selection as a Partial Order: A Blackwell Framework and Verified LLM Evidence](https://doi.org/10.3390/make8100336),” Machine Learning and Knowledge Extraction, vol. 8, no. 10, Art. 336, 2026.

[16] M. Singhal, T. Aggarwal, A. Awasthi, N. Natarajan, and A. Kanade, “[NoFunEval: Funny How Code LMs Falter on Requirements Beyond Functional Correctness](https://proceedings.colm.cc/paper_files/paper/2024/hash/c85107521f0565bf3d6bb6bb14a9eec8-Abstract-Conference.html),” First Conference on Language Modeling (COLM 2024), 2024.

[17] J. Kim, “[Inducing Code Change in LLM Self-Debugging: Effects on Program Repair](https://doi.org/10.3390/ai7100392),” AI, vol. 7, no. 10, Art. 392, 2026.

[18] J. Kim, “[Understanding Regression in Code Self-Refinement: A Study of Refinement Protocols Without Execution Feedback](https://doi.org/10.3390/ai7100416),” AI, vol. 7, no. 10, Art. 416, 2026.

[19] H. Usami, K. Hara, A. Tsuboi, and N. Matsuda, “[From Candidate Admission to Task-Level Return: Auditing LLM-Generated Code under Execution Contracts](https://arxiv.org/abs/2610.24609v1),” arXiv:2610.24609v1, preprint, 2026.

[20] X. Gao, J. Yang, and Q. Yang, “[Looping Is Not Reliability: State-Bound Evidence and Typed Revision Contracts for Agentic Code Repair](https://doi.org/10.1145/3843282.3844438),” Proceedings of the 1st International Workshop on Agentic AI for Next-Generation Software Development (AgenticDev 2026), pp. 100–110, 2026.

[21] T. Gloaguen, N. Mündler-Sasahara, M. N. Müller, V. Raychev, and M. Vechev, “[Coding Agents Don't Know When to Act](https://proceedings.colm.cc/paper_files/paper/2026/hash/b328c5bd9ff8e3a5e1be74baf4a7a456-Abstract-Conference.html),” Third Conference on Language Modeling (COLM 2026), 2026.

[22] S. E. Farrag, “[What Do Explanations and Fixes Add to LLM Code Review? A Replication on Audited Benchmarks](https://arxiv.org/abs/2611.39209v1),” arXiv:2611.39209v1, preprint, 2026.

[23] Y. R. Dong et al., “[Value of Information: A Framework for Human–Agent Communication](https://doi.org/10.18653/v1/2026.acl-long.1987),” ACL, pp. 42879–42896, 2026.

[24] Z. Fang et al., “[ClarifyCodeBench: Evaluating LLMs on Clarifying Ambiguous Requirements for Code Generation](https://arxiv.org/abs/2607.00711v2),” arXiv:2607.00711v2, preprint, 2026.

[25] M. Z. Haque, S. Afrin, and A. Mastropaolo, “[Does One Question Suffice? Single-Turn Clarification for Underspecified Code Generation](https://arxiv.org/abs/2612.17115v1),” arXiv:2612.17115v1, preprint, 2026.

[26] A. Rajput and A. Vogelstein, “[Pareto-Dominant Clarification: Post-Training Coding LLMs via PPO-Lagrangian Budget Constraints](https://arxiv.org/abs/2610.04089v1),” arXiv:2610.04089v1, preprint, 2026.

[27] C. Richter, J. Shakya, A. Akli, J. J. Wu, and M. Papadakis, “[ClarifySDK: A Benchmark and Development Kit for Coding Assistants that Ask Questions](https://arxiv.org/abs/2612.04314v1),” arXiv:2612.04314v1, preprint, 2026.

[28] Z. R. Tam, C.-K. Wu, Y.-L. Tsai, C.-Y. Lin, H.-y. Lee, and Y.-N. Chen, “[Let Me Speak Freely? A Study On The Impact Of Format Restrictions On Large Language Model Performance](https://doi.org/10.18653/v1/2024.emnlp-industry.91),” Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing: Industry Track, pp. 1218–1236, 2024.

[29] I. Y. Lee, L. D'Antoni, and T. Berg-Kirkpatrick, “[The Format Tax: Separating the Cost of Requesting Structure from the Cost of Enforcing It](https://proceedings.colm.cc/paper_files/paper/2026/hash/ccf4d038975434f974374fcc18119e4d-Abstract-Conference.html),” Third Conference on Language Modeling (COLM 2026), 2026.

[30] Z. Qi, F. Long, S. Achour, and M. Rinard, “[An Analysis of Patch Plausibility and Correctness for Generate-and-Validate Patch Generation Systems](https://doi.org/10.1145/2771783.2771791),” ISSTA, 2015.

[31] H. Ye, M. Martinez, T. Durieux, and M. Monperrus, “[A comprehensive study of automatic program repair on the QuixBugs benchmark](https://doi.org/10.1016/j.jss.2020.110825),” Journal of Systems and Software, vol. 171, Art. 110825, 2021.

[32] C. F. Manski, “[Partial identification with missing data: concepts and findings](https://doi.org/10.1016/j.ijar.2004.10.006),” International Journal of Approximate Reasoning, vol. 39, no. 2–3, pp. 151–165, 2005.

[33] R. Brier and D. Bryant, “[On the Steiner Quadruple System with Ten Points](https://bica.the-ica.org/Volumes/91/Reprints/BICA2020-20-Reprint.pdf),” Bulletin of the Institute of Combinatorics and its Applications, vol. 91, pp. 115–127, 2021.

[34] V. Iyer, A. Tal, and M. Whitmeyer, “[Junta Distance Approximation with Sub-Exponential Queries](https://doi.org/10.4230/LIPIcs.CCC.2021.24),” 36th Computational Complexity Conference (CCC 2021), vol. 200, pp. 24:1–24:38, 2021.

[35] E. Demirović et al., “[MurTree: Optimal Decision Trees via Dynamic Programming and Search](https://www.jmlr.org/papers/v23/20-520.html),” Journal of Machine Learning Research, vol. 23, no. 26, pp. 1–47, 2022.

[36]  dycw, “[Change case_sensitive=False by default across all functions](https://github.com/dycw/python-utilities/pull/1236),” Python Utilities, pull request 1236, 2025.

[37] M. S. Alvim, K. Chatzikokolakis, C. Palamidessi, and G. Smith, “[Measuring Information Leakage Using Generalized Gain Functions](https://doi.org/10.1109/CSF.2012.26),” IEEE 25th Computer Security Foundations Symposium, pp. 265–279, 2012.

[38] D. Russo and B. Van Roy, “[An Information-Theoretic Analysis of Thompson Sampling](https://www.jmlr.org/papers/v17/14-087.html),” Journal of Machine Learning Research, vol. 17, no. 68, pp. 1–30, 2016.

[39] C. Li, Y. Xu, Z. Wang, S. H. Tan, and T.-H. Chen, “[Probe to Generate: Program Variant-Guided Test Augmentation for Repository-Level Repair Benchmarks](https://doi.org/10.1145/3832783.3837534),” Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering, pp. 3023–3035, 2026.

[40] A. Chander, D. Dhurjati, K. Sen, and D. Yu, “[Optimal Test Input Sequence Generation for Finite State Models and Pushdown Systems](https://doi.org/10.1109/ICST.2011.64),” Fourth IEEE International Conference on Software Testing, Verification and Validation, pp. 140–149, 2011.

[41] Y. Geifman and R. El-Yaniv, “[Selective Classification for Deep Neural Networks](https://proceedings.neurips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html),” Advances in Neural Information Processing Systems, vol. 30, 2017.
