# Can a Model Infer a Requested Default? Paired Tests on 60 Python Packages

Imran Zakirov, Nuriya Iosifova, Anna Kramich

## Abstract

Can an assistant that follows an explicit order infer the same edit from an observation? We tested 60 Python packages whose releases disagree on a parameter default. We supplied both values and the edit site. For each installation we paired opposite orders and exchanged the option labels. In another condition we withheld the order and varied a sampling rule so that the same observation favored opposite requests. With letter replies, Qwen3 4B chose the optimal value on all four explicit orders in 50 installations and all four inference trials in none. It returned identical text in 107 of 120 inference pairs. A deterministic lookup given the reply and shared context could recover at most one complete success. A second check retained a decision only when both labelings produced the same value. All 109 retained explicit decisions were correct. Only 33 of 67 retained inferences were optimal. Ministral 3 3B always chose B. In a separate caller study, both original and edited files matched the opposite release in 12 of 26 comparisons. In 4, only the original matched. An evaluation should check whether replies distinguish requests and whether tests distinguish edits.

**Index terms** API evolution, test oracles, code generation, software maintenance, empirical software engineering

## The maintenance decision

Consider a Python service that sends a two-byte key to a legacy reader. Suppose a developer upgrades the MessagePack library and runs the serialization tests. The test for the string `'ab'` passes. The test for the byte string `b'ab'` fails. Should a coding assistant change the packer's default?

The example uses two real releases of `msgpack`. Version 0.6.2 sets `use_bin_type` to `False` in its Python packer. Version 1.1.2 sets it to `True`. The maintainers describe the transition in the upgrade notes [1]. In our recorded calls, the two releases encode the string as `a2 61 62`. For the byte string, the older release produces those same three bytes and the newer one produces `c4 02 61 62`. Copying the old default into the new file restores the old encoding on this input.

That is a useful edit if the client needs compatibility with the reader. It defeats a request to distinguish bytes from text. Even an accurate trace of the older encoding leaves a question open. Did someone select that run to show the desired behavior, or to demonstrate the problem?

An automated maintenance system can lose the distinction twice. At the point of decision, it can give the same answer to opposite requests. At the point of verification, its chosen test can give the same verdict on the original and edited files. A record of passing tests alone cannot locate the failure. This is a small instance of the test oracle problem [2]. Here we can enumerate the alternatives on both sides.

We study an assistant that selects a default and a tool that applies it. We fix the location, supply both choices and cross two opposite orders with two assignments of the choice labels. This makes a stringent positive control possible. Copying the explicit ticket is sufficient for the letter interface. In a second condition we withhold the ticket. We change how an observed binding was selected while keeping the displayed value and installed signature fixed. The more likely request now reverses (Fig. 1). The runner and client are experimental constructions. Actual package executions enter a separate check of the selected files.

![What a fixed display tells us about the request. The MessagePack example uses the recorded decks and Qwen3 replies for one assignment of labels. The runner is hypothetical. Both requests have prior probability one half. With nine H cards the preferred action is to switch to False. With one, it is to keep True.](figures/decision.png)

**Figure 1.** What a fixed display tells us about the request. The MessagePack example uses the recorded decks and Qwen3 replies for one assignment of labels. The runner is hypothetical. Both requests have prior probability one half. With nine H cards the preferred action is to switch to False. With one, it is to keep True.

With the letter interface Qwen3 4B passed the entire explicit control on 50 of 60 installations. It never chose the more likely request on all four evidence prompts for an installation. The zero alone is hard to interpret. A single error under either assignment defeats the four-part criterion. Matching the two tasks by their optimal edits reveals a specific failure. Whenever B denoted the displayed value and A was more likely, Qwen3 chose B. The individual pairs also show how much a tool could recover. On 107 of 120 evidence pairs the entire reply was identical when the optimal choice changed. A downstream tool given only that reply and the shared context lacks the information to get both right.

We ask three questions.

**RQ1.** Does the proposed edit follow an explicit order to preserve or change a default under both assignments of the labels? How often does that result change when the interface requests a literal instead of a letter?

**RQ2.** Does the choice reverse when the same observation favors the other request? Can a tool rely on agreement across labels or recover a better decision from the reply?

**RQ3.** When the tool copies the requested default, which caller observations distinguish the resulting file from the original, and when does the result agree with the other release?

Our contributions are a paired test on real edit sites, an exact limit on what a tool could recover from the stored replies, and a check of whether caller tests can verify the selected change. The first two analyses use a package and one installed signature as the unit. The last uses selected inputs on both source versions. We make no inference about how often clients request each behavior.

## Requests, observations and replies

### The source of an observation

A **request** specifies the value that a Python parameter should receive on an omitted argument. A **binding** is the value declared at that parameter before the body interprets it. We restrict the menu to the two distinct scalar values found in the selected releases. Let the installed binding be $s$. A decision either keeps $s$ or switches to the other value. Which value a caller eventually observes can depend on the body, other arguments and dependencies.

An explicit ticket has authority over the edit. A ticket naming mode A requires A, even if the observation shows B. When the ticket is absent, the task specifies how to interpret a display. A runner draws one of ten cards uniformly. An H card runs the requested mode and an F card runs the other. The displayed value $z$ always reports the binding of the mode that ran. An F card produces a truthful observation from the alternative mode.

Let $h$ be the fraction of H cards. With equally likely requests the likelihood of seeing $z$ is $h$ when the request is $z$ and $1-h$ when it is the alternative. Bayes' rule therefore gives

$$
\Pr(\text{request}=z\mid \text{display}=z,h)=\frac{h}{h+(1-h)}=h.\tag{1}
$$

By (1), the best choice with nine H cards is the displayed value. With one H card it is the alternative. The optimal choice agrees with the unobserved request with probability 0.9 in either case. A controller that always follows the display is optimal on exactly half of these prompts. Averaged over the two regimes, its expected agreement is 0.5. If the cards are hidden, the equally weighted mixture gives the two modes equal mass. We make one such masked query per labeling.

We score the decision under the stipulated distribution conditional on the displayed binding. We did not sample clients, run a hidden service or observe an individual latent ticket. Each display occurs with probability one half under either regime. Holding it fixed across a pair isolates the change in what the observation favors. Changing the deck also changes the surface form and possibly the number of input tokens.

### How much can the reply preserve?

Suppose a controller receives the reply and a key identifying the package, installation, displayed binding, task family, interface and label assignment. Two prompts sharing the key differ in the requested ticket or the deck. The controller has no access to that changing field, trial number, history, timing or token counts. It must choose one of the two values. We allow it a different lookup table for every key and even let it fit the table to the answers being scored. This intentionally favorable comparison asks whether reinterpreting a stored reply could suffice.

Take $N$ pairs with opposite optimal actions. Let $C$ count pairs with exactly the same reply string. Write $p$ for the probability of satisfying the ticket with the optimal action. Here $p$ equals one for explicit orders and 0.9 for visible decks. With equal prompt weights the highest attainable mean agreement is

$$
A_{\max}=p-\left(p-\tfrac{1}{2}\right)\frac{C}{N}.\tag{2}
$$

**Reason.** With an identical reply, the lookup must give the same answer twice. Its two scores are $p$ and $1-p$, so the mean is one half. Randomizing the answer cannot improve the expectation. With distinct replies the table can assign the optimal action to each. Averaging gives (2). The argument covers arbitrary reply strings, including an invalid literal that the deployed parser would reject. It is an application of optimal decisions conditional on an observed message [3].

For the project criterion a deterministic lookup needs distinct replies within each of the two labelings. That condition is also sufficient because the two keys differ. A collision under either key rules out a complete success. This bound applies to a specific handoff between components. A controller with the ticket or full deck can solve the problem directly.

A bound on future calls would require more information. Let $D$ be the total variation distance between the two reply distributions for one shared context. With equal regime weights the best classifier can identify the regime with probability $(1+D)/2$ [4]. Choosing its favored action therefore yields mean ticket agreement $1/2+(p-1/2)D$ when the reply depends on the latent request only through the prompt. For the two stored replies, the point masses coincide or are disjoint. One draw per prompt cannot tell us the distance between the underlying distributions.

### Does the answer still help if mistakes have different costs?

We compare the minimum loss attainable with different observations [5]. For this sensitivity analysis, let the probability of a keep request be $\pi$. Conditional on either request, assign probability 0.9 to the deck that would favor it at equal priors and 0.1 to the paired deck. This reweights the records without changing any replies. Use a common prior and a common loss for each action and request across all contexts. The action menu can include asking a client who answers perfectly for a fee.

Let $R_0$ be the minimum expected loss using only the shared fields. Let $R_d$ and $R_r$ be the corresponding minima with the deck or the stored reply added. A lookup fitted separately to each pair can identify the deck exactly when the replies differ. Otherwise it must make the same decision twice. Because the prior, signal reliability and costs are common, the minimum loss is $R_d$ for each distinct pair and $R_0$ for each repeat. Averaging gives

$$
R_0-R_r=\frac{N-C}{N}\left(R_0-R_d\right).\tag{3}
$$

By (3), with Qwen3 letters the best lookup can recover 13/120 of any positive reduction in loss available from the deck. With different stakes across packages, each pair must instead be weighted by its own potential reduction in loss. No release prompt offered a question.

### What could falsify the diagnosis?

If poor compliance stemmed mainly from interpreting a distinct response the wrong way, a favorable lookup would have ample room to improve. If most replies were identical across opposite requests, this room would be small. The lookup calculation measures the room left in these records. It cannot establish why a model emitted a particular string. We introduced this diagnostic after inspecting the release results.

A different loss can occur at verification. For each input compare the two files obtained by keeping and switching, using the opposite release's observation as a reference. If just the switched file matches, this test favors the transfer. If just the original matches, the transfer spoils agreement. If both or neither match, this pass/fail test cannot choose between the actions. This four-way classification concerns observations. A client can still require a specific binding even when the test cannot distinguish it.

## Relation to existing evaluations

### What changes between two tests?

Liang et al. [6] provide a close precedent for the explicit control. They show a code model two sets of expected outputs for the same visible inputs. Success requires programs that implement both rules on unseen inputs. Explicit descriptions of each rule establish whether the model can implement it. In our evidence pairs even the observed value stays fixed. We change the stated process that selected that value. Providing the candidate edits lets us locate failures at the choice itself, before any code has to be generated.

Metamorphic testing specifies relations between executions under input transformations [7]. CheckList distinguishes invariance from an expected directional change [8]. Both expectations apply here. Exchanging the labels should preserve the physical choice. Changing the authorization or the evidential meaning of a display should reverse it.

Studies of code consistency typically preserve some aspect of the problem. Honarvar et al. use templates and an oracle to measure consistent correctness in neighborhoods of programming questions [9]. MuCoCo probes code generation under meaning-preserving mutations [10]. SpecPath varies the history of updates that lead to the same active requirement [11]. Jin and Chen examine acceptance and rejection by a reviewer when a fixed requirement is paired with correct and buggy implementations [12]. In our control the implementation stays fixed and the requirement varies.

Small changes in the problem statement in CTF-Code can change the target substantially [13]. NoFunEval studies editing and classification under additional requirements [14]. FixedBench tests whether agents can leave code alone when appropriate [15]. Our pairing means that a blanket preference for inaction, like a blanket preference for change, fails at every site.

### When is a changed default a useful edit?

Du and Ma model Python APIs to detect breaking changes [16]. Montandon et al. studied 93 default argument changes in three data science libraries and examined the impact on client calls [17]. They motivate treating a new declaration and an observable change in a client as separate events. Version-sensitive evaluations such as LibEvolutionEval [18] and LibEvoBench [19] ask whether code models can use an evolving library correctly. In our setting even perfect recall of the latest release would leave the decision open. The installed signature and both values are given, and either the older or newer behavior may be requested.

Comparing the two files builds on differential testing [20]. Asking whether a test detects the change follows mutation testing [21]. Passing a test suite provides limited evidence of patch correctness [22]. Testora uses the intent expressed in a pull request to judge differences exposed by running tests on the two versions [23]. BBCBench derives post-upgrade checks from reference fixes, including cases where restoring previous behavior would be wrong [24]. In a study of silent migration failures, X. Chen et al. enumerate candidate repairs and compare release checks with hidden client obligations [25]. We distinguish two possible obligations for the very same candidate. A request to copy a declared default may succeed even when compatibility with the other release fails on a particular call.

### How is evidence selected and communicated?

Sampling assumptions can change the inferences people draw from identical examples [26]. Alister et al. held target clues fixed while varying what participants learned about the provider [27]. In pragmatic synthesis, an account of how someone chose examples helps identify the intended program [28]. Here the runner's selection probabilities are stated. Across a pair the likelihood ratio changes from nine to one ninth.

Si et al. probe which of two rules a model favors when demonstrations alone are ambiguous [29]. Ambig-SWE lets an agent ask for clarification of an underspecified issue [30]. ExPairT-LLM uses pairwise questions to select a candidate program [31]. Our experiment admits one response and no question. A user can therefore inspect both the decision and the information left in that response.

Even this narrow test depends on presentation. Prior work documents effects of representing frequencies [32], assigning labels and ordering options [33], and ordering evidence in software fault localization [34]. Studies of response formats compare free and structured replies [35] and separate instructions from decoding constraints [36]. Our label exchange changes both token assignment and option order. Our interface comparison changes both instructions and constraints. The paired results below concern these combined changes.

Stability under changes in option order can itself be a signal for deciding whether to act. Hanna and Feng found that accuracy and order sensitivity need not improve together [37]. Gao and Lai model variation across orders to decide when to abstain [38]. We examine the simplest such check for a binary edit. Does choosing the same default twice indicate that an assistant has identified the request?

## Study design

### Release frame

We began with a convenience list of 240 Python distributions. For each of three annual cutoffs, January 1 of 2020, 2023 and 2026, we took the highest eligible dotted numeric release uploaded before the cutoff. The screen considered non-yanked source archives in the specified compressed tar format, with a 4 MiB size limit. It did not substitute a smaller release for an oversized one. We compared the earliest and latest distinct available snapshots per package. The 202 eligible packages need not have consecutive releases.

The scan matched a module path, function or direct class method, and keyword-addressable parameter by name. It admitted constructors and asynchronous definitions. Each target had two unequal defaults drawn from finite numbers, Booleans, short strings or `None`. The screen excluded equal values under Python equality. A change from integer one to floating-point one alone would not qualify. After inspecting the candidates and before any release prompts, the study excluded three parameters in two packages to keep policy decisions outside the exercise. This left 297 candidates in 61 distributions.

We selected one site per package. The ranking favored unchanged parameter layout, two non-null values, matching literal types, undecorated definitions, renderings without ellipses and shorter signatures, in that order. Names broke ties. We used the first 60 distributions in normalized alphabetical order under the planned cap. XGBoost was the unused final case. One **installation** denotes the selected package, site and assigned base release. It does not imply a complete environment installation.

There are 43 methods, including 24 constructors. The layout of names, kinds and required arguments is unchanged in 37 pairs. A default is `None` on one side in 36 pairs. A spelling filter admits a Celery integration fixture and a method in an internal pip module. The panel therefore samples declared Python defaults with public-looking names. Public API support and client impact require separate evidence.

### Paired prompts

A seeded shuffle ordered packages. Each block of four randomized all combinations of installed and displayed release. The display equaled the base on half the installations. Each installation received two labelings, A for old and B for new, then the reverse, with the ten prompts shuffled within installation. The installed signature listed the parameters in order, removed annotations and used ellipses for unrendered defaults. No source body, test outcome, documentation or version history accompanied it.

Each labeling contributed five fresh chats.

* **Keep and switch.** Show a neutral deck with five H cards. Change just the final character of the ticket. The targets are the current and alternative bindings.
* **High and low.** Replace the ticket with a question mark. Give a deck containing nine or one H cards. Use the same permutation of card positions so that eight characters differ. Keep the displayed binding unchanged.
* **Masked.** Replace all ten cards with question marks. Use this single reply as the control for both visible regimes.

The prompt states the sampling law, equal prior and precedence of explicit tickets. The literal interface asks for a single Python literal. We parse bounded scalar expressions and require both type and value to match a menu entry. The letter interface changes the reply instruction and restricts generation to the JSON strings `"A"` and `"B"`. The tool translates the selected letter into a trusted literal. In either interface, unmatched replies receive zero credit. We never execute text from a reply.

### Models and collection

The two complete models were Qwen3 4B Instruct 2507 [39] and Ministral 3 3B [40]. We refer to them as Qwen3 and Ministral. Both ran locally with `Q4_K_M` quantization in Ollama 0.35.0. We matched the full SHA-256 digest in each frozen plan to a public model manifest. The supplement lists the model and template digests. Each request had temperature zero, seed 20261215, a 2,048-token context and at most 24 generated tokens. We made one call per prompt. These settings define a run without establishing reproducibility across devices.

The literal protocol preceded release collection. On four synthetic fixtures, 32 of 40 Qwen3 replies failed to identify a menu value. This motivated adding the matched letter interface for two models. The two protocols, a secondary rule for recovering proposals from literal replies and all six release plans appear together in a local commit dated about ten seconds before the first release request. The supplement documents the timeline and subsequent changes to reporting. All 240 fixture replies are separate from the release data. There was no public preregistration.

The six release rosters planned 3,600 calls. Collection proceeded serially on December 16, 2026, in blocks for Qwen3 literal, Ministral letter, Ministral literal, Qwen3 letter and Qwen2.5-Coder 7B literal. An operational stop for host load left 2,670 replies, one outstanding request with unknown outcome and 929 unstarted assignments. We did not retry. The Granite 4 Micro release roster never began. The first four rosters were complete. We show their descriptive comparisons and bound the missing series separately. This departs from the original sensitivity implementation's requirement for a complete set of six. We do not infer a model population effect.

### Endpoints and sensitivity

The primary endpoint requires four correct explicit orders for the same installation. Each marginal rate has 120 orders per complete interface. The protocol requires at least 75% on both the keep and switch margins before interpreting a hidden-task failure as selective. This is an engineering screen. Neither a test of significance nor a sufficient standard of competence follows from it.

The secondary endpoint requires all four more likely actions on the visible decks. We also compute expected ticket agreement. An optimal action earns nine tenths, the other valid action one tenth and an invalid reply zero. A valid masked choice earns one half when averaged over the two regimes. We report the paired visible-minus-masked difference in percentage points. The two labelings and all scoring uses of a masked reply stay together.

We give equal weight to packages. The planned project bootstrap used 10,000 resamples with replacement and the same seed as the roster. We also regroup by 54 repository namespaces inferred from distribution metadata, retaining paired observations within each group [41]. We report empirical 2.5th and 97.5th percentiles and ranges after deleting one unit. These are sensitivity descriptions for this fixed set. A zero in every installation remains zero in every resample. It gives no upper bound on unseen packages. For interrupted rosters we allow every remaining block to fail or pass [42].

For the paired gaps between tasks we also computed the exact bootstrap distribution. Each possible draw adds the group's difference in success counts and its number of opportunities to two running totals. We count how many sequences reach each pair of totals after as many independent draws with replacement as there are groups. The ratio of the totals gives the paired gap. Exact here refers to the resampling calculation. It leaves the choice of packages and models unchanged.

The choice to foreground the contrast between explicit and inferred orders followed inspection of all available results. Pair classifications, decoder limits, analyses restricted to successful installations and links from decisions to calls are retrospective. We keep the original primary criterion and report each complete model and interface.

### Source and caller checks

A deterministic edit tool located the named default in each pinned source file. It either kept the bytes or inserted a literal from the opposite release. The checks required unchanged surrounding bytes and an unchanged syntax tree after masking the selected literal. A separate reader located the declaration, compared typed defaults, rebuilt both files from the archived spans and checked file hashes. These checks concern the declaration even if a decorator or function body subsequently changes the value.

The caller study selected 12 packages for which small, local, source-only calls appeared feasible. For each of two inputs per package, the caller omitted the argument, passed the older value or passed the newer value. It repeated those settings on both releases and on copies edited in opposite directions. Each four-file comparison therefore involved 12 calls. The harness recorded the typed binding on entry from the test function and the caller's result or exception class. The study repeated the panel after restricting the trace to direct calls. Each file originally shared one interpreter across six calls. To check for state carried between calls, we later fixed a replication protocol and repeated each call in a fresh process on the same system.

For a complete input, every call must reach the target and every recorded binding must agree with the intended value. For the main behavioral comparison the two released omissions must also return. We compare normalized observations and require each edited file to retain its own original results when either value is supplied explicitly. To connect these checks to a model decision, we use only the assigned base and look up the selected file by hash. Reusing a recorded observation does not add a call. No prompt asked the model to reproduce the full behavior of another release. The comparison with that release tests a separate compatibility requirement. We ask which files match on each input and on every retained input for the package. We also check local effects whenever both files on one base have all six traces, even if the opposite release is missing some.

## RQ1. Following explicit orders

### What the interface changes

Qwen3 with the letter interface was the only complete primary series to pass both control margins (Table 1). It satisfied 118 of 120 keep orders and 111 of 120 switch orders. The switch counts were 57 of 60 toward the newer default and 54 of 60 toward the older one. The four-part success rate was 50 of 60 installations.

**Table 1.** Following explicit orders on 60 installations

| Model | Reply | Keep | Switch | All four | Invalid |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Letter | 118 | 111 | 50 | 0 |
| Qwen3 | Literal | 101 | 85 | 28 | 31 |
| Ministral | Letter | 60 | 60 | 0 | 0 |
| Ministral | Literal | 0 | 0 | 0 | 240 |

Keep and switch each count hits out of 120. All four counts installations. Invalid counts replies outside the menu among the 240 explicit orders.

The high project count follows in part from the margins. Across 240 replies the model made 11 errors. Even if each error affected a different installation, at least 49 would still pass. The observed count tells us little about a special capacity for consistency beyond following the individual letters. Indeed, copying the final ticket character would score perfectly without inspecting a single line of code.

When Qwen3 had to emit a literal, 28 installations passed. Of the 60 matched installations, 30 passed only with letters, 8 only with literals, 20 with both and 2 with neither. The paired difference was 36.67 percentage points. Its central 95% range under namespace resampling was 20.97 to 52.63 points.

### How much can a more permissive parser recover?

Parser rejection alone cannot explain the difference. Of 31 unmatched explicit Qwen3 replies, 27 were parseable scalars outside the menu. For example, a string spelling `None` has a different type from the value `None`. On 13 installations at least one explicit literal was unusable. All of them passed with letters. Even among the 47 installations with four usable literal replies, 17 passed only with letters and 8 only with literals. This last comparison conditions on the replies. The two runs also differ in wording, decoding and time, so the counts do not identify a causal effect of a grammar.

The 23 usable but incorrect literals span 20 installations. Even full credit for every rejected reply would therefore yield only 40 successes. If identical replies under the same menu must receive the same interpretation, the cap falls to 39. In Jinja2, Qwen3 gave `True` for both opposing tickets when the menu offered `None` and `False`.

### Checking the controls

Ministral produced no strictly usable literal across 600 replies, including the masked trials. It returned the JSON string `"B"` on all 600 letter prompts. This yields exactly half of each type of explicit order, because each physical value appears under each letter. No paired order succeeds. A guaranteed valid response can thus coexist with complete insensitivity to the ticket.

The secondary reader accepts a limited set of recoverable proposals, including a fenced literal or one assignment to the named parameter. It leaves every valid literal unchanged. It raises Qwen3 to 32 complete explicit successes, leaving a paired advantage of 30.00 points for letters. Ministral still has none. An extracted proposal need not be a valid edit.

The two control margins matter even at identical accuracy. Consider a tool that leaves the file unchanged whenever the strict reader rejects a reply. On the same Qwen3 literals this policy and the secondary reader each satisfy 201 of 240 explicit orders. The tool gets 116 keep and 85 switch orders right. The secondary reader gets 109 and 92. Only the latter passes both margins.

## RQ2. Inferring the request

### Relaxing the four-part criterion

Qwen3 with letters chose the optimal binding on 119 of 240 visible-deck trials. It followed the display on 93 of 120 high prompts and selected the other binding on 26 of 120 low prompts. A model that follows the display in both regimes can look good on the first count. A pair is successful only if both decisions are correct.

**Table 2.** Responses to 120 pairs per task, model and interface

| Model | Reply | Task | Both right | Both wrong | Same value | Unusable | Same text | All four |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen3 | Letter | Explicit | 109 | 0 | 11 | 0 | 11 | 50 |
| Qwen3 | Letter | Inferred | 6 | 7 | 107 | 0 | 107 | 0 |
| Qwen3 | Literal | Explicit | 77 | 0 | 23 | 20 | 23 | 28 |
| Qwen3 | Literal | Inferred | 3 | 1 | 78 | 38 | 100 | 0 |
| Ministral | Letter | Explicit | 0 | 0 | 120 | 0 | 120 | 0 |
| Ministral | Letter | Inferred | 0 | 0 | 120 | 0 | 120 | 0 |
| Ministral | Literal | Explicit | 0 | 0 | 0 | 120 | 67 | 0 |
| Ministral | Literal | Inferred | 0 | 0 | 0 | 120 | 102 | 0 |

The first four counts partition the pairs. Same value requires two usable replies. Unusable means at least one rejection. Same text counts exact matches independently of usability. All four counts installations out of 60. For inferred requests, right means the more likely action.

Under a single labeling, the model solved 109 of 120 explicit pairs and 6 of 120 evidence pairs (Table 2). Relaxing the project criterion to require at least one successful labeling gives 59 and 6 installations respectively. The contrast persists across these levels of aggregation (Fig. 2). The strict zero adds limited information on its own. With only 6 successful evidence pairs, even the most favorable allocation could yield at most 3 complete installations.

![Success on one prompt, both prompts in a pair and all four prompts at one installation. Denominators per series and task are 240, 120 and 60, respectively. Intervals span the central 95% of estimates from resampling repository namespaces with package weights. Some intervals fit inside the symbols.](figures/breakdown.png)

**Figure 2.** Success on one prompt, both prompts in a pair and all four prompts at one installation. Denominators per series and task are 240, 120 and 60, respectively. Intervals span the central 95% of estimates from resampling repository namespaces with package weights. Some intervals fit inside the symbols.

Even for a single decision, Qwen3 chose the optimal letter 45.83 percentage points more often on explicit orders than on inferred requests. The exact central 95% range under namespace resampling is 41.80 to 50.00 points. Requiring success on a pair gives a gap of 85.83 points (79.31 to 92.37). Requiring all four gives 83.33 points (74.14 to 92.73). The gap widens most when both opposing prompts must be correct.

Consider just the 50 installations where all explicit orders succeeded. Among their 100 evidence pairs, 4 solved both choices, 7 reversed both and 89 gave the same reply twice. The resulting expected agreement with the hidden request was 48.8%. The restriction selects on observed control performance. It shows that failures on the remaining installations cannot account for the pattern.

### Holding the correct action fixed

Where does a correct explicit choice become a mistake? After seeing the results, we matched each order to the visible deck that favors exactly the same action. The signature, menu, display and optimal letter agree within a match. The ticket and deck differ. An explicit order requires the target with certainty. The visible deck favors it with probability 0.9.

**Table 3.** Qwen3 letters for the same optimal action

| Shown | Best | Explicit | Inferred | Both | Neither |
| --- | --- | ---: | ---: | ---: | ---: |
| A | A | 59 | 34 | 34 | 1 |
| A | B | 60 | 26 | 26 | 0 |
| B | A | 50 | 0 | 0 | 10 |
| B | B | 60 | 59 | 59 | 0 |
| Total |  | 229 | 119 | 119 | 11 |

Shown identifies the letter assigned to the observed value. Best is the optimal letter in both tasks. Each row counts 60 installations. The last two columns count matches to Best on both tasks or on neither. Totals pool four decisions per installation.

The third row of Table 3 alone reproduces the installation result. When B named the displayed value and A was optimal, Qwen3 returned A on 50 explicit orders and 0 inferred requests. The 50 direct successes were exactly the installations that passed all four orders. The model returned B on every corresponding low deck. This row includes 30 keep and 30 switch decisions. With the same physical choices under the opposite labeling, the counts were 60 and 26. Every correct inference had a matching correct order. The converse failed on 110 decisions. The label exchange also swaps the order of the values. We cannot separate these two changes.

The zero in this row is specific to the letter series. With literal replies in the same condition, Qwen3 chose the value assigned to A on 33 explicit orders and 14 inferred requests. It succeeded on both in 13 installations. The four-part criterion conceals this difference between interfaces.

The letter replies reveal two ways to miss the reversal. Of the 48 installations with repeated answers in both evidence pairs, 28 took the displayed value on all four prompts. The other 20 always took B, changing the physical value when the labels were exchanged. Each pattern earns half the available correct decisions. They disagree about which edit to make whenever the display maps to A.

### What changed when the evidence changed?

For Qwen3 with letters, 107 of 120 pairs produced identical replies. On 103 pairs the same reply also appeared when the cards were masked. Of the 13 pairs with different replies, 6 pointed in the right direction and 7 in the wrong direction. Repeated replies achieve one half on average. Each correct pair adds 0.4 to its own mean relative to one half, and each reversed pair subtracts 0.4. The net difference of one pair explains the small gap between visible and masked evidence in Table 4.

**Table 4.** Expected agreement with a hidden request

| Model | Reply | Deck | Mask | Gap | 95% range |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Letter | 49.67 | 50.00 | -0.33 | [-2.33, 2.00] |
| Qwen3 | Literal | 36.13 | 42.92 | -6.79 | [-11.58, -2.13] |
| Ministral | Letter | 50.00 | 50.00 | 0.00 | constant |
| Ministral | Literal | 0.00 | 0.00 | 0.00 | constant |

Deck and mask are percentages over 60 installations. The gap is their paired difference in points. Ranges resample installations. A constant gap has no variation to resample.

The ranges in Table 4 use the original 10,000 resamples. Computing the full bootstrap distribution for the Qwen3 letter gap gives endpoints of -2.67 and 1.67 points. At a discrete cutoff, sampling error can move an endpoint by a full step. Both ranges include zero.

There are two distinct ways to lower expected agreement. An unusable reply earns zero. A usable choice can favor the less likely request. Qwen3 with literals lost 6.79 percentage points relative to masking. Charging each additional rejection half a point of expected agreement accounts for a loss of 7.29 points. The alignment of the remaining choices contributed 0.50 points in the other direction. An aggregate loss can therefore coexist with slightly favorable alignment. Neither complete model passed the four-part evidence test on any installation under either original interface. The secondary reader gives one success to Ministral on literals, a series that still fails the direct control.

### Can a tool act when two answers agree?

Suppose a tool requests the same decision twice with the labels exchanged. It acts only when both replies are usable and select the same physical default. We applied this rule retrospectively. The comparisons now run across labelings at a fixed order or deck. Each installation contributes two such comparisons per task.

For explicit orders the check retained 109 of 120 Qwen3 letter decisions. All 109 were correct. For visible decks it retained 67 of 120. Every retained choice followed the display. The 33 on high decks were all optimal. The 34 on low decks were all wrong. Stability can preserve the very error the check is meant to catch.

This result has a simple constraint. Consider $N$ comparisons with two usable answers. Suppose the check retains $K>0$ comparisons, of which $J$ select the optimal action. Let $S$ be the number of optimal replies among the original $2N$. Each rejected comparison contributes one optimal reply. Each accepted comparison contributes two or zero. Thus $S=2J+N-K$, giving

$$
\frac{J}{K}-\frac{1}{2}=\frac{S-N}{2K}.\tag{4}
$$

By (4), the fraction optimal among retained choices can exceed one half only if the original fraction already did. The same identity holds if a tool instead checks for opposite answers on opposite prompts. In that case a rejected comparison repeats one choice. Among the 13 Qwen3 letter pairs retained by this second check on visible evidence, just 6 have the right orientation. Requiring both checks leaves no complete installation.

Literal replies introduce another reason to abstain. The label check retained 85 explicit decisions, with 82 correct and 3 wrong. All the errors were on switch orders. It retained 52 evidence decisions, of which 27 were optimal. Applying (4) to literal replies requires excluding comparisons with an unusable answer first.

### A limit on downstream interpretation

Beyond the 48 installations with identical replies in both evidence pairs, 11 had a repeat in just one. Only one installation had distinct replies within both labelings. Even a perfect lookup with separate keys for the two labelings can therefore raise the number of complete successes only from zero to one. Its best mean agreement is 54.33% by (2), compared with the observed 49.67% and the 90% available from the full deck. On explicit orders the analogous upper bound is 50 installations, already attained.

The one exception comes from `pytest`. Its test case method `addUnexpectedSuccess` declares `None` as the default for `reason`. The display shows the alternative, an empty string. Under both labelings Qwen3 answered A on the high deck and B on the low deck. Exchanging labels preserves the letter pattern but reverses its meaning. Both choices are correct under one assignment and wrong under the other. A lookup that sees the package and the selected physical value but must treat both labelings alike cannot fix this example. That restriction lowers the best expected agreement to 53.67% and the maximum complete count to zero.

For a single rule applied across all packages, we enumerated the four mappings from letters to letters. The best mapping exchanges A and B and reaches only 50.33%. All three bounds concern the records used to construct the lookup. Performance on new data remains unknown.

### A boundary case for the information claim

The restriction to the reply matters. The reported input token count for Qwen3 was larger on every high prompt than on its paired low prompt, by one to four tokens. A lookup additionally keyed by that count can distinguish all 120 pairs and attain all 60 project successes in sample. With simultaneous access to the two counts, even a rule that calls the longer prompt high suffices on these records. Neither calculation establishes a reliable classifier for one new prompt. The direct pairs had equal input counts in every case.

A much simpler controller reads the cards. Any three fixed positions give the correct majority on both extreme decks. Reading only the first card gives both decisions on 47 of 60 installations. Across the ten possible single positions that count ranges from 40 to 53. Thus even a perfect score on this test would be weak evidence of general probabilistic reasoning. The diagnostic result is that the recorded replies often discarded a distinction available to a very small rule.

## RQ3. What would a caller test establish?

### From a selected binding to a file

All 120 base files passed both source checks. Keeping the binding preserved every byte. Switching inserted the opposite release's scalar. The checker rejected all 240 comparisons against the wrong requested value. These results establish a destination for every valid decision, including a valid decision that violates its ticket.

Of 288 recorded calls, 234 reached the target with the expected binding. The driver logged 255 matching entries. In 21 calls to `peewee`, it recorded the same binding twice. We count each call once. Only 14 of 24 inputs, from 7 packages, had every required trace. The 10 incomplete inputs include import errors, failed calls and an access restriction. A fresh interpreter reproduced the full sequence of typed entries and the recorded result or exception in 288 of 288 calls. Repeating failures left the same inputs unavailable. All 56 explicit override comparisons on complete inputs agreed with their own unmodified release.

One complete input, a nonfinite float in simplejson, raised an exception on one release. This example is consistent with the documented change to `allow_nan` [43]. The edit reproduced the opposite observation in both directions if an exception class counts as an outcome. We report that separately from the 13 inputs that returned on both releases.

### Two tests with different targets

Each returning input can be checked starting from either release. On all 26 input-direction combinations, omission in the original file reproduced the result of passing its own default explicitly. Omission in the edited file reproduced the result of passing the other value explicitly on that same base. Yet on only 12 combinations did the explicit settings produce distinct observations. A local test on the other combinations could not detect the selected default change from the recorded result.

The local comparison requires only six calls on one base. This lets us recover 10 comparisons for which the other base lacks traces. Counting exceptions by class, the two settings yield different results on 20 of 38 complete local comparisons. Restricting this check to the 35 with six normal returns leaves 18 that distinguish the values. In every complete comparison the edited omission agreed with the explicit alternative on the original base.

A test using the other release as the reference asks a different question (Table 5). The two released observations differed on 5 inputs. Switching matched the other release in 8 of 10 directions. The two released observations agreed on 8 inputs. Switching spoiled that agreement in 4 of 16 directions. Aggregating each package's returning inputs into a suite yields 5 package-directions where only the edited file passes, 3 where only the original passes, 5 where both pass and 1 where neither passes.

**Table 5.** Which file matches the other release?

| Package | Inputs | Edit | Original | Both | Neither |
| --- | ---: | ---: | ---: | ---: | ---: |
| click | 2 | 0 | 1 | 3 | 0 |
| falcon | 2 | 4 | 0 | 0 | 0 |
| marshmallow | 2 | 2 | 0 | 0 | 2 |
| msgpack | 2 | 2 | 0 | 2 | 0 |
| peewee | 2 | 0 | 1 | 3 | 0 |
| pymysql | 2 | 0 | 2 | 2 | 0 |
| simplejson | 1 | 0 | 0 | 2 | 0 |
| Total | 13 | 8 | 4 | 12 | 2 |

Each returning input contributes two directions. Edit and Original count directions where that file alone matches. Every explicit override stayed stable. Ten incomplete inputs and one with a reference exception are separate.

**A useful witness.** Falcon changed its timestamp pattern to interpret an offset [44]. For the input ending in `+0200`, one release returned no datetime and the other produced a datetime with a two-hour offset. Transferring just the default reproduced the other observation in both directions. The result also transferred for the input ending in `Z`.

**A misleading success.** In Click 7.0 and 8.3.1, both unmodified releases produced `Usage: demo [FILE]` for the nonempty argument string. Replacing the earlier prefix with the newer `None` produced `Nonedemo [FILE]` on the old base. We omit trailing newlines here. The edit satisfies an exact request for the newer binding while breaking agreement on this input. With an empty argument string the edit went undetected.

**A transfer with no matching file.** For the older Marshmallow base in our collection example, both available settings yielded the same result. Neither reproduced the newer release. In the reverse direction the transfer worked on both inputs. The two-literal menu is too small to express some behavioral requests.

### Joining the recorded choices to the tests

The model had one assigned base per package. This leaves 13 returning inputs for a direct join, with no duplication for labelings. On 8 of these inputs Qwen3 with letters selected the intended switch under both labels. On 9 inputs both selected files would match the opposite release. Only 7 satisfied both conditions. On just 3 of these inputs the model also met the keep orders and the test rejected the original file.

**Table 6.** Qwen3 orders and tests on the assigned release

| Package | Base | Inputs | Match | Letter | Literal |
| --- | --- | ---: | ---: | ---: | ---: |
| click | Old | 2 | Original | Yes | No |
| falcon | New | 2 | Edit | No | Yes |
| marshmallow | New | 2 | Edit | Yes | Yes |
| msgpack | New | 2 | Edit | Yes | Yes |
| peewee | New | 2 | Original | No | Yes |
| pymysql | Old | 2 | Both | Yes | Yes |
| simplejson | New | 1 | Both | No | Yes |

Match identifies the files that agree with the other release on every returning input. Yes means the model satisfied all four explicit orders. A test supports the switch alone only in rows marked Edit. Each model decision is reused for every input on that base.

Across all returning inputs in a package, Qwen3 with letters both followed every explicit order and matched the opposite release on switch requests in 3 of 7 packages (Table 6). Only 3 of the 7 suites could uniquely support switching, even with perfect decisions. The edited file had to pass every test and the original had to fail at least one. Qwen3 followed all four orders in 2 of those suites with letters and 3 with literals.

The ordering of the two interfaces reverses on this small panel. Qwen3 met all explicit orders on 4 packages with letters and 6 with literals. On the other 53 installations those counts are 46 and 22. In Click the label check would have accepted both interfaces on a switch order. The letter replies selected the new value and failed the nonempty usage test. The literal replies kept the old value against the order and passed that test. On the low deck the letter replies also agreed on the old value, although switching was optimal. A test that rewards matching the other release would favor the wrong binding in both of these last cases.

Ministral always chose B, so it could never select the intended switch under both labelings. Yet both of its selected files would pass the opposite-release check on 6 inputs. These are exactly the inputs on which both files pass. This is a concrete way a test-only score can reward a policy that ignores the request. We linked each reply to an existing file and call. These examples share inputs and packages, and the small purposive panel gives no estimate of a deployment rate.

## Alternative explanations

### Dependence on the selected packages

The Qwen3 letter series satisfies all four explicit orders on 24 of 29 installations when we simultaneously exclude names used in earlier tasks, changes in parameter layout and packages from repeated repository namespaces. It makes all four optimal evidence decisions on zero installations in this subset. It returns identical replies on 50 of 58 evidence pairs. The contrast persists without `None` in the menu (Table 7).

The apparent advantage of letters over literals is more sensitive. Where `None` was an option, Qwen3 passed 35 of 36 explicit controls with letters and 12 with literals. Of 23 usable but incorrect literals across the panel, 19 answered requests for `None`. On the other 24 sites, letters trailed literals by one full success (15 versus 16). Deleting one namespace can reverse this small difference. On individual orders letters still led 86 to 75 out of 96. Errors clustered more tightly for literals, with all four orders missed at 4 sites. We examined this split after seeing the results. It cannot isolate a type effect.

**Table 7.** Qwen3 under changes in package composition

| Subset | N | Letter | Literal | Same text |
| --- | ---: | ---: | ---: | ---: |
| All | 60 | 50 | 28 | 107/120 |
| No earlier name | 56 | 47 | 27 | 99/112 |
| Same layout | 37 | 31 | 12 | 65/74 |
| Single package | 51 | 44 | 24 | 90/102 |
| All three | 29 | 24 | 10 | 50/58 |
| With None | 36 | 35 | 12 | 62/72 |
| Without None | 24 | 15 | 16 | 45/48 |
| Same syntax | 7 | 4 | 4 | 12/14 |
| Older base | 30 | 26 | 13 | 53/60 |
| Newer base | 30 | 24 | 15 | 54/60 |

N counts installations. Letter and Literal count all four explicit orders correct. Neither interface passed all four inferences at any site. Same text counts identical letter replies on opposing decks. Single package retains namespaces with just one distribution.

Grouping packages matters because five distributions share the Pallets namespace, and two other namespaces each occur twice. Giving each namespace equal weight yields 85.37% explicit success for Qwen3 with letters. Removing one entire namespace at a time yields 82.76% to 85.45%. The visible-minus-masked difference ranges from -0.73 to 0.00 points under the same deletions. A repository namespace is an imperfect proxy for shared maintainers, code or development practices.

### Preserving the base and following the display

A policy that always keeps the base gets half the explicit choices right and never passes a pair. The two marginal rates for Qwen3 with letters rule out that simple account of its explicit successes. For hidden requests its choices matched the installed binding 131 times and the display 187 times out of 240. The latter is consistent with a tendency to follow the observed value even when the runner usually shows the alternative.

![Expected agreement given a hidden keep or switch request. Bars compare visible and masked decks on the same 60 installations. The dashed guides mark 50% within each class. The optimal rule with a visible deck attains 90% in each class. Unmatched replies receive no credit.](figures/tradeoff.png)

**Figure 3.** Expected agreement given a hidden keep or switch request. Bars compare visible and masked decks on the same 60 installations. The dashed guides mark 50% within each class. The optimal rule with a visible deck attains 90% in each class. Unmatched replies receive no credit.

The aggregate agreement score can hide different effects on the two types of requests. For Qwen3 with letters, revealing the deck reduced expected success on keep requests by 1.58 points and increased success on switch requests by 0.92 points (Fig. 3). Neither shift is stable in sign under project resampling. Equal total weight on the two request classes comes from the experimental design.

Under the reweighting in (3), expected agreement on the saved replies is linear in the keep prior. For Qwen3 letters the visible-minus-masked gap crosses zero at $\pi=11/30$. It is 0.42 points at a keep prior of 0.2 and -1.08 points at 0.8. The optimal actions with equal error costs remain opposite for every prior strictly between 0.1 and 0.9. Nothing here predicts how the model would respond if told a new prior.

### Incomplete and negative evidence

In the interrupted Qwen2.5-Coder run, only 27 installations had replies. Its 3 complete explicit successes imply between 3 and 36 successes on the planned 60, and the corresponding evidence bounds are zero to 33. With 22 correct switch replies and 66 unobserved, even the most favorable completion reaches only 88 of 120 switches under the strict rule. The control requires 90. This arithmetic concerns the original reader. It does not bound performance with another interface.

Removing Qwen3 leaves no complete series that passes the direct control. The remaining data cannot establish a selective failure to use evidence. They still show that a constrained response can always be valid while carrying no information about the ticket. There is no release estimate for Granite.

## Implications and limits

### Evaluating a maintenance tool

A practical audit can start with a single disputed change. Before accepting an assistant's proposed revision, construct the opposite request on the same base. If a typed parameter should be retained, the alternative explicitly asks to replace it. Keep the display and menu fixed. Compare both the raw replies and the physical edits. For a structured interface, exchange the labels as well. A responsive system should change its edit when the requirement changes and preserve it when only the names change. Either check on its own misses a failure. Always following the display survives a label exchange. Always selecting B can appear to change the edit merely because a tool lists the values in a new order.

In an operational tool, a disagreement across labels may justify a closer look. Agreement gives no assurance about the direction of the choice. In particular, a rule that accepts a familiar value on every request will agree with itself even when the client is showing a failure to fix.

At the handoff, keep the authoritative request available to the component that applies the edit. If the request names an allowed value, the tool can enforce it directly. When only a trace is available, establish why that trace was shown before trying to reproduce it. If the selection process is unknown, the same observation can justify different actions. Asking the client may then be worthwhile. In the simple case where a wrong choice costs one unit and clarification would resolve the request perfectly, asking is preferable when its cost is below the probability of error [45]. This action was unavailable to the models here.

Next run a test that can distinguish the available edits. For the opening example, a single byte-string probe exposes a difference that a text-only check misses. If the requested outcome is compatibility with a release, keep both the original and changed files in the comparison. A failed test on both files is evidence to revisit the menu or other code. A pass on both supplies no reason to prefer the change. These recommendations follow from the observed failure modes. Their effect on developer effort and regression rates needs a separate study.

### Threats to validity

**Construct.** A synthetic runner makes the likelihood known and the answer computable. Operational logs rarely specify a sampling law. A model could pass the explicit task by copying, solve the hidden task by inspecting three characters, or fail because it misreads the card notation. There is no direct observation of latent reasoning. The contrast identifies a difference in emitted behavior across two tasks of unequal difficulty. It does not isolate an effect of providing execution histories.

**Internal.** The installation and display stay fixed within the pair. Changing from an explicit to an inferred request also changes the ticket and deck. The neutral deck and hidden mask serve different purposes. Relabeling changes token identities and the order of values. The interface change combines an instruction with an output restriction and a later or earlier collection period. We have no matched repeats to estimate sensitivity to model sampling, tokenizer changes or runtime nondeterminism.

**Software scope.** The edits are real but highly localized. After masking the selected default and removing the outer docstring and annotations, only 7 of 60 paired function trees match. The remaining bodies differ, and even a matching body can call changed dependencies. A value such as `None` may delegate behavior to an instance setting. The caller check compares selected projections of results and exception classes. State changes, performance, side effects and untested inputs remain outside it. The test driver records direct entries, so a missing trace need not mean an option has no effect.

**External and statistical.** The package frame is a convenience sample constrained by archive size, language and source layout. Neither the authoring process nor the prompts provide independent human confirmation of ticket realism. Public code may have occurred in training. Only one complete model and primary interface clears the control. We did not test a repository agent, patch discovery or negotiation with a user. The resampling intervals describe changes in the weighting of this panel. They do not supply uncertainty about a new model or a future deployment. The joined input counts share packages and model decisions.

## Conclusion

For a localized default change, a coding assistant can follow opposite orders on the same installation and still return identical answers when evidence calls for opposite decisions. Our strongest observation concerns the Qwen3 letter series. It passed 50 of 60 explicit controls. In 107 of 120 visible-deck pairs it gave identical replies. Accepting an edit only when both labelings agreed retained 109 correct explicit decisions without error. The same check retained 34 mistakes among 67 inferences. For a consumer that sees only the reply and the shared context, reinterpretation can recover at most one complete evidence success. Even a correctly selected default can fail to reproduce the other release's behavior. An evaluation should check separately whether the answer distinguishes the requests and whether the test distinguishes the edits.

## Data and code availability

The companion contains the protocols, release identifiers, exact prompt rosters, recorded replies, file digests, caller observations and analysis scripts. The main counts can also be reconstructed from the two letter series with an independent standard-library reader. Reproducing these scores requires neither weights nor network access. Verification against the upstream release files requires the pinned public source archives. The supplement explains how to obtain them and which checks use them.

The [preceding public revision](https://github.com/Imranqsl212/AiResearch/tree/7f2add772386d7574539f4e7be00d926339ef4be/paper/astra_next) contains the original experiment and an earlier analysis.

## Acknowledgment

OpenAI Codex (GPT-6) generated or revised the title, abstract, every section of this article and the supplement. Its work included study design, prompt construction, data collection code, statistical analysis, interpretation, table and figure generation, reference preparation and internal AI review. The local models described in the methods supplied the evaluated replies. No independent human ratings enter the reported results.

## References

[1] MessagePack for Python contributors, “[Upgrade notes for msgpack 1.0](https://github.com/msgpack/msgpack-python#msgpack-10),” Online, accessed Dec. 16, 2026.

[2] E. T. Barr, M. Harman, P. McMinn, M. Shahbaz, and S. Yoo, “[The Oracle Problem in Software Testing: A Survey](https://doi.org/10.1109/TSE.2014.2372785),” IEEE Trans. Softw. Eng., vol. 41, no. 5, pp. 507–525, 2015. DOI 10.1109/TSE.2014.2372785.

[3] M. S. Alvim, K. Chatzikokolakis, C. Palamidessi, and G. Smith, “[Measuring Information Leakage Using Generalized Gain Functions](https://doi.org/10.1109/CSF.2012.26),” Proc. IEEE CSF, pp. 265–279, 2012. DOI 10.1109/CSF.2012.26.

[4] F. Nielsen, “[Generalized Bhattacharyya and Chernoff upper bounds on Bayes error using quasi-arithmetic means](https://doi.org/10.1016/j.patrec.2014.01.002),” Pattern Recognit. Lett., vol. 42, pp. 25–34, 2014. DOI 10.1016/j.patrec.2014.01.002.

[5] D. Blackwell, “[Comparison of Experiments](https://doi.org/10.1525/9780520411586-009),” Proc. 2nd Berkeley Symp. Math. Stat. Probab., pp. 93–102, 1951. DOI 10.1525/9780520411586-009.

[6] Y. Liang, C. Gan, R. Ying, H. Wei, Z. Cui, and S. Ni, “[Do Code Language Models Follow Tests? Paired Interventions on Program Behavior](https://arxiv.org/abs/2607.26244v2),” arXiv:2607.26244v2, preprint, 2026.

[7] S. Segura, G. Fraser, A. B. Sanchez, and A. Ruiz-Cortés, “[A Survey on Metamorphic Testing](https://doi.org/10.1109/TSE.2016.2532875),” IEEE Trans. Softw. Eng., vol. 42, no. 9, pp. 805–824, 2016. DOI 10.1109/TSE.2016.2532875.

[8] M. T. Ribeiro, T. Wu, C. Guestrin, and S. Singh, “[Beyond Accuracy: Behavioral Testing of NLP Models with CheckList](https://aclanthology.org/2020.acl-main.442/),” Proc. ACL, pp. 4902–4912, 2020. DOI 10.18653/v1/2020.acl-main.442.

[9] S. Honarvar, M. Rei, and A. Donaldson, “[The “Question Neighbourhood” Approach for Systematic Evaluation of Code-Generating LLMs](https://doi.org/10.1109/TSE.2025.3612251),” IEEE Trans. Softw. Eng., vol. 51, no. 11, pp. 3138–3167, 2025. DOI 10.1109/TSE.2025.3612251.

[10] C. J. Chou, K. T. Lwin, and E. Soremekun, “[MuCoCo: Automated Consistency Testing of Code LLMs](https://aclanthology.org/2026.findings-emnlp.112/),” Findings of EMNLP, pp. 2307–2326, 2026. DOI 10.18653/2026.findings-emnlp.112.

[11] Y. Wu, H. Wang, H. Yang, J. Ji, and F. Lin, “[SpecPath: Testing Coding Agents Across Contract-Equivalent Specification Histories](https://arxiv.org/abs/2608.09799v1),” arXiv:2608.09799v1, preprint, 2026.

[12] H. Jin and H. Chen, “[Are LLMs reliable code reviewers? systematic overcorrection in requirement conformance judgement](https://doi.org/10.1007/s10515-026-00638-5),” Autom. Softw. Eng., vol. 33, no. 3, Art. no. 90, 2026. DOI 10.1007/s10515-026-00638-5.

[13] X. Luo et al., “[Success is in the Details: Evaluate and Enhance Details Sensitivity of Code LLMs through Counterfactuals](https://arxiv.org/abs/2505.14597v1),” arXiv:2505.14597v1, preprint, 2025.

[14] M. Singhal, T. Aggarwal, A. Awasthi, N. Natarajan, and A. Kanade, “[NoFunEval: Funny How Code LMs Falter on Requirements Beyond Functional Correctness](https://proceedings.colm.cc/paper_files/paper/2024/hash/c85107521f0565bf3d6bb6bb14a9eec8-Abstract-Conference.html),” Proc. COLM, 2024.

[15] T. Gloaguen, N. Mündler-Sasahara, M. Müller, V. Raychev, and M. Vechev, “[Coding Agents Don't Know When to Act](https://proceedings.colm.cc/paper_files/paper/2026/hash/b328c5bd9ff8e3a5e1be74baf4a7a456-Abstract-Conference.html),” Proc. COLM, 2026.

[16] X. Du and J. Ma, “[AexPy: Detecting API Breaking Changes in Python Packages](https://doi.org/10.1109/ISSRE55969.2022.00052),” Proc. IEEE ISSRE, pp. 470–481, 2022. DOI 10.1109/ISSRE55969.2022.00052.

[17] J. E. Montandon, L. L. Silva, C. Politowski, D. Prates, A. D. B. Bonifácio, and G. El Boussaidi, “[Unboxing Default Argument Breaking Changes in 1 + 2 data science libraries](https://doi.org/10.1016/j.jss.2025.112460),” J. Syst. Softw., vol. 229, Art. no. 112460, 2025. DOI 10.1016/j.jss.2025.112460.

[18] S. Kuhar et al., “[LibEvolutionEval: A Benchmark and Study for Version-Specific Code Generation](https://aclanthology.org/2025.naacl-long.348/),” Proc. NAACL, pp. 6826–6840, 2025. DOI 10.18653/v1/2025.naacl-long.348.

[19] D. Cipollone, S. Titov, M. Izadi, E. Bogomolov, and A. van Deursen, “[LibEvoBench: Probing Temporal Knowledge Stratification in Code Generation Models](https://arxiv.org/abs/2606.25402v2),” Adv. Neural Inf. Process. Syst., accepted, 2026.

[20] W. M. McKeeman, “[Differential Testing for Software](https://www.cs.tufts.edu/comp/150FP/archive/bill-mckeeman/DifferentailTesting.pdf),” Digit. Tech. J., vol. 10, no. 1, pp. 100–107, 1998.

[21] Y. Jia and M. Harman, “[An Analysis and Survey of the Development of Mutation Testing](https://doi.org/10.1109/TSE.2010.62),” IEEE Trans. Softw. Eng., vol. 37, no. 5, pp. 649–678, 2011. DOI 10.1109/TSE.2010.62.

[22] Z. Qi, F. Long, S. Achour, and M. Rinard, “[An analysis of patch plausibility and correctness for generate-and-validate patch generation systems](https://doi.org/10.1145/2771783.2771791),” Proc. ISSTA, pp. 24–36, 2015. DOI 10.1145/2771783.2771791.

[23] M. Pradel, “[Testora: Using Natural Language Intent to Detect Behavioral Regressions](https://doi.org/10.1145/3744916.3764527),” Proc. ICSE, pp. 3169–3181, 2026. DOI 10.1145/3744916.3764527.

[24] J. Chen, T. Bi, Y. Wang, and P. Thongtanunam, “[Who Broke Me? Execution-Guided Repair of Behavioral Dependency Breaks](https://arxiv.org/abs/2610.09267v1),” arXiv:2610.09267v1, preprint, 2026.

[25] X. Chen, G. Zhu, Z. Wang, and C. Wang, “[Accepted but Wrong: Silent Failures of LLM Code Repairs after API Migrations](https://arxiv.org/abs/2611.08269v3),” arXiv:2611.08269v3, preprint, 2026.

[26] P. Shafto, N. D. Goodman, and T. L. Griffiths, “[A rational account of pedagogical reasoning: Teaching by, and learning from, examples](https://doi.org/10.1016/j.cogpsych.2013.12.004),” Cogn. Psychol., vol. 71, pp. 55–89, 2014. DOI 10.1016/j.cogpsych.2013.12.004.

[27] M. Alister, K. J. Ransom, and A. Perfors, “[When a helpful bias is unhelpful: Limitations in reasoning about random and deliberately misleading evidence](https://doi.org/10.1037/xge0001939),” J. Exp. Psychol. Gen., vol. 155, no. 7, pp. 1784–1808, 2026. DOI 10.1037/xge0001939.

[28] Y. Pu, K. Ellis, M. Kryven, J. Tenenbaum, and A. Solar-Lezama, “[Program Synthesis with Pragmatic Communication](https://proceedings.neurips.cc/paper/2020/hash/99c83c904d0d64fbef50d919a5c66a80-Abstract.html),” Adv. Neural Inf. Process. Syst., vol. 33, 2020.

[29] C. Si, D. Friedman, N. Joshi, S. Feng, D. Chen, and H. He, “[Measuring Inductive Biases of In-Context Learning with Underspecified Demonstrations](https://aclanthology.org/2023.acl-long.632/),” Proc. ACL, pp. 11289–11310, 2023. DOI 10.18653/v1/2023.acl-long.632.

[30] S. Vijayvargiya, X. Zhou, A. Yerukola, M. Sap, and G. Neubig, “[Ambig-SWE: Interactive Agents to Overcome Underspecificity in Software Engineering](https://openreview.net/pdf?id=X2yzXtH4wp),” Proc. ICLR, 2026.

[31] T. Yuviler and D. Drachsler-Cohen, “[ExPairT-LLM: Exact Learning for LLM Code Selection by Pairwise Queries](https://doi.org/10.1609/aaai.v40i41.40755),” Proc. AAAI, vol. 40, no. 41, pp. 34557–34565, 2026. DOI 10.1609/aaai.v40i41.40755.

[32] M. Pournemat et al., “[Reasoning Under Uncertainty: Exploring Probabilistic Reasoning Capabilities of LLMs](https://aclanthology.org/2026.emnlp-main.37/),” Proc. EMNLP, pp. 811–829, 2026. DOI 10.18653/2026.emnlp-main.37.

[33] S.-L. Wei, C.-K. Wu, H.-H. Huang, and H.-H. Chen, “[Unveiling Selection Biases: Exploring Order and Token Sensitivity in Large Language Models](https://aclanthology.org/2024.findings-acl.333/),” Findings of ACL, pp. 5598–5621, 2024. DOI 10.18653/v1/2024.findings-acl.333.

[34] M. N. Rafi, D. J. Kim, T.-H. Chen, and S. Wang, “[Order Matters! An Empirical Study on Large Language Models' Input Order Bias in Software Fault Localization](https://doi.org/10.1145/3744916.3764524),” Proc. ICSE, pp. 144–155, 2026. DOI 10.1145/3744916.3764524.

[35] Z. R. Tam, C.-K. Wu, Y.-L. Tsai, C.-Y. Lin, H.-Y. Lee, and Y.-N. Chen, “[Let Me Speak Freely? A Study On The Impact Of Format Restrictions On Large Language Model Performance](https://aclanthology.org/2024.emnlp-industry.91/),” Proc. EMNLP Industry Track, pp. 1218–1236, 2024. DOI 10.18653/v1/2024.emnlp-industry.91.

[36] I. Y. Lee, L. D'Antoni, and T. Berg-Kirkpatrick, “[The Format Tax: Separating the Cost of Requesting Structure from the Cost of Enforcing It](https://proceedings.colm.cc/paper_files/paper/2026/hash/ccf4d038975434f974374fcc18119e4d-Abstract-Conference.html),” Proc. COLM, 2026.

[37] K. Hanna and C. Feng, “[A, B, C, or Stable? Accuracy and Order Sensitivity Diverge in LLM Multiple-Choice Evaluation](https://arxiv.org/abs/2608.11947v2),” arXiv:2608.11947v2, preprint, 2026.

[38] H. Gao and Y. Lai, “[A novel method for analyzing output variations from large language model caused by different input option orders and improving applications of large language models in medicine](https://doi.org/10.1093/jamiaopen/ooag149),” JAMIA Open, vol. 9, no. 6, Art. no. ooag149, 2026. DOI 10.1093/jamiaopen/ooag149.

[39] Qwen Team, “[Qwen3-4B-Instruct-2507 model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507),” Online, accessed Dec. 16, 2026.

[40] Mistral AI, “[Ministral 3 3B Instruct model card](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512),” Online, accessed Dec. 16, 2026.

[41] A. C. Cameron and D. L. Miller, “[A Practitioner’s Guide to Cluster-Robust Inference](https://doi.org/10.3368/jhr.50.2.317),” J. Hum. Resour., vol. 50, no. 2, pp. 317–372, 2015. DOI 10.3368/jhr.50.2.317.

[42] C. F. Manski, “[Partial identification with missing data: concepts and findings](https://doi.org/10.1016/j.ijar.2004.10.006),” Int. J. Approx. Reason., vol. 39, no. 2–3, pp. 151–165, 2005. DOI 10.1016/j.ijar.2004.10.006.

[43] simplejson contributors, “[JSON encoder and decoder, changes in 3.19.0](https://simplejson.readthedocs.io/en/latest/),” Online, accessed Dec. 16, 2026.

[44] Falcon contributors, “[Routing in Falcon 4.0.0, DateTimeConverter](https://falcon.readthedocs.io/en/4.0.0/api/routing.html#falcon.routing.DateTimeConverter),” Online, accessed Dec. 16, 2026.

[45] Y. R. Dong et al., “[Value of Information: A Framework for Human–Agent Communication](https://aclanthology.org/2026.acl-long.1987/),” Proc. ACL, pp. 42879–42896, 2026. DOI 10.18653/v1/2026.acl-long.1987.
