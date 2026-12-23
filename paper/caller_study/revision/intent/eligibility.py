"""Check a priori package and repository disjointness. Never claim training disjointness."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from .panel import ROOT,cases,info,canonical,files

def collect(roster):
    paper=ROOT.parents[2]
    frames=[paper/"astra_next/release_defaults/frame.tsv",paper/"astra_next/release_expansion/additional.tsv"]
    prior=[v.lower() for f in frames for row in f.read_text().splitlines() for v in row.split()[1:]]
    repos=[r['repo'].casefold() for r in csv.DictReader(roster.open())]
    first=re.findall(r"^\| ([\w.-]+/[\w.-]+) \|",(ROOT.parent/'extension/PROTOCOL.md').read_text(),re.M)
    upstream=[row['source'].split('github.com/')[1].split('/blob/')[0].casefold()
              for row in json.loads((paper/'astra_next/upstream/cases.json').read_bytes())]
    migrations=[row['repo'].casefold() for row in json.loads((paper/'astra_next/migrations/spec.json').read_bytes())]
    print("Earlier frames",len(prior),len(first),len(repos),len(upstream),len(migrations))
    assert (len(prior),len(first),len(repos))==(240,14,700)
    packages=json.loads((ROOT/'packages.json').read_bytes())
    sources={r['package']:(['xolox/python-humanfriendly'] if r['package']=='humanfriendly' else r['repositories'])
            for r in packages}
    history=set(repos+first+upstream+migrations)
    panel=list(cases().items())
    assert len({c.package for pid,c in panel})==len(panel)==30
    owners=set()
    output=[]
    for (pid,c),item in zip(panel,packages):
        assert item['package']==c.package and len(sources[c.package])==1
        repo=sources[c.package][0]
        owner=repo.split('/')[0]
        assert c.package not in prior and repo not in history and owner not in owners,(pid,c.package,repo)
        owners.add(owner)
        assert len(c.inputs)==len(set(map(canonical,c.inputs)))==10 and len(set(c.options))==2,pid
        for ix in [None,0,1]:
            compile(c.source(ix),pid,'exec')
        output.append(dict(project=pid,package=c.package,release=item['version'],repo=repo,
                   option=c.setting,previous_target=False,withheld=8))
    print("Different owners",len(owners),"prior target overlap",len(set(prior)&set(sources)),"including dependencies")
    print("Previous frames in support dependencies only",sorted(set(prior)&set(sources)))
    return output
def write(roster,out):
    records=collect(roster)
    out.mkdir(exist_ok=True,parents=True)
    with (out/"eligibility.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,list(records[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(records)
    data=canonical(info()).encode()
    print('Panel SHA256',hashlib.sha256(data).hexdigest())
    (out/'panel.json').write_bytes(data)
if __name__=='__main__':
    write(Path(sys.argv[1]),Path(sys.argv[2]))
    files(Path(sys.argv[3]))
