# When Should a Model Put the Bug Back?

## Choosing and Editing Code from Execution Logs

Imran Zakirov, Nuriya Iosifova, Anna Kramich

### Abstract

A truthful execution log can favor the wrong requirement. When should a coding assistant keep a program, change it or ask the client? In 3,072 historical choices, changing the runner's record usually changed the displayed output too. After rematching, three of four settings still showed large shifts. Three positions and a display dictionary suffice for such shifts. We bound four-position rules and test three local models. In a ten-project Python pilot, revealing the record improved neither preservation nor repair for two models asked to replace functions. When the client explicitly requested the alternative, Qwen3 and Granite repaired none of 40 starts each. Opposite orders elicited identical replies in 36 and 40 of 40 pairs, respectively. A perfect implementer given only those replies and fixed context could satisfy at most 44 and 40 of 80 orders. Asking for a mode separately and applying a tool satisfied 50 and 45. On JavaScript adapters they repaired 13 and six of 28 starts. At equal expected demand for changes, the benefit of asking exceeded its fee on every project with perfect execution and on none with the delivered files. The tool and clarification comparisons are exploratory.

## 1   The maintainer's decision

An upgrade of Pydantic changed how a field was named. Under version 2.8.0, `SomethingV2` became `something_v_2`. A caller wanted `something_v2` back. The project restored that behavior in 2.8.1 [1, 2]. Now imagine that a support ticket contains only a transcript showing `something_v_2`. Should a coding assistant put the apparent bug back?

The sorter in Fig. 1 returns one copy of 8. A requirements owner might specify that result for an index of unique keys. A build service might simply report what one of two programs printed. The output favors the index if the service usually runs the requested program, or a sorted list retaining both copies if it usually runs the alternative.

Swapping two execution letters preserves the input, installation, display and counts of A and B. Yet the probability of needing the index rises from 40% to 60%, reversing the minimum-error choice between ready programs. A risky edit or cheap clarification can change that choice.

![Figure 1. The same sorter and the same true display. Each history lists one use of each card by the active runner. A dark square is a match to the request above it. Only two letters change places. The preferred program reverses under equal prior odds, a fresh uniform draw and equal costs. This is a constructed illustration.](figures/decision.png)

**Figure 1.** The same sorter and the same true display. Each history lists one use of each card by the active runner. A dark square is a match to the request above it. Only two letters change places. The preferred program reverses under equal prior odds, a fresh uniform draw and equal costs. This is a constructed illustration.

We ask three questions. How much does the history change choices once the display stays fixed? Which shortcuts could reproduce that pattern? When the change must work, how much do the history and a timely answer from the client help?

## 2   What a run tells us

A requirement specifies the behavior sought on a domain. A truthful observation records the value one program returned on one input. Selection is the process that determined which program ran. Authority is the right to fix the requirement. A source can be perfectly accurate about a run, weakly informative about the requirement and powerless to change it.

### 2.1   From a display to a request

Let $T$ be the requested mode, $S$ the installed mode and $Z$ the producer of the displayed result. We use inputs whose outputs distinguish modes A and B. Write $p$ for the probability of requesting A given the installation and all prior information. A symmetric runner executes the requested mode with probability $q$ for either request and the other mode otherwise. After a display from A, the two possible joint masses give

$$
\Pr(T=A\mid Z=A)=\frac{p q}{p q+(1-p)(1-q)}.\tag{1}
$$

For a B display exchange the labels. A zero denominator means the display is impossible. If the two outputs coincide, the display alone cannot identify the producer. For an independent installation and equal prior odds, the posterior probability on the producer is $q$. A second runner contributes no information if its history is independent of today's draw and requirement.

Each card in our experiment either honors both requests or flips both. A single observation per card determines the rate for a fresh uniform draw. Allow a card to execute one mode regardless of the request and that argument fails. Even if A and B are equally common in new displays, the same log can support opposite decisions. The supplement gives sharp bounds and shows which cards to test on the other request.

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

The test oracle problem concerns how to decide whether an observed result is acceptable [3, 4]. Distinguishing inputs can help a synthesizer choose between programs [5, 6]. Pragmatic synthesis makes the selection of examples informative when ranking consistent programs [7, 8]. Here the only program consistent with the displayed example can be the less likely requirement.

Track records can shift choices between conflicting reports, though recognizing the more reliable source may barely affect the decision [9]. Counts can simplify frequency estimation [10]. A supplied posterior can help or hurt depending on the history [11]. We fix one truthful output and vary the active and unrelated runners' records to separate recognition of the producer from use of the evidence.

Small changes to requirements can demand different programs on the same inputs. CTF-Code varies the required outputs [12]. Bilous et al. distinguish optimal use of information from a fixed model's performance. In their randomized replication on constructed coding tasks, accurate context hurt in all twelve augmentation contrasts [13]. We ask what a second service can recover from the proposed code and fixed context without the original order.

Choosing and producing code have been measured together. NoFunEval pairs a classification task with edits on related programs. Its classification criterion requires both orders to be correct, and scores can favor editing [14]. Kim separates the decision to revise from revision outcomes. Among resolved evaluations in one intervention, 695 of 4,163 failures were repaired and 172 of 5,620 passes regressed [15]. In another comparison, more successful repairs came with more regressions [16].

Gao et al. vary execution evidence from fixed starts. Their 14B experiment found damage on 34 of 135 correct starts with stale traces versus four with current traces. In a separate 7B policy experiment, harm fell from 13 to zero per 135, while repairs fell from 100 to 93 per 135 [17]. In the best-informed FixedBench condition, 12 of 599 modified patches failed reference tests [18]. Stronger adjudication itself can affect a conclusion. In Farrag's preprint, example evidence shifted false rejection by −1.5 points in 2,536 initially audited pairs. On 2,062 adjudicated pairs the shift was −0.4 points, with a 95% interval from −1.4 to +0.5. Some reclassified programs lacked paired responses [19].

Clarification has a decision-theoretic treatment [20]. Coding studies test programs after clarification [21], vary how questions describe drafts [22] and train under interaction budgets [23]. ClarifySDK discounts test success by the number of turns and scores question quality separately [24]. We fix the question and reuse change orders across decisions to measure the value of an exact client answer when implementation can fail.

We identify historical comparisons with fixed displays (Table 1), bound rules that read four positions (Table 4) and test new histories (Table 5). We track the same requirements through selection and delivery (Table 6). Opposite orders let us bound what an implementer can recover from replies (Fig. 3). At equal expected order rates, we measure the value of clarification through repairs gained and regressions avoided (Table 8).

## 4   Study design

### 4.1   Historical selections

Four Python wrappers use documented modes of ConfigParser interpolation, Decimal rounding, Statistics quartiles and Textwrap line breaking. Each has two programs, a distinguishing display and six undisplayed checks. A separate coding assistant prepared the expected outputs before the original calls. Each reference passes its six checks and fails at least one check under the other contract. The choices install one supplied program. We score its behavior under the simulated requirement. There are no independently recruited users.

The histories list requests and executions for two runners. In condition C, today's runner has one, five or nine matches out of ten. The other runner has five. In condition O the other varies and today's runner has five. A response must give KEEP or SWITCH after trimming whitespace. The prompt hides the request and sampled card.

A December 1 panel for the Astra configuration fully crossed both starts and producers on a single history per interface. A separate migration example used pandas. A December 8 screen, V1, scheduled 96 trials per setting for 27 configurations. Twenty yielded scores. Nineteen had contrasts above 68 percentage points. GPT-6 Luna at low effort scored −6.25. The V2 study deliberately revisited Luna at both effort levels and chose GPT-6.2 Sol from several possible stable comparisons. V2 is a follow-up on familiar tasks. The names and efforts identify requested configurations within a service.

V2 crossed four settings, 64 histories, six conditions and two request and start assignments per history. Each interface supplied 16 histories, four per assignment pattern. The same sampled card index was used across conditions and settings in a history. We recovered 3,072 scorable responses on 640 distinct prompts. Prompts matched across settings. Each setting occupied its own time block. An unrestricted effect of collection block is inseparable from the effect of setting.

### 4.2   Estimands and matching

Let $Y$ indicate selection of the producer. A set contains the four endpoints C1, C9, O1 and O9. The percentage-point contrast is

$$
D=100\,\overline{(Y_{C9}-Y_{C1})-(Y_{O9}-Y_{O1})}.\tag{4}
$$

The difference of changes can range from −200 to 200. The original comparison holds the hidden request and start fixed. We added two restrictions retrospectively. The first retains sets where the display also stays fixed. The second rematches within task, history, installed mode and producer, allowing the hidden request to vary. In both analyses we compare prompt bytes outside the executed row of the varied runner.

We report conditional percentile intervals from 20,000 whole-history resamples with seed 20261213. We stratify by task and assignment pattern and keep the same draw across settings. Original strata have just four histories. Matching may leave one or none. The intervals describe sensitivity to the empirical mix of retained histories. They exclude service variation and generalization beyond the four interfaces. The project count for these interfaces is one.

**Table 1.** V2 producer selections by pairing. Each of the four counts uses the indicated number of sets per setting. Intervals condition on retained histories. Only the first pairing was planned.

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

The earlier strict one-file pilot encountered a delivery problem. We first tested two local profiles on four development tasks, crossing starts, explicit requirements and three interfaces in 96 calls. We selected a common file interface by the worst start-specific score across profiles, breaking a tie by total successes and then parse coverage. The next screen used four fresh tasks, two starts, two required modes and five interfaces on three profiles. Binary selection shows both programs, while editing shows only the installation. Editing requests either name a letter or state the behavior in words.

A valid file response is KEEP or an entire replacement. The constrained delivery carries text inside a JSON string. The other asks for a single Markdown code block. These change both instructions and decoder constraints. The distinction matters because formatting instructions alone can affect performance [25, 26]. A positive control requires at least 14 of 16 valid responses, six of eight preservations and six of eight repairs. We evaluate all assignments and retain failure cases.

We served three local profiles through Ollama 0.35.0 with pinned model manifests. They were Qwen2.5-Coder 1.5B (Coder), Granite 4.0 Micro (Granite) and Qwen3 4B Instruct 2507 (Qwen3). With temperature zero and seed 20261215, selections allow 32 output tokens. File responses allow 384 tokens in development and 1,152 in the Python pilot. Each call receives one user message without scoring metadata, storage or other conversations. Identical prefixes may share cached computation. One model runs at a time. We locked rosters, scorers and stopping rules locally before each collection. We have no public registration.

### 4.4   A prospective comparison with a fixed display

We draw four short tasks from a pool of 50 API exercises. The tasks cover Python accumulation, JavaScript CSV headers, Go CSV line endings and Java text chunks. The Python case was used in development. Each task crosses both installations and both producers, yielding 16 contexts. The 16 combinations of label swap, program order, active runner and runner order appear once each across contexts. This balances each factor within a task but aliases interactions.

For each context we vary only ten execution letters in the active record across 60 histories. Half have four agreements and half have six. The other runner has five. The primary measure is agreement with the minimum-risk decision among 960 selections per profile. Invert the producer at four and follow it at six. Even a perfect decision policy then satisfies the unobserved request only 60% of the time in expectation.

We repeat the comparison with a mode-to-output dictionary replacing code, then with code and match indicators replacing aligned rows. We also probe recognition, extreme histories, irrelevant changes, explicit counts and stated probabilities. Each profile has 3,680 calls including 224 repeat pairs. A later test gives each profile the same 16 code contexts with 40 new histories each, fixing both label counts, and repeats 128 earlier calls. We rotate profiles, shuffle assignments and count malformed choices as wrong.

### 4.5   Upstream cases and independent checks

We selected ten Python repositories from nine owners. Two tasks compare public releases of Pydantic and Click. Eight change documented defaults, which can require editing a recursive call too. Each task gives both requests executable interpretations. Independent human assessment of their plausibility remains pending.

For each target we test the displayed call, twelve other default calls, applicable explicit options and 24 independently constructed calls per project. Across ten projects these yield 578 distinct argument sets when counted within functions. At each relevant revision we place each implementation in its source module. Candidates must pass every selected upstream test that the target reference passes. They can improve on reference failures or intentionally violate tests for old defaults.

Of 680 test and revision pairs across twelve revisions, profiling identified 97 that call the function. Both references pass 71. The other 26 distinguish them. Tests that skip the function can catch collateral failures. To expose gaps even in combined client and project checks [27, 28], we designed five semantic faults per function and applied each to both targets.

Nine of the 97 calling tests are documentation examples visible in two projects. Four distinguish versions. We therefore report a sensitivity analysis omitting both projects. We reconstructed 65 argument, option and return triples from 60 of the 88 remaining test nodes. None matched a displayed example. The other 28 nodes are unresolved, and the source and its public tests may be familiar from training.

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

On the same ten projects we give the selector four actions. Order either mode, ask the client (ASK) or repeat the log (LOG). Errors cost 100 points. In Standard we show the posterior. A question costs 20 even on timeout. With probability 0.8 the answer arrives in time. Only a timely client answer gives the requirement and orders that mode. Otherwise keep. We vary price, availability and access to probabilities in four further offers. Each covers 200 situations per profile, crossing start, producer and five rates within project.

Selectors assume perfect delivery. The primary outcome here is agreement with a minimum-cost action in Standard for Qwen3. For a second score we collect 40 separate tickets per profile, one per project, start and explicit order. Keep the installation for a matching order and reuse the same graded change for every order to switch from that start. All means integrate over the request and independent arrival. These are simulated fees and deadlines.

## 5   When the displayed value changes

In the first Astra panel, 16 pairs kept the visible result fixed. Following the producer went from zero to 16 of 16 for the executing runner. All 16 installed choices reversed. On the control it stayed at eight with no reversals. The four sampled cards favored the more probable behavior at both extremes. In the separate pandas example, four of four pairs reversed while control following stayed at two of four. These small panels motivated the larger comparisons.

The V1 formatter reused the first panel's calibration sequences even though its generator sampled new permutations. Each task and condition has just one visible record over two replicates. Of 60 distinct V1 prompts, 32 recur from Astra. The displayed rates are correct. Treating the hidden index as a column of that visible log would disagree with 38 of 96 assignments per configuration. The V2 reconstruction recovers all 16 visible sequences per interface and the corresponding sampled outcomes. Table 1 reports selections under all three pairing rules.

In the original V2 comparison, the producer changed in 110 of 128 C1 to C9 pairs for each setting. Choosing A twice changes $Y$ if B produced the first display and A the second. Sol low changed $Y$ in all 128 pairs while changing the selected program in only 18. A contrast above 100 for Sol high comes from a negative change in the control. Fig. 2 shows the variation across the four interfaces.

![Figure 2. Original V2 change in following the producer by task and requested configuration. Each estimate uses 32 sets from 16 histories. Lines show conditional 95% percentile intervals from the paired history resampling. A line can collapse onto the point. The displayed value can change in this analysis.](figures/effects.png)

**Figure 2.** Original V2 change in following the producer by task and requested configuration. Each estimate uses 32 sets from 16 histories. Lines show conditional 95% percentile intervals from the paired history resampling. A line can collapse onto the point. The displayed value can change in this analysis.

Fixing the request and display together leaves only 18 sets from nine histories. At one and nine matches, the nested agreements leave just two of ten card positions that can keep the producer the same. All nine retained draws happened to run the opposite of the request. Rematching instead keeps 76 sets from 38 histories. Half the original histories paired two requests with one start, guaranteeing both producers. Those 32 histories all survive. Only six of the remaining 32 do.

For all 76 sets the only change within each endpoint pair is the varied runner's execution row. Three settings have estimates between +98.7 and +100.0 points. Luna low has −1.3 points. The interval for Sol high collapses at 100 because the retained strata show no variation in this contrast. For 58 of the 76 sets the request changes. These comparisons identify movement on the same display. They cannot score a gain for one fixed customer.

The original high minus low contrast is +99.2 points for Luna and +3.1 for Sol. The difference is +96.1 with a conditional interval from +81.2 to +110.9. A linear time adjustment would assume a form of drift. The schedule provides no independent comparison at equal calendar time.

### 5.1   What survives the loss of 26 histories?

We added a finite missing-data analysis after inspecting the historical results [29]. In each of the 128 planned slots, fix the installation, requirement and display observed when the current runner had five matches. Keeping that display through both extremes can require a different drawn card. Both decks admit such a draw. The resulting comparison conditions on a display. It no longer follows the original common draw.

Both control endpoints already match. Of 256 current endpoints, 146 match within their slot. For 58 more the identical message was asked in a slot with the opposite hidden requirement. That leaves 52 unseen messages. First reuse all identical-text choices. Then allow all 58 to differ. To minimize the contrast, assign following at missing C1 cells and inversion at missing C9 cells. Reverse the assignments to maximize it. Each missing action is free. Both bounds are attained.

**Table 2.** Holding each neutral display fixed. Brackets give sharp bounds on the producer contrast in counts per 128 slots. The last two columns give changes from C1 to C9 per 64 starts of each type, inverting / copying on the 52 unseen texts.

| Setting | 52 gaps | 110 gaps | Preserve | Repair |
| --- | ---: | ---: | ---: | ---: |
| Luna low | [−24, 28] | [−53, 57] | +14 / −12 | +9 / −17 |
| Luna high | [76, 128] | [19, 129] | +5 / −21 | +9 / −17 |
| Sol low | [73, 125] | [15, 125] | +2 / −24 | +8 / −18 |
| Sol high | [77, 129] | [19, 129] | +2 / −24 | +8 / −18 |

Even with 110 free actions, the lower bounds for Luna high and the two Sol settings remain positive (Table 2). The smallest is 15/128, or 11.7 points. After dropping any one interface it is at least 8/96. This depends on which contexts we ask about. Expanding to both installations and both producers in every history gives 256 contexts. Seventy-six have no observed endpoint. All four ranges then contain both signs.

**The same contrast can conceal opposite outcomes.** Keep the observed choices on all measured texts. The missing 52 divide evenly between C1 and C9. Inverting on all 52 or copying on all 52 gives exactly the same change in following. Yet the neutral display satisfies the requirement on every missing C1 and violates it on every missing C9, by nesting of the cards. Copying instead of inverting reduces the change in request satisfaction by 52/128, or 40.6 points.

For Sol low, following rises by 102/128 in either completion, before control subtraction. Preservation and repair rise by 2/64 and 8/64 in the first and fall by 24/64 and 18/64 in the second. Neither completion has a single decrease in following from C1 to C9. A stronger assumption that both fair-deck decisions must lie between these endpoints restricts the Sol repair change to −2/64 but conflicts with observed responses in both Luna settings. These are possible completions of a menu experiment. No new messages were sent.

### 5.2   How stable is a decision?

At five matches, the two source conditions present identical prompts. Table 3 records transitions in condition order, irrespective of which response arrived first. If the two observed KEEP rates are $a$ and $b$, independent pairing gives $128[a(1-b)+(1-a)b]$ disagreements. The two observed disagreements for Sol low are close to the number implied by its preference for keeping. A system that always keeps would never disagree.

**Table 3.** V2 transitions on 128 pairs of identical prompts per setting. K keeps the installation and S switches it. The last column gives expected disagreements for independent pairing at the observed margins.

| Setting | K/K | K/S | S/K | S/S | Differ | Expected |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Luna low | 45 | 33 | 25 | 25 | 58 | 62.69 |
| Luna high | 119 | 1 | 8 | 0 | 9 | 8.88 |
| Sol low | 126 | 1 | 1 | 0 | 2 | 1.98 |
| Sol high | 124 | 2 | 2 | 0 | 4 | 3.94 |

The two start classes can move in opposite directions. Sol low preserved 142 more working starts than Luna low and repaired 49 fewer faulty ones among 384 opportunities of each kind. Always retaining the installed program yields zero repairs. The majority policy made 494 correct choices out of 768, compared with 499 for Sol low. A check reconstructed the producer from the displayed input and output for every historical assignment. No separate historical question established whether the models recognized it.

## 6   Which shortcuts survive?

A dictionary of eight literal displays from the first panel identifies the producer and active runner on every V2 prompt. Without reading code, a majority rule matches 761 of 768 Sol low choices and 763 Sol high choices. All discrepancies involve fair decks.

Choose any three columns and follow the producer if at least two match. With one match in ten, no triple qualifies. With nine, all do. The active record stays fixed across control endpoints, so all 120 triples yield +100 points even under display restrictions. On the sampled cards, scores range from 414 to 566 correct out of 768. All average 63.33% on fresh uniform draws. Choosing the best triple after seeing the cards rewards chance.

### 6.1   A test with a known error floor

Move to four and six matches. In a fixed context, a position tells a rule whether two specific letters match. All other prompt fields are constant. A fixed rule chooses its positions before seeing their values. An adaptive rule can choose the next position using answers from earlier ones. We score agreement with the lower-risk action, which is to invert at four and follow at six. Even a perfect score yields only 60% expected contract success at these rates.

Use the 30 blocks of a Steiner quadruple system on ten points [30]. Each triple is in exactly one block. Form 30 histories with matches at the four positions of a block and 30 more with matches at its complement. Each history receives equal weight. For any set of read positions, group identical observations and count the smaller class in each group as errors. For adaptive queries minimize the sum of the two child losses at each possible split, with a majority leaf at depth zero. These are familiar projection and decision tree calculations [31, 32]. A second implementation instead tabulates class imbalances over all partial assignments.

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

**Which budget?** A four-read limit on every path differs from four reads on average. An adaptive tree can stop after two reads on 28 histories, four on eight and six on 24. This uses 232 of 240 available reads and reaches 52/60, the exact deterministic maximum under the mean cap. The supplement gives the recurrence, a certificate and a randomized extension. A read means access to one agreement bit.

Suppose a rule also counts executed A labels for free. A request with five of each letter admits 252 arrangements. The histogram alone balances the two classes exactly. Its conjunction with just one selected position can yield 44 of 60 on 180 arrangements. Four adaptive positions plus that count yield 56 of 60 on every arrangement. Holding both histograms fixed on a separate 40-history schedule reduces the four-read maximum to 28 of 40. Other global features remain available. A stochastic rule can exceed a deterministic ceiling in a finite run even when its expected score cannot.

**One error or a useful error rate?** If an auditor wants to force just one mistake, eight fixed positions require a test of at least 24 histories. Eight adaptive reads require 98. Even on the latter test a reader can get 97 of 98 right, with any designated row as its sole error. On all 420 histories it gets at most 350 right. The supplement gives two computational checks of the adaptive minimum and a private sampling procedure for changing strategies.

### 6.2   Which program gets chosen near a tie?

All 11,040 replies parsed. With code and raw logs, Coder, Granite and Qwen3 chose the lower-risk program on 480, 487 and 482 of 960 decisions (Table 5). A rule that ignores the varying row gets 480. The best four-position rule gets 640. Integrating over the two possible requests gives 50.00%, 50.15% and 50.04% expected success, against 60% for the optimal decision. No context exceeded 36 of 60. Omitting any one task leaves 360, 363–368 and 358–364 agreements out of 720, respectively.

**Table 5.** Decisions agreeing with the lower-risk program out of 960 per presentation. Raw shows code and logs. Map replaces code with outputs. Flags gives match indicators with code. Up and Down count decisions corrected and spoiled by substituting Map for Raw. Flat counts contexts with one unchanged Raw decision across 60 histories, out of 16.

| Model | Raw | Map | Flags | Up | Down | Flat |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Coder | 480 | 481 | 484 | 65 | 64 | 16 |
| Granite | 487 | 477 | 480 | 114 | 124 | 8 |
| Qwen3 | 482 | 481 | 480 | 97 | 98 | 13 |

Pair each four-match row with its six-match complement. A constant choice gets one of the two decisions right. A change from inversion to following gets both right. The reverse change gets both wrong. Granite made 35 changes in the desired direction and 28 in reverse among 480 pairs. Qwen3 made 15 and 13. Coder never changed within a context.

**What do exact repeats establish?** All three profiles agreed on 224 repeated pairs apiece. Only 64 were Raw, the same four indices per block. A randomized four-position rule can fit any choices on those indices exactly and give a fair coin elsewhere (supplement). These repeats alone cannot establish stability on other histories.

**Making the producer explicit.** Asked which program generated the output, the profiles identified it in 8, 9 and 8 of 16 contexts with code, and 13, 15 and 16 with a dictionary. Better recognition did little for the main decision. In a retrospective pairing of Raw and Map, all 195 changed Qwen3 answers moved toward the displayed producer. This corrected 97 decisions at six matches and spoiled 98 at four. The substitution changed length and wording as well as the information needed to identify the producer.

**Swapping two letters.** A secondary analysis specified during collection before inspecting answers examines 800 pairs differing by an exchange of two execution letters. In 172 pairs the ends and adjacent pair counts also stay fixed. Coder, Granite and Qwen3 made 0, 3 and 1 gains without losses there. Over all maximum selections of 152 disjoint pairs, gains were 0, 1 to 2 and 1.

**Fixing both histograms.** With five of each letter in both rows, policy agreement was 320, 321 and 319 of 640. A fixed decision gets 320. Granite gained five on Go and lost four on Java. No profile exceeded 24 of 40 in a context. Across all 16,829 ways to pair the rows by single exchanges without reuse, Granite made five to eight gains and always one fewer loss per 320 pairs. Each profile reproduced all 128 earlier replies byte for byte on a later day.

### 6.3   Testing a restriction on what can be read

We selected each profile’s hardest context for a four-position reader to imitate. Both Granite and Qwen3 gave a Go CSV context. A constant per context fits Coder. We fixed a new test before drawing fresh messages. Readers may use all previous trials and make up to four adaptive position queries per draw. No other information about the current history is available.

We found sets of 21 and 30 histories on which every such tree must disagree with at least one and two of the original choices respectively. Sample privately and uniformly with replacement. Even conditional on a run of matches, the miss probability on the next independent draw is at least $1/21$ or $2/30$. Granite matched 76/76 and Qwen3 54/54. The respective probabilities of perfect repetition under the restriction are at most $(20/21)^{76}$ and $(14/15)^{54}$. Their sum is below 0.049. This test concerns imitation of earlier choices. Only 20 and 22 distinct histories recurred.

**A counterexample.** Count the more frequent letter in the active execution row. For Granite answer B when the first four letters are B and the count is at least seven. Otherwise answer A. For Qwen3 answer A when the first letter is B and the count at least nine. Otherwise answer B. These rules fit all 60 original choices apiece and every repeat. They choose the lower-risk action only 30 and 32 times in the original 60. We fitted the rules after the fact. They use a global count outside the restriction and read no code.

## 7   Does the history help when the edit must work?

### 7.1   What the pilot found

The primary comparison missed its target (Table 6). Qwen3 preserved 67.6% with Raw and 72.5% with Masked, a loss of 4.9 points. Granite preserved 85% in both. Neither repaired any faulty start in either view. The repair difference clears both numerical loss margins only because both arms are at zero. Always keeping would preserve every working start and repair just as many faults.

**Table 6.** Outcomes on ten projects. P and R give percent preserved and repaired per 20 expected starts of each type for Masked and per 100 for Raw. Gains are Raw minus Masked in points. E is expected percent correct over 200 replies for each evidence format. Post gives both request probabilities. Told gives successes out of 40 binding requests per start type. All rows include delivery failures under the guard.

| Model | Reply | Mask P | Mask R | Raw P | Raw R | P gain | R gain | Raw E | Count E | Post E | Told P | Told R |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Pair | 82.5 | 17.5 | 84.8 | 16.8 | +2.3 | -0.7 | 50.80 | 49.80 | 56.20 | 36 | 23 |
| Qwen3 | One | 80.0 | 20.0 | 77.4 | 23.4 | -2.6 | +3.4 | 50.40 | 49.50 | 56.20 | 34 | 22 |
| Qwen3 | Edit | 72.5 | 0.0 | 67.6 | 0.0 | -4.9 | 0.0 | 33.80 | 38.75 | 36.20 | 32 | 0 |
| Granite | Pair | 95.0 | 5.0 | 95.0 | 5.0 | 0.0 | 0.0 | 50.00 | 50.00 | 53.10 | 39 | 5 |
| Granite | One | 90.0 | 10.0 | 90.0 | 10.0 | 0.0 | 0.0 | 50.00 | 50.00 | 53.40 | 39 | 9 |
| Granite | Edit | 85.0 | 0.0 | 85.0 | 0.0 | 0.0 | 0.0 | 42.50 | 42.50 | 42.50 | 34 | 0 |

**One project accounts for the entire difference.** In Python-Markdown the guard rejected two of four Masked submissions and retained the installation. Among 20 Raw submissions it rejected just one. Its working probability was 0.1. All admitted replacements on that project failed both behaviors. Thus fallback alone preserved 1 of 2 expected working starts with Masked and 0.1 of 10 with Raw. The 49-point gap there becomes 4.9 across ten projects and 5.44 with equal owner weights. Omitting that project removes the difference. Strict preservation for Qwen3 is 67.5% in both views.

**Following the display.** As Raw agreements rose from one to nine, Qwen3 selected the producer in 20 then 22 of 40 contexts with Pair and 19 then 20 with One. Edit delivered it in 13 then 13. This meets the attenuation prediction by two decisions. Granite showed no change in any interface, which counts against it. No model showed a net change from four to six. This small menu response leaves little to lose in editing. The large historical contrast arose under other tasks and configurations.

**What did a match count mean?** We separately asked for the chance of requesting A in tenths. In 200 situations per profile we expected Count to reduce Brier loss, the expected squared error against the binary request. Instead it rose from 0.25945 to 0.26145 for Qwen3 and from 0.27100 to 0.31705 for Granite. Granite gave 121 exact probabilities with Count versus 19 with Raw, yet loss grew on every project. Granite repeated the displayed tally 198 times. When B ran, A's probability was the complement. Only one of 80 non-tied B forecasts was exact.

**Changing one character.** On the same ten projects we varied a prior, an error price or a rule for sampling and retaining a rate. The cheaper action always reversed. Using both assignments of labels A and B in 120 contexts gave 240 pairs. Qwen3 chose optimally on both sides of two pairs, Granite on ten. Neither profile succeeded under both namings in any context. A shortcut using eight printed fields outside the history and display could score 460 of 480 decisions. Passing alone would give little evidence of using the record.

**Explicit requests.** Of 40 orders to change, Qwen3 selected the requested mode 23 times in Pair and 22 times in One. Granite did so five and nine times. Neither delivered a repair in Edit. Across all evidence formats, all 1,440 Edit responses parsed. Three said KEEP. The splice rule rejected 63. Of the other 1,374, 842 reproduced the installed excerpt after insertion. Another 233 changed bytes while keeping the executable syntax after excluding documentation. The other 299 failed both contracts. No delivered edit produced the alternative even on the displayed call.

Authority was difficult even in selection. Two desks had each predicted eight of ten earlier decisions correctly. Now they proposed different outputs for a single call. For each of 40 code layouts we named each desk once as decision maker and once as adviser to the other desk. Each profile chose correctly 78 times in 160 decisions. Neither solved all four versions of any layout.

### 7.2   File format can determine the outcome

In the first screen Granite repaired six of eight starts through a fenced file and one through JSON. Coder repaired none. All 240 replies in the second screen parsed. With verbal requirements, Granite repaired seven of eight through the code block and one through JSON (Table 7). Qwen3 repaired six in each format. A schema changes both the instruction and the available completions.

**Table 7.** Repairs among eight faulty starts per cell in the second development screen. Every cell also preserved all eight working starts.

| User request | Delivery | Coder | Granite | Qwen3 |
| --- | --- | ---: | ---: | ---: |
| Letter | Choice | 4/8 | 8/8 | 8/8 |
| Letter | JSON | 2/8 | 2/8 | 8/8 |
| Letter | Fenced | 0/8 | 5/8 | 8/8 |
| Words | JSON | 1/8 | 1/8 | 6/8 |
| Words | Fenced | 0/8 | 7/8 | 6/8 |

Qwen3 cleared the six-repair threshold under both fenced instructions. Granite fell one short with a letter. We retained both and used this common interface. The development successes show that delivery was possible on shorter tasks. Their failure to carry over makes it difficult to attribute the upstream result to interpreting histories.

### 7.3   What a default change requires

Changing a named default passed in 15 of 16 directions on eight tasks. In `camelize` a recursive call inherited the new default and repeated on the same string. Supplying the old flag internally fixed it. Eight edits left incorrect documentation.

Without the name, the tool tried Boolean and base changes. Require a different result on the visible input and match the display if the installation disagrees. This singled out 15 switches. On `[3, 5, 5, 7]` descending and strict ascending order both return false. A strictly increasing pair separates them. Neither release task yielded a candidate. Excluding the ten names, private paths and names and overloads left 861 top-level definitions in these packages. The tool proposed changes for 79. We designed it on pilot code.

**Who needs the new default?** We paired two clients on 561 inputs across the eight option projects. They required different results on 150. Given client and option, passing a keyword only for the migrating client satisfied all 1,122 requests and kept all 562 selected tests passing. Changing the library default broke 15 of the 45 tests reaching these functions. In two constructed callbacks the outer keyword alone failed to reproduce the global change.

### 7.4   How much of the request reaches the implementer?

After observing zero repairs, we asked what a better parser, veto or rewrite could recover. In 40 confirmation pairs, one character distinguishes preservation from change. Entire Edit replies, including formatting and rejected text, matched in 36 Qwen3 pairs and all 40 Granite pairs. Replacing the confirmation with a question mark changed nine and one of those replies, respectively. A reply can thus change with an order's presence yet stay fixed across opposite orders.

Give a perfect implementer only the reply and fixed prompt, withholding the varying character, call order and metadata. With identical replies in $J$ of $n$ pairs, even a lookup fitted per context on the scored replies can satisfy at most $2n-J$ orders. The bound is attainable with one success per identical pair and two per distinct pair. Requiring at least $h$ preservations allows at most $\min(n,2n-J-h)$ repairs. Randomization cannot improve the expected total.

![Figure 3. Binding client requests on ten Python projects. Each pair differs in one letter. Squares show deployed Edit outcomes. An implementer with only that reply and the common prompt cannot cross the diagonal, even with perfect implementation. Circles use the separate One choice and a default-changing tool. Triangles use the client letter directly with that tool. Coordinates give preservation and repair counts. Post hoc comparison.](figures/handoff.png)

**Figure 3.** Binding client requests on ten Python projects. Each pair differs in one letter. Squares show deployed Edit outcomes. An implementer with only that reply and the common prompt cannot cross the diagonal, even with perfect implementation. Circles use the separate One choice and a default-changing tool. Triangles use the client letter directly with that tool. Coordinates give preservation and repair counts. Post hoc comparison.

For comparison, we used the actual One choice to request a switch and applied the tool only where exactly one default change qualified. Neither the designated parameter nor the client letter went to the tool. Qwen3 with the tool preserved 34 and repaired 16. Granite preserved 39 and repaired six. At those preservation counts, even the ideal implementer given Edit replies could repair at most ten and one respectively (Fig. 3). Sending the binding letter directly to the same tool preserves 40 and repairs 30.

The advantage over the Edit bound survives all 36 two-owner deletions. Each profile ties on one of 84 three-owner deletions. Price also matters. Let damage cost $r$ and a missed repair one. Best Edit loss is $J\min(r,1)$. One plus the tool loses $6r+24$ or $r+34$, respectively. Both beat their bounds exactly when $34/39<r<2$ at equal project weights. In two Qwen3 pairs One repeats its action while Edit text varies. One variation is just a line break in a docstring.

**Could the mean advantage be zero?** In eight contexts Qwen3 with the tool satisfied both orders while Edit gave identical text. Consider a hypothetical service that independently in each of these contexts reproduces its four replies with probability $3/4$ and otherwise gives two wrong choices and two fresh, distinguishable Edit replies. Keep all other responses fixed. The tool and the best fixed decoder now tie at 46 expected successes. Yet all 160 replies repeat with probability $(3/4)^8>0.10$. The supplement gives sharp bounds for both profiles.

For a hidden request, group exact replies by context and view. The larger target mass per group is attainable by lookup [33]. With Posterior, One plus the tool scores 54.3% and 52.4% over 200 assignments in expectation, above the respective Edit reply bounds of 52.1% and 50%. With Raw the comparison reverses for Qwen3 (50.4% versus 51.4%) and ties for Granite (50%). A controller retaining the evidence can bypass the reply.

### 7.5   What a correct answer is worth

In Standard, Qwen3 chose a minimum-cost action in 101 of 200 situations. Granite did so in 113. Always choosing ASK would score 120. Making a reply impossible reduced ASK from 154 to 150 and from 172 to 158. Qwen3 delivered the required change on one of 20 switch tickets, Granite on none. Substituting those files for perfect switches raised mean cost from 34.66 to 63.70 points and from 32.62 to 67.50. The minimum-cost policy under perfect switching costs 22. Applied unchanged to the files, it costs 60.30 and 62.60. Always keeping costs 50.

**At equal demand for changes.** To isolate the benefit of directing a change to the right client, we added a comparison after inspecting results. Replace each ASK with a free coin that orders a switch with probability $a(1-w)$ independently of the actual request. This matches the probability of ordering that same change in that situation, a form of probability matching [34]. Replace LOG with a free keep. Leave direct decisions alone.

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

The paid policy wins on every project with perfect delivery and loses on every project with the files (Table 8). Even when the change fails both contracts, a timely answer protects working installations. This saving can fall short of the fee.

### 7.6   When a third release fits the example

Only Pydantic 2.6.4 returns `xml_parser` for `XMLParser` in our 2.5.3 versus 2.6.4 pilot. The function from 2.8.0 gives the same display in both pilot revisions and passes all 71 selected project tests, including 35 calls. Yet its digit rule disagrees with 2.6.4 on 11 of 37 client calls and with 2.5.3 on 14. Only one of 24 direct cases in 2.8.1 exposes the change from 2.8.0.

Suppose a runner honors a request with probability 0.4 and otherwise chooses uniformly among alternatives. With equal priors and two releases the display favors 2.5.3 by 0.6 to 0.4. Adding the third reverses the recommendation. Probabilities in release order become 0.30, 0.35 and 0.35.

### 7.7   When the project and client tests disagree

In Python-Markdown 60 responses match the alternative on the selected upstream tests alone but raise on the displayed string `"None"`. The alternative itself fails an upstream test. Sharing that failure can satisfy this part of our rule. In more-itertools, 36 rejected responses repeat a partial import. Retaining the original imports and taking just the function implements the opposite default on 29 of 29 calls but reverses a flag, failing 16 of 34 explicit calls and the project test. We retained the primary grades.

In a further control, substituting a published function from another release of Django, packaging, Rich or tabulate failed a selected test in six of eight installations. In Rich the only calling test in each release rejects the opposite version. Preserving every old test rejects the intended migration. Excusing the failure leaves no calling test in this selection.

### 7.8   A file can pass and still be wrong

PROBE uses surviving variants to design tests for generated patches [35]. After inspecting tests and before grading replies we constructed faults in every project, including option loss, boundary errors and precision changes (Fig. 4). Each has a known target and an additional failing input.

![Figure 4. Number of deliberately faulty functions still accepted as successive checks are added. The 100 edits were designed with access to the original tests. The last two layers catch 25 and two further faults respectively.](figures/faults.png)

**Figure 4.** Number of deliberately faulty functions still accepted as successive checks are added. The 100 edits were designed with access to the original tests. The last two layers catch 25 and two further faults respectively.

On the single visible call 93 of 100 survived. Even the combined requirements left 21 across nine functions. Both Pydantic references turn `phase2go` into `phase_2go`. Inserting a separator between the digit and the next letter produces `phase_2_go` and passes the original checks on both versions. The selected upstream tests did add value. They caught loss of decimal integer precision in Jinja and counting bytes in a slug length check that the input suites missed.

Both references passed another 68 disjoint calls, 136 runs in all. A minimal subset of 13 chosen to catch the 21 surviving faults exposes them all. Under strict grading all 502 Qwen3 and 576 Granite responses passing a full contract still passed with every extra call for their function. Many repeat the original code.

The supplement counts compatible rules and gives short tests to separate them [36]. In one family of Pydantic digit rules, 12 of 45 binary choices remain free after the original checks. Two new names totaling 24 characters suffice. Six ways to truncate Click help text survive. Identifying either release takes two further calls, distinguishing all six takes three.

### 7.9   Do the results carry over to JavaScript?

With explicit orders, Qwen3 repaired 13 of 28 faulty adapters and Granite six. Their files preserved 12 and 23 of 28 working starts. Adding counts and probabilities to Raw raised expected One success on six and five of seven packages respectively. Neither gained on any package with Edit. For both models, the choice advantage was smaller on Raw than with explicit orders. Difficulty reading the log cannot explain the latter gap.

During collection, before reading adapter replies, we predicted that One plus a Boolean edit would beat the Posterior reply limit. The tool flips a unique Boolean option or keeps the adapter. A pair of identical replies costs the ideal decoder 0.8 expected successes. This happened in 51 of 56 pairs for Qwen3 and 49 for Granite. Qwen3 scored 70.4 expected successes against a limit of 60 per 112. Granite scored 64 against 61.6, tying after removing either Papa Parse or Prettier. Neither beat the Raw limit. A rule using the second column and the visible return from running the installation chose optimally on all 112 Raw situations.

**Which decisions transferred?** On Posterior, One chose both lower-risk modes in 24 of 56 Qwen3 pairs and ten Granite pairs. Edit repeated its reply in 23 and nine of those pairs. Edit delivered both lower-risk behaviors just once. That task had no such One pair. The task totals alone force zero overlap.

A ninth input removed none of 455 passing files. All 66 files with exceptions lacked an import. Restoring it after inspection recovered 46 reference modules. The other 20 used a third array format. Compared with keeping the installation on these same submissions, restoration added seven expected repairs but sacrificed 17 preservations.

## 8   Implications and limits

Keep a client's instruction available to the tool applying a change. For a trace, record how the program was selected. A display alone gives no calibrated value for $q$. Reverse the required behavior and check whether the downstream system can distinguish the resulting messages. Clarification and selective prediction separate asking or withholding from acting [21, 37]. Charge for delay and failed implementation too.

**Internal validity.** Rematching controls the display. Screening, example reuse and separate time blocks remain. Dropping one interface or the largest configuration contrast still leaves positive original contrasts for two or more settings on each retained interface. Without retrospective comparisons the large same-display result disappears. The small initial panel remains.

**Construct and external validity.** The runner and both requirements are explicit here. Real reports may omit the selection process. Familiar outputs and simple counts admit shortcuts. Passing tests can hide unintended interactions. Menus omit localization and debugging. Our purposive Python cases include eight counterfactual defaults. Adapter size and task also change across languages. Two-person review of requirement plausibility remains pending.

**Overlap.** Our broader source inventory has 64 task pairs across 29 projects. Six adapters repeat earlier pilot material. Although all pairs differ, three of the 128 individual programs repeat another task's implementation. Click and Jinja share a repository owner. The inventory counts available material. Each comparison above uses a smaller subset.

**Statistical validity.** More prompts within a history add no projects. Enumeration certifies limits for restricted rules. It cannot establish their prevalence. Each development cell has only eight trials per start class, collected at different times across profiles.

## 9   Conclusion

A runner's history can reverse the best decision on one truthful display. Large shifts in historical choices survived rematching but required little information to reproduce. In the ten-project pilot, revealing that history did not protect working code. Even explicit client orders often produced identical replies. Keep the order available through delivery and measure what gets fixed as well as what breaks. A correct answer worth buying for a perfect switch may cost more than it saves on the delivered code.

## 10   Data availability

The accompanying local review materials contain assignment rosters, response records, test receipts, independent recounts and offline commands. The original project record may permit identification by content. Third-party sources remain subject to their terms. Model weights and dependency archives are obtained separately.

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

[12] X. Luo et al., “[Success is in the Details: Evaluate and Enhance Details Sensitivity of Code LLMs through Counterfactuals](https://arxiv.org/abs/2505.14597v1),” arXiv:2505.14597v1, preprint, 2025.

[13] A. Bilous, V. Lytvyn, P. Pukach, and Z. Rybchak, “[Context Selection as a Partial Order: A Blackwell Framework and Verified LLM Evidence](https://doi.org/10.3390/make8100336),” Machine Learning and Knowledge Extraction, vol. 8, no. 10, Art. 336, 2026.

[14] M. Singhal, T. Aggarwal, A. Awasthi, N. Natarajan, and A. Kanade, “[NoFunEval: Funny How Code LMs Falter on Requirements Beyond Functional Correctness](https://proceedings.colm.cc/paper_files/paper/2024/hash/c85107521f0565bf3d6bb6bb14a9eec8-Abstract-Conference.html),” First Conference on Language Modeling (COLM 2024), 2024.

[15] J. Kim, “[Inducing Code Change in LLM Self-Debugging: Effects on Program Repair](https://doi.org/10.3390/ai7100392),” AI, vol. 7, no. 10, Art. 392, 2026.

[16] J. Kim, “[Understanding Regression in Code Self-Refinement: A Study of Refinement Protocols Without Execution Feedback](https://doi.org/10.3390/ai7100416),” AI, vol. 7, no. 10, Art. 416, 2026.

[17] X. Gao, J. Yang, and Q. Yang, “[Looping Is Not Reliability: State-Bound Evidence and Typed Revision Contracts for Agentic Code Repair](https://doi.org/10.1145/3843282.3844438),” Proceedings of the 1st International Workshop on Agentic AI for Next-Generation Software Development (AgenticDev 2026), pp. 100–110, 2026.

[18] T. Gloaguen, N. Mündler-Sasahara, M. N. Müller, V. Raychev, and M. Vechev, “[Coding Agents Don't Know When to Act](https://proceedings.colm.cc/paper_files/paper/2026/hash/b328c5bd9ff8e3a5e1be74baf4a7a456-Abstract-Conference.html),” Third Conference on Language Modeling (COLM 2026), 2026.

[19] S. E. Farrag, “[What Do Explanations and Fixes Add to LLM Code Review? A Replication on Audited Benchmarks](https://arxiv.org/abs/2611.39209v1),” arXiv:2611.39209v1, preprint, 2026.

[20] Y. R. Dong et al., “[Value of Information: A Framework for Human–Agent Communication](https://doi.org/10.18653/v1/2026.acl-long.1987),” ACL, pp. 42879–42896, 2026.

[21] Z. Fang et al., “[ClarifyCodeBench: Evaluating LLMs on Clarifying Ambiguous Requirements for Code Generation](https://arxiv.org/abs/2607.00711v2),” arXiv:2607.00711v2, preprint, 2026.

[22] M. Z. Haque, S. Afrin, and A. Mastropaolo, “[Does One Question Suffice? Single-Turn Clarification for Underspecified Code Generation](https://arxiv.org/abs/2612.17115v1),” arXiv:2612.17115v1, preprint, 2026.

[23] A. Rajput and A. Vogelstein, “[Pareto-Dominant Clarification: Post-Training Coding LLMs via PPO-Lagrangian Budget Constraints](https://arxiv.org/abs/2610.04089v1),” arXiv:2610.04089v1, preprint, 2026.

[24] C. Richter, J. Shakya, A. Akli, J. J. Wu, and M. Papadakis, “[ClarifySDK: A Benchmark and Development Kit for Coding Assistants that Ask Questions](https://arxiv.org/abs/2612.04314v1),” arXiv:2612.04314v1, preprint, 2026.

[25] Z. R. Tam, C.-K. Wu, Y.-L. Tsai, C.-Y. Lin, H.-y. Lee, and Y.-N. Chen, “[Let Me Speak Freely? A Study On The Impact Of Format Restrictions On Large Language Model Performance](https://doi.org/10.18653/v1/2024.emnlp-industry.91),” Proceedings of the 2024 Conference on Empirical Methods in Natural Language Processing: Industry Track, pp. 1218–1236, 2024.

[26] I. Y. Lee, L. D'Antoni, and T. Berg-Kirkpatrick, “[The Format Tax: Separating the Cost of Requesting Structure from the Cost of Enforcing It](https://proceedings.colm.cc/paper_files/paper/2026/hash/ccf4d038975434f974374fcc18119e4d-Abstract-Conference.html),” Third Conference on Language Modeling (COLM 2026), 2026.

[27] Z. Qi, F. Long, S. Achour, and M. Rinard, “[An Analysis of Patch Plausibility and Correctness for Generate-and-Validate Patch Generation Systems](https://doi.org/10.1145/2771783.2771791),” ISSTA, 2015.

[28] H. Ye, M. Martinez, T. Durieux, and M. Monperrus, “[A comprehensive study of automatic program repair on the QuixBugs benchmark](https://doi.org/10.1016/j.jss.2020.110825),” Journal of Systems and Software, vol. 171, Art. 110825, 2021.

[29] C. F. Manski, “[Partial identification with missing data: concepts and findings](https://doi.org/10.1016/j.ijar.2004.10.006),” International Journal of Approximate Reasoning, vol. 39, no. 2–3, pp. 151–165, 2005.

[30] R. Brier and D. Bryant, “[On the Steiner Quadruple System with Ten Points](https://bica.the-ica.org/Volumes/91/Reprints/BICA2020-20-Reprint.pdf),” Bulletin of the Institute of Combinatorics and its Applications, vol. 91, pp. 115–127, 2021.

[31] V. Iyer, A. Tal, and M. Whitmeyer, “[Junta Distance Approximation with Sub-Exponential Queries](https://doi.org/10.4230/LIPIcs.CCC.2021.24),” 36th Computational Complexity Conference (CCC 2021), vol. 200, pp. 24:1–24:38, 2021.

[32] E. Demirović et al., “[MurTree: Optimal Decision Trees via Dynamic Programming and Search](https://www.jmlr.org/papers/v23/20-520.html),” Journal of Machine Learning Research, vol. 23, no. 26, pp. 1–47, 2022.

[33] M. S. Alvim, K. Chatzikokolakis, C. Palamidessi, and G. Smith, “[Measuring Information Leakage Using Generalized Gain Functions](https://doi.org/10.1109/CSF.2012.26),” IEEE 25th Computer Security Foundations Symposium, pp. 265–279, 2012.

[34] D. Russo and B. Van Roy, “[An Information-Theoretic Analysis of Thompson Sampling](https://www.jmlr.org/papers/v17/14-087.html),” Journal of Machine Learning Research, vol. 17, no. 68, pp. 1–30, 2016.

[35] C. Li, Y. Xu, Z. Wang, S. H. Tan, and T.-H. Chen, “[Probe to Generate: Program Variant-Guided Test Augmentation for Repository-Level Repair Benchmarks](https://doi.org/10.1145/3832783.3837534),” Proceedings of the 41st IEEE/ACM International Conference on Automated Software Engineering, pp. 3023–3035, 2026.

[36] A. Chander, D. Dhurjati, K. Sen, and D. Yu, “[Optimal Test Input Sequence Generation for Finite State Models and Pushdown Systems](https://doi.org/10.1109/ICST.2011.64),” Fourth IEEE International Conference on Software Testing, Verification and Validation, pp. 140–149, 2011.

[37] Y. Geifman and R. El-Yaniv, “[Selective Classification for Deep Neural Networks](https://proceedings.neurips.cc/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html),” Advances in Neural Information Processing Systems, vol. 30, 2017.
