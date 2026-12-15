"""Optimal fixed lists and decision trees on the six surviving Click settings."""
from functools import cache
from itertools import combinations, product
from .design import audit, explanation
from ..record import check

SETTINGS = tuple(product((1,2),(45,46,47)))
TESTS = {"stop":".. x", "w46":"x"*46, "w47":"x"*47,
         "early46":".. "+"x"*43, "early47":".. "+"x"*44,
         "late46":"x"*44+".. x", "late47":"x"*45+".. x"}


def partition(outputs):
    return tuple(sorted(tuple(i for i,y in enumerate(outputs) if y==x) for x in set(outputs)))


def splits(configs):
    check([(c[2],c[3]) for c in configs] == list(SETTINGS),"wrong residual settings")
    cells = {}
    for k,x in TESTS.items():
        parts = partition([explanation(x,config) for config in configs])
        check(len(parts)>1 and parts not in cells, "duplicate or empty probe")
        cells[parts] = k
    # A and B are lengths normalized under the two stop rules.
    # All lengths above 47 act alike. Here 48, 49 and 50 also witness
    # the smallest extensions after an A of 46 or 47.
    lower = {}
    for a in range(51):
        for b in [a,*range(max(a+2,4),51)]:
            if a!=b and a<2:
                continue
            parts = partition(["short" if a!=b and s==1 and a<=w else
                               "long" if b<=w else "cut" for s,w in SETTINGS])
            if len(parts)>1:
                lower[parts] = min(lower.get(parts,b),b)
    check({r:len(TESTS[k]) for r,k in cells.items()} == lower, "partition minimum")
    return {k:r for r,k in cells.items()}


def fixed(questions):
    lengths = []
    for n in range(1,8):
        for keys in combinations(questions,n):
            if len({tuple(next(j for j,v in enumerate(questions[k]) if i in v)
                          for k in keys) for i in range(6)})==6:
                lengths.append((n,sum(len(TESTS[k]) for k in keys),keys))
    return min(x[0] for x in lengths), min(x[1] for x in lengths)


def frontier(questions):
    @cache
    def solve(ids):
        if len(ids)==1:
            return {(0,0,0,0):ids[0]}
        choices = {}
        for key,partitioning in questions.items():
            parts = [tuple(i for i in ids if i in group) for group in partitioning]
            parts = [p for p in parts if p]
            if len(parts)==1:
                continue
            size = len(TESTS[key])
            for children in product(*(solve(p).items() for p in parts)):
                costs,trees = zip(*children)
                score = (1+max(x[0] for x in costs),size+max(x[1] for x in costs),
                         len(ids)+sum(x[2] for x in costs),len(ids)*size+sum(x[3] for x in costs))
                choices.setdefault(score,(key,tuple(zip(parts,trees))))
        return {x:t for x,t in choices.items() if not any(
                x!=y and all(a<=b for a,b in zip(y,x)) for y in choices)}
    return solve(tuple(range(6)))


def run(tree, index, configs):
    calls = []
    seen = set(range(6))
    while type(tree) is not int:
        key, kids = tree
        x = TESTS[key]
        y = explanation(x,configs[index])
        seen = {i for i in seen if explanation(x,configs[i])==y}
        tree, = (branch for group,branch in kids if set(group)==seen)
        calls.append(key)
    check(seen=={tree}=={index},"wrong setting")
    return len(calls),sum(len(TESTS[k]) for k in calls)


def costs(configs):
    q = splits(configs)
    check(fixed(q)==(3,97),"fixed list minima")
    trees = frontier(q)
    for values, root in trees.items():
        depth,chars = zip(*(run(root,i,configs) for i in range(6)))
        check(values==(max(depth),max(chars),sum(depth),sum(chars)), "path costs")
    return trees


if __name__=="__main__":
    for record in audit()["help"]:
        print(costs(record["standalone"]))
