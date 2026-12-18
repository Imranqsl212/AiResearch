"""Build an offline reader for the 2,400 trials in the four complete primary series."""
from argparse import ArgumentParser
from base64 import b64encode
from hashlib import sha256
import json
import re

from .build import DISPLAY, HERE, require, rows
from ..checks import recount

ARMS = ("keep","change","high","low","mask")
SLOTS = ("old","new")


def encode():
    """Read plans and replies directly. Check every menu and pair against the publication."""
    cases = json.loads((recount.BASE/"release_expansion/cases.json").read_bytes())[:60]
    headers = {f"Edit only the Python default for {c['parameter']} in {c['function']}{c[s]['signature']}.":
               (c,s) for c in cases for s in SLOTS}
    sites = {r["case"]:r for r in rows("installations")}
    menus = {(r["series"],r["case"],r["mode_A"]):r for r in rows("display")}
    pairs = {(r["series"],r["case"],r["mode_A"],r["task"]):r for r in rows("pairs")
             if r["series"] in {code for code,_,_ in DISPLAY} and r["scoring"]=="primary"}
    require((len(headers),len(sites),len(menus),len(pairs))==(120,60,480,960),"unexpected panel")
    lines, book = {}, []
    for c in cases:
        v = sites[c["id"]]
        require(v["project"]==c["project"],"package")
        book.append(dict(id=c["id"],name=c["project"],fn=c["function"],param=c["parameter"],
                         base=v["base"],shown=v["shown"],version=c[v["base"]]["version"],
                         old=c["old"]["default"],new=c["new"]["default"]))
    profiles = []
    for code,family,syntax in DISPLAY:
        plan, answers, _ = recount.read_wave(code)
        require(len(plan)==len(answers)==600,"incomplete profile")
        series = {c["id"]:{s:{} for s in SLOTS} for c in cases}
        for t in plan:
            uid = t["trial_id"]
            c, base, menu, shown, arm, target = recount.context(t["prompt"],headers)
            site, first, reply = c["id"], menu["A"], answers[uid]
            v = sites[site]
            method = "letter" if syntax=="Letters" else "strict"
            y = recount.decode(reply, menu, c["parameter"], c["function"], method)
            k = (code,site,first)
            row = menus[k]
            p = pairs[(*k,"direct" if arm in ARMS[:2] else "evidence")]
            slot = ("left","right","left","right","masked")[ARMS.index(arm)]
            letter = "X" if y=="X" else "K" if y==base else "S"
            require(row[arm]==letter and v["base"]==base and v["shown"]==shown,"menu mismatch")
            require((p[slot+"_arm"],p[slot+"_id"],p[slot+"_position"],p[slot+"_binding"],p[slot+"_target"])
                    ==(arm,uid,str(t["position"]),"invalid" if y=="X" else y,target or "tie"),"trial mismatch")
            refs = [lines.setdefault(s,len(lines)) for s in t["prompt"].split("\n")]
            require(arm not in series[site][first] and re.fullmatch("[a-f0-9]{24}",uid)
                    and isinstance(reply,str),"duplicate or invalid trial")
            series[site][first][arm] = dict(id=uid,num=t["position"],lines=refs,reply=reply,
                                           action=letter,goal=target and ("K" if target==base else "S"))
        require(all(set(block)==set(ARMS) for site in series.values() for block in site.values()),"arms")
        profiles.append(dict(code=code,name=family+" · "+syntax,records=series))
    strings = list(lines)
    for profile in profiles:
        # Recover the whole prompt from the shared line dictionary, including trailing newlines.
        plan, replies, _ = recount.read_wave(profile["code"])
        ordered = {r["num"]:r for s in profile["records"].values() for obs in s.values() for r in obs.values()}
        for t in plan:
            r = ordered[t["position"]]
            require(r["id"]==t["trial_id"] and r["reply"]==replies[r["id"]]
                    and "\n".join(strings[i] for i in r["lines"])==t["prompt"],"text round trip")
    return dict(lines=strings,sites=book,profiles=profiles)


def script_hash(content):
    return b64encode(sha256(content.encode("utf-8")).digest()).decode("ascii")


def page():
    def read(name):
        return (HERE/name).read_text(encoding="utf-8")
    raw = json.dumps(encode(),separators=(",",":"),ensure_ascii=True).replace("<",r"\u003c")
    script, styles = read("decisions.js"), read("decisions.css")
    template = read("decisions.html.in")
    require(all(template.count("@@"+marker+"@@")==1 for marker in
                ("STYLES","LOGIC","RECORDS","SCRIPTHASH","STYLEHASH")),"template markers")
    require("</script" not in script.lower() and "</style" not in styles.lower(),"inline tags")
    return (template.replace("@@STYLES@@",styles).replace("@@LOGIC@@",script)
            .replace("@@SCRIPTHASH@@",script_hash(script)).replace("@@STYLEHASH@@",script_hash(styles))
            .replace("@@RECORDS@@",raw)).encode("utf-8")


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions in the record reader")
    arg = ArgumentParser(description=__doc__)
    arg.add_argument("--write",action="store_true")
    path = HERE/"decisions.html"
    opts = arg.parse_args()
    data = page()
    if opts.write:
        path.write_bytes(data)
    require(path.read_bytes()==data,"rebuild decisions.html")
    print("Checked 2,400 prompts, replies and scores across 480 menus in decisions.html.")


if __name__=="__main__":
    main()
