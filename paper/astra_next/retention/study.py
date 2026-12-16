"""Diagnose whether withholding the old Masked edits could suffice."""
from argparse import ArgumentParser
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from .controls import controls,example,matched
from .rules import GAIN,MARGINS,encode
from ..record import RUNS,ROOT,check,digest,dump,create,finished

HERE=Path(__file__).resolve().parent
PROTOCOL="b6eb0f9e1ff08f3b954df3bd9bf1d49c54b3b93d4946f39633a62b2f980d12eb"
VIEWS=("raw","count","posterior")
RATES=(1,4,5,6,9)


def basis():
    from .card import table
    return dict(synthetic=example(),policies=table())


def aggregate(group):
    """Recount the two joint outcomes on one subpanel of identical context inventory."""
    tallies=Counter()
    for row in group:
        s=row["start"]
        y=row["guarded_joint"]
        check(y in (None,0,1) and type(y) is not bool and y==(row["joint"] if row["valid"] else s),
              "invalid fallback")
        f=row["goal_tenths"][1-s]
        rate=5 if row["n"] is None else row["n"]
        check(f==(rate if s!=row["producer"] else 10-rate) and sum(row["goal_tenths"])==10,
              "probability drift")
        tallies.update(rows=1,invalid=int(not row["valid"]),working=10-f,faulty=f,
                       installed=int(y==s),alternative=int(y==1-s),neither=int(y is None),
                       kept_mass=(10-f)*int(y==s),repaired_mass=f*int(y==1-s))
    n=tallies["rows"]
    check(n>0 and tallies["working"]==tallies["faulty"]==5*n and
          tallies["installed"]+tallies["alternative"]+tallies["neither"]==n,"denominators")
    p=F(tallies["kept_mass"],5*n)
    r=F(tallies["repaired_mass"],5*n)
    return dict(preservation=p,repair=r,success=(p+r)/2,**tallies)


def panel(rows,uids):
    data=[v for v in rows if v["uid"] in uids and v["mode"]=="edit" and v["view"] in (*VIEWS,"masked")]
    expected={(u,s,z,"masked",None) for u,s,z in product(uids,(0,1),(0,1))}
    expected.update(product(uids,(0,1),(0,1),VIEWS,RATES))
    keys=[tuple(v[k] for k in ("uid","start","producer","view","n")) for v in data]
    check(len(keys)==len(expected) and set(keys)==expected,"panel schedule")
    tally={k:aggregate([v for v in data if v["view"]==k]) for k in ("masked",*VIEWS)}
    a=tally["masked"]
    base=controls(*(a[v] for v in ("installed","alternative","neither")))
    s,r=a["preservation"],a["repair"]
    check(s==base["preservation"] and r==base["repair"],"inconsistent baseline")
    for k in VIEWS:
        row=tally[k]
        p,d=row["preservation"],row["repair"]
        dp,dr=p-s,d-r
        row.update(dp=dp,dr=dr,meets={str(m):dp>=GAIN and dr> -m for m in MARGINS},
                   at_observed=matched(s,r,p,d))
    return dict(projects=sorted(uids),observed=tally,mask_controls=base)


def verify_aggregate(truth, row):
    # The primary scorer counts valid replies. This reader counts invalid ones.
    left = (truth["rows"], truth["rows"]-truth["valid"], truth["working_mass"],
            truth["faulty_mass"], truth["kept_mass"], truth["repaired_mass"])
    right = tuple(row[k] for k in ("rows","invalid","working","faulty","kept_mass","repaired_mass"))
    check(left == right, "original grade discrepancy")


def measured():
    from ..consistency_edit.__main__ import Inputs,transfer
    from ..transfer.score import aggregate as original,corpus
    heads=[finished(RUNS/("transfer_"+key))[0] for key in "gt"]
    check([h["count"] for h in heads]==[2160,2160],"two full profiles required")
    reader=Inputs(ROOT)
    ledger,sha=transfer(reader,reader.load("upstream/provenance.json"))
    check(digest(reader.load("transfer/executions.json.gz",raw=True))==sha,"execution bank")
    projects=set(corpus())
    owners={u:info["repository"].split("/")[0].lower() for u,(_,info) in corpus().items()}
    check(len(owners)==10 and len(set(owners.values()))==9,"lineage map")
    out={}
    for profile in "tg":
        rows=[v for v in ledger if v["profile"]==profile and v["mode"]=="edit"]
        subsets={"all":projects}
        subsets.update({"drop_"+u:projects-{u} for u in sorted(projects)})
        subsets.update({"without_"+owner:{u for u in projects if owners[u]!=owner}
                        for owner in sorted(set(owners.values()))})
        out[profile]={}
        for label,subset in subsets.items():
            result=panel(rows,subset)
            for k,row in result["observed"].items():
                truth=original([v for v in rows if v["view"]==k and v["uid"] in subset])
                verify_aggregate(truth,row)
            out[profile][label]=result
    return dict(profiles=out,sha256_uncompressed=reader.hashes)


def compare(sealed=False,write=False):
    check(digest((HERE/"PROTOCOL.md").read_bytes())==PROTOCOL,"changed protocol")
    out=measured() if sealed else basis()
    result=encode(out)
    dest=HERE/("results.json" if sealed else "controls.json")
    raw=(dump(dict(protocol=PROTOCOL,**result))+"\n").encode()
    if write:
        create(dest,raw)
    check(dest.read_bytes()==raw,"retention discrepancy")
    if sealed:
        from .report import render
        doc=HERE/"comparison.md"
        text=render(out).encode()
        if write:
            create(doc,text)
        check(doc.read_bytes()==text,"retention table drift")
        for k in "tg":
            row=result["profiles"][k]["all"]["observed"]["raw"]
            print(k,"Raw",row["dp"],row["dr"],row["at_observed"])
    else:
        for key,g in result["policies"]["all"].items():
            print(key,g["raw_uniform"]["success"],g["contrasts"]["masked_follow"]["dp"])
    return result


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    parser.add_argument("--sealed",action="store_true")
    compare(**vars(parser.parse_args()))
