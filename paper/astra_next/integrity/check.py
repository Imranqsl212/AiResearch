"""Recreate model-visible requests before consulting any scores or receipts."""
import argparse
import json
from pathlib import Path
from ..record import ROOT, RUNS, build, check, digest, frozen, finished, lines, wire, dump
from ..profiles import PROFILES

ANCHOR = "89e6754f56e1c418aad91ac070867e231ca8dba56d3c7d55fd87413c9133afb7"
COUNTS = {
    "cal": ("qg", 48, 12800),
    "screen": ("qgt", 80, 25088),
    "panel": ("qgt", 3680, 117760),
    "transfer": ("tg", 2160, 875520),
    "clarify": ("tg", 1040, 78080),
    "authority": ("tg", 304, 9728),
    "forecast": ("tg", 400, 12800),
    "priors": ("tg", 480, 15360),
    "cycle": ("qgt", 768, 24576),
    "js_transfer": ("tg", 560, 152320),
    "crossed": ("tg", 3584, 114688),
    "modules": ("tg", 106, 97824)
}


def rosters():
    raw = Path(__file__).with_name("rosters.sha256").read_bytes()
    check(digest(raw) == ANCHOR, "changed roster index")
    entries = [line.split("  ") for line in raw.decode().splitlines()]
    headers = {name:h for h,name in entries}
    waves = {kind+"_"+k for kind,(profiles,n,b) in COUNTS.items() for k in profiles}
    check(waves == set(headers) == {p.parent.name for p in RUNS.glob("*/freeze.json")}
          and len(entries)==len(headers)==27, "missing or extra wave")
    return headers


def make(wave):
    from .. import authority, calibrate, panel, priors, screen
    from ..transfer.plan import plan as transfer
    from ..balanced_history.study import plan as cycle
    from ..clarify.plan import plan as clarify
    from ..crossed.plan import plan as crossed
    from ..forecast.study import plan as forecast
    from ..js_transfer.plan import plan as js
    from ..module_scope.plan import plan as modules
    builders = dict(authority=authority.plan,cal=calibrate.plan,panel=panel.plan,priors=priors.plan,
                    screen=screen.plan,transfer=transfer,cycle=cycle,clarify=clarify,crossed=crossed,
                    forecast=forecast,js_transfer=js,modules=modules)
    prefix,k = wave.rsplit("_",1)
    return list(builders[prefix](k))


def header(wave, h):
    prefix,k = wave.rsplit("_",1)
    profiles,n,cap = COUNTS[prefix]
    check(h["wave"]==wave and k in profiles and h["count"]==n, "assignment denominator")
    check((h["model"],h["manifest"]) == PROFILES[k] and h["ollama"]=="0.35.0", "profile identity")
    check(h["maximum_output_tokens"]==cap,"output reservation")


def visible(assigned, model, expected):
    """Check the actual outbound whitelist independently of the collector."""
    body = {"model":model,"messages":[{"role":"user","content":expected["prompt"]}],
            "options":expected["options"],"stream":False,"keep_alive":"3m"}
    if expected["schema"] is not None:
        body["format"] = expected["schema"]
    check(dump(wire(assigned,model)) == dump(body), "unexpected visible message or field")


def bound(wave, h, records, design):
    header(wave,h)
    check(len(records)==len(design)==h["count"], "lost or duplicated assignment")
    for item, expected in zip(records,design,strict=True):
        visible(item,h["model"],expected)
    reference = build(wave,h["model"],design)
    check(lines(records)==lines(reference),"trial metadata or ordering drift")


def verify(sealed=False):
    pins = rosters()
    total = tokens = 0
    for wave,value in sorted(pins.items()):
        folder = RUNS/wave
        check(digest((folder/"freeze.json").read_bytes())==value, "changed freeze "+wave)
        if sealed:
            h, pairs = finished(folder)
            rows = [r for r,_ in pairs]
        else:
            h, rows = frozen(folder)
        bound(wave,h,rows,make(wave))
        total += len(rows)
        tokens += h["maximum_output_tokens"]
    check((total,tokens)==(30948,3240512), "combined roster size")
    return dict(waves=len(pins), assigned=total, token_cap=tokens, receipt_check=sealed)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sealed",action="store_true",help="Require every assigned receipt and seal")
    print(json.dumps(verify(p.parse_args().sealed),sort_keys=True))
