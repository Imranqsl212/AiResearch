"""Build a two-input identification exercise from the two archived Jinja constructions."""
from argparse import ArgumentParser
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import re

from ..optin.control import RAW,OUTPUT,batch
from ..optin.selector import source
from ..record import check, digest, dump, obj_hash
from ..transfer.checks import excerpt
from ..transfer.grade import Bank

HERE = Path(__file__).resolve().parent
PAGE = HERE/"clients.html"
TAG = '<script type="application/json" id="cases">'


def exercise():
    report = json.loads(OUTPUT.read_bytes())
    bank = Bank(receipt=RAW)
    check(obj_hash(bank.data)==report["execution_sha256"],"control receipt")
    requests = [[[str(x)],{}] for x in range(10,100)]
    responses = []
    for rule in "AB":
        current = report["cases"]["U06"][rule]
        text = excerpt("U06",0,source("U06",rule))
        check(digest(text)==current["file"],"unknown Jinja implementation")
        responses.append(batch("U06",text,requests,bank))
        t = report["totals"][rule]
        check(t["calls"]["calls"]==561 and t["calls"]["new_errors"]==0 and
              t["calls"]["legacy_errors"]==150 and t["projects"]["passed"]==562,"test totals")
    table = {}
    for x,(a,b) in enumerate(zip(*responses,strict=True),10):
        modes = [x,int(str(x),16)]
        check(a in modes and b in modes,"unmapped return")
        table[str(x)] = modes+[a,b]
    multiplicities = Counter(len(set(zip(u,v))) for u,v in combinations(table.values(),2))
    check(sum(multiplicities.values())==4005 and multiplicities[4]==244,"distinguishing pairs")
    reject = [x for x,(_,new,a,b) in table.items() if new not in (a,b)]
    check(len(reject)==11 and reject[0]=="12","single tests")
    return dict(rows=table,counts=multiplicities,reject=reject)


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    data = exercise()
    raw = PAGE.read_text()
    after,n = re.subn(re.escape(TAG)+"[^<]*</script>",TAG+dump(data)+"</script>",raw)
    check(n==1 and "<" not in dump(data),"data block")
    if p.parse_args().write:
        PAGE.write_text(after)
    else:
        check(raw==after,"stale exercise")
    print(dict(sorted(data["counts"].items())),len(data["reject"]),"single tests")


if __name__=="__main__":
    main()
