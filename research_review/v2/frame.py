"""Offline census reconciliation, disposition checks and cohort identity. No transport."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
import json
import re

if __package__:
    from . import provenance as s, protocol
else:
    import provenance as s, protocol

FRAME = s.FRAME
need = s.need


def wire(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(",",":"),
                      allow_nan=False).encode()


def digest(obj):
    return sha256(wire(obj)).hexdigest()


def inventory(repo, pages):
    """Projection of one ordered public pass. Raw page receipts verified upstream."""
    active, cursor, seen, numbers, rows, last = True, None, set(), set(), [], None
    need(repo in FRAME, "repository")
    for page in pages:
        need(active and set(page)=={"repo","after","next","items","proof"} and
             page["repo"]==repo and page["after"]==cursor and s.oid(page["proof"],64),
             "out-of-order page")
        items = page["items"]
        cursor = page["next"]
        need(type(items) in (tuple,list) and len(items)<=100 and
             (cursor is None or (items and type(cursor) is str and cursor and cursor not in seen)),
             "unreconciled cursor")
        seen.add(cursor)
        older = bool(items)
        for n,t in items:
            t = s.utc(t)
            need(type(n) is int and n>0 and n not in numbers and
                 (last is None or last>=t), "duplicate or unordered inventory")
            numbers.add(n)
            last = t
            older &= t<s.START
            if s.START<=t<s.END:
                rows.append((t,n))
        active = cursor is not None and not older
    need(not active, "incomplete inventory")
    return tuple(sorted(rows,reverse=True))


def reconcile(repo, first, second):
    first,second = tuple(first),tuple(second)
    a, b = inventory(repo,first), inventory(repo,second)
    receipts = [p["proof"] for p in first+second]
    need(len(set(receipts))==len(receipts), "page receipt reused")
    need(a==b, "inventory drift")
    return a


@dataclass(frozen=True)
class Disposition:
    repo: int
    pr: int
    kind: str
    reason: str
    evidence: str
    case: s.Candidate | None = None


# A verified absence never includes network failures or a truncated source.
EXCLUSIONS = frozenset(("outside", "closure", "history", "architecture", "reuse", "test",
                        "leak", "context", "missing_positive_record"))
BLOCK = frozenset(("transport", "identity", "access", "conflict", "coverage"))


def lock(inventories, suspended, rows, links=(), *, integration_census=None):
    """Exactly one disposition per observed in-scope PR in each fully covered repository."""
    need(type(inventories) is type(suspended) is dict and not inventories.keys() & suspended.keys()
         and inventories.keys() | suspended.keys()==set(FRAME), "all 30 dispositions required")
    for cause, receipt in suspended.values():
        need(cause in BLOCK and s.oid(receipt,64), "suspension proof")
    remaining, eligible, counts = {}, [], Counter()
    # For commit attribution reconcile every PR, including later exclusions.
    # None is allowed only for a positively verified unmerged PR.
    if integration_census is not None:
        need(set(integration_census)==set(inventories), "repository integration coverage")
        for r,prs in integration_census.items():
            need(type(prs) is dict and set(prs)=={n for _,n in inventories[r]} and
                 all(x is None or s.oid(x,40) for x in prs.values()),"PR integration coverage")
    for repo, pairs in inventories.items():
        for t,pr in pairs:
            need((repo,pr) not in remaining and type(pr) is int and pr>0 and s.START<=s.utc(t)<s.END,
                 "duplicate inventory key")
            remaining[repo,pr] = t
    for r in rows:
        need(isinstance(r,Disposition) and (r.repo,r.pr) in remaining
             and s.oid(r.evidence,64), "foreign, duplicated or unverified PR")
        t = remaining.pop((r.repo,r.pr))
        if r.kind=="eligible":
            need(isinstance(r.case,s.Candidate) and (r.case.repo,r.case.pr)==(r.repo,r.pr)
                 and r.case.pr_opened==t and r.case.merged>t and r.reason=="static", "wrong case")
            if r.case.history_flags[2]=="commit":
                need(integration_census is not None, "commit mapping needed")
                census = integration_census[r.repo]
                need(census[r.pr]==r.case.merge_sha and
                     list(census.values()).count(r.case.merge_sha)==1,"commit ambiguity")
            if integration_census is not None:
                need(integration_census[r.repo][r.pr]==r.case.merge_sha,"integration ID")
            eligible.append(r.case)
        else:
            need(r.kind=="excluded" and r.reason in EXCLUSIONS and r.case is None, "disposition")
        counts[r.reason] += 1
    need(not remaining, "unfinished census")
    chosen, groups = protocol.select(eligible,links,suspended)
    return chosen,groups,dict(counts)


def schedule(codes):
    """Return request and execution UIDs. No generation of random IDs here."""
    need(type(codes) is dict and codes.keys()<=set(FRAME), "sample ID")
    ordered = [codes[r] for r in FRAME if r in codes]
    for code, old in ordered:
        need(type(old) is bool, "secondary structural availability")
    requests = protocol.order([c for c,_ in ordered])
    tests = [f"{code}.{kind}.{i}" for code,old in ordered
             for kind in (("primary","unchanged") if old else ("primary",)) for i in range(4)]
    need(len(requests)==len(set(requests))<=240 and len(tests)==len(set(tests))<=240,"budget")
    return requests,tests


def commitment(key, salt, body):
    need(type(key) is str and re.fullmatch("[a-f0-9]{32}",key) and
         type(salt) is bytes and len(salt)==32 and type(body) is bytes, "commitment inputs")
    return sha256(b"issue-contrast-v2|"+key.encode()+b"\0"+salt+body).hexdigest()


def freeze(inventories, suspended, rows, links, *, integration_census):
    """Protocol entry point. The lower-level lock routine can also test partial fixtures."""
    need(type(integration_census) is dict, "complete merge census mandatory")
    rows = tuple(rows)
    result=lock(inventories,suspended,rows,links,integration_census=integration_census)
    # Check every statically eligible projection, including losing duplicates.
    # External proof of fit, source authenticity and exposure is still required.
    routes(rows, result[0])
    return result


def routes(rows, chosen):
    """Nested eligibility accounting. Never rerank or substitute an observation."""
    stages = ("strict_core","with_revisions","with_parameters","with_title_only",
              "with_archives","all_branches")
    keys = [set() for _ in stages]
    for row in rows:
        if row.kind != "eligible":
            continue
        c=row.case
        try:
            tier=protocol.displays(c)[0]["primary"]["stratum"]
        except protocol.oracles.Ineligible as e:
            raise s.Gap("static eligibility conflict") from e
        proof,body,_,branch,_=c.history_flags
        minimum = max(("new","revised","parameter").index(tier),
                      3 if not body else 0, 4 if proof=="archived_original" else 0,
                      5 if branch!="verified_default" else 0)
        for group in keys[minimum:]:
            group.add((c.repo,c.pr))
    selected={(k,c.pr) for k,c in chosen.items()}
    need(selected<=keys[-1] and bool(selected)==bool(keys[-1]), "selection coverage")
    return {name:dict(candidates=len(group),repos=len({r for r,p in group}),
                      selected=len(group & selected)) for name,group in zip(stages,keys)}
