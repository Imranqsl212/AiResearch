"""Serial GitHub discovery. No repository code, private records or excerpts written.

The research supplement uses select_projects.py against the frozen metadata.
Rediscovery is optional, since the index and default branches change.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

if __package__:
    from . import select_projects as sp
    from .maccontrol import ready, utc
else:
    import select_projects as sp
    from maccontrol import ready, utc

ATTRIBUTE = r"\.(?:(?:body|content|data|text)\b|get_data\(\s*\))"
START = r"""(?<!\w)[rubRUB]{0,2}["']{1,3}\s*[\[{]"""
STRONG = re.compile(ATTRIBUTE + r"\s*(?:==|,)\s*" + START +
                    "|" + START + r".{0,120}?(?:==|,)\s*[\w.]*" + ATTRIBUTE)
CANDIDATE = re.compile(START)
MATCH = re.compile(r"\b(?:assertEqual|assertEquals)\b|==")
OPENING = re.compile(r"[\[{]")
PUBLIC = '''{total_count, incomplete_results, count:(.items|length),
items:[.items[] | .repository as $r |
select($r.private==false and $r.fork==false) |
{id:$r.id,repo:$r.full_name,path,sha,text:[.text_matches[]?.fragment]}]}'''
PUBLIC_REPOS = '''{total_count, incomplete_results, count:(.items|length),
items:[.items[] | select(.private==false and .archived==false and .fork==false) |
{id,repo:.full_name}]}'''


def test_path(s):
    p = Path(s)
    return (s.endswith(".py") and (any(x in ("test","tests") for x in p.parts[:-1])
            or p.name.startswith("test_") or p.name.endswith("_test.py")))


def flags(term, text):
    strong = bool(STRONG.search(text))
    weak = bool(CANDIDATE.search(text) or (MATCH.search(text) and OPENING.search(text)))
    leaf = re.escape(term.split(".")[-1])
    value_start = r"""(?:[rubRUB]{0,2}["']|[\[({]|-?\d|True\b|False\b|None\b)"""
    if term == "unicodedata.normalize":
        value_start = r"""["'][^"']+["']\s*,\s*""" + value_start
    literal = bool(re.search(r"\b" + leaf + r"\s*\(\s*" + value_start, text))
    return strong, weak, literal


def screen(item, term):
    texts = tuple(f for f in item["text"] if isinstance(f,str))
    flags_by_fragment = [flags(term,t) for t in texts]
    return dict(id=item["id"], repo=item["repo"], blob=item["sha"],
                test=test_path(item["path"]), excerpt=bool(texts),
                **{k:any(x[i] for x in flags_by_fragment)
                   for i,k in enumerate(("strong","weak","literal"))})


def request(key, q, page):
    repos = key[0] == "R"
    args = ["gh","api","--hostname","github.com","--method","GET",
            "search/repositories" if repos else "search/code",
            "-f","q="+q, "-F","per_page=100","-F","page="+str(page)]
    if repos:
        args += ["-f","sort=stars","-f","order=desc"]
    else:
        args += ["-H","Accept: application/vnd.github.text-match+json"]
    args += ["--jq",PUBLIC_REPOS if repos else PUBLIC]
    # gh supplies its normal authentication only to the fixed GitHub endpoint.
    p = subprocess.run(args, capture_output=True, timeout=80)
    if p.returncode:
        err = p.stderr.decode(errors="replace")
        m = re.search(r"HTTP (\d+)",err)
        raise RuntimeError(m[1] if m else "network")
    return json.loads(p.stdout)


def retrieve(out, key, phrase, q, page, limit, last_started):
    failures = []
    for i in range(4):
        wait = max(0., last_started[0]+6.4-time.monotonic())
        if i:
            wait = max(wait, (70 if failures[-1] in ("403","429") else 6*2**i))
        ready(out, key+"-"+str(page), wait)
        last_started[0] = time.monotonic()
        try:
            a = request(key, q, page)
        except (RuntimeError, subprocess.TimeoutExpired, json.JSONDecodeError) as e:
            error = str(e) if isinstance(e, RuntimeError) else type(e).__name__
            failures.append(error)
            print("query failure", key, page, error, flush=True)
            if error in ("401","422"):
                raise
            continue
        rows = a["items"] if key[0]=="R" else [screen(x,phrase) for x in a["items"]]
        last = page == limit or a["count"]<100 or a["total_count"]<=page*100
        return dict(key=key,query=q,page=page,utc=utc(),failed=False,
                    attempts=i+1,issues="|".join(failures),last=last,
                    total=a["total_count"],partial=bool(a["incomplete_results"]),
                    count=a["count"],rows=rows)
    if "403" in failures or "429" in failures:
        raise RuntimeError("Rate limit. Allow time for reset.")
    return dict(key=key, query=q, page=page, utc=utc(),failed=True,attempts=4,
                issues="|".join(failures),last=(page==limit), total="",partial=True,count=0,rows=[])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    a = p.parse_args()
    out = a.folder
    pages = out / "pages"
    pages.mkdir(parents=True,exist_ok=True)
    sources = ("PROTOCOL.md","discover.py","select_projects.py")
    signature = {name: hashlib.sha256((sp.HERE/name).read_bytes()).hexdigest() for name in sources}
    ledger = out / "screen.json"
    if not ledger.exists():
        ledger.write_text(json.dumps(dict(utc=utc(),sha256=signature),indent=2)+"\n")
    elif json.loads(ledger.read_bytes())["sha256"] != signature:
        raise ValueError("Screening specification changed")
    last_started=[0]
    for key,term,q,limit in sp.queries():
        for page in range(1,limit+1):
            dest=pages/f"{key}-{page}.json"
            if dest.exists():
                entry=json.loads(dest.read_bytes())
            else:
                entry=retrieve(out,key,term,q,page,limit,last_started)
                tmp=dest.with_suffix(".part")
                tmp.write_text(json.dumps(entry,sort_keys=True,separators=(",",":"))+"\n")
                os.replace(tmp,dest)
                print(entry["utc"],key,page,len(entry["rows"]),entry["partial"],flush=True)
            if entry["last"]:
                break
    sp.export(pages,out)
    print("ROSTER",hashlib.sha256((out/"roster.csv").read_bytes()).hexdigest())


if __name__=="__main__":
    main()
