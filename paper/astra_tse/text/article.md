# Can a Model Infer a Requested Default? Paired Tests on 60 Python Packages

Imran Zakirov, Nuriya Iosifova, Anna Kramich

## Abstract

An execution trace can illustrate a requirement or a bug. Can its selection process tell an assistant which behavior to preserve? We tested choices between two defaults in 60 Python packages. Explicit tickets named the target. Without a ticket, reversing the sampling probabilities made the same displayed binding favor opposite requests. We crossed opposite optimal actions with two label assignments. In a retrospective comparison, Qwen3 4B with letter replies followed all four orders at 50 of 60 installations and made all four optimal inferences at 0 of 60. Across 120 inference pairs, it chose both optimal actions in 6, chose neither in 7 and repeated its answer in 107. A lookup fitted separately to each installation and labeling could recover only one complete success from single replies. Ministral 3 3B always chose B with letter replies. Neither task required reading code. Separately, a deterministic rule used caller results to select files in 7 packages. Under an assumed sampling law, using this evidence reduced expected mismatch on new inputs from 25% to 15%. Only 14 of 56 comparisons required different files for opposite requests. In that subset mismatch fell from 50% to 10%. No model saw these caller observations.

**Index terms** API evolution, test oracles, code generation, software maintenance, empirical software engineering

## The maintenance decision

Suppose a developer upgrades the MessagePack library in a service that sends keys to a legacy reader. A test for the string `'ab'` passes. A test for the byte string `b'ab'` fails. Should a coding assistant change the packer's default?

We ran these inputs on two releases of `msgpack`. The Python packer changed `use_bin_type` from `False` in version 0.6.2 to `True` in 1.1.2 [1]. Both releases encoded the string as `a2 61 62`. For the byte string, the older packer produced those same three bytes and the newer one produced `c4 02 61 62`. Copying the old default into the new file restored the old encoding on this input.

The change helps a client who needs compatibility with the reader. It defeats a request to distinguish bytes from text. Even a faithful record of the old encoding leaves a question open. Did the client select that run to show what should happen, or to demonstrate a bug?

Two distinctions matter. An assistant can give the same answer to opposite requests. A test can give the same verdict on opposite edits. Passing a test alone cannot locate either failure. This small instance of the test oracle problem [2] lets us enumerate the alternatives at both steps.

We study an assistant that chooses a default and a tool that applies it. At each site we supply the location and both values. We cross two opposite orders with two assignments of the choice labels. With letter replies, copying the ticket suffices. Next we withhold the ticket and change how a displayed binding was selected. The binding and installed signature stay fixed while the more likely request reverses (Fig. 1).

![What a fixed display tells us about the request. The MessagePack example uses the recorded decks and Qwen3 replies for one assignment of labels. The runner is hypothetical. Both requests have prior probability one half. With nine H cards the preferred action is to switch to False. With one, it is to keep True.](figures/decision.png)

**Figure 1.** What a fixed display tells us about the request. The MessagePack example uses the recorded decks and Qwen3 replies for one assignment of labels. The runner is hypothetical. Both requests have prior probability one half. With nine H cards the preferred action is to switch to False. With one, it is to keep True.

With letter replies Qwen3 4B followed all four orders at 50 of 60 installations. It never chose the more likely request on all four inference prompts at an installation. One error defeats this strict criterion. Across 120 pairs, Qwen3 reversed correctly 6 times and incorrectly 7 times. In the remaining 107 pairs it gave identical replies when the optimal choice changed. A tool given only that reply and the common context cannot recover both choices.

Neither task requires code comprehension. We therefore test the files separately. We compare the selected edits with caller observations on both releases, then ask whether the source of an observation can help select a file for other inputs. The first contrast is retrospective. We fixed the additional inputs and file choices before executing those tests.

**RQ1.** Does the assistant follow explicit orders under both labelings? How do results differ between letter and literal replies?

**RQ2.** Does the choice reverse when the same display favors the other request? What can a tool recover from one reply or from both labelings?

**RQ3.** When do caller tests distinguish the two files and confirm agreement with the other release?

**RQ4.** Can a rule using a recorded caller result and its selection probability reduce mismatches on new inputs?

The model study measures decisions. The caller studies measure behavior on selected inputs. At the sites they share, each valid reply selects one of the two tested files. We make no assumption that a correct choice of binding guarantees compatibility.

## Requests, observations and replies

### The source of an observation

A **request** specifies the value a parameter should receive when a caller omits the argument. The **binding** is the declared default, before the body interprets it. We offer the distinct scalar defaults from two releases. An action keeps the installed binding or switches to the other one. Either action can have consequences beyond the declaration.

An explicit ticket naming mode A requires A even if the display shows B. Without a ticket, the prompt specifies how to interpret the display. A runner draws one of ten cards uniformly. An H card runs the requested mode and an F card runs the other. In either case the display reports the binding of the mode that ran.

Let $h$ be the fraction of H cards. The likelihood of seeing binding $z$ is $h$ if the request is $z$ and $1-h$ otherwise. With equally likely requests, Bayes' rule gives

$$
\Pr(\text{request}=z\mid \text{display}=z,h)=\frac{h}{h+(1-h)}=h.\tag{1}
$$

By (1), the optimal choice follows the display with nine H cards and opposes it with one. It satisfies the latent request with probability 0.9 in either regime. Always following the display averages 0.5 over equally weighted regimes. If the cards are hidden and the regimes equally likely, both actions also score 0.5.

We score conditional on the displayed binding under this stipulated law. We never sampled a client or observed a latent ticket. Either binding has probability one half under either regime. The paired design holds the binding fixed and changes which request it favors. The deck change can also alter the number of input tokens.

### What could a downstream tool recover?

Give a controller one reply and a key identifying the installation, display, task, interface and label assignment. The key is shared by two prompts with opposite optimal actions. Exclude the changing ticket or deck, trial order, history, timing and token counts. The controller must select a binding. To measure the information left in a reply, allow a separate lookup for each key, fitted to the very answers being scored.

Among $N$ pairs let $C$ have identical reply strings. Write $p$ for the probability of satisfying the request with the optimal action. Here $p$ is one for orders and 0.9 for visible decks. With equally weighted prompts, maximum mean agreement is

$$
A_{\max}=p-\left(p-\tfrac{1}{2}\right)\frac{C}{N}.\tag{2}
$$

**Proof.** On identical replies the lookup gives the same answer twice, scoring $p$ and $1-p$. Randomization cannot improve the expected mean of one half. On distinct replies the lookup can always assign the optimal actions. Averaging gives (2). This is optimal decision making from an observed message [3], even when that message is an invalid literal.

At an installation a deterministic lookup can succeed throughout if and only if replies differ within each labeling. The two keys can use different mappings. A tool given both replies together has more information. One given the original ticket or deck can solve the problem directly.

This calculation describes stored replies. For future calls, let $D$ be the total variation distance between the two reply distributions for one key. The optimal classifier identifies the regime with probability $(1+D)/2$ [4]. Mean agreement is then $1/2+(p-1/2)D$, assuming that the reply depends on the latent request only through the prompt. One observed reply per prompt cannot establish $D$.

### What if errors have different costs?

To compare the value of different signals [5], set a common prior $\pi$ on keep requests. Conditional on either request, give probability 0.9 to the deck that would favor it at equal priors and 0.1 to its counterpart. This reweights existing replies. Use the same loss for each action and request across contexts. One possible action asks a perfectly informed client for a fee.

Let $R_0$ denote minimum expected loss given the key, and $R_d$ and $R_r$ the corresponding minima with the deck or the reply added. A fitted lookup identifies the deck exactly on pairs with distinct replies. Its risk is $R_d$ there and $R_0$ elsewhere. Thus

$$
R_0-R_r=\frac{N-C}{N}\left(R_0-R_d\right).\tag{3}
$$

By (3), Qwen3 letter replies can preserve at most 13/120 of any positive loss reduction available from the deck. If stakes vary across packages, each pair instead carries the weight of its own possible reduction. No release prompt offered clarification.

### Two tests of the diagnosis

If the parser merely misinterprets distinct replies, a fitted lookup could recover the lost decisions. Repeated replies put a limit on that explanation. We developed this diagnostic after seeing the release results. It cannot establish why the model emitted a particular string.

Verification can also lose a distinction. Compare both files with the opposite release on one input. A pass by the edited file alone favors transfer. A pass by the original alone means the transfer spoils agreement. If both or neither pass, the test cannot choose. The client can still require a particular binding.

## Relation to existing evaluations

### Opposite requests for the same program

Liang et al. [6] give a code model two sets of expected outputs for the same inputs. Success requires implementing both rules on unseen inputs. Descriptions of each rule control for implementation ability. Here even the observed binding stays fixed. What changes is how the observation was selected. Supplying the candidate edits exposes errors before code generation.

Metamorphic testing relates executions under input transformations [7]. CheckList separates invariance from directional change [8]. Our edit should survive relabeling and reverse with the request. Honarvar et al. [9] test consistent correctness in neighborhoods of programming questions. MuCoCo [10] uses meaning-preserving mutations. SpecPath [11] varies the history leading to the same active requirement. Jin and Chen [12] test reviewers on correct and buggy implementations of a fixed requirement. Our explicit control varies the requirement for a fixed implementation.

In CTF-Code small wording changes can alter the target substantially [13]. NoFunEval tests editing and classification under additional requirements [14]. FixedBench asks whether agents can leave code alone when warranted [15]. Pairing orders makes unconditional action and unconditional inaction equally unsuccessful at every site.

### Which edits preserve behavior?

Du and Ma [16] model Python APIs to detect breaking changes. Montandon et al. [17] examine client impact for 93 default changes in three data science libraries. LibEvolutionEval [18] and LibEvoBench [19] test code models on evolving libraries. Here both values are supplied. Even perfect recall of the newest release leaves the request open.

DeBBI prioritizes clients for detecting behavioral incompatibilities [20]. Jayasuriya et al. compare client tests across dependency updates [21]. Gilesi compares snapshots of API interactions [22]. A snapshot can illustrate either intended or unwanted behavior. We ask whether knowing how it was selected helps preserve the intended behavior on new inputs.

Our comparison draws on differential testing [23], mutation testing [24] and evidence that passing tests need not imply patch correctness [25]. Testora judges observed differences against pull request intent [26]. BBCBench includes upgrades where restoring previous behavior would be wrong [27]. X. Chen et al. [28] compare release checks with hidden client obligations for candidate migration repairs. We test the same file against two obligations. A correct transfer of a declared default can fail an explicit comparison with another release.

### Selection and presentation of evidence

Sampling assumptions change what people infer from identical examples [29]. Alister et al. [30] held target clues fixed while varying information about the provider. Pragmatic synthesis models example selection to identify the intended program [31]. Here the likelihood ratio for the displayed binding moves from nine to one ninth.

Si et al. [32] probe preferences between rules consistent with ambiguous demonstrations. Ambig-SWE [33] allows clarification of an underspecified issue. ExPairT-LLM [34] uses pairwise questions to select programs. Our model experiment allows one response. We examine how much information that response preserves and separately evaluate the value of a perfect answer.

Presentation matters for frequencies [35], option labels and positions [36], and ordering evidence in fault localization [37]. Prior studies compare free and structured replies [38] and disentangle instructions from decoding constraints [39]. Our relabeling changes token assignment and option order together. Our interfaces change instructions and constraints together.

Hanna and Feng [40] found that accuracy and order sensitivity need not improve together. Gao and Lai [41] use variation across orders to decide when to abstain. We test a binary version of that idea. Does choosing the same default under both labelings identify a reliable action?

Three comparisons address what these evaluations leave open. We match orders to inferences requiring the same edit (Table 3), bound how many distinctions a tool can recover from one or two replies ((2), [S26](../supplement/guide.md#two-answers)) and test on new inputs whether the source of a caller result can change a migration outcome (Table 7).

## Study design

### Release frame

We screened 240 Python distributions chosen for convenience ([S6](../supplement/guide.md#frame)). At each January 1 cutoff in 2020, 2023 and 2026 we selected the highest eligible dotted numeric release uploaded before that date. We required a non-yanked source tarball in the specified format. If an archive exceeded 4 MiB, we skipped that snapshot without substituting an older release. For 202 packages we could compare distinct earliest and latest snapshots. These releases need not be consecutive.

We matched a module path, function or direct class method, and keyword-addressable parameter by name. Constructors and asynchronous definitions qualified. Both defaults had to be finite numbers, Booleans, short strings or `None`, unequal under Python equality. An integer one and floating-point one alone would not qualify. After inspecting candidates but before any release prompts, the study excluded three parameters in two packages to avoid policy decisions. This left 297 candidates in 61 distributions.

Within packages we preferred, in order, unchanged parameter layouts, two non-null values, matching literal types, undecorated definitions, no ellipses and shorter signatures. Names broke ties. We took one site per package for the first 60 distributions in normalized alphabetical order under the planned cap. XGBoost was the unused final case. An **installation** denotes the package, site and assigned base release ([S7](../supplement/guide.md#sites1)–[S9](../supplement/guide.md#sites3)). We did not install these distributions.

The sample includes 43 methods and 24 constructors among them. Names, kinds and required arguments have the same layout in 37 pairs. In 36 pairs one default is `None`. Our spelling filter admits a Celery integration fixture and a method internal to pip. A public-looking name cannot establish API support or client impact.

### Paired prompts

We shuffled packages with a fixed seed. In each block of four we randomly assigned each combination of installed and displayed release once. Thus the display matched the installation half the time. Ten randomly ordered prompts per installation crossed both labelings with five conditions. The signature preserved parameter order, removed annotations and used ellipses for unrendered defaults. We supplied no body, tests, documentation or release history.

Each labeling contributed five fresh chats ([S12](../supplement/guide.md#example)).

* **Keep and switch.** Show a neutral deck with five H cards. Change only the ticket's final character to request the current or alternative binding.
* **High and low.** Replace the ticket with a question mark. Show nine or one H cards. Use the same permutation of positions so eight characters differ. Hold the displayed binding fixed.
* **Masked.** Replace all ten cards with question marks. Reuse this single reply as a control for both visible regimes.

Prompts state the sampling law, equal prior and precedence of explicit tickets. The literal interface requests one Python literal. A bounded parser checks both type and value against the menu. The letter interface changes the instruction and constrains generation to the JSON strings `"A"` and `"B"`. The tool maps letters to trusted literals. Unmatched replies earn zero. We never execute model text.

### Models and collection

Qwen3 4B Instruct 2507 [42] and Ministral 3 3B [43] completed both interfaces. Both ran locally with `Q4_K_M` quantization in Ollama 0.35.0. We matched full SHA-256 digests in the plans to public model manifests ([S11](../supplement/guide.md#models)). Each prompt received one request with temperature zero, seed 20261215, a 2,048-token context and at most 24 generated tokens. These settings do not guarantee reproducibility across devices.

On four synthetic fixtures, 32 of 40 Qwen3 literal replies failed to identify a menu value. This motivated adding the matched letter interface for two models. A local commit about ten seconds before the first release request contains both protocols, a secondary reader for literal proposals and six release plans ([S4](../supplement/guide.md#timeline)–[S5](../supplement/guide.md#history)). We exclude all 240 fixture replies. There was no public preregistration.

The six rosters planned 3,600 calls. Collection ran serially on December 16, 2026, in blocks for Qwen3 literal, Ministral letter, Ministral literal, Qwen3 letter and Qwen2.5-Coder 7B literal. A host-load stop left 2,670 replies, one request with unknown outcome and 929 unstarted assignments. We did not retry. Granite 4 Micro never began ([S13](../supplement/guide.md#interruption)). Departing from the sensitivity code's requirement for all six rosters, we describe the four complete blocks and bound the missing results separately.

### Endpoints and sensitivity

The primary endpoint requires four correct orders at an installation. Each interface has 120 keep orders and as many switch orders. The protocol requires at least 75% correct on each margin to interpret an inference failure as selective. This engineering screen has no significance level.

The secondary endpoint requires all four more likely actions on visible decks. For expected ticket agreement, the optimal action earns 0.9, the other valid action 0.1 and an invalid reply zero. Averaged over regimes a valid masked choice earns 0.5. We report paired visible-minus-masked differences in percentage points, keeping both labelings and all uses of a masked reply together.

We weight packages equally. The planned bootstrap used 10,000 package resamples with replacement and the roster seed. We also group by 54 repository namespaces inferred from distribution metadata [44]. We report 2.5th and 97.5th percentiles and ranges after deleting one unit. For paired gaps we additionally computed exact bootstrap distributions. Each draw contributes a group's success difference and opportunity count. We count all sequences reaching each pair of totals after as many draws as groups, then take ratios ([S37](../supplement/guide.md#law)–[S40](../supplement/guide.md#simulation)). These ranges describe sensitivity to weighting. An all-zero panel stays zero in every resample and supplies no upper bound for unseen packages. For interruptions we allow each missing block to fail or pass [45].

We selected the contrast between orders and inferences after inspecting the results. Pair classifications, fitted limits, subsets defined by performance and links to calls are retrospective. We retain the planned primary criterion for every complete interface.

### Source and caller checks

The edit tool kept the original bytes or inserted the opposite literal in the pinned file. Checks required unchanged surrounding bytes and an unchanged syntax tree after masking that literal. A separate reader located the declaration, compared typed defaults, rebuilt both files from archived spans and verified hashes.

We selected 12 packages that appeared to support local calls from source ([S43](../supplement/guide.md#probes)). For two inputs per package the driver omitted the argument or supplied either value, on both releases and both edited copies. Each input required 12 calls. The harness recorded typed argument bindings at entry and the projected result or exception class. The original study repeated the panel after excluding indirect entries. Its driver shared one interpreter across six calls per file. We later specified a repeat with one fresh process per call on the same host ([S50](../supplement/guide.md#replication)).

Completeness requires entry on every call with the intended binding throughout. The main comparison also requires normal returns for both released omissions. We check each explicit override for stability after editing. Local comparisons require only the six traces on one base. To link decisions to tests we look up the selected file by hash on the assigned base. Reusing a result adds no call. We assess compatibility per input and across each package's returning inputs. This requirement is separate from the ticket for a binding.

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

When Qwen3 had to emit a literal, 28 installations passed. Of the 60 matched installations, 30 passed only with letters, 8 only with literals, 20 with both and 2 with neither. The paired difference was 36.67 percentage points. Its simulated central 95% range under namespace resampling was 20.97 to 52.63 points.

### How much can a more permissive parser recover?

Rejected replies explain only part of the gap ([S16](../supplement/guide.md#parsing)–[S17](../supplement/guide.md#optimistic)). Of 31 unmatched explicit Qwen3 replies, 27 were parseable scalars outside the menu. For example, a string spelling `None` has a different type from the value `None`. On 13 installations at least one explicit literal was unusable. All of them passed with letters. Even among the 47 installations with four usable literal replies, 17 passed only with letters and 8 only with literals. This last comparison conditions on the replies. The two runs also differ in wording, decoding and time, so the counts do not identify a causal effect of a grammar.

The 23 usable but incorrect literals span 20 installations. Even full credit for every rejected reply would therefore yield only 40 successes. If identical replies under the same menu must receive the same interpretation, the cap falls to 39. In Jinja2, Qwen3 gave `True` for both opposing tickets when the menu offered `None` and `False`.

### Checking the controls

Ministral produced no strictly usable literal across 600 replies, including the masked trials. It returned the JSON string `"B"` on all 600 letter prompts. This yields exactly half of each type of explicit order, because each physical value appears under each letter. No paired order succeeds. A guaranteed valid response can thus coexist with complete insensitivity to the ticket.

The secondary reader accepts a limited set of recoverable proposals, including a fenced literal or one assignment to the named parameter. It leaves every valid literal unchanged. It raises Qwen3 to 32 complete explicit successes, leaving a paired advantage of 30.00 points for letters. Ministral still has none. An extracted proposal need not be a valid edit.

The two control margins matter even at identical accuracy. Consider a tool that leaves the file unchanged whenever the strict reader rejects a reply. On the same Qwen3 literals this policy and the secondary reader each satisfy 201 of 240 explicit orders. The tool gets 116 keep and 85 switch orders right. The secondary reader gets 109 and 92. Only the secondary reader passes both margins ([S18](../supplement/guide.md#fallback)).

## RQ2. Inferring the request

### How much does the unit matter?

Qwen3 with letters chose the optimal value on 119 of 240 evidence prompts. It followed the display on 93 of 120 high prompts and chose the alternative on 26 of 120 low prompts. Following the display throughout would succeed on every high prompt and fail on every low one.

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

Under a single labeling, Qwen3 solved 109 of 120 explicit pairs and 6 of 120 evidence pairs (Table 2). At least one labeling succeeded at 59 and 6 installations respectively. Even the most favorable allocation of the 6 evidence successes could yield at most 3 complete installations. The observed zero therefore adds little to the pair counts.

![Success on one prompt, both prompts in a pair and all four prompts at one installation. Denominators per series and task are 240, 120 and 60, respectively. Intervals span the central 95% of estimates from resampling repository namespaces with package weights. Some intervals fit inside the symbols.](figures/breakdown.png)

**Figure 2.** Success on one prompt, both prompts in a pair and all four prompts at one installation. Denominators per series and task are 240, 120 and 60, respectively. Intervals span the central 95% of estimates from resampling repository namespaces with package weights. Some intervals fit inside the symbols.

The gap between orders and evidence grows most when success requires both opposing choices (Fig. 2). It is 45.83 percentage points per reply, 85.83 per pair and 83.33 per installation. The corresponding exact central 95% ranges under namespace resampling are 41.80 to 50.00, 79.31 to 92.37 and 74.14 to 92.73 points.

The 50 installations that passed every order provide 100 evidence pairs. Qwen3 solved 4, reversed 7 and repeated its answer on 89. Expected agreement with the hidden request was 48.8%. This subset conditions on observed control performance. Failures outside it cannot explain the pattern.

### Holding the optimal edit fixed

After collection we matched each order to the deck favoring the same action. The signature, menu, display and optimal letter agree. The ticket and deck change ([S20](../supplement/guide.md#match)). An explicit ticket requires the action with certainty. The deck favors it with probability 0.9.

**Table 3.** Qwen3 letters for the same optimal action

| Shown | Best | Explicit | Inferred | Both | Neither |
| --- | --- | ---: | ---: | ---: | ---: |
| A | A | 59 | 34 | 34 | 1 |
| A | B | 60 | 26 | 26 | 0 |
| B | A | 50 | 0 | 0 | 10 |
| B | B | 60 | 59 | 59 | 0 |
| Total |  | 229 | 119 | 119 | 11 |

Shown identifies the letter assigned to the observed value. Best is the optimal letter in both tasks. Each row counts 60 installations. The last two columns count matches to Best on both tasks or on neither. Totals pool four decisions per installation.

One cell in Table 3 accounts for the installation result. When B denoted the display and A was optimal, Qwen3 chose A on 50 explicit orders and 0 inferences. The 50 were exactly the installations passing all four orders. This cell spans 30 keep and 30 switch decisions. With the labels exchanged, the corresponding counts were 60 and 26. Every optimal inference had a matching correct order. The converse failed on 110 decisions. Label and option position changed together.

The zero in this cell depends on the interface. With literals, Qwen3 chose the value assigned to A on 33 orders and 14 inferences, succeeding on both at 13 installations.

### What information survives in the answer?

Qwen3 returned identical letters in 107 of 120 evidence pairs. In 103 pairs the masked prompt also received that answer. Of 48 installations with repeats under both labelings, 28 always chose the display and 20 always chose B. Both patterns earn half credit. They select different edits whenever the display is A.

**Table 4.** Expected agreement with a hidden request

| Model | Reply | Deck | Mask | Gap | 95% range |
| --- | --- | ---: | ---: | ---: | ---: |
| Qwen3 | Letter | 49.67 | 50.00 | -0.33 | [-2.33, 2.00] |
| Qwen3 | Literal | 36.13 | 42.92 | -6.79 | [-11.58, -2.13] |
| Ministral | Letter | 50.00 | 50.00 | 0.00 | constant |
| Ministral | Literal | 0.00 | 0.00 | 0.00 | constant |

Deck and mask are percentages over 60 installations. The gap is their paired difference in points. Ranges resample installations. A constant gap has no variation to resample.

Of the 13 remaining pairs, 6 reversed correctly and 7 reversed incorrectly. Each correct pair raises its mean agreement by 0.4 relative to one half. Each reversed pair lowers it by 0.4. A net deficit of one pair accounts for the entire gap in Table 4. The table uses 10,000 simulated resamples. The exact project bootstrap range for the Qwen3 letter gap is -2.67 to 1.67 points. Both ranges include zero.

For literals, rejection and choice have different effects. Qwen3 lost 6.79 points relative to masking. Extra rejections at half credit forgone each cost 7.29 points. Alignment among usable choices added 0.50 points. Neither complete model passed the evidence criterion at any site under either primary interface. The secondary reader gives Ministral one such success while it still fails the explicit control.

### What does agreement certify?

Consider a tool that requests both labelings of one order or deck. It acts only on two usable answers selecting the same physical default. Applied retrospectively to Qwen3 letters, it returned 109 of 120 explicit decisions. All 109 were correct. This follows from a margin. One presentation of each order has B as its target, and Qwen3 got all 120 such presentations right. Whenever the other answer agrees, it must also be correct.

With abstentions counted as unfilled orders, the tool completes 109 of 120 correctly. Choosing a labeling uniformly at random would give 95.42% correct in expectation. The cost of unresolved requests matters ([S30](../supplement/guide.md#fees)). On evidence the check retained 67 of 120 decisions. Every retained choice followed the display. All 33 high choices were optimal and all 34 low choices were wrong.

Among $N$ comparisons with two usable answers, suppose the tool accepts $K>0$ and gets $J$ of these right. Each rejection contributes one optimal reply and each acceptance two or zero. The original $2N$ replies contain $S=2J+N-K$ optimal choices. Hence

$$
\frac{J}{K}-\frac{1}{2}=\frac{S-N}{2K}.\tag{4}
$$

By (4), filtering cannot move a fraction from below one half to above it. The identity also holds when a test instead requires different choices on opposite prompts. Only 6 of 13 such Qwen3 evidence pairs have the right orientation. No installation passes both checks ([S29](../supplement/guide.md#contrast)).

For literals the label check retained 85 orders. It got 82 right and 3 switch orders wrong. Of 52 retained inferences, 27 were optimal. The identity applies after excluding comparisons with an unusable reply.

### How many decisions could a lookup recover?

**One reply at a time.** At 11 additional installations the replies repeat under one labeling. Only one installation has distinct replies under both. A fitted lookup keyed by installation and labeling can therefore recover one complete evidence success and at most 54.33% expected agreement by (2). The observed mean is 49.67% and the full deck permits 90%. For orders the limit is 50 installations, already attained ([S24](../supplement/guide.md#mappings)).

The exception is `pytest`. In `addUnexpectedSuccess`, the installed default for `reason` is `None`. The display shows the alternative, an empty string. Qwen3 answered A on the high deck and B on the low deck under both menus. Exchanging labels reverses the meaning of both answers. A lookup given the installation and proposed physical value without the labeling recovers zero complete sites and at most 53.67% agreement. The best single mapping from letters to letters across sites exchanges A and B and reaches 50.33%.

**Both replies together.** Now give the tool both presentations of the same condition. It returns one binding per condition. A separate fitted lookup per site can choose correctly for both conditions whenever at least one labeling distinguishes them. The upper bound rises to 12 of 60 sites and 58% agreement ([S26](../supplement/guide.md#two-answers)).

A practical distinction is whether one rule can work across packages. Put the reply from the menu naming the display A first. There are four ordered reply vectors and 16 binary rules. Even the best shared rule solves at most 6 sites or 61 of 120 individual evidence decisions. Retaining agreements and choosing against the display on disagreements gives 119 of 120 correct orders and 59 of 120 optimal inferences ([S27](../supplement/guide.md#shared-rules)). We examined these rules after seeing the records. Fitted scores do not predict performance on new calls.

### Where the limit ends

For Qwen3 the high prompt always used one to four more input tokens than its low counterpart. A lookup additionally given that count can distinguish all 120 pairs in sample. Simultaneous access to both counts suffices to identify the longer prompt. Direct pairs had equal counts throughout.

A controller reading just three fixed cards can always recover the majority on these decks. The first card alone solves both conditions at 47 installations. Across positions this ranges from 40 to 53. The task can reveal a failure of a binary decision interface. Passing it requires neither code comprehension nor general probabilistic reasoning.

## RQ3. What would a caller test establish?

### From a selected binding to a file

All 120 base files passed both source checks ([S42](../supplement/guide.md#source-files)). Keeping the binding preserved every byte. Switching inserted the opposite release's scalar. The checker rejected all 240 comparisons against the wrong requested value. These results establish a destination for every valid decision, including a valid decision that violates its ticket.

Of 288 recorded calls, 234 reached the target with the expected binding. The driver logged 255 matching entries. In 21 calls to `peewee`, it recorded the same binding twice. We count each call once. Only 14 of 24 inputs, from 7 packages, had every required trace. The 10 incomplete inputs include import errors, failed calls and an access restriction. A fresh interpreter reproduced the full sequence of typed entries and the recorded result or exception in 288 of 288 calls. Repeating failures left the same inputs unavailable. All 56 explicit override comparisons on complete inputs agreed with their own unmodified release.

One complete input, a nonfinite float in simplejson, raised an exception on one release. This example is consistent with the documented change to `allow_nan` [46]. The edit reproduced the opposite observation in both directions if an exception class counts as an outcome. We report that separately from the 13 inputs that returned on both releases.

### Two tests with different targets

Each returning input can be checked starting from either release. On all 26 input-direction combinations, omission in the original file reproduced the result of passing its own default explicitly. Omission in the edited file reproduced the result of passing the other value explicitly on that same base. Yet on only 12 combinations did the explicit settings produce distinct observations. A local test on the other combinations could not detect the selected default change from the recorded result.

The local comparison requires only six calls on one base. This lets us recover 10 comparisons for which the other base lacks traces. Counting exceptions by class, the two settings yield different results on 20 of 38 complete local comparisons. Restricting this check to the 35 with six normal returns leaves 18 that distinguish the values. In every complete comparison the edited omission agreed with the explicit alternative on the original base.

Using the other release as a reference changes the question (Table 5). Both files matched in 12 of 26 comparisons. Only the original matched in 4. The two released observations differed on 5 inputs. Switching matched the other release in 8 of 10 directions. The two released observations agreed on 8 inputs. Switching spoiled that agreement in 4 of 16 directions. Aggregating each package's returning inputs into a suite yields 5 package-directions where only the edited file passes, 3 where only the original passes, 5 where both pass and 1 where neither passes.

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

**A useful witness.** Falcon changed its timestamp pattern to interpret an offset [47]. For the input ending in `+0200`, one release returned no datetime and the other produced a datetime with a two-hour offset. Transferring just the default reproduced the other observation in both directions. The result also transferred for the input ending in `Z`.

**A misleading success.** In Click 7.0 and 8.3.1, both unmodified releases produced `Usage: demo [FILE]` for the nonempty argument string. Replacing the earlier prefix with the newer `None` produced `Nonedemo [FILE]` on the old base. Page [S46](../supplement/guide.md#other-base) lists all four results. We omit final newlines here. The edit satisfies an exact request for the newer binding while breaking agreement on this input. With an empty argument string the edit went undetected.

**A transfer with no matching file.** For the older Marshmallow base in our collection example, both available settings yielded the same result. Neither reproduced the newer release. In the reverse direction the transfer worked on both inputs. The two-literal menu is too small to express some behavioral requests.

### Joining the recorded choices to the tests

The model saw one base per package ([S48](../supplement/guide.md#joins)–[S49](../supplement/guide.md#linked-sites)). This leaves 13 returning inputs for a direct join, with no duplication for labelings. On 8 of these inputs Qwen3 with letters selected the intended switch under both labels. On 9 inputs both selected files would match the opposite release. Only 7 satisfied both conditions. On just 3 of these inputs the model also met the keep orders and the test rejected the original file.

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

Selection changes the interface ranking. Among all 12 attempted packages, Qwen3 fulfilled every explicit order at 8 with each interface. Restricting to 7 with returning inputs leaves 4 with letters and 6 with literals. On the other 53 installations the counts are 46 and 22 ([S51](../supplement/guide.md#caller-selection)).

Consider scoring only agreement with the opposite release on switch requests. Always keeping passes 8 inputs and always switching passes 11 of 13. Qwen3 literals pass 12. The apparent gain over always switching comes from Click. Both literal replies kept the old value against the order, passing the nonempty usage test. Both letters implemented the switch and failed that test. Without Click, literals and always switching each pass 10 of 11 inputs.

Ministral always chose B, so it could never select the intended switch under both labelings. Yet both of its selected files would pass the opposite-release check on 6 inputs. These are exactly the inputs on which both files pass. This is a concrete way a test-only score can reward a policy that ignores the request. We linked each reply to an existing file and call. These examples share inputs and packages, and the small purposive panel gives no estimate of a deployment rate.

## RQ4. Using a result to guide migration

### A prediction from earlier calls

The model prompts always reveal the binding that ran. A recorded result need not do so. In the opening example, either setting can explain the string encoding but only one can explain the byte encoding. We tested when that difference could improve a migration decision.

We used all 7 packages with returning inputs. A hypothetical client wants to preserve the reference release's behavior under one fixed setting, equally likely to be either value. A maintainer migrating in either direction must select one destination file for four new inputs. Loss is the fraction of results that differ from the reference under the desired setting. A traced exception is compared by class.

We estimated both files' losses under each setting on the two earlier inputs. We selected the first calibration input whose two reference results differed, falling back to the first input if neither did. On that input we supplied one result. The runner uses the client's setting with probability $q$, equally often 0.9 or 0.1. When the result identifies which setting produced it, that setting has posterior probability $q$ by (1). Otherwise the prior stands.

The fixed rule minimizes mean calibration loss. The informed rule uses the same losses weighted by the posterior. Both keep the installed file on a tie. Only in Falcon, msgpack and simplejson could the result change the action. We predicted lower mismatch on new inputs in all six of those directions. Any tie or increase would defeat this prediction. The eight remaining ties follow by construction.

We fixed the inputs, actions, prediction and scoring code locally before testing ([S52](../supplement/guide.md#migration-plan)–[S54](../supplement/guide.md#migration-inputs)). We already knew the packages and earlier results. No model saw the caller observations.

### Measured inputs and expected mismatch

All 336 calls reached the target. The 12 traced exceptions were `ValueError` on nonfinite inputs to simplejson. For each of 56 input-direction combinations we enumerated both regimes, both settings and ten card draws. The 2,240 equally weighted cases describe a probability calculation on seven packages.

**Table 7.** Mismatch on four new inputs per package

| Package | Up, fixed | Signal | Down, fixed | Signal |
| --- | ---: | ---: | ---: | ---: |
| click | 50.0 | 50.0 | 0.0 | 0.0 |
| falcon | 25.0 | 5.0 | 25.0 | 5.0 |
| marshmallow | 0.0 | 0.0 | 50.0 | 50.0 |
| msgpack | 37.5 | 7.5 | 37.5 | 7.5 |
| peewee | 0.0 | 0.0 | 25.0 | 25.0 |
| pymysql | 0.0 | 0.0 | 50.0 | 50.0 |
| simplejson | 25.0 | 5.0 | 25.0 | 5.0 |
| Total | 19.6 | 9.6 | 30.4 | 20.4 |

Up migrates from the older release to the newer one. Down reverses that direction. Each pair of columns gives mismatch percentages without and with the recorded result and sampling rule. Each package has equal weight. A traced exception counts as an observation.

Mismatch fell from 25% to 15%, a reduction of 10 percentage points (Table 7). Both directions improved for each of the three predicted packages. Deleting one package at a time leaves gains of 6.67 to 11.67 points. Requiring normal returns in every call leaves 52 comparisons and a gain of 7.69 points. The calibration stays fixed.

The sign depends on knowing how the result was chosen. Interchanging the two probabilities raises mismatch to 35%. Copying the more likely setting when identifiable and otherwise retaining the installation gives 22.14%. Hiding the result reproduces the fixed rule. Even fitting both rules to the four test inputs leaves their losses unchanged in every direction ([S57](../supplement/guide.md#migration-controls)–[S59](../supplement/guide.md#migration-ask)).

### Which inputs account for the gain?

Each input and direction gives two possible contracts. Across the 112 contracts, 56 had one matching file, 42 had two and 14 had none. Comparing the sets of reference and destination results reveals four equally sized groups of 14 comparisons ([S56](../supplement/guide.md#migration-overlap)). This retrospective partition explains the average.

* **Both files work.** The reference settings and the files all give the same result.
* **Only the file matters.** The reference settings agree. Just one file matches, regardless of the client's preference.
* **Only the setting matters.** The files agree. Both match one setting and neither matches the other. Even a perfect answer cannot eliminate this loss.
* **Both matter.** The settings give different results and the files reproduce them one each. Here mismatch drops from 50% to 10%. The overall gain is this difference multiplied by 14/56. The calls establish which comparisons qualify. The assumed sampling law sets the reduction in this group.

The benefit depends on the client mix ([S62](../supplement/guide.md#migration-reliability)). In the last group the fixed rule keeps the file. If only 5% of clients want reference behavior under the alternative literal, the fixed rule misses 5% there and the informed rule still misses 10%. Overall mismatch then rises by 1.25 points. Conversely, if all clients require the reference default, a fixed rule that knows this can match the best informed rule.

### A check against the original replies

For each package's original installation and display, we tested the file selected by each Qwen3 letter reply on the four new inputs. In 14 of 14 package and labeling combinations, Qwen3 chose the same file on the high, low and masked prompts. For the visible decks, expected mismatch against the requested setting on the installation itself was 30.36%. Choosing the more likely binding would give 6.07% ([S60](../supplement/guide.md#migration-projection)–[S61](../supplement/guide.md#migration-assigned)). These replies used a displayed binding. The migration rule used one caller result and the calibration data.

## Alternative explanations

### Dependence on the selected packages

The Qwen3 letter series satisfies all four explicit orders on 24 of 29 installations when we simultaneously exclude names used in earlier tasks, changes in parameter layout and packages from repeated repository namespaces. It makes all four optimal evidence decisions on zero installations in this subset. It returns identical replies on 50 of 58 evidence pairs. The contrast persists without `None` in the menu (Table 8).

The apparent advantage of letters over literals is more sensitive. Where `None` was an option, Qwen3 passed 35 of 36 explicit controls with letters and 12 with literals. Of 23 usable but incorrect literals across the panel, 19 answered requests for `None`. On the other 24 sites, letters trailed literals by one full success (15 versus 16). Deleting one namespace can reverse this small difference. On individual orders letters still led 86 to 75 out of 96. Errors clustered more tightly for literals, with all four orders missed at 4 sites. This retrospective split cannot isolate a type effect ([S34](../supplement/guide.md#types)–[S35](../supplement/guide.md#type-targets)).

**Table 8.** Qwen3 under changes in package composition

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

Grouping packages matters because five distributions share the Pallets namespace, and two other namespaces each occur twice. Giving each namespace equal weight yields 85.37% explicit success for Qwen3 with letters. Removing one entire namespace at a time yields 82.76% to 85.45%. The visible-minus-masked difference ranges from -0.73 to 0.00 points under the same deletions. A shared namespace need not imply shared maintainers. Giving each of the 41 distinct high and low deck pairs equal weight yields 83.94% explicit successes and zero evidence successes ([S41](../supplement/guide.md#deck-weights)).

### Preserving the base and following the display

A policy that always keeps the base gets half the explicit choices right and never passes a pair. The two marginal rates for Qwen3 with letters rule out that simple account of its explicit successes. For hidden requests its choices matched the installed binding 131 times and the display 187 times out of 240. The latter is consistent with a tendency to follow the observed value even when the runner usually shows the alternative.

![Expected agreement given a hidden keep or switch request. Bars compare visible and masked decks on the same 60 installations. The dashed guides mark 50% within each class. The optimal rule with a visible deck attains 90% in each class. Unmatched replies receive no credit.](figures/tradeoff.png)

**Figure 3.** Expected agreement given a hidden keep or switch request. Bars compare visible and masked decks on the same 60 installations. The dashed guides mark 50% within each class. The optimal rule with a visible deck attains 90% in each class. Unmatched replies receive no credit.

The aggregate agreement score can hide different effects on the two types of requests. For Qwen3 with letters, revealing the deck reduced expected success on keep requests by 1.58 points and increased success on switch requests by 0.92 points (Fig. 3). Neither shift is stable in sign under project resampling. Equal total weight on the two request classes comes from the experimental design.

Under the reweighting in (3), expected agreement on the saved replies is linear in the keep prior. For Qwen3 letters the visible-minus-masked gap crosses zero at $\pi=11/30$. It is 0.42 points at a keep prior of 0.2 and -1.08 points at 0.8. The optimal actions with equal error costs remain opposite for every prior strictly between 0.1 and 0.9. This calculation holds the replies fixed ([S31](../supplement/guide.md#priors)–[S33](../supplement/guide.md#values)).

### Incomplete and negative evidence

In the interrupted Qwen2.5-Coder run, only 27 installations had replies. Its 3 complete explicit successes imply between 3 and 36 successes on the planned 60, and the corresponding evidence bounds are zero to 33. With 22 correct switch replies and 66 unobserved, even the most favorable completion reaches only 88 of 120 switches under the strict rule. The control requires 90. This arithmetic concerns the original reader. It does not bound performance with another interface.

Removing Qwen3 leaves no complete series that passes the direct control. The remaining data cannot establish a selective failure to use evidence. They still show that a constrained response can always be valid while carrying no information about the ticket. There is no release estimate for Granite.

### When the probabilities are supplied

We revisited two earlier studies of prompts that showed an installed function or adapter ([S65](../supplement/guide.md#earlier-cues)–[S66](../supplement/guide.md#earlier-contrast)). For each installation we crossed two diagnostic outputs with two logs. The requested and executed modes matched once or nine times in ten trials. Labels stayed fixed. With logs alone, neither Qwen3 nor Granite made all four optimal choices on any of 20 Python or 28 JavaScript installations. Adding just the count in Python left this unchanged.

With the count and both request probabilities by label, Qwen3 succeeded on 6 Python and 9 JavaScript installations. Granite succeeded on 2 and 3. A rule can then choose the label with the larger probability. Both studies used different tasks and response formats from the release experiment. Neither model met both control margins in either study.

## Implications and limits

### Evaluating a maintenance tool

On one base, request a change and then request that the file stay as it is. Exchange the labels and check which file each answer selects. The edit should change with the order and survive relabeling. Following the display passes the second check while ignoring the order. Choosing B every time can change the edit merely because the tool reordered its menu.

Keep the request available to the tool that applies the edit. Enforce a named value directly when possible. For a trace, establish why the client selected it. With the MessagePack example, a developer could ask whether a reader must accept the existing encoding or reject that encoding for byte strings. Either goal is consistent with the trace.

What is that question worth [48]? For a choice of two bindings, a perfect answer avoids all errors. With unit error cost, ask if the fee is below the current probability of error ([S30](../supplement/guide.md#fees)). For behavior, the answer may leave no suitable file. Ask only if the expected reduction in loss exceeds the fee. In the migration study, at a fee of 0.2 per input the informed rule never asked ([S59](../supplement/guide.md#migration-ask)). The models had no opportunity to ask.

To test compatibility, run both files on an input where the two client settings give different results. The MessagePack byte string does this. A result shared by both files cannot identify a better edit. If neither file meets the requirement, look beyond the declaration. Whether these checks reduce developer effort remains open.

### Threats to validity

**Construct.** The runner gives each observation a known likelihood. Operational logs rarely do. Copying a ticket and reading three cards suffice here. The tasks differ in difficulty and neither requires code comprehension. A failure identifies a decision the tested interface could not reliably deliver. It cannot establish how the model reasoned.

**Internal.** The installation and display stay fixed within a pair. With just one display per installation, we cannot isolate the effect of changing it. Comparing an order to an inference changes both ticket and deck. Relabeling changes token identities and option order together. The interfaces differ in instruction, decoding constraint and collection time. We have one draw per prompt, with no matched repeats to assess sampling, tokenizer or runtime variation.

**Software scope.** After masking the selected default and removing outer docstrings and annotations, only 7 of 60 paired function trees match. Even a matching body can call changed dependencies. An argument such as `None` can delegate behavior to an instance setting. The caller projections omit state changes, side effects and performance. Direct entry tracing can miss indirect effects. The new inputs were chosen with knowledge of the packages. They can expose a failed prediction about those cases but cannot estimate its frequency in client code.

**External and statistical.** Archive size, language and source layout constrain the convenience sample. No independent human ratings establish ticket realism. Public code may have appeared in training. Only one complete primary series clears the control. We did not test repository agents, patch discovery or negotiation. The resampling intervals describe changes in panel weights. They cannot quantify uncertainty about a new model or deployment. Several inputs share each package and reuse the same decisions.

A stronger test would interleave multiple control-passing models on caller results that do and do not identify their producer. It would independently vary the display, sampling description, option order and labels, with matched abstract prompts to measure what the code adds.

## Conclusion

Qwen3 with letters followed all four orders at 50 of 60 installations. It gave identical replies in 107 of 120 pairs favoring opposite choices. Agreement across labels retained 109 orders without error but 34 errors among 67 inferences. A fitted lookup can recover one complete inference success from single replies and 12 using both labelings. On new inputs, a separate rule that used the source of a caller observation reduced mismatch by 10 points. All of that gain came from 14 of 56 comparisons where opposite settings required opposite files. An evaluation needs to establish both distinctions before it can credit an edit with meeting a client's request.

## Data and code availability

The companion contains the protocols, release identifiers, exact prompt rosters, recorded replies, file digests, caller observations and analysis scripts. An independent reader reconstructs both letter series offline with the Python standard library. Verification against upstream code requires the pinned public archives. Pages [S67](../supplement/guide.md#rebuild)–[S70](../supplement/guide.md#new-model) give commands and identify inputs for each check.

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

[20] L. Chen, F. Hassan, X. Wang, and L. Zhang, “[Taming behavioral backward incompatibilities via cross-project testing and analysis](https://doi.org/10.1145/3377811.3380436),” Proc. ICSE, pp. 112–124, 2020. DOI 10.1145/3377811.3380436.

[21] D. Jayasuriya, V. Terragni, J. Dietrich, and K. Blincoe, “[Understanding the Impact of APIs Behavioral Breaking Changes on Client Applications](https://doi.org/10.1145/3643782),” Proc. ACM Softw. Eng., vol. 1, no. FSE, pp. 1238–1261, 2024. DOI 10.1145/3643782.

[22] G. Monce, T. Degueule, J.-R. Falleri, and R. Robbes, “[Client-Library Compatibility Testing with API Interaction Snapshots](https://doi.org/10.1109/ICSME64153.2025.00081),” Proc. ICSME, pp. 791–796, 2025. DOI 10.1109/ICSME64153.2025.00081.

[23] W. M. McKeeman, “[Differential Testing for Software](https://www.cs.tufts.edu/comp/150FP/archive/bill-mckeeman/DifferentailTesting.pdf),” Digit. Tech. J., vol. 10, no. 1, pp. 100–107, 1998.

[24] Y. Jia and M. Harman, “[An Analysis and Survey of the Development of Mutation Testing](https://doi.org/10.1109/TSE.2010.62),” IEEE Trans. Softw. Eng., vol. 37, no. 5, pp. 649–678, 2011. DOI 10.1109/TSE.2010.62.

[25] Z. Qi, F. Long, S. Achour, and M. Rinard, “[An analysis of patch plausibility and correctness for generate-and-validate patch generation systems](https://doi.org/10.1145/2771783.2771791),” Proc. ISSTA, pp. 24–36, 2015. DOI 10.1145/2771783.2771791.

[26] M. Pradel, “[Testora: Using Natural Language Intent to Detect Behavioral Regressions](https://doi.org/10.1145/3744916.3764527),” Proc. ICSE, pp. 3169–3181, 2026. DOI 10.1145/3744916.3764527.

[27] J. Chen, T. Bi, Y. Wang, and P. Thongtanunam, “[Who Broke Me? Execution-Guided Repair of Behavioral Dependency Breaks](https://arxiv.org/abs/2610.09267v1),” arXiv:2610.09267v1, preprint, 2026.

[28] X. Chen, G. Zhu, Z. Wang, and C. Wang, “[Accepted but Wrong: Silent Failures of LLM Code Repairs after API Migrations](https://arxiv.org/abs/2611.08269v3),” arXiv:2611.08269v3, preprint, 2026.

[29] P. Shafto, N. D. Goodman, and T. L. Griffiths, “[A rational account of pedagogical reasoning: Teaching by, and learning from, examples](https://doi.org/10.1016/j.cogpsych.2013.12.004),” Cogn. Psychol., vol. 71, pp. 55–89, 2014. DOI 10.1016/j.cogpsych.2013.12.004.

[30] M. Alister, K. J. Ransom, and A. Perfors, “[When a helpful bias is unhelpful: Limitations in reasoning about random and deliberately misleading evidence](https://doi.org/10.1037/xge0001939),” J. Exp. Psychol. Gen., vol. 155, no. 7, pp. 1784–1808, 2026. DOI 10.1037/xge0001939.

[31] Y. Pu, K. Ellis, M. Kryven, J. Tenenbaum, and A. Solar-Lezama, “[Program Synthesis with Pragmatic Communication](https://proceedings.neurips.cc/paper/2020/hash/99c83c904d0d64fbef50d919a5c66a80-Abstract.html),” Adv. Neural Inf. Process. Syst., vol. 33, 2020.

[32] C. Si, D. Friedman, N. Joshi, S. Feng, D. Chen, and H. He, “[Measuring Inductive Biases of In-Context Learning with Underspecified Demonstrations](https://aclanthology.org/2023.acl-long.632/),” Proc. ACL, pp. 11289–11310, 2023. DOI 10.18653/v1/2023.acl-long.632.

[33] S. Vijayvargiya, X. Zhou, A. Yerukola, M. Sap, and G. Neubig, “[Ambig-SWE: Interactive Agents to Overcome Underspecificity in Software Engineering](https://openreview.net/pdf?id=X2yzXtH4wp),” Proc. ICLR, 2026.

[34] T. Yuviler and D. Drachsler-Cohen, “[ExPairT-LLM: Exact Learning for LLM Code Selection by Pairwise Queries](https://doi.org/10.1609/aaai.v40i41.40755),” Proc. AAAI, vol. 40, no. 41, pp. 34557–34565, 2026. DOI 10.1609/aaai.v40i41.40755.

[35] M. Pournemat et al., “[Reasoning Under Uncertainty: Exploring Probabilistic Reasoning Capabilities of LLMs](https://aclanthology.org/2026.emnlp-main.37/),” Proc. EMNLP, pp. 811–829, 2026. DOI 10.18653/2026.emnlp-main.37.

[36] S.-L. Wei, C.-K. Wu, H.-H. Huang, and H.-H. Chen, “[Unveiling Selection Biases: Exploring Order and Token Sensitivity in Large Language Models](https://aclanthology.org/2024.findings-acl.333/),” Findings of ACL, pp. 5598–5621, 2024. DOI 10.18653/v1/2024.findings-acl.333.

[37] M. N. Rafi, D. J. Kim, T.-H. Chen, and S. Wang, “[Order Matters! An Empirical Study on Large Language Models' Input Order Bias in Software Fault Localization](https://doi.org/10.1145/3744916.3764524),” Proc. ICSE, pp. 144–155, 2026. DOI 10.1145/3744916.3764524.

[38] Z. R. Tam, C.-K. Wu, Y.-L. Tsai, C.-Y. Lin, H.-Y. Lee, and Y.-N. Chen, “[Let Me Speak Freely? A Study On The Impact Of Format Restrictions On Large Language Model Performance](https://aclanthology.org/2024.emnlp-industry.91/),” Proc. EMNLP Industry Track, pp. 1218–1236, 2024. DOI 10.18653/v1/2024.emnlp-industry.91.

[39] I. Y. Lee, L. D'Antoni, and T. Berg-Kirkpatrick, “[The Format Tax: Separating the Cost of Requesting Structure from the Cost of Enforcing It](https://proceedings.colm.cc/paper_files/paper/2026/hash/ccf4d038975434f974374fcc18119e4d-Abstract-Conference.html),” Proc. COLM, 2026.

[40] K. Hanna and C. Feng, “[A, B, C, or Stable? Accuracy and Order Sensitivity Diverge in LLM Multiple-Choice Evaluation](https://arxiv.org/abs/2608.11947v2),” arXiv:2608.11947v2, preprint, 2026.

[41] H. Gao and Y. Lai, “[A novel method for analyzing output variations from large language model caused by different input option orders and improving applications of large language models in medicine](https://doi.org/10.1093/jamiaopen/ooag149),” JAMIA Open, vol. 9, no. 6, Art. no. ooag149, 2026. DOI 10.1093/jamiaopen/ooag149.

[42] Qwen Team, “[Qwen3-4B-Instruct-2507 model card](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507),” Online, accessed Dec. 16, 2026.

[43] Mistral AI, “[Ministral 3 3B Instruct model card](https://huggingface.co/mistralai/Ministral-3-3B-Instruct-2512),” Online, accessed Dec. 16, 2026.

[44] A. C. Cameron and D. L. Miller, “[A Practitioner’s Guide to Cluster-Robust Inference](https://doi.org/10.3368/jhr.50.2.317),” J. Hum. Resour., vol. 50, no. 2, pp. 317–372, 2015. DOI 10.3368/jhr.50.2.317.

[45] C. F. Manski, “[Partial identification with missing data: concepts and findings](https://doi.org/10.1016/j.ijar.2004.10.006),” Int. J. Approx. Reason., vol. 39, no. 2–3, pp. 151–165, 2005. DOI 10.1016/j.ijar.2004.10.006.

[46] simplejson contributors, “[JSON encoder and decoder, changes in 3.19.0](https://simplejson.readthedocs.io/en/latest/),” Online, accessed Dec. 16, 2026.

[47] Falcon contributors, “[Routing in Falcon 4.0.0, DateTimeConverter](https://falcon.readthedocs.io/en/4.0.0/api/routing.html#falcon.routing.DateTimeConverter),” Online, accessed Dec. 16, 2026.

[48] Y. R. Dong et al., “[Value of Information: A Framework for Human–Agent Communication](https://aclanthology.org/2026.acl-long.1987/),” Proc. ACL, pp. 42879–42896, 2026. DOI 10.18653/v1/2026.acl-long.1987.
