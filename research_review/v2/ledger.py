"""Offline reference for immutable normalized evidence. No collector or real-run entry point."""
from copy import deepcopy
from hashlib import sha256
import json

if __package__:
    from . import protocol as p, frame, oracles as o, switches
else:
    import protocol as p, frame, oracles as o, switches

need = p.require
wire = frame.wire
SYNTH = "SYNTHETIC DATA"
STUDY = "ARCHIVAL STUDY"
SCHEMA = "issue-contrast-v2.1"
ZERO = "0"*64


def unique(pairs):
    result = {}
    for k,v in pairs:
        need(k not in result,"duplicate JSON key")
        result[k] = v
    return result


def pack(tag, study, case, items, *, offset=0, previous=ZERO):
    """Canonical bytes for a segment. A separate receipt must bind count, root and end."""
    need(tag in (SYNTH,STUDY) and frame.s.oid(study,64) and
         frame.s.oid(previous,64) and type(offset) is int and offset>=0,"segment")
    blobs = []
    for i, row in enumerate(items, offset):
        data = wire(dict(version=SCHEMA, domain=tag, commitment=study, scenario=case,
                         index=i, previous=previous, event=row))
        previous = sha256(data).hexdigest()
        blobs.append(data+b"\n")
    return b"".join(blobs), previous


def check(data, *, domain, study, scenario, seal):
    """Read only the requested domain against a separately held commitment."""
    need(type(data) is bytes and domain in (SYNTH,STUDY) and frame.s.oid(study,64) and
         frame.s.oid(seal,64) and
         (domain==SYNTH and type(scenario) is str and scenario or domain==STUDY and scenario is None),
         "evidence domain")
    need(len(data)<64*1024**2, "normalized ledger limit")
    previous = ZERO
    events = []
    for i, line in enumerate(data.splitlines(keepends=True)):
        decoded = json.loads(line.decode("utf-8"),object_pairs_hook=unique)
        need(type(decoded) is dict and type(decoded.get("event")) is dict,"row structure")
        row = decoded["event"]
        canonical, previous = pack(domain,study,scenario,[row],offset=i,previous=previous)
        need(canonical==line, "domain, source, position or content mismatch")
        events.append(row)
    need(seal==frame.digest([domain,study,scenario,len(events),previous]),"wrong ledger seal")
    return events


def binding(domain, scenario, locks, cases, bind, tests):
    return frame.digest([SCHEMA,domain,scenario,locks,cases,list(bind.items()),tests])


def replay(data, locks, cases, bind, tests, *, domain, study, scenario, seal):
    """Check a complete normalized stream against two independently held digests.

    The study commitment must predate collection. The seal must cover the final
    ledger. Neither establishes raw provenance or authorizes a measurement.
    A sealed prefix can be read by check but cannot replace a complete schedule.
    """
    inputs = deepcopy((locks,cases,bind,tests))
    need(binding(domain,scenario,*inputs)==study,"changed analysis inputs")
    rows = check(data,domain=domain,study=study,scenario=scenario,seal=seal)
    return project(*inputs,rows)


def _check_pair(case):
    """Only compare verdicts on the same ordered files and target function."""
    primary, secondary = case["primary"],case["secondary"]
    if secondary is None:
        return
    target = ("implementation","module","symbol","previous_sha256","merged_sha256")
    node = ("path","name","row")
    need(all(type(test) is dict and all(k in test for k in target+node)
             for test in (primary,secondary)), "incomplete paired test identities")
    need(all(primary[k]==secondary[k] for k in target),"different target or file mapping")
    need(any(primary[k]!=secondary[k] for k in node),"reused primary as unchanged check")


def project(locks, cases, bind, tests, rows):
    """Low-level join of verified projections. Use replay to verify seals and inputs."""
    need(set(locks)==set(cases) and len(locks)==len({r for r,_ in locks.values()}),"membership")
    for case in cases.values():
        _check_pair(case)
    codes = {r:(c,cases[c]["secondary"] is not None) for c,(r,_) in locks.items()}
    need(frame.schedule(codes)==(list(bind),tests),"schedule")
    need(len(rows)==len(bind)+len(tests),"all planned positions including unsent")
    calls, runs = [], {}
    for uid, row in zip(bind,rows[:len(bind)],strict=True):
        need(set(row)=={"uid","kind","request","state","content"} and row["uid"]==uid
             and row["kind"]=="answer" and row["request"]==bind[uid]
             and frame.s.oid(row["request"],64),"answer binding")
        calls.append((uid,row["state"],row["content"]))
    choices = p.decode(locks,calls)
    for uid,row in zip(tests,rows[len(bind):],strict=True):
        code,kind,slot = uid.split(".")
        need(set(row)=={"uid","kind","file","status","proof"} and row["kind"]=="check"
             and row["uid"]==uid and row["file"]==o.ORDER[int(slot)],"execution binding")
        proof = row["proof"]
        if proof is not None:
            need(type(proof) is dict and set(proof)==set(o.PINNED) | {
                "implementation_sha256","phase","hits","origin","verified","observation_sha256"
            }, "proof schema")
        runs.setdefault((code,kind),[]).append((row["file"],row["status"],proof))
    outcomes, secondary, traces, reasons = {},{},{},{}
    for c in locks:
        primary = o.reduce_test(cases[c]["primary"],runs[c,"primary"])
        outcomes[c],traces[c] = primary["outcomes"],primary["traces"]
        old, why = None, None
        if cases[c]["secondary"] is not None:
            result = o.reduce_test(cases[c]["secondary"],runs[c,"unchanged"])
            old,why = result["outcomes"],result["reasons"]
        secondary[c] = old
        reasons[c] = primary["reasons"],why
    return switches.reduce_panel(locks,outcomes,choices,secondary,traces,reasons=reasons)
