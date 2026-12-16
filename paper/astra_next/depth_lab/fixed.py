"""Short obstructions for a single common projection, including balanced witnesses."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations, product
from pathlib import Path

from ..challenge.witness import audit
from ..eight_min.witness import HISTORIES
from ..fixed_short.run import WITNESSES, bits
from ..record import check,dump

OUT=Path(__file__).with_name("fixed.json")


def identifier(depth,balanced):
    return ("fixedbalanced-" if balanced else "fixed-")+str(depth)


def words(depth,balanced):
    check(type(depth) is int and 1<=depth<=8 and type(balanced) is bool,"bad fixed budget")
    if depth==8:
        return sorted(HISTORIES)
    if depth>=5:
        for d,lo,hi,_ in WITNESSES:
            if d==depth and (not balanced or len(lo.split())==len(hi.split())):
                return sorted([bits(k) for k in lo.split()]+[1023^bits(k) for k in hi.split()])
        raise ValueError("missing obstruction")
    if balanced and depth in (1,3):
        # One coordinate for each of four possible sole mistakes, plus three
        # common ones. For depth three, add leaves by flipping disjoint pairs.
        lo=[bits("456")|(1<<j) for j in (0,1)]
        hi=[bits("0123456")^(1<<j) for j in (2,3)]
        leaves=[lo[0]^bits("78"),hi[0]^bits("45")] if depth==3 else []
        return sorted(lo+hi+leaves)
    # Start at weight four and alternately add and remove disjoint pairs.
    path=[bits("0123")]
    for edge in ("45","01","67","23","89")[:depth+1]:
        path.append(path[-1]^bits(edge))
    return sorted(path)


def loss(rows,d):
    """Minimum weighted errors on a projection. Input is (ten characters, weight)."""
    best=sum(w for _,w in rows)
    for subset in combinations(range(10),d):
        hist=[Counter(),Counter()]
        for word,w in rows:
            key=tuple(word[i] for i in subset)
            hist[word.count("1")==6][key]+=w
        best=min(best,sum((hist[0]&hist[1]).values()))
    return best


def summary():
    out={}
    for d,balanced in product(range(1,9),(False,True)):
        report=audit(words(d,balanced),d)
        n=report["size"]
        expected=(3,4,5,6,9,12,16,24)[d-1]
        check(n==expected+balanced*(expected%2) and (not balanced or report["low"]==report["high"]),
              "fixed support size")
        check(report["fixed"][d:d+2]==[1,0] and report["fixed_sole"]==n,"fixed obstruction")
        check(loss([(w,1) for w in report["words"]],d)==1,"fixed loss")
        out[identifier(d,balanced)]=dict(depth=d,balanced=balanced,**report)
    return out


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    opts=parser.parse_args()
    data=summary()
    raw=(dump(data)+"\n").encode()
    if opts.write:
        OUT.write_bytes(raw)
    check(OUT.read_bytes()==raw,"fixed schedule drift")
    for key,stat in data.items():
        print(key,stat["size"],stat["low"],stat["high"],stat["adaptive"].index(0))
