"""Validate the two sides of the optimum without solving any matching problem."""
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def require(condition, why):
    if not condition:
        raise ValueError(why)


def verify(y, proof, value):
    n = len(y)
    require(n >= 2 and n.bit_count()==1 and not set(y)-set("AB?"), "response table")
    pairs, fit = proof["pairs"], proof["increasing"]
    require(len(fit)==n and set(fit)<=set("AB"),"candidate table")
    for mask, letter in enumerate(fit):
        if letter == "B":
            for j in range(n.bit_length()-1):
                require(fit[mask | (1<<j)] == "B", "downward jump")
    unique = set()
    for lo,hi in pairs:
        require(all(type(i) is int and 0<=i<n for i in (lo,hi)), "index bounds")
        require(y[lo]+y[hi]=="BA" and lo | hi == hi,"false inversion")
        unique.update((lo,hi))
    require(len(unique)==2*len(pairs), "overlap")
    changes = sum(a!=b for a,b in zip(fit,y,strict=True))
    require(value==changes==len(pairs)+y.count("?"),"different lower and upper bounds")
    return changes


def receipt(e):
    if e["finish"] == "stop":
        try:
            a = json.loads(e["response"],object_pairs_hook=list)
            if a in ([("answer","A")],[("answer","B")]):
                return a[0][1]
        except (ValueError,RecursionError):
            pass
    return "?"


def actual(p):
    path = HERE/"rosters"/("rows_"+p)
    require((path/"seal.json").is_file(),"unsealed")
    plans = gzip.decompress((path/"plan.jsonl.gz").read_bytes()).splitlines()
    events = gzip.decompress((path/"events.jsonl.gz").read_bytes()).splitlines()
    require(2*len(plans)==len(events)==4094, "delivery count")
    grid = {arm:{} for arm in ("active","unrelated")}
    central = {"Iris":"1001011100","Opal":"1001001110"}
    orders = {"Iris":"BABAABBABA","Opal":"AAABBBBABA"}
    who = "Iris" if p=="g" else "Opal"
    for a,b in zip(plans,events[1::2],strict=True):
        row, e = json.loads(a), json.loads(b)
        require(e["status"]=="received" and row["trial_id"]==e["trial_id"] and
                sha256(e["response"].encode()).hexdigest()==e["response_sha256"], "response integrity")
        msg = row["prompt"]
        require("Today "+who+" executed one mode." in msg, "context")
        masks, tally = {}, {}
        for name in orders:
            req, = re.findall("^"+name+r" requested: ([AB ]+)$",msg,re.M)
            out, = re.findall("^"+name+r" executed:  ([AB ]+)$",msg,re.M)
            req,out = req.replace(" ",""),out.replace(" ","")
            require(req==orders[name] and len(out)==10,"execution row")
            masks[name] = "".join("1" if x==z else "0" for x,z in zip(req,out,strict=True))
            tally[name] = out.count("B")
        slots = 0
        for name,other in (("Iris","Opal"),("Opal","Iris")):
            if masks[other]==central[other]:
                table = grid["active" if who==name else "unrelated"]
                key = int(masks[name],2)
                require(key not in table,"reused observation")
                table[key] = (receipt(e),tally[name],orders[name])
                slots += 1
        require(slots>0,"no fixed runner")
    return grid


def check_all():
    ledger = json.loads((HERE/"final.json").read_bytes())
    require(ledger["full_rows"]["status"]=="complete","incomplete, withhold results")
    report = json.loads((HERE/"shape.json").read_bytes())
    for p in "gt":
        for arm, rows in actual(p).items():
            info = report[p][arm]
            require(len(rows)==info["n"]==1024,"incomplete cube")
            y = "".join(rows[i][0] for i in range(1024))
            require(y==info["responses"] and y.count("?")==info["invalid"] and
                    {z[2] for z in rows.values()}=={info["requested"]}, "observations")
            n = info["changes"]
            verify(y,info["proof"],n["increasing"])
            group = {k:{} for k in ("constant","matches","displayed_B","matches_and_B")}
            steps = [0]*12
            rational = 0
            for i,(a,b,_) in rows.items():
                q = bin(i).count("1")
                rational += a=="?" or (a=="A" and q>5) or (a=="B" and q<5)
                for k,key in zip(group,(0,q,b,(q,b)),strict=True):
                    group[k][key] = group[k].get(key,"")+a
                for t in range(12):
                    steps[t] += a != ("A" if q<t else "B")
            for k,bins in group.items():
                errors = sum(min(len(s)-s.count(c) for c in "AB") for s in bins.values())
                require(n[k]==errors, "minimum changes for "+k)
            require(steps==info["thresholds"] and min(steps)==n["threshold"],"thresholds")
            if arm=="active":
                require(rational==info["active_optimum"],"lower-risk rule")
            else:
                require("active_optimum" not in info,"irrelevant row")
            print(p,arm,1024,"verified",n["increasing"])


if __name__=="__main__":
    check_all()
