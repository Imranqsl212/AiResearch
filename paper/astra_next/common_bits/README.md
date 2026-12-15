# Three agreement checks suffice across all ten projects

On the [frozen Python transfer layouts](../transfer/README.md#evidence), **one adaptive rule gets every non-tie Bayes decision right in at most three queries**. A shared fixed reader needs five positions. Even an exact decision incurs **25% expected client loss**. These are properties of the prompt design. They say nothing about which cues a model uses or whether an edit works.

Assume the producer is given and either mode can be implemented perfectly. A reader chooses whether to follow the producer or invert it. Its only evidence is $b_j$, agreement between requested and executed labels at the active runner's position $j$, numbered from one. All projects use the same reader. It gets no project identifier, source, output, timing, earlier examples or other labels.

The [verifier](verify.py) compares active rows in both frozen prompt rosters. It checks 1,200 Raw prompts and excludes all 240 ties at five matches. Starts, producers, interfaces and profiles repeat each project and rate combination 24 times. Collapse those repetitions to ten projects times four equally weighted rates, retaining duplicate words across projects. Positions one and ten are constant.

## The shared rule

- If $b_9=0$, follow exactly when both $b_2$ and $b_4$ are one.
- If $b_9=1$, inspect $b_3$. Use $b_8$ when $b_3=0$ and $b_7$ otherwise. A one on this last test means follow the producer and a zero means invert.

Among perfect depth-three trees that stop at pure nodes and split both ways, the only freedom is the order of tests two and four in the first branch. The tree uses six distinct positions across its branches. The only perfect five-position fixed sets are $\{2,3,4,7,9\}$, $\{2,3,7,8,9\}$ and $\{2,4,5,6,7\}$.

## Two separate objectives

With $n$ agreements, the Bayes decision follows at six or nine and inverts at one or four. Client loss is $(10-n)/10$ when following and $n/10$ when inverting. A directional mistake adds $0.8$ at an extreme and $0.2$ in the middle. Optimize both objectives separately.

| Maximum queries | Fixed mistakes / 40 | Adaptive mistakes / 40 | Fixed client loss | Adaptive client loss |
|---|---|---|---|---|
| 0 | 20 | 20 | 50% | 50% |
| 1 | 5 | 5 | 27.5% | 27.5% |
| 2 | 4 | 2 | 27% | 26% |
| 3 | 2 | 0 | 26% | 25% |
| 4 | 1 | 0 | 25.5% | 25% |
| 5 or more | 0 | 0 | 25% | 25% |

For four versus six alone, zero queries give ten mistakes in twenty cells. At every positive budget both mistake columns stay as shown, now out of twenty. A reader making $m$ mistakes there incurs $(40+m)\%$ expected client loss.

For fixed readers, try all 256 interior subsets and take the cheaper action within each observed pattern. For adaptive readers, compare stopping with splitting at every nonconstant bit and summing the optimal child costs at one less depth. Position seven alone is uniquely optimal at one query. At two, an optimal adaptive reader uses $b_2$ when $b_3=0$ and $b_7$ otherwise.

## How layout choice matters

A simple majority on positions two, three and four misses six decisions and costs 28%. The perfect tree was fitted to all ten layouts. Refitting on nine at a time, choose the smallest perfect tree of depth at most three by internal node count, breaking ties by position recursively with the zero branch first. The omitted projects in U01–U10 order give $0,0,1,1,2,0,0,1,0,0$ mistakes, five overall and 27.5% client loss.

As a separate design check, uniformly permute the eight interior ranks. At four and six there are 56 possible words apiece. Give each extreme word the same total weight of 56. On these 224 units the fitted three-query rule misses 37 and costs $634/2240$, while the simple majority misses 32 and costs $624/2240$. This hypothetical reordering illustrates how the advantage depends on the selected layouts.

Run offline from the repository root with Python 3.11 or newer. The scripts read no responses or grades.

~~~sh
python3 -I -B -S paper/astra_next/common_bits/verify.py
python3 -I -B -S paper/astra_next/common_bits/test_verify.py
~~~
