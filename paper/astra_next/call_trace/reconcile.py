"""Cross-check the two typed-argument readers and their test inventories."""
import json
from ..record import check
from .record import RAW
from .study import OUT
from .verify import recount


def compare(s,t):
    check(s["archive_sha256"]==t["archive_sha256"],"input")
    a,b = s["static"],t["static"]
    check(not s["disagreements"] and not b["missing"],"site discrepancy")
    for k,f in (("nodes","with_triple"),("matched","found"),("triples","expected")):
        check(sum(c[k] for c in b["categories"].values())==a[f],"static count")
    n = 0
    for name,group in s["groups"].items():
        behavior,runner = name.split("_")
        info = t["groups"][("doctest" if runner=="doc" else runner)+"/"+behavior]
        check(group["selected"]==info["selected_nodes"],"node count")
        for k,f,g in (("invoked","calls","events"),("invoked","nodes","calling"),
                      ("raise","calls","raises"),("opaque_input","calls","opaque")):
            check(info["events"][k][f]==group[g],"outcome "+g)
        for fixture,source in (("sample","shown"),("visible","visible"),("doc","docs"),
                               ("independent","independent"),("hidden","hidden"),("option","override")):
            for tag,field in (("first","first"),("call","call_input"),("bound","bound_input"),
                              ("exact","call_triple"),("same_bound","bound_triple")):
                detail = info["matches"][source][field]
                for p,key in (("","calls"),("nodes_","nodes")):
                    check(detail[key]==group.get(p+tag+"_"+fixture,0),(name,fixture,field,key))
                    n += 1
    check(n==240,"coverage")
    return n


if __name__=="__main__":
    print(compare(json.loads(OUT.read_bytes()),recount(RAW)),"matched call and node counts")
