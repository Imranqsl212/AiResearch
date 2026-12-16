"""Finite, deliberately selected edges of ten independent checkers. No upstream imports."""
from itertools import product
from ..record import check,dump
from ..transfer.checks import checks
from ..extra_checks.study import extra


def original(uid):
    pairs = [(x,y) for _,x,y in checks(uid)]
    pairs.extend((x,y) for _,x,y,_ in extra()[uid])
    check(len({dump(x) for x,y in pairs})==len(pairs),"overlap")
    return pairs


def strings(alphabet,k):
    for n in range(1,k+1):
        for chars in product(alphabet,repeat=n):
            yield "".join(chars)


def raw(uid):
    def args(value,**kw):
        return [[value],kw]
    if uid=="U01":
        for word in strings("aA1_",6):
            yield args(word)
    elif uid=="U02":
        for lead,n,ending,sep,last in product(("", "a ", "\b ", "a. "),range(38,49),
                                                ("","."),(" ", "\t", "\n\n"),("c","de.","f g")):
            yield args(lead+"b"*n+ending+sep+last)
    elif uid=="U03":
        for n in range(1,4):
            for words in product(("a","A","x1","2b","ID"),repeat=n):
                yield args("_".join(words))
    elif uid=="U04":
        for n in range(7):
            for values in product((0,1,2),repeat=n):
                yield args(list(values))
    elif uid=="U05":
        yield args(None)
        for name in "yes y true on 1 no n false off 0 none".split():
            for chars in product(*[sorted({c,c.upper()}) for c in name]):
                yield args("".join(chars))
    elif uid=="U06":
        for word in strings("01xF_.",4):
            yield args(word)
        for word in ("1__2","0x_FF","3_.5","_4","-0x_f","+1e_2","1.e+2","1\x1c"," \t42\n"):
            yield args(word)
        for base,prefix in [(2,"0b"),(8,"0o"),(10,""),(16,"0x")]:
            for sign,sep,tail in product(("","+","-"),("","_","__"),("1","1_0","11_", "9")):
                yield args(sign+prefix+sep+tail,base=base,default=7)
    elif uid=="U07":
        for word in strings("!?a —",4):
            yield args(word)
    elif uid=="U08":
        for n in range(255):
            for fraction in (.499999,.5,.500001):
                yield args([(n+fraction)/255,1,0])
    elif uid=="U09":
        for n in range(1,4):
            for words in product(("a","bc","def"),repeat=n):
                for length in range(10):
                    yield [[" ".join(words),length],{}]
                    yield [["-".join(words),length],{"separator":"-","save_order":True}]
    elif uid=="U10":
        for n in range(6):
            for row in product((-1.,-0.,0.,1.),repeat=n):
                yield args(list(row))
    else:
        raise ValueError("unknown task")


def fresh(uid):
    seen = {dump(x) for x,y in original(uid)}
    for x in raw(uid):
        key = dump(x)
        if key not in seen:
            yield x
            seen.add(key)
