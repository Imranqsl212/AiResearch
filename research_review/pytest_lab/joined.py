"""SYNTHETIC DATA only. No collection, pytest calls, model or project inputs.

Bind the saved lab runs to the exact normalized requests and check whether
a deterministic function of those bytes can match all the test verdicts.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from fractions import Fraction
import gzip
from itertools import permutations, product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent/"v2")]
try:
    import cases
    import run as lab
    import response_lab as responses
    import token_lab
    import frame
    import independent
    import ledger
    import oracles
    import protocol
    import provenance
    import strata
    import synthetic
finally:
    del sys.path[:3]

TAG = "SYNTHETIC DATA"
SOURCE = "invented meter, joined replay 1"
COMPRESSED = "83c13cbe9564c523048794b168aff66358c209308e924f477eca485fe630741f"
EXACT = "1307458c08c1c7bbc29dfed2d493d8bf28285960b4f3f8b43c1c26cd00725561"
PATTERNS = responses.METER
ROOT = "0b258a1f32160213059152906aa0dbe70c71ced7a56d85e01715639a22876878"
need = protocol.require
sha = cases.digest


def receipts():
    raw = HERE.joinpath("SYNTHETIC.json.gz").read_bytes()
    need(sha(raw) == COMPRESSED, "pinned rehearsal only")
    data = gzip.decompress(raw)
    need(sha(data) == EXACT, "changed rehearsal")
    bundle = json.loads(data, object_pairs_hook=ledger.unique)
    lab.check_receipts(bundle)
    need(bundle["domain"] == TAG and tuple(bundle["order"]) == oracles.ORDER and
         bundle["selector_sha256"] == sha(Path(oracles.__file__).read_bytes()) == cases.SELECTOR
         and bundle["dependencies_sha256"] == lab.DEPENDENCIES, "laboratory identities")
    return bundle["runs"]


def history(i, name):
    """Rebuild a fictional first-parent and issue record from the fixed sources."""
    example = cases.CASES[name]
    row = synthetic.source(i)
    files = example.files()
    old = {cases.PATH: ("100644",files["previous"])}
    if example.old:
        old[cases.TEST] = ("100644",example.old)
    new = {cases.PATH: ("100644",files["merged"]), cases.TEST: ("100644",example.test)}
    def marker(role):
        return frame.digest([TAG,SOURCE,name,role,sha(files["previous"]),sha(files["merged"]),
                             sha(example.old),sha(example.test)])
    target, head, merge = (marker(r)[:40] for r in ("target","head","merge"))
    t = synthetic.T + synthetic.H
    row.update(versions=[(synthetic.T,TAG,"An invented instrument.")],
               target=target,head=head,merge_sha=merge,parents=[target,head],merge_bases=[target],
               integrations=[(7,merge)], trees={target:old,head:new,merge:new.copy()},
               history={head:(t,t,[t],[cases.PATH,cases.TEST])},
               evidence={k:marker(k) for k in provenance.PROOFS})
    return row


def selected():
    names = dict(zip(provenance.FRAME[:len(cases.CASES)], cases.CASES, strict=True))
    inventory, census, rows = {}, {}, []
    for i,repo in enumerate(provenance.FRAME):
        pages = [[synthetic.page(repo,repo in names,j)] for j in (0,1)]
        inventory[repo] = frame.reconcile(repo,*pages)
        census[repo] = {}
        if repo in names:
            source = history(i,names[repo])
            candidate = provenance.validate(source)
            census[repo][7] = candidate.merge_sha
            proof = frame.digest([TAG,source["evidence"]])
            rows.append(frame.Disposition(repo,7,"eligible","static",proof,candidate))
    chosen,_,_ = frame.freeze(inventory,{},rows,[],integration_census=census)
    need(chosen.keys() == names.keys(), "source selection changed")
    return [(names[r],chosen[r]) for r in provenance.FRAME if r in chosen]


@dataclass(frozen=True)
class Study:
    names: dict
    locks: dict
    tests: dict
    slots: tuple
    checks: list
    flags: dict
    edges: list

    def inputs(self):
        return self.locks, self.tests, {s.uid:sha(s.body) for s in self.slots}, self.checks

    def root(self):
        return frame.digest([TAG,SOURCE,self.names,self.flags,self.edges,
                             strata.precommit(self.flags,self.edges),self.inputs(),
                             [s.uid for s in self.slots],
                             [(s.count,s.profile,sha(s.body)) for s in self.slots]])


def prepare():
    spec = responses.configuration()
    request = spec["request"]
    need((request.pop("user_messages"), request.pop("additional_messages")) == (1,0), "messages")
    names, presentations, flags, tests, codes = {}, {}, {}, {}, {}
    for name, case in selected():
        code = frame.digest([TAG,SOURCE,name])[:32]
        names[code] = name
        tests[code], messages = protocol.displays(case)
        toy = token_lab.audit(messages)
        need(toy["all_fit"] and len(messages)==8, "toy fit")
        presentations[code] = messages, toy["counts"]
        primary = tests[code]["primary"]
        need(primary == cases.CASES[name].locked(oracles) and tests[code]["secondary"] is None,
             "production of a different synthetic node")
        codes[case.repo] = code,False
        hashes = tuple(sha(x.encode()) for x in oracles.view(case.path,case.before,case.after))
        flags[code] = dict(text_proof="unedited",nonempty_body=True,default_status="unknown",
                           stratum=primary["stratum"],missing_push=False,owner="fiction-"+code,
                           definition_hashes=hashes,view_sizes=tests[code]["view_sizes"],
                           **{k:primary["signals"][k] for k in
                              ("symbol_named","call_overlap","literal_overlap")})
    edges = [(a,b,"absent") for a,b in permutations(sorted(names),2)]
    groups = strata.precommit(flags,edges)["confirmed"]
    membership = {c:g for g,members in groups.items() for c in members}
    locks = {code:(r,membership[code]) for r,(code,_) in codes.items()}
    requests, checks = frame.schedule(codes)
    slots = []
    for uid in requests:
        c,a,b = uid.split(".")
        messages, counts = presentations[c]
        body = frame.wire(dict(request,messages=[dict(role="user",content=messages[a,b])]))
        slots.append(responses.Slot(uid,body,counts[a+"."+b],request["model"],
                                    frame.digest(spec["profile_target"])))
    return Study(names,locks,tests,tuple(slots),checks,flags,edges)


def execution_rows(plan, saved):
    """Never take one fixture's verdict for another, even on identical prompts."""
    need(plan.root() == ROOT and saved.keys() == cases.CASES.keys(), "scope of saved run")
    need(sha(lab.wire(saved)) == sha(lab.wire(receipts())), "fixture evidence")
    checked = {}
    for code,name in plan.names.items():
        recorded = saved[name]
        replayed = lab.reconcile(oracles, name, recorded["runs"])
        need(lab.wire(replayed) == lab.wire(recorded["verdicts"]), "laboratory replay")
        checked[code] = replayed["outcomes"]
    rows = []
    for uid in plan.checks:
        code,kind,i = uid.split(".")
        need(kind == "primary", "unexpected secondary")
        entry = saved[plan.names[code]]["runs"][int(i)]
        rows.append(dict(uid=uid,kind="check",file=oracles.ORDER[int(i)],
                         proof=entry["proof"],status=entry["status"]))
    return rows, checked


def answers(plan, pattern):
    """The adoption pattern uses the hidden assignment deliberately as a probe."""
    need(pattern in PATTERNS and plan.root()==ROOT, "unknown synthetic condition")
    study = ledger.binding(TAG,pattern,*plan.inputs())
    source = responses.precommit(pattern,study,plan.slots)
    events, mapping = [], {}
    for i,slot in enumerate(plan.slots):
        _,a,b = slot.uid.split(".")
        letter = "A" if pattern == "meter-A" or (a=="shown") == (b[0]=="1") else "B"
        need(mapping.setdefault(slot.body,letter) == letter, "inconsistent answer at equal bytes")
        terminal = responses.envelope(slot,json.dumps(letter))
        events.extend([responses.event(slot,"intent",10*i,slot.body),
                       responses.event(slot,"send",10*i+1,slot.body),
                       responses.event(slot,"terminal",10*i+2,terminal,200)])
    events = tuple(events)
    proof = responses.receipt(source,events)
    rows,stop = responses.reconcile(source,plan.slots,events,proof)
    need(stop is None and all(r["state"]=="completed" for r in rows), "fabricated responses")
    return study,proof,rows


def completions(outcomes):
    keys = [(k,f) for k,vec in outcomes.items() for f,v in enumerate(vec) if v is None]
    need(len(keys) <= len(cases.CASES), "fixture bound")
    for values in product((0,1),repeat=len(keys)):
        state = {k:list(v) for k,v in outcomes.items()}
        for (k,i),value in zip(keys,values,strict=True):
            state[k][i] = value
        yield state


def action(slot, letter):
    """Recover the file index directly from the assigned letter."""
    need(letter in ("A","B"), "invalid probe")
    return int(letter=="B") ^ int(slot.uid.split(".")[2][0])


def floor(slots, state):
    """Minimum failures per arm when equal bytes must elicit the same letter."""
    by_body = defaultdict(list)
    for slot in slots:
        code,_,_ = slot.uid.split(".")
        by_body[slot.body].append([state[code][action(slot,x)] for x in "AB"])
    separate = sum(min(cost) for group in by_body.values() for cost in group)
    shared = sum(min(map(sum,zip(*group,strict=True))) for group in by_body.values())
    return separate, shared


def range_of(numbers):
    return min(numbers),max(numbers)


def limits(slots, outcomes):
    result = {}
    for arm in protocol.ARMS:
        subset = [s for s in slots if s.uid.split(".")[1]==arm]
        bodies = Counter(s.body for s in subset)
        pairs = [floor(subset,state) for state in completions(outcomes)]
        result[arm] = dict(positions=len(subset),distinct=len(bodies),
                           repeated=sum(n>1 for n in bodies.values()),completions=len(pairs),
                           separate=range_of([i for i,_ in pairs]),shared=range_of([j for _,j in pairs]),
                           excess=range_of([j-i for i,j in pairs]))
    return result


def punctuated_slots(plan):
    """Post-result negative control. Change one fictional issue's final byte only.

    Compute a bound on request bodies. Never feed these slots to the ledger.
    """
    name = "duplicate"
    row = history(list(cases.CASES).index(name),name)
    t,title,body = row["versions"][0]
    row["versions"] = [(t,title,body[:-1]+"!")]
    chosen, messages = protocol.displays(provenance.validate(row))
    toy = token_lab.audit(messages)
    need(toy["all_fit"], "control overflow")
    revised = []
    changes = 0
    for slot in plan.slots:
        c,arm,bits = slot.uid.split(".")
        if plan.names[c]==name:
            need(chosen == plan.tests[c], "punctuation changed the node")
            request = json.loads(slot.body)
            request["messages"][0]["content"] = messages[arm,bits]
            raw = frame.wire(request)
            changed = [(x,y) for x,y in zip(slot.body,raw,strict=True) if x!=y]
            need(changed == ([(46,33)] if arm=="shown" else []), "punctuation only")
            changes += len(changed)
            slot = replace(slot,body=raw,count=toy["counts"][arm+"."+bits])
        revised.append(slot)
    need(changes == 4, "control coverage")
    return tuple(revised)


def punctuation(plan, outcomes):
    return limits(punctuated_slots(plan),outcomes)


def replay(plan, pattern, runs, verdicts):
    study,proof,rows = answers(plan,pattern)
    need((runs,verdicts) == execution_rows(plan,receipts()), "changed execution linkage")
    rows += runs
    data,last = ledger.pack(TAG,study,pattern,rows)
    end = frame.digest([TAG,study,pattern,len(rows),last])
    master = ledger.replay(data,*plan.inputs(),domain=TAG,study=study,scenario=pattern,seal=end)
    second = independent.reconstruct(plan.locks,plan.tests,rows,bind=plan.inputs()[2])
    need(second["outcomes"] == verdicts and all(v is None for v in second["secondary"].values()),
         "independent verdicts")
    physical = {}
    for slot,row in zip(plan.slots,rows[:len(plan.slots)],strict=True):
        code,arm,layout = slot.uid.split(".")
        task = master["primary"]["tasks"][code]
        selected = action(slot,json.loads(row["content"]))
        physical[slot.uid] = selected
        need(task["outcomes"] == verdicts[code] and
             master["tasks"][code]["gain"] == second["tasks"][code] and
             task["choices"][arm][int(layout,2)] == second["choices"][slot.uid] ==
             ("previous","merged")[selected], "linked test or decision")
    gains = []
    for state in completions(verdicts):
        difference = 0
        for uid,chosen in physical.items():
            code,arm,_ = uid.split(".")
            difference += (1 if arm=="withheld" else -1)*state[code][chosen]
        gains.append(Fraction(difference,4*len(state)))
    need(range_of(gains) == master["panel"]["gain"] == second["panel"], "gain")
    slices = strata.reduce_panel(master,plan.flags,plan.edges)
    for key, group in strata.precommit(plan.flags,plan.edges).items():
        need(slices["components"][key]["members"] == group, "group assignment")
    return dict(gain=list(map(str,range_of(gains))),observed=master["observed"]["matched"],
                envelope=proof,seal=end)


def audit():
    plan = prepare()
    runs, verdicts = execution_rows(plan,receipts())
    groups = strata.precommit(plan.flags,plan.edges)
    joined = groups["confirmed_plus_definitions"]
    pairs = [[plan.names[x] for x in seq] for seq in joined.values() if len(seq)>1]
    return dict(domain=TAG,plan=plan.root(),conditions=len(plan.slots),executions=len(runs),
                tasks=len(plan.names),failures=limits(plan.slots,verdicts),
                punctuation_only=punctuation(plan,verdicts),
                verdicts={plan.names[c]:v for c,v in verdicts.items()},
                groups=len(groups["confirmed"]),groups_with_equal_views=len(joined),
                equal_view_groups=pairs, patterns={k:replay(plan,k,runs,verdicts) for k in PATTERNS})


if __name__ == "__main__":
    print(json.dumps(audit(),sort_keys=True,indent=2))
