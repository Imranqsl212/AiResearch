"""Offline grade arithmetic. See README.md for data definitions and limits."""
import argparse
import csv
import hashlib
from io import StringIO
from itertools import product
from pathlib import Path
import re
import sys
import zipfile

HEAD = "model project interface start producer view matches reply delivery grade trial".split()
COLS = ("model interface view replies invalid installed alternate neither follow "
        "working10 faulty10 preserved10 repaired10 preservation_pct repair_pct success_pct").split()
DIFF = "model project mask_P mask_R raw_P raw_R delta_P delta_R".split()
PROJECTS = [f"U{i:02}" for i in range(1,11)]
MODELS = ["Qwen3","Granite"]
MODES = ["Pair","One","Edit"]
RATES = ["Raw","Count","Posterior"]
ARMS = [("Masked","",""), *((v,k,"") for v in RATES for k in "14569"),
        ("Confirmed","5","0"),("Confirmed","5","1")]
FILES = ["__main__.py","grades.csv","reference.csv","changes.csv","README.md"]


def ensure(ok,why):
    if not ok:
        raise ValueError(why)


def write_csv(items):
    out = StringIO(newline="")
    csv.writer(out,lineterminator="\n").writerows(items)
    return out.getvalue().encode("ascii")


def load(raw):
    data = csv.reader(StringIO(raw.decode("ascii"),newline=""),strict=True)
    ensure(next(data,None)==HEAD,"unexpected columns")
    keys,ids,rows = set(),set(),[]
    for row in data:
        m,u,a,s,z,v,n,c,d,g,i = row
        key = (m,u,a,s,z,(v,n,c))
        ensure(key not in keys,"duplicate assignment")
        keys.add(key)
        ensure(re.fullmatch("[a-f0-9]{24}",i) and (m,i) not in ids,"trial identity")
        ids.add((m,i))
        if a=="Edit":
            ensure(d in ["keep","same","change","invalid","rejected"],"invalid Edit status")
        else:
            ensure(d in ["choice","invalid"],"invalid selection status")
        ensure(g in ("","0","1"),"unexpected behavior")
        ensure((d=="change") or (d=="choice" and g) or
               (d in ["keep","same"] and g==s) or (d in ["invalid","rejected"] and not g),
               "grade incompatible with delivery")
        rows.append(row)
    ensure(keys==set(product(MODELS,PROJECTS,MODES,"01","01",ARMS)),"missing or unexpected assignment")
    return rows


def masses(row,strict):
    _,_,_,s,z,v,n,c,d,g,_ = row
    invalid = d in ("invalid","rejected")
    if invalid and not strict:
        g = s
    if v=="Masked":
        w = 5
    elif v=="Confirmed":
        w = 10 if c==s else 0
    else:
        w = int(n) if z==s else 10-int(n)
    return invalid,g==s,bool(g and g!=s),not g,g==z,w,10-w,w*(g==s),(10-w)*bool(g and g!=s)


def summarize(rows,strict):
    tally,delta = [COLS],[DIFF]
    for m,a in product(MODELS,MODES):
        all_rows = [r for r in rows if r[0]==m and r[2]==a]
        for u in ["All",*PROJECTS] if a=="Edit" else ["All"]:
            group = [r for r in all_rows if u=="All" or r[1]==u]
            rates = []
            for v in ["Masked",*RATES,"Confirmed"]:
                obs = [masses(r,strict) for r in group if r[5]==v]
                totals = list(map(sum,zip(*obs)))
                t = len(obs)
                bad,ins,alt,neither,follow,w,f,p,y = totals
                ensure(t>0 and w==f==5*t and ins+alt+neither==t,"imbalanced cell")
                rates.append((100*p/w,100*y/f))
                if u=="All":
                    tally.append([m,a,v,t,*totals,*[f"{x:.1f}" for x in rates[-1]],f"{100*(p+y)/(w+f):.2f}"])
            if a=="Edit":
                (s,d),(p,y) = rates[:2]
                delta.append([m,u,*[f"{x:.1f}" for x in (s,d,p,y,p-s,y-d)]])
    return tally,delta


def manifest(files):
    return "".join(hashlib.sha256(files[k]).hexdigest()+"  "+k+"\n" for k in sorted(FILES)).encode("ascii")


def inputs():
    path = Path(sys.argv[0])
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            ensure(sorted(z.namelist())==sorted([*FILES,"SHA256SUMS"]),"unexpected member")
            return {k:z.read(k) for k in z.namelist()}
    return {k:(path.parent/k).read_bytes() for k in [*FILES,"SHA256SUMS"]}


def verify(files):
    ensure(manifest(files)==files["SHA256SUMS"],"file digest mismatch")
    rows = load(files["grades.csv"])
    tally,delta = summarize(rows,False)
    ensure(write_csv(tally)==files["reference.csv"],"different endpoint table")
    ensure(write_csv(delta)==files["changes.csv"],"different paired changes")
    return rows


def aligned(rows):
    widths = [max(len(str(x)) for x in items) for items in zip(*rows,strict=True)]
    for row in rows:
        print("  ".join(str(x).rjust(w) for x,w in zip(row,widths)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--strict",action="store_true",help="Assign zero credit on unusable replies.")
    p.add_argument("--all",action="store_true",help="Show every interface and presentation.")
    p.add_argument("--projects",action="store_true",help="Show all ten project contrasts.")
    p.add_argument("--trial",help="Inspect one ID across profiles.")
    args = p.parse_args()
    rows = verify(inputs())
    print("Verified 4,320 grade rows, 30 rate cells and 22 Edit contrasts.")
    tally,delta = summarize(rows,args.strict)
    print("Strict scoring." if args.strict else "Unusable responses retain the installation.")
    if args.trial:
        found = [row for row in rows if row[-1]==args.trial]
        ensure(found,"unknown trial")
        for row in found:
            print(" ".join(f"{k}={x or 'NA'}" for k,x in zip(HEAD,row)))
            print("In tenths, working, faulty, preserved and repaired",*masses(row,args.strict)[-4:])
        return
    print("Preservation and repair percentages. Differences in points.")
    aligned([delta[0]]+[r for r in delta[1:] if args.projects or r[1]=="All"])
    if args.all:
        print()
        aligned([r[:5]+r[9:] for r in tally])


if __name__=="__main__":
    main()
