# Ten questions for the authors

These are draft responses for discussion. The numbers refer to [manuscript Tables 1–6](../manuscript.md), the [V2 recount](../stat.json) and [pilot scores](../lab/results.json).

### 1. Haven’t other studies already shown that source history can reverse a choice?

Yes. [Zhang and colleagues](https://arxiv.org/html/2610.12788v1) exchanged histories on conflicting reports. [Pu and colleagues](https://proceedings.mlr.press/v235/pu24c.html) model how users select informative examples. Here a single true output can count against choosing the program that produced it. We compare relevant and irrelevant histories while tracking what happens to the starting program. This is a narrow behavioral test. [FixedBench](https://arxiv.org/html/2605.07769v1) already examines unnecessary editing of resolved issues.

### 2. Could a system pass without reading the code?

Yes. A lookup table can map these few outputs to producers, then count agreements. Given producer identity, copying above five agreements, inverting below five and keeping at five gets 494/768 correct. The models never had to name the producer separately. A stronger test would score identification on separate prompts and compare against an explicit mapping without code. Then change costs or priors so that counting alone favors the wrong action.

### 3. Does the displayed value itself explain the apparent reversal?

It can explain much of the original score. Sol low changed its follow indicator in 128/128 current-runner pairs while switching its selected program in 18/128. In the alternate match the starting program and display stay fixed. Sol low follows in 0/76 at one agreement and 76/76 at nine, against 37/76 and 38/76 for the unrelated runner. That leaves a net change of 75/76, or 98.7 percentage points.

### 4. Did rematching select the easiest cases?

It changed the mix. Histories where both assignments share a start account for 32/38 retained histories versus 32/64 originally. In 58/76 rematched sets the request changes. The analysis therefore estimates choice behavior in the retained set. Only 18/128 original sets from nine histories hold both request and display fixed. A new design should cross both starts and producers within every history before collection.

### 5. How can a score exceed 100 percentage points?

It subtracts two changes. In the original pairing Sol high rose from 0/128 to 128/128 for the current runner. The unrelated comparison fell from 59/128 to 58/128. Subtracting the second change yields 129/128 times 100, rounded to +100.8 points. The mathematical range is −200 to +200. Correctness is scored separately.

### 6. Does a low disagreement rate mean reliable reasoning?

A policy that always keeps the start never disagrees. It also repairs 0/384 faulty starts here. Sol low disagreed on 2/128 midpoint pairs. Its marginal KEEP rates alone predict 1.98 differences under independent pairing. Across the full schedule it preserved 374/384 working starts and repaired 125/384 faulty ones. At equal probabilities and losses either immediate action can be optimal.

### 7. Did extra reasoning effort cause the difference?

That cannot be established. The screen scored 1,919/2,592 assignments and yielded data for 20/27 planned configurations. The follow-up selected two aliases after observing the screen. Each configuration occupied its own time window. Requested aliases and logged usage cannot independently identify a server build. Interleave configurations in short blocks and record the returned versions where available.

### 8. Do 3,072 decisions establish generality?

There were 640 distinct prompts and 64 simulated histories on four APIs from one project. The paired intervals resample histories within the observed task and assignment patterns. An interval with equal endpoints reflects the available resampling variation. There is no project-level variance estimate. In the original pairing the three strongly responsive configurations remain positive on each API. Dropping any one such setting or API cannot establish transfer. Removing retrospective controls also removes the larger fixed-display result.

### 9. Did the local pilot disprove transfer to actual edits?

No. A different, small local model gave 5/48 valid final replies and 0/48 target successes under the fixed parser. The file arm had 0/12 valid replies. Extracting the first fenced code block after inspecting responses gave 6/12 target successes, including 5/9 preservations and 1/3 repairs. This large measurement change motivates a separate interface pilot. Neither parser establishes what the original configurations would do when editing.

### 10. What would change the recommendation to ask or edit?

With equal unit losses and a certain, perfect answer, ask if its cost is lower than the best immediate expected loss. If a request for A starts at 20% and a symmetric runner selects the request 60% of the time, seeing A puts its probability at 3/11. Choose B if an answer costs 0.4, and ask if it costs 0.1. For a real engineering recommendation, [the prospective design](../design/PREREGISTRATION.md) would require both a reduction in regressions and a lower bound on the change in repair above −5 percentage points. The proposed margin and power assumptions still need external justification.
