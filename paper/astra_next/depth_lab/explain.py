"""Inspect one compact fixed-position support and its exact adaptive classifier."""
from collections import Counter
from itertools import combinations
from math import comb
from . import design
from ..record import check
from ..identification.score import adaptive


def explain(depth,balanced=False):
    details=design.describe(depth,balanced,True,True,True)
    rows=[word for word,_ in design.histories(details["schedule"])]
    labels=[w.count("1")==6 for w in rows]
    hist=Counter()
    example=None
    for query in combinations(range(10),depth):
        groups=[Counter(),Counter()]
        for w,y in zip(rows,labels,strict=True):
            groups[y]["".join(w[i] for i in query)]+=1
        overlap=groups[0]&groups[1]
        errors=sum(overlap.values())
        hist[errors]+=1
        if errors==1 and example is None:
            observed=next(iter(overlap))
            ties=[w for w in rows if "".join(w[i] for i in query)==observed]
            example=dict(positions=query,observed=observed,indistinguishable=ties)
    check(sum(hist.values())==comb(10,depth) and min(hist)==1 and example,"projection bound")
    optimum=adaptive(rows,labels,True)
    limit=optimum["errors"].index(0)
    check(limit==details["adaptive_perfect_depth"],"perfect depth")
    paths={}
    for w,y in zip(rows,labels,strict=True):
        node=optimum["perfect_tree"]
        path=[]
        while isinstance(node,dict):
            j=node["column"]
            check(j not in path,"repeated position")
            path.append(j)
            node=node[w[j]]
        check(node==y and len(path)<=limit,"adaptive path")
        paths[w]=dict(read=path,ones=6 if y else 4)
    return dict(design=details,positions="Zero-based, before column permutation. True means six matches.",
                fixed_error_frequencies=dict(hist),one_error_example=example,
                optimal_adaptive_errors=optimum["errors"],tree=optimum["perfect_tree"],paths=paths)
