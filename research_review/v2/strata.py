"""Descriptive slices of a verified ledger.project result. No source or outcome collection."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations
import re

if __package__:
    from . import protocol, switches
else:
    import protocol, switches

c = switches.c
need = c.require
BOOL = (False, True)
LEVELS = {
    "text_proof": ("unedited", "archived_original"),
    "nonempty_body": BOOL,
    "default_status": ("verified_default", "other", "unknown"),
    "stratum": ("new", "revised", "parameter"),
    "symbol_named": BOOL, "call_overlap": BOOL, "literal_overlap": BOOL,
    "missing_push": BOOL,
}
DERIVED = {"verified_default": BOOL, "call_or_literal": BOOL, "old_available": BOOL,
           "polarity": (0, 1)}
STATIC = set(LEVELS) | {"owner", "view_sizes", "definition_hashes"}


def _evidence(flags, codes, relations):
    need(type(flags) is dict and set(flags)==set(codes), "one static row per task")
    lengths = {}
    for row in flags.values():
        need(type(row) is dict and set(row)==STATIC, "static schema")
        for name, levels in LEVELS.items():
            need(type(row[name]) is type(levels[0]) and row[name] in levels, name)
        owner = row["owner"]
        need(type(owner) is str and re.fullmatch(r"[A-Za-z0-9-]+", owner), "one owner segment")
        sizes, hashes = row["view_sizes"], row["definition_hashes"]
        need(all(type(xs) in (tuple,list) and len(xs)==2 for xs in (sizes,hashes)),
             "previous and merged definitions")
        for size, digest in zip(sizes, hashes, strict=True):
            need(type(size) is int and size>0 and type(digest) is str and
                 re.fullmatch("[0-9a-f]{64}",digest), "definition evidence")
            need(lengths.setdefault(digest,size)==size, "incompatible view lengths")
        need(hashes[0]!=hashes[1], "identical displays")

    need(type(relations) in (list,tuple), "directed dependency rows required")
    edges = {}
    for row in relations:
        need(type(row) in (tuple,list) and len(row)==3, "dependency row")
        a,b,state = row
        need(type(a) is type(b) is str and a in flags and b in flags and a!=b and
             (a,b) not in edges and state in ("present","absent","unresolved"),
             "dependency identity, duplicate or state")
        edges[a,b]=state
    need(set(edges)==set(permutations(codes,2)), "every directed pair is required")
    return edges


def _mean(rows):
    return tuple(sum(values,F())/len(rows) for values in zip(*rows,strict=True)) if rows else None


def _subset(tasks,codes):
    rows = {key:tasks[key] for key in codes}
    counts, cells, signs = c._panel_counts(rows)
    return dict(codes=tuple(rows), n=len(rows), planned_pairs=4*len(rows), file_cells=cells,
                counts=counts, feasible_win_tie_loss=signs,
                panel=c._average([t["bounds"] for t in rows.values()]))


def _shorter(tasks, flags):
    """Reuse joint comparator bounds directly. Ties take the uniform expected loss."""
    decisions = {a:Counter(dict.fromkeys(("shorter","longer","equal","invalid","unknown"),0))
                 for a in c.ARMS}
    result = {}
    for code,t in tasks.items():
        p,m = flags[code]["view_sizes"]
        pick = "uniform" if p==m else c.P if p<m else c.M
        result[code] = dict(rule=pick, loss=t["bounds"][pick+"_loss"],
                            minus_shown=t["bounds"][pick+"_minus_shown"])
        for arm in c.ARMS:
            for choice in t["choices"][arm]:
                key = ("unknown" if choice is None else "invalid" if choice==c.I
                       else "equal" if p==m else "shorter" if choice==pick else "longer")
                decisions[arm][key]+=1
    return dict(n=len(tasks), tasks=result, choices={k:dict(v) for k,v in decisions.items()},
                **{k:_mean([v[k] for v in result.values()]) for k in ("loss","minus_shown")})


def _block_cells(tasks, codes):
    """Restrict to matched layouts, never to complete observations."""
    first = {}
    for uid in protocol.order(codes):
        key, arm, bits = uid.split(".")
        first.setdefault((key,bits),arm)
    polarity = {k:int(first[k,"00"]==c.S) for k in codes}
    cells = {}
    for file in (c.P,c.M):
        for arm in c.ARMS:
            alias = int(file==c.M)^int(arm==c.S)
            selected = tuple(k for k in codes if polarity[k]==alias)
            counts, limits = Counter(), []
            for key in selected:
                t = tasks[key]
                pairs = [(w,b,s,b) for b,w,s in zip(c.LAYOUTS,t["choices"][c.W],
                         t["choices"][c.S],strict=True)
                         if protocol.positions(b)[0][1]==file and first[key,b]==arm]
                need(len(pairs)==2,"first-file and order alias")
                counts.update(c._pairs(t["outcomes"],pairs))
                # Sum both positions for each common physical completion before optimizing.
                points = []
                for p,m in c._file_states(t["outcomes"]):
                    lo, hi = 0, 0
                    cost = {c.P:p,c.M:m,c.I:1}
                    for w,_,s,_ in pairs:
                        lo += cost.get(w,min(p,m))-cost.get(s,1)
                        hi += cost.get(w,1)-cost.get(s,min(p,m))
                    points.extend((F(lo,2),F(hi,2)))
                limits.append((min(points),max(points)))
            cells.setdefault(file,{})[arm] = dict(polarity=alias, codes=selected,
                n=len(selected), planned_pairs=2*len(selected), gain=_mean(limits),
                counts=dict(counts) if selected else c._pairs((None,None),[]))
    need(sum(r["planned_pairs"] for row in cells.values() for r in row.values())==4*len(tasks),
         "partition of all planned pairs")
    return polarity, cells


def _groups(codes,flags,edges,*,unresolved,definitions):
    group = {k:k for k in codes}
    for a,b in combinations(codes,2):
        x,y = flags[a],flags[b]
        states = edges[a,b],edges[b,a]
        if (x["owner"].casefold()==y["owner"].casefold() or "present" in states or
                (unresolved and "unresolved" in states) or
                (definitions and set(x["definition_hashes"])==set(y["definition_hashes"]))):
            keep,drop = sorted((group[a],group[b]))
            group = {k:(keep if v==drop else v) for k,v in group.items()}
    return {g:tuple(k for k in codes if group[k]==g) for g in sorted(set(group.values()))}


def precommit(flags, relations):
    """Membership of all four scenarios without importing any measured data."""
    codes=tuple(sorted(flags))
    edges=_evidence(flags,codes,relations)
    return {label+suffix:_groups(codes,flags,edges,unresolved=extra,definitions=pairs)
            for label,extra in (("confirmed",False),("with_unresolved",True))
            for suffix,pairs in (("",False),("_plus_definitions",True))}


def _components(tasks,codes,flags,edges,*,unresolved,definitions):
    members=_groups(codes,flags,edges,unresolved=unresolved,definitions=definitions)
    def score(keys):
        return _mean([tasks[k]["bounds"][c.PRIMARY] for k in keys])
    means = {g:score(rows) for g,rows in members.items()}
    return dict(members=members, component_means=means, equal_components=_mean(list(means.values())),
                omit_component={g:score([k for k in codes if k not in members[g]]) for g in members})


def reduce_panel(report, flags, relations):
    """Pass the verified ledger.project output, complete static rows and directed edge census."""
    primary = report["primary"]
    tasks = primary["tasks"]
    codes = tuple(sorted(tasks))
    old = report["diagnostics"]
    available = set(old["unchanged"]["tasks"])
    absent = set(old["absent"])
    need(len(codes)==primary["n"]==old["n"] and available | absent == set(codes)
         and not available & absent and set(report["tasks"])==set(codes), "report membership")
    edges = _evidence(flags,codes,relations)
    polarity,cells = _block_cells(tasks,codes)
    levels = {}
    for key,row in flags.items():
        levels[key] = dict(row, verified_default=row["default_status"]=="verified_default",
                           call_or_literal=row["call_overlap"] or row["literal_overlap"],
                           old_available=key in available, polarity=polarity[key])
    slices = {name:{value:_subset(tasks,[k for k in codes if levels[k][name]==value])
                    for value in values} for name,values in (LEVELS | DERIVED).items()}
    components = {}
    for label,extra in (("confirmed",False),("with_unresolved",True)):
        for suffix,pairs in (("",False),("_plus_definitions",True)):
            components[label+suffix] = _components(tasks,codes,flags,edges,
                                                    unresolved=extra,definitions=pairs)
    return dict(n=len(codes), slices=slices, shorter=_shorter(tasks,flags),
                first_file_arm=cells, components=components,
                omit_repo={key:_mean([tasks[k]["bounds"][c.PRIMARY] for k in codes if k!=key])
                           for key in codes})
