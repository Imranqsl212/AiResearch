"""Paired project estimates in mass units. No rounding before forming differences."""
from fractions import Fraction as F
from statistics import mean
from ..record import check

PROJECTS = ["Pydantic","Click","inflection","more-itertools","Markdown",
            "Jinja","TextBlob","colour","python-slugify","boltons"]
MODEL = {"t":"Qwen3","g":"Granite"}
ENDPOINTS = ("preservation","repair")
VIEWS = {"masked":40,"raw":200,"count":200,"posterior":200,"confirmed":80}
UNITS = [f"U{i:02}" for i in range(1,11)]


def decimal(x,signed=False):
    check((x*10).denominator==1,"inexact endpoint")
    return ("+" if signed and x>0 else "") + f"{float(x):.1f}"


def parse(item,n):
    check(n==item["rows"] and item["working_mass"]==item["faulty_mass"]==5*n,"wrong start masses")
    a,b = item["kept_mass"],item["repaired_mass"]
    check(all(type(x) is int and 0<=x<=5*n for x in (a,b)),"invalid mass")
    rates = F(100*a,5*n),F(100*b,5*n)
    for k,x in zip((*ENDPOINTS,"success"),(*rates,mean(rates))):
        check(abs(x/100-item[k])<1e-11,"rate does not match masses")
    return rates


def contrast(pair):
    return tuple(r-m for r,m in zip(pair["raw"],pair["masked"]))


def summary(series):
    rows = [["Model","Reply","Mask P","Mask R","Raw P","Raw R","P gain","R gain",
             "Raw E","Count E","Post E","Told P","Told R"]]
    graph = {}
    for k,name in MODEL.items():
        for mode in ("pair","one","edit"):
            arm = series["by_profile"][k]["interfaces"][mode]
            data = {v:parse(arm["guarded"][v],n) for v,n in VIEWS.items()}
            shift = contrast(data)
            check(all(abs(x/100-arm["raw_minus_masked"][p])<1e-11
                      for x,p in zip(shift,ENDPOINTS)),"change mismatch")
            told = [F(2,5)*x for x in data["confirmed"]]
            check(all(x.denominator==1 for x in told),"confirmation counts")
            rows.append([name,mode.title(),*[decimal(x) for x in data["masked"]+data["raw"]],
                         *[decimal(x,True) for x in shift],
                         *[f"{float(mean(data[v])):.2f}" for v in ("raw","count","posterior")],
                         *map(str,told)])

            if mode=="edit":
                cases = arm["by_project"]
                check(set(cases)==set(UNITS),"missing projects")
                individual = [contrast({v:parse(cases[u][v],VIEWS[v]//10) for v in ("raw","masked")})
                              for u in UNITS]
                check(tuple(map(mean,zip(*individual)))==shift,"project weighting")
                for uid,pair in zip(UNITS,individual):
                    check(all(abs(x/100-arm["sensitivity"]["per_project"][uid][p])<1e-11
                              for x,p in zip(pair,ENDPOINTS)),"project difference")
                graph[k] = [*individual,shift]
    return rows,graph


def draw(figure,series):
    from .figures import GHOST,INK,RULE,SEA,TEXT,TINT,WHITE
    from math import ceil
    _,data = summary(series)
    f = figure
    limit = max(10,max(abs(x) for group in data.values() for row in group for x in row))
    width = 10*ceil(limit/10)
    zero = (155,368)
    def symbol(i,x,y):
        if i==0:
            f.point(x,y,2.25,INK,True)
        else:
            f.rect(x-2.45,y-2.45,4.9,4.9,SEA)
            f.rect(x-1.3,y-1.3,2.6,2.6,WHITE)
    def fmt(x):
        return (("+" if x>0 else "")+(str(x) if x.denominator==1 else f"{float(x):.1f}")).replace("-","−")

    f.text(0,10,"Raw minus Masked",9.7,INK,True)
    f.text(116,10,"Change in percentage points",9,TEXT)
    for index,(label,x) in enumerate([("Qwen3",378),("Granite",442)]):
        symbol(index,x,7)
        f.text(x+8,10,label,9.2,INK,True)
    f.line(0,17,507,17,INK)
    f.text(0,31,"Project",9.1,INK,True)
    f.rect(0,212,508,19,TINT)
    for i,label in enumerate(PROJECTS+["All ten"]):
        y = 58+16.0*i+(7 if i==10 else 0)
        f.text(0,y,label,9.0,INK,i==10,limit=80)

    for j,title in enumerate(("Working starts preserved","Faulty starts repaired")):
        x0 = zero[j]
        pos = lambda value:x0+float(value)*62/width
        f.text(x0-64,31,title,9.1,INK,True)
        for tick in (-width,0,width):
            center = pos(tick)
            f.line(center,48,center,230,RULE if tick else TEXT,.5 if tick else .9)
            f.text(center,44,fmt(tick),8.6,TEXT,False,"center")
        for h,k in enumerate(MODEL):
            col = x0+97+33*h
            symbol(h,col-8,41)
            for i,point in enumerate(data[k]):
                y = 58+16*i+(7 if i==10 else 0)
                if h==0 and i not in (0,10):
                    f.line(x0-65,y-11,x0+137.5,y-11,GHOST,.35)
                v = point[j]
                t = y-3+(h*6-3)
                f.line(x0,t,pos(v),t,INK if h==0 else SEA,1.1)
                symbol(h,pos(v),t)
                f.text(col,y,fmt(v),8.7,INK if h==0 else SEA,i==10,"right",limit=34)
    f.line(291,22,291,230,RULE)
    f.line(0,211,507,211,INK)
    f.save()
