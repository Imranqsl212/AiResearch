"""Small uniform history sets forcing a single mistake under an adaptive read limit."""
import argparse
from itertools import product
from pathlib import Path

from ..adaptive_middle.verify import construction
from ..adaptive_once.witness import rows
from ..challenge.witness import audit
from ..record import check,dump

BLOCKS=Path(__file__).with_name("compact.json")


def words(depth,balanced):
    check(type(depth) is int and 1<=depth<=8 and type(balanced) is bool,"bad compact design")
    if balanced and depth<4:
        return sorted(31 ^ (1<<j) for start in (0,5) for j in range(start,start+depth+1))
    if not balanced and depth==5:
        return construction()
    return sorted(rows(depth))


def identifier(depth,balanced):
    return ("even-" if balanced else "small-")+str(depth)


def summary():
    table={}
    for d,balanced in product(range(1,9),(False,True)):
        data=audit(words(d,balanced),d)
        n=data["size"]
        target=((3,4,7,10,19,30,50,98),(4,6,8,10,20,30,50,98))[balanced][d-1]
        check(n==target and (not balanced or data["low"]==data["high"]),"bad support")
        check(data["adaptive"][d:d+2]==[1,0] and data["adaptive_sole"]==n,"individual error")
        table[identifier(d,balanced)]=dict(depth=d,balanced=balanced,**data)
    return table


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    data=summary()
    raw=(dump(data)+"\n").encode()
    if args.write:
        BLOCKS.write_bytes(raw)
    check(BLOCKS.read_bytes()==raw,"compact schedule drift")
    for name,block in data.items():
        print(name,block["size"],"histories",block["adaptive_sole"],"possible sole mistakes")
