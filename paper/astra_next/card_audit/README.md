# Independent check of the one-card services

For the [one-card policy](../retention/PROTOCOL.md#a-second-use-of-one-card), **Named and Last each achieve 60.88% expected success** across ten projects, compared with 50% when following the producer under masking. An ideal switch reaches 63.6%. The [full table](results.csv) covers all 252 combinations of six services, fourteen readers and three project groups.

The [checker](verify.py) reads the two public transfer plans and the [pretested mechanical controls](../mechanical/controls.json). Each profile gives the same 200 Raw and 40 Masked One assignments. Report them once. These are calculated expectations on the selected prompts. They do not measure model behavior or generalization.

## What gets delivered

Match each installed excerpt to a control by its source hash. Compare the displayed return with the installation's return on that call, tabulated from the public contracts. Equal means the producer was the installation. The two modes have distinct outputs. The inferred producers agree with all plan labels.

Reconstruct the five [service choices](../mechanical/PROTOCOL.md#what-information-is-needed) from the supplied option, visible-call eligibility and parameter order. Literal uses the separate literal candidate. An accepted change must have zero diagnostic errors and pass the corresponding reference suite to receive credit for a mode. A declined change retains the installation. A submitted change satisfying neither mode receives no credit under either requirement.

The outcomes of a switch order were identical for both producers at each of twenty installations. All five tools decline the four release directions. On the sixteen option directions, Literal fails at U03 start 0, First fails at U04 start 0, and One declines U04 start 0. All other option switches pass.

## Results

Each triple gives **preservation / repair / expected success**, in percent. Preservation conditions on a working installation and repair on a faulty one. The two conditions have equal mass, so success is their average.

| Service | Raw uniform, all | Raw uniform, eight options | Masked follow or fair switch, all | Masked follow or fair switch, eight options |
|---|---|---|---|---|
| Literal, First | 70.88 / 47.7 / 59.29 | 63.6 / 59.625 / 61.6125 | 60 / 37.5 / 48.75 | 50 / 46.875 / 48.4375 |
| Named, Last | 70.88 / 50.88 / 60.88 | 63.6 / 63.6 / 63.6 | 60 / 40 / 50 | 50 / 50 / 50 |
| One | 72.7 / 47.7 / 60.2 | 65.875 / 59.625 / 62.75 | 62.5 / 37.5 / 50 | 53.125 / 46.875 / 50 |
| Ideal | 63.6 / 63.6 / 63.6 | 63.6 / 63.6 / 63.6 | 50 / 50 / 50 | 50 / 50 / 50 |

Masked KEEP gives 100 / 0 / 50 throughout. The mechanical services also give 100 / 0 / 50 on releases for every reader. Ideal on releases has the same uniform and Masked scores as Ideal overall. Following the producer under masking and ordering a switch by fair coin coincide in aggregate because the producers are balanced and service outcomes are producer-independent here.

## Counting check

Raw includes the tie at five matches. Sample one history position uniformly, following the producer on agreement and inverting otherwise. For each order, enumerate all ten possible client cards **independently**. Reusing the sampled card as the client's draw would give the ideal switch perfect success spuriously. Masked averages over the two equally likely requirements and both coin outcomes. The integer denominators express these exact averages over the same assignments.

Independently, let $a$ denote the ideal probability of choosing correctly at one installation after averaging over producers and rates. For uniform sampling it is the mean of $q^2+(1-q)^2$ over $q=0.1,0.4,0.5,0.6,0.9$, giving $0.636$. At a fixed first or last position $a=0.5$. At each interior position $a=0.66$, rising to $0.70$ if it separates four from six. A successful switch service yields $(a,a)$ for preservation and repair, a decline yields $(1,0)$, and a failed delivery yields $(a,0)$. Averaging these pairs independently reproduces every entry.

Position seven gives the highest all-project success on this layout. Ideal reaches 68%, Named and Last 64.4%, One 63.4%, and Literal and First 62.65%. The [position rows](results.csv) also show why the tie between Literal and First under uniform sampling need not persist. Their failures affect different projects. Literal trails First by 0.10 percentage points at position five and leads by the same amount at nine.

Run from the repository root with Python 3.11 or newer. The audit takes the recorded test outcomes as given. It uses no study responses, candidate execution or primary scoring code.

~~~sh
python3 -I -B -S paper/astra_next/card_audit/verify.py
~~~
