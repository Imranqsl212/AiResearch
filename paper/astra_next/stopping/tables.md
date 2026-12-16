# Adaptive stopping by schedule

Each history receives equal weight. The hard cap applies on every path. The mean cap permits longer paths. A lottery draws its tree independently of the history.

## Four reads

| Schedule | Hard cap, hits/rows | Mean cap, hits/rows | Reads used/allowed at mean cap | Mean cap lottery, hit rate | Lottery, success |
|---|---:|---:|---:|---:|---:|
| quad60 | 40/60 | 52/60 | 232/240 | 224/255 | 734/1275 |
| cycle40 | 28/40 | 37/40 | 157/160 | 17/18 | 53/90 |
| full420 | 280/420 | 330/420 | 1676/1680 | 552/695 | 1942/3475 |
| balanced200 | 140/200 | 183/200 | 793/800 | 17/18 | 53/90 |

## Price of information

Each line is a vertex of the upper boundary for lotteries. The last column gives the price per read at which the next vertex ties this one. Below that price the next vertex beats this one. One incorrect deployment costs one unit. Success integrates over the unobserved request before deducting read costs.

| Schedule | Reads/rows | Mean reads | Hits/rows | Success | Price tie |
|---|---:|---:|---:|---:|---:|
| quad60 | 0/60 | 0 | 30/60 | 1/2 | 1/50 |
| quad60 | 60/60 | 1 | 36/60 | 13/25 | 4/215 |
| quad60 | 232/60 | 58/15 | 52/60 | 43/75 | 3/170 |
| quad60 | 300/60 | 5 | 58/60 | 89/150 | 1/60 |
| quad60 | 324/60 | 27/5 | 60/60 | 3/5 | end |
| cycle40 | 0/40 | 0 | 20/40 | 1/2 | 1/45 |
| cycle40 | 180/40 | 9/2 | 40/40 | 3/5 | end |
| full420 | 0/420 | 0 | 210/420 | 1/2 | 1/50 |
| full420 | 420/420 | 1 | 252/420 | 13/25 | 9/695 |
| full420 | 2088/420 | 174/35 | 360/420 | 4/7 | 2/177 |
| full420 | 2796/420 | 233/35 | 400/420 | 62/105 | 1/116 |
| full420 | 3028/420 | 757/105 | 410/420 | 25/42 | 1/120 |
| full420 | 3220/420 | 23/3 | 418/420 | 629/1050 | 1/200 |
| full420 | 3300/420 | 55/7 | 420/420 | 3/5 | end |
| balanced200 | 0/200 | 0 | 100/200 | 1/2 | 1/45 |
| balanced200 | 900/200 | 9/2 | 200/200 | 3/5 | end |

## Perfect policy agreement in a fixed order

An observer can stop after any prefix. Each of the 3,628,800 orders is counted once. Costs in the four middle columns are total coordinate reads over the block. Only the last column averages over both rows and orders. Display order follows the saved design before any common permutation.

| Schedule | Rows | Adaptive | Best prefix | Display prefix | Worst prefix | Random order mean |
|---|---:|---:|---:|---:|---:|---:|
| quad60 | 60 | 324 | 366 | 388 | 388 | 44/7 |
| cycle40 | 40 | 180 | 180 | 276 | 302 | 649/105 |
| full420 | 420 | 3300 | 3300 | 3300 | 3300 | 55/7 |
| balanced200 | 200 | 900 | 900 | 1460 | 1522 | 99/14 |

## Reading the witnesses

In [frontiers.json](frontiers.json), deterministic policies are indexed from zero in order of total reads. The vertices, mean-cap index and lottery weights refer to this list. The hard-cap witness is given separately. Each tree starts with a zero-based coordinate followed by its zero and one subtrees, or ends in + for follow and − for invert. For instance, the three characters 0-+ mean to follow if the first bit equals one.

See [analysis and assumptions](README.md) for the two benchmarks and verification commands.
