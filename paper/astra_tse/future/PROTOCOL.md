# Caller evidence and deployment choices

**Prospective pilot design, 16 December 2026 UTC. No model responses collected.** The seven packages, 28 calibration probes, selected versions and the results for the four evaluation inputs per direction are known to the designers. The model does not receive those evaluation outcomes. Reusing an existing panel makes this a method development exercise. The manuscript contains no estimate from this pilot.

## Question that could change a maintenance decision

After a version change a caller result may favor keeping the installed default, switching to the other one, or asking the client. Can a model use the supplied sampling law **and** a two-branch deployment rule? Does replacing that rule by its truth table change performance on exactly the same cases? The table gives the same information but changes length and wording. Even complete success can reflect a finite shortcut. The study measures the joint task under these presentations. It does not isolate code comprehension or ask the model to edit a package.

**Primary descriptive comparison.** For each qualified model, report the paired table-minus-code difference in complete four-choice success. Give counts of blocks solved by both, by each alone and by neither. Report the raw difference and the mean of the three within-package differences. Keep zero and negative differences. The directional conjecture is that the table helps on each package in both families. Any package tie or reversal in either family defeats this uniform claim. A positive pooled contrast cannot rescue it.

**Secondary behavioral comparison.** Score one selected file on four inputs per destination. Compare average loss with always keeping, always switching, minimizing calibration loss before seeing the result, and minimizing that loss after observing the result and knowing the law. Give the four calibration strata separately. Less loss than the fixed rule on distinct, decision-changing observations is the proposed practical gain. An increase or tie defeats that claim. Do not infer deployment incidence, migration success outside these inputs or independent software samples from the number of prompts.

## Fixed material and exposure

Each of Click, Falcon, marshmallow, msgpack, peewee, PyMySQL and simplejson supplies two migration directions and two probes per direction. X is the destination literal and Y the other literal. The request gives X and Y equal prior probability. Each calibration row counts mismatches on two earlier inputs against reference behavior under one explicit setting. The files keep the destination default or replace it with the other release's literal. The four later input comparisons per direction remain on the evaluator side.

The reference runner uses the requested setting on 1 or 9 of 10 equiprobable cards, reversing it otherwise. Retain both displays when the two recorded results differ. When both settings give the same result, show that single result once and give it double weight in expected loss. There are 42 distinct displays across 28 probes. Display and choice labels have no fixed association.

| Calibration comparison | Opposite strictly preferred files across the two requests | Other loss rows |
|---|---:|---:|
| Two distinct probe results | 8 | 6 |
| Same probe result | 4 | 10 |

Only the top left cell contributes to the primary endpoint. Falcon contributes four probes. MessagePack and simplejson contribute two each. The other cells detect inappropriate dependence on the display, the law or the file. Identification of the producing setting alone need not change the optimal file. Neither probe for Falcon is uninformative. Thus a within-package effect of identifiability cannot be estimated there.

## Assignments and controls

The deployment maps profiles elm and oak one-to-one to keep and switch. The Python presentation changes only `==` to `!=` within an operator pair. Its matched table exchanges the selected files. The anchor profile and first branch vary by context. Letter assignment and presentation order of the menu vary independently. The file descriptions precede both. A direct order names a file, never the correct response letter.

| Presentation | Per profile | Design |
|---|---:|---|
| Python deployment | 672 | 42 displays × 2 rates × 2 operators × 2 labelings × 2 menu orders |
| Equivalent table | 672 | Same decisions and permutations |
| Direct file orders | 448 | 14 directions × 2 demanded files × 2 deployments × 4 layouts × 2 presentations |
| Neutral rate | 84 | 42 displays × 2 deployments at 5 of 10 |
| Ask the client | 756 | 42 displays × 2 deployments × 3 rates × 3 fees |
| Matched history | 168 | 42 displays × 2 deployments × 2 rates represented by pairs of past settings |
| Abstract table | 168 | 42 displays × 2 deployments × 2 rates with opaque result symbols |
| **Total** | **2,968** | One scheduled attempt per unique message |

One layout per probe is selected for the last four diagnostics. Each of the four layouts occurs seven times across probes. Compare each diagnostic only to its matched layout and decision rule. In a history, a card that matched its past request always follows a new request, and a card that differed always reverses it. The abstract arm retains the loss table and renames the outputs. It changes wording and length as well as context.

For each direct presentation there are 112 orders per physical action. Require at least 84 successes on **each** of the four margins in each model before comparing qualified families. A score of 84 is a 75% engineering screen. It has no significance interpretation. Preserve every profile and its raw scores if the screen fails. Two pinned families are required and cannot be replaced after seeing results. A failed control means no qualified two-family comparison.

Run one fresh chat at a time in a laboratory environment. The deterministic schedule sorts short blocks and then their contents by seeded SHA-256 keys. Each prompt receives the two profiles in a separately randomized order before the next prompt. The schedule ignores model outputs. Use no warm conversational state or exposed workspace. Confirm an actual digest for weights, chat template, tokenizer and runner before generating a plan. Test the transport, budget, token counting, model identity and stop rule on unrelated examples first. Record refusal and truncation. Preserve requested and actual identifiers. No retries, post hoc repairs, additional families or extension of a successful cell.

## What could solve the task?

A primary block varies only the deployment and rate at fixed package, direction, probe, display, labeling and menu order. The number of blocks per presentation is 8 × 2 × 4 = 64. All four targets are strict. They form a diagonal pattern with two As and two Bs. Ignoring either deployment or rate precludes complete success in a block. Ignoring letter assignment can still solve a block, but precludes success on both label assignments for that menu. The verifier tests the actual strings after deleting each field. It also demonstrates that a grammar reader using only the displayed information can succeed without running Python or understanding the libraries.

Given a distinguishable Y display, the posterior on Y equals the runner's match rate. A distinguishable X display complements it. Shared displays leave equal weights. The calibration loss is the posterior-weighted mean mismatch per input. Any minimizing choice earns credit. The ask option reveals the request and takes the better calibrated file for the known setting, keeping on a tie. Add a fee of 0.025, 0.200 or 0.600 mismatches per input. On 252 assignments per fee, the unique optimum is to ask on 120, 56 and 0 respectively. These are mathematical targets.

The primary score counts a failure for a missing or invalid choice. Expected losses penalize one mismatch per input for such an assignment. The scorer also reports usable-only performance and the coverage. Ties can inflate single-choice success, so give them separately. Never turn a selected literal into executable code. Score the file by looking up the previously measured outcomes.

## Precision and scale

Three packages determine the primary result. Even unanimous nonzero differences give a minimum exact two-sided sign probability of 2/8 = 0.25. There is no confirmatory test here. A larger project sample must precede any population claim. Neither repeated menus nor eight measurements from one package increase the number of independent units.

For planning only, suppose independent projects have a 25% tie probability. Given a difference, let p be the chance the table wins. For a proposed project count n, enumerate the binomial number m of non-ties and the binomial number of wins given m. Reject on either tail whose doubled null probability is at most 0.025, allowing two prespecified model tests by Bonferroni at family level 0.05. The table gives per-model rejection probabilities. Dependence across models prevents a simple multiplication for joint power.

| Conditional p | 15 projects | 30 | 60 | 100 | 150 |
|---|---:|---:|---:|---:|---:|
| 0.65 | 0.066 | 0.149 | 0.356 | 0.609 | 0.814 |
| 0.75 | 0.207 | 0.490 | 0.865 | 0.986 | 0.999 |
| 0.85 | 0.496 | 0.879 | 0.998 | 1.000 | 1.000 |

Values are rounded to three decimals. The [full enumeration](design.json) includes a null check, zero ties and both test levels. The scenarios do not use an estimated pilot effect. A confirmatory comparison would need a new frame, an independent pilot on other packages, a domain-specific loss threshold, a public plan fixed before observation and a separate analysis of failed qualification.

## Budget and stopping

There are 5,936 planned attempts for two profiles. With a 2,048-token total window, at most 16 generated tokens per request and no retries, the maxima are 12,156,928 total token slots and 94,976 generated tokens. The former includes the latter. Message bodies span 443–1,449 UTF-8 bytes. Byte counts cannot establish tokenizer fit. Count the fully templated prompt and reserve the full generation budget before any send. Different templates or truncation require a separate design. No machine time, monetary cost or throughputs for model evaluation have been measured.

The software exports and scores JSON locally. No inference provider, funding, real profiles, human ratings or external dispatch are configured. The authorized model spending for this preparation is zero. A future laboratory must verify resources, approval and hardware independently. Stop at the end of the plan or the first host, identity, delivery or resource limit. Keep completed replies and give missing statuses explicitly. See the [record specification](SCHEMA.md).
