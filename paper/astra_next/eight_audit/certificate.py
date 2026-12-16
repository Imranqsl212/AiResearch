"""Verify both fixed-eight witnesses and all terminal cases, with optional C++ enumeration."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit

BASE = audit.ROOT.parent
SAVED = audit.ROOT/"certificate.json"


def sources():
    pins = ("eight_min/bound.cc","eight_min/witness.py","eight_audit/audit.cc",
            "eight_audit/audit.py","eight_audit/certificate.py")
    return {p:sha256((BASE/p).read_bytes()).hexdigest() for p in pins}


def build(src,binary):
    flags = ["-O3","-std=c++17","-Wall","-Wextra","-pedantic"]
    if sys.platform=="darwin":
        sdk = Path(subprocess.check_output(["xcrun","--show-sdk-path"],text=True).strip())
        flags.extend(["-isystem",sdk/"usr/include/c++/v1"])
    subprocess.run([os.environ.get("CXX","c++"),*flags,BASE/src,"-o",binary],check=True)


def enumeration(data):
    results = {}
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp)/"bound"
        build("eight_min/bound.cc",binary)
        for tag,args in (("symmetry",[]),("plain",["--plain"])):
            print("Enumerating",tag,flush=True)
            rows = subprocess.check_output([binary,*args],text=True)
            results[tag] = rows.splitlines()
        print("Enumerating by component shapes",flush=True)
        other = Path(tmp)/"audit"
        build("eight_audit/audit.cc",other)
        rows = subprocess.check_output([other,"13"],input=data,text=True)
        results["independent"] = rows.splitlines()
    return dict(sha256=sources(),**results)


def verify(obj):
    assert obj["sha256"]==sources()
    assert set(obj)=={"sha256","plain","symmetry","independent"}
    counts = {}
    for k,expected in (("symmetry",222561313),("plain",373241939)):
        *rows,last = obj[k]
        assert last=="One forced fixed-eight error requires at least 24 histories."
        assert len(rows)==4
        counts[k] = {}
        for n,row in enumerate(rows,10):
            m = re.fullmatch(r"(\d+) avoid pivot, (\d+) contain it, (\d+) cases, (\d+) pass size bound, "
                             r"(\d+) not packed, 0 covers",row)
            assert m
            i,b,total,large,hard = map(int,m.groups())
            assert i==n and b+i==23 and total>=large>=hard>=0
            counts[k][n] = total
        assert sum(counts[k].values())==expected
    raw = obj["independent"]
    assert raw[:3]==["Component shapes by size 2 1 2 3 6 10 20 34 56 65",
                     "Both positive controls passed.","base_size  bases  beyond_greedy  beyond_independent"]
    assert raw[-1]=="No cover on 23 histories."
    n = 10
    terminal = []
    for row in raw[3:-1]:
        if row.startswith("base "):
            words = tuple(map(int,row.split()[1:]))
            assert len(words)==n
            audit.residual(words)
            terminal.append(words)
        else:
            i,total,beyond,remaining = map(int,row.split())
            assert i==n and total==counts["plain"][n]>=counts["symmetry"][n]
            assert total>=beyond>=remaining==sum(len(w)==n for w in terminal)
            n += 1
    assert n==14 and len(terminal)==17 and sum(len(w)==12 for w in terminal)==4
    print("Checked counts, source hashes and 17 terminal descriptions.")


def main():
    if not __debug__:
        raise SystemExit("Enable Python assertions")
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--write",action="store_true",help="create an absent certificate by enumeration")
    group.add_argument("--exhaustive",action="store_true",help="require both C++17 enumerations to match")
    a = p.parse_args()
    data = audit.upper()
    if a.write:
        assert not SAVED.exists()
        obj = enumeration(data)
        verify(obj)
        with SAVED.open("x",encoding="utf-8") as f:
            f.write(json.dumps(obj,sort_keys=True,indent=2)+"\n")
    else:
        saved = json.loads(SAVED.read_bytes())
        verify(saved)
        if a.exhaustive:
            assert enumeration(data)==saved
            print("Both C++ programs reproduced every saved line.")
        else:
            print("Use --exhaustive to recompute coverage of the remaining cases.")


if __name__=="__main__":
    main()
