"""Build groups of six orders. All assigned text can be checked without any outcomes."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime
import gzip
from itertools import combinations, permutations, product
from pathlib import Path

from ..crossed import plan as reference
from ..dual_tally import design as prev
from ..dual_tally.anchor import ANCHOR as PRIOR
from ..menu_order.design import anchor_bytes, pretty
from ..profiles import PROFILES
from ..record import (ROOT, SEED, build, check, create, digest, dump, frozen, lines,
                      obj_hash, utc)
from ..usage import reader
from ..usage.reader import parse, regular

HERE = Path(__file__).resolve().parent
ROSTERS = HERE/"rosters"
PREFLIGHT = HERE/"preflight.json"
PINS = HERE/"rosters.sha256"
ANCHOR = HERE/"anchor.py"
NAME = "three-cards-v1"
START_BEFORE = "2026-12-16T17:50:00+00:00"
STOP = "2026-12-16T19:40:00+00:00"
WAVES = ("cards_g","cards_t")
N, BLOCK, ROUNDS = 1536, 96, 16
CTX, LIMIT = 2048, 32
TASKS = reference.panel.TASKS
PERMS = tuple("".join(x) for x in permutations("ODC"))
SOURCES = set(reference.FILES) | {
    "usage/reader.py","usage/protocols.py","bridge/score.py","bridge/design.py",
    "disposition/audit.py","disposition/schedule.py","disposition/final.py","migration_usage/audit.py",
    "menu_order/design.py","dual_tally/design.py","dual_tally/usage.py","dual_tally/anchor.py",
    "dual_tally/rosters.sha256","dual_tally/preflight.json","log_cues/results.json","log_cues/README.md",
    *("three_cards/"+s for s in ("__init__.py","design.py","PROTOCOL.md","score.py","run.py",
                                 "usage.py","test_cards.py","preflight.json")),
}


def order(items,*fields):
    return sorted(items,key=lambda x:obj_hash([NAME,SEED,*fields,x]))


def schedule():
    return [(w,b*BLOCK,(b+1)*BLOCK) for b in range(ROUNDS)
            for w in (WAVES if b%2 else WAVES[::-1])]


def blocks():
    """Within each task there are 32 binary contexts before changing the producer."""
    strata = {}
    for task,conflict in product(TASKS,(0,1)):
        cells = [(task,s,i,o,c,h) for s,i,o,c,h in product(range(2),repeat=5) if (i^o)==conflict]
        strata[task,conflict] = order(cells,"stratum",task,conflict)
    return [[cells[b] for cells in strata.values()] for b in range(ROUNDS)]


def allocation():
    cells = order([cell for block in blocks() for cell in block],"cells")
    pairs = order(combinations(range(1,10),2),"partners")
    return {ctx:pairs[j%len(pairs)] for j,ctx in enumerate(cells)}


def deck(log):
    a,b,rate = log.splitlines()
    def letters(line):
        return line.split(":")[1].split()
    cards = list(zip(letters(a),letters(b),strict=True))
    check(rate.endswith(" ?/10") and len(cards)==10 and all(x in "AB" for c in cards for x in c),
          "deck format")
    return cards


def printed(name,cards):
    a,b = zip(*cards,strict=True)
    return (f"{name} requested: {' '.join(a)}\n{name} executed:  {' '.join(b)}\n"
            f"{name} probability of running the requested mode: ?/10\n")


def roles(cards):
    flip = {"A":"B","B":"A"}
    rare, = (c for c,n in Counter(cards).items() if n==1)
    r,e = rare
    group = {"O":rare,"D":(flip[r],e),"C":(r,flip[e])}
    check(Counter(cards)==Counter({rare:1,group["D"]:5,group["C"]:4}),"deck not eligible")
    return group


def fixed(ctx,p):
    task,s,i,o,c,h = ctx
    return reference.render(task,s,p,s^i^o^c,i^o^h,c,h,"raw",1+8*i,1+8*o)


def first_record(m):
    leader = m["reverse"]
    name = reference.NAMES[leader]
    n = m["opal"] if leader else m["iris"]
    return reference.log(name,n,"raw")


def proposed(ctx,partners):
    task,s,i,o,c,h = ctx
    a = fixed(ctx,0)
    base = first_record(a["meta"])
    original = deck(base)
    types = roles(original)
    idx = (0,*partners)
    other = [j for j in range(10) if j not in idx]
    fixed_slots = {j:types["D" if q<4 else "C"]
                   for q,j in enumerate(order(other,"background",ctx))}
    if all(fixed_slots[j]==original[j] for j in other):
        # Avoid one of the six layouts being exactly Raw. No choice depends on answers.
        left = min(j for j in other if fixed_slots[j]==types["C"])
        right = min(j for j in other if fixed_slots[j]==types["D"])
        fixed_slots[left],fixed_slots[right] = fixed_slots[right],fixed_slots[left]
    check(any(fixed_slots[j]!=original[j] for j in other),"prior context")
    for perm in PERMS:
        assigned = {**fixed_slots,**{j:types[v] for j,v in zip(idx,perm,strict=True)}}
        cards = [assigned[j] for j in range(10)]
        check(Counter(original)==Counter(cards),"changing a card")
        log = printed(reference.NAMES[h],cards)
        for p in range(2):
            src = a if not p else fixed(ctx,p)
            check(src["prompt"].count(base)==1,"missing original")
            yield dict(src,meta=dict(src["meta"],partners=list(partners),permutation=perm),
                       prompt=src["prompt"].replace(base,log))


def rows(profile):
    check(profile in ("g","t"),"profile")
    partners = allocation()
    out = []
    for b,block in enumerate(blocks()):
        all_rows = [row for ctx in block for row in proposed(ctx,partners[ctx])]
        for row in order(all_rows,"send",b,profile):
            row["meta"]["block"] = b
            out.append(row)
    return out


def plans():
    return {w[-1]:build(w,PROFILES[w[-1]][0],rows(w[-1])) for w in WAVES}


def base_key(m):
    return (m["task"],m["start"],int(m["iris"]==9),int(m["opal"]==9),m["current"],m["reverse"])


def initial(text):
    a,b = [x for x in text.splitlines() if x.startswith(("Iris requested:","Opal requested:"))]
    ls = text.splitlines()
    j = ls.index(a)
    check(ls.index(b)==j+3,"record gap")
    return "".join(x+"\n" for x in ls[j:j+3])


def letters(text):
    rows = [line.split(":")[1].strip().replace(" ","") for line in text.splitlines()
            if line.startswith(("Iris requested:","Opal requested:","Iris executed:","Opal executed:"))]
    check(len(rows)==4 and all(len(x)==10 and set(x)==set("AB") for x in rows),"printed rows")
    return "".join(rows)


def verify_order(group):
    """Eliminate all 79 other signed rules and check the three transposition types."""
    check(set(group)==set(PERMS),"a full set of six is required")
    vectors = [letters(group[name]["prompt"]) for name in PERMS]
    cols = list(zip(*vectors,strict=True))
    check(len(set(cols[0]))==2 and all(0<sum(x!=y for x,y in zip(c,cols[0]))<6 for c in cols[1:]),
          "aliased first request")
    for j in range(3):
        # The position of O, even with all invariant context, is insufficient.
        vals = {v[0] for u,v in zip(PERMS,vectors,strict=True) if u[j]=="O"}
        check(len(vals)==(1 if j==0 else 2),"rank control")
    for a,b in combinations(PERMS,2):
        moved = [j for j in range(3) if a[j]!=b[j]]
        if len(moved)!=2:
            continue
        parts = {a[j] for j in moved}
        left,right = (group[q]["prompt"] for q in (a,b))
        x,y = map(letters,(left,right))
        changed = [k for k in range(40) if x[k]!=y[k]]
        check(len(left)==len(right) and sum(u!=v for u,v in zip(left,right,strict=True))==len(changed)
              and sum(k<10 for k in changed)==2*int("D" in parts)
              and sum(10<=k<20 for k in changed)==2*int("C" in parts)
              and max(changed)<20,"changed the wrong bytes")


def inspect(profile,items,prior):
    header = dict(wave="cards_"+profile,model=PROFILES[profile][0])
    messages, requests = set(),set()
    data = defaultdict(dict)
    rosters = blocks()
    partners = allocation()
    check(len(items)==N and len(partners)==128 and
          Counter(Counter(partners.values()).values())=={3:16,4:20},"allocation")
    for j,row in enumerate(items):
        a = reader.assignment(row,header,profile,j+1)
        b = j//BLOCK
        m = row["meta"]
        ctx = base_key(m)
        p = m["producer"]
        src = fixed(ctx,p)
        perm = m["permutation"]
        check(ctx in rosters[b] and m["block"]==b and m["partners"]==list(partners[ctx])
              and perm in PERMS and perm not in data[ctx,p],"block coverage")
        check({k:m[k] for k in src["meta"]}==src["meta"] and
              row["options"]==src["options"] and row["schema"]==src["schema"] and
              a.setting==("answer",CTX,LIMIT),"service changed")
        new,old = initial(row["prompt"]),first_record(m)
        pending = deck(new)
        check(new!=old and Counter(pending)==Counter(deck(old)) and
              row["prompt"].replace(new,old)==src["prompt"] and
              new==printed(reference.NAMES[m["reverse"]],pending),"changed text")
        loc = roles(pending)
        check([pending[i] for i in (0,*partners[ctx])]==[loc[x] for x in perm],
              "permutation not realized")
        check(a.prompt not in prior,"earlier planned text")
        data[ctx,p][perm] = row
        messages.add(a.prompt)
        requests.add(a.request)
    check(len(messages)==len(requests)==N and len(data)==256,"coverage")
    for ctx in partners:
        for p in range(2):
            verify_order(data[ctx,p])
        sample = reference.panel.CASES[ctx[0]]["examples"][0]
        x,y = ["Its actual output was "+dump(z)+".\n" for z in sample["outputs"]]
        for perm in PERMS:
            left,right = (data[ctx,p][perm]["prompt"] for p in (0,1))
            check(x!=y and left.count(x)==right.count(y)==1 and left.replace(x,y)==right,
                  "not a single display pair")
    for t in TASKS:
        cells = [(*c[1:],p,r["swap"],r["order"]) for (c,p),group in data.items() if c[0]==t
                 for r in (group["ODC"]["meta"],)]
        for idx in combinations(range(8),3):
            f = Counter(tuple(c[j] for j in idx) for c in cells)
            check(len(f)==8 and set(f.values())=={8},"factor balance")
    return dict(count=N,plan_sha256=digest(lines(items)),contexts=len(partners),groups=len(data),
                order_pairs=len(data)*9,display_pairs=N//2,distinct_prompts=len(messages),
                distinct_requests=len(requests),prior_prompt_occurrences=0,
                prompt_set_sha256=obj_hash(sorted(messages)),maximum_output_tokens=N*LIMIT,
                matched_rules=[1],partner_repetitions=sorted(Counter(partners.values()).values()))


def preflight(items):
    check(set(items)=={"t","g"},"profile keys")
    index,old = earlier()
    profiles = {p:inspect(p,items[p],index) for p in "tg"}
    check(profiles["g"]["prompt_set_sha256"]==profiles["t"]["prompt_set_sha256"]
          and len({r["request_sha256"] for plan in items.values() for r in plan})==2*N,
          "cross-profile coverage")
    cap = sum(x["maximum_output_tokens"] for x in profiles.values())
    return dict(conditional=True,attempts=2*N,maximum_output_tokens=cap,
                combined=old["assigned"]+2*N,combined_cap=old["maximum_output_tokens"]+cap,
                assigned_rosters=len(old["counts"])+len(items),previous=old,profiles=profiles,
                tasks=TASKS,schedule=schedule())


def pin_bytes(hashes, waves=WAVES):
    return prev.pin_bytes(hashes, waves)


def earlier():
    """Extend the pinned 47-plan index with the two forecast registrations."""
    index, old = prev.earlier()
    audit = regular(prev.PREFLIGHT).read_bytes()
    check(old == parse(audit)["previous"], "earlier pins")
    pins = regular(prev.PINS).read_bytes()
    check(digest(pins) == PRIOR, "prior anchor")
    hashes = old["freeze_sha256"]
    for wave in prev.WAVES:
        path = prev.ROSTERS/wave
        raw = regular(path/"freeze.json").read_bytes()
        h = parse(raw)
        check(wave not in hashes and h["wave"] == wave and
              (h["model"], h["manifest"]) == PROFILES[wave[-1]] and
              h["plan_sha256"] == parse(audit)["profiles"][wave[-1]]["plan_sha256"] and
              h["sources"]["dual_tally/design.py"] == digest(regular(prev.HERE/"design.py").read_bytes()), "prior registration")
        hashes[wave] = digest(raw)
        count = cap = 0
        for count, (r, _) in enumerate(reader.lines(path/"plan.jsonl.gz", h["plan_sha256"]), 1):
            a = reader.assignment(r, h, wave[-1], count)
            index[a.prompt].append((wave, a.request, a.arm, None))
            cap += a.setting[2]
        check((count, cap) == (h["count"], h["maximum_output_tokens"]), "prior plan size")
        old["assigned"] += count
        old["maximum_output_tokens"] += cap
    check(pins == pin_bytes(hashes, prev.WAVES), "prior registration drift")
    counts = Counter(w for hits in index.values() for w, *_ in hits)
    check(counts.keys() == hashes.keys() and len(hashes) == 49 and
          sum(counts.values()) == old["assigned"] == 46988 and
          old["maximum_output_tokens"] == 4988224, "earlier design size")
    return index, dict(old, counts=dict(counts), distinct_prompt_sha256=len(index))


def bindings():
    return {name: digest(regular(ROOT/name).read_bytes()) for name in sorted(SOURCES)}


def header(p, items):
    model, manifest = PROFILES[p]
    design = dict(name=NAME, order=obj_hash(schedule()), tasks=list(TASKS),
                  start_before=START_BEFORE, stop_utc=STOP)
    return dict(wave="cards_"+p, model=model, manifest=manifest, seed=SEED, ollama="0.35.0",
                design=design, count=len(items), maximum_output_tokens=len(items)*LIMIT,
                plan_sha256=digest(lines(items)), sources=bindings())


def registrations(both, make):
    headers = {w: header(w[-1], both[w[-1]]) for w in WAVES}
    check(len({obj_hash(h["sources"]) for h in headers.values()}) == 1, "source drift")
    if make:
        stamp = utc()
        check(reader.utc(stamp) < datetime.fromisoformat(START_BEFORE), "late freeze")
        ROSTERS.mkdir(exist_ok=False)
        for w in WAVES:
            path = ROSTERS/w
            path.mkdir()
            create(path/"plan.jsonl.gz", gzip.compress(lines(both[w[-1]]), mtime=0))
            create(path/"freeze.json", pretty(dict(headers[w], frozen_utc=stamp)))
    check(not ROSTERS.is_symlink() and ROSTERS.is_dir() and
          {p.name for p in ROSTERS.iterdir() if p.is_dir() or p.is_symlink()} == set(WAVES),
          "roster directories")
    hashes, stamps = {}, set()
    for w in WAVES:
        path = ROSTERS/w
        check(path.is_dir() and not path.is_symlink(), "indirect roster")
        raw = regular(path/"freeze.json").read_bytes()
        regular(path/"plan.jsonl.gz")
        h, plan = frozen(path)
        stamp = h["frozen_utc"]
        check(reader.utc(stamp) < datetime.fromisoformat(START_BEFORE)
              and raw == pretty(dict(headers[w], frozen_utc=stamp)) and plan == both[w[-1]],
              "registration drift")
        hashes[w] = digest(raw)
        stamps.add(stamp)
    check(len(stamps) == 1, "different freeze times")
    pins = pin_bytes(hashes)
    if make:
        create(PINS, pins)
        create(ANCHOR, anchor_bytes(pins))
    check(regular(PINS).read_bytes() == pins and regular(ANCHOR).read_bytes() == anchor_bytes(pins),
          "roster pin drift")


def verify(make=False, *, check_only=False, write_preflight=False):
    check(sum((make, check_only, write_preflight)) <= 1, "choose one operation")
    if make or write_preflight:
        check(all(not p.exists() and not p.is_symlink() for p in (ROSTERS, PINS, ANCHOR)),
              "already registered")
    both = plans()
    audit = preflight(both)
    expected = pretty(audit)
    if write_preflight or (make and not PREFLIGHT.exists()):
        create(PREFLIGHT, expected)
    check(regular(PREFLIGHT).read_bytes() == expected, "preflight drift")
    if not (check_only or write_preflight):
        registrations(both, make)
    return {k: v for k, v in audit.items() if k not in ("previous", "profiles", "projects", "schedule")}


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--preflight", action="store_true")
    mode.add_argument("--write-preflight", action="store_true")
    mode.add_argument("--freeze", action="store_true")
    args = parser.parse_args()
    print(dump(verify(args.freeze, check_only=args.preflight, write_preflight=args.write_preflight)))
