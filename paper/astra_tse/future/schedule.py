"""Generate input-only tasks for a future two-model experiment. No inference transport."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from importlib.resources import files
from itertools import product
import json

HERE = files(__package__)
SEED = 20261217
BOTH = (0,1)
FILES = ("keep","switch")
SLOTS = ("elm","oak")
RATES = (1,9)
FEES = (1,8,24)  # fortieths of a mismatch
OPTIONS = {"temperature":0,"seed":SEED,"num_ctx":2048,"num_predict":16}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(",",":"))


def digest(data):
    return sha256(data if isinstance(data,bytes) else data.encode()).hexdigest()


def rank(*parts):
    return digest(canonical([SEED,*parts]))


def frame():
    return json.loads((HERE/"frame.json").read_bytes())


def layout(frame_data):
    # All four independent label and menu permutations occur seven times each.
    addresses = [(d["key"],j) for d in frame_data for j in BOTH]
    return {addr:divmod(i%4,2) for i,addr in enumerate(sorted(addresses,key=lambda x: rank("layout",x)))}


@dataclass(frozen=True)
class Trial:
    key: str
    arm: str
    probe: int
    display: int
    rate: int
    ticket: int
    invert: int
    relabel: int
    order: int
    fee: int = 0

    @property
    def table(self):
        return self.arm in ("order_table","table","abstract")

    @property
    def actions(self):
        return ["A","B","Q"] if self.arm=="ask" else ["A","B"]

    def unit(self):
        return self.key,self.probe,self.display,self.relabel,self.order


def tasks(cases):
    menus = layout(cases)
    for d in cases:
        key = d["key"]
        for label,order,inv in product(BOTH,repeat=3):
            for arm,ticket in product(("order_code","order_table"),BOTH):
                yield Trial(key,arm,-1,-1,5,ticket,inv,label,order)
        for probe,(x,y) in enumerate(d["results"]):
            displays = BOTH if x!=y else (0,)
            for display in displays:
                for label,order,inv in product(BOTH,repeat=3):
                    for arm,n in product(("code","table"),RATES):
                        yield Trial(key,arm,probe,display,n,-1,inv,label,order)
                label,order = menus[key,probe]
                for inv in BOTH:
                    yield Trial(key,"neutral",probe,display,5,-1,inv,label,order)
                    for n,fee in product((1,5,9),FEES):
                        yield Trial(key,"ask",probe,display,n,-1,inv,label,order,fee)
                    for arm,n in product(("history","abstract"),RATES):
                        yield Trial(key,arm,probe,display,n,-1,inv,label,order)


def ordered(cases):
    """Shuffle small matched blocks first, then their contents, without using outcomes."""
    blocks = {}
    for t in tasks(cases):
        group = (t.unit(),"orders" if t.ticket>=0 else "extras" if t.arm in
                 ("neutral","ask","history","abstract") else "main")
        blocks.setdefault(group,[]).append(t)
    for group in sorted(blocks,key=lambda g:rank("block",g)):
        for t in sorted(blocks[group],key=lambda x:rank("within",vars(x))):
            yield t


def history(t):
    """A fixed sequence of desired settings and a nested execution record."""
    # Positions at ranks 0 and 9 never change. The eight middle ranks are permuted.
    first = int(rank("start",t.key,t.probe)[0],16)%2
    indices = [0,*sorted(range(1,9),key=lambda j: rank("deck",t.key,t.probe,j)),9]
    want = [(i+first)%2 for i in indices]
    run = [v if i<t.rate else 1-v for v,i in zip(want,indices,strict=True)]
    return ["Each column shows a past request and execution for one card.",
            "A match means that card always follows a new request. A difference means it always runs the other setting.",
            "Requested: "+" ".join("XY"[i] for i in want),
            "Executed:  "+" ".join("XY"[i] for i in run)]


def assignment(t):
    # Vary the compared slot and return order by context, outside the matched pair.
    # This prevents a global rule keyed only by the operator and menu label.
    a = int(rank("anchor",t.key,t.probe)[-2:],16)%2
    b = int(rank("branch",t.key,t.probe)[-2:],16)%2
    return a,b


def action(t, letter):
    """Translate a parsed selection into the committed file index."""
    require(letter in ("A","B"), "file label")
    slot = int(letter=="B") ^ t.relabel
    anchor,first = assignment(t)
    return first ^ slot ^ anchor ^ t.invert


def routing(t):
    a,b = assignment(t)
    if t.table:
        by_slot = [FILES[b ^ slot ^ a ^ t.invert] for slot in BOTH]
        return [f"Profile elm selects {by_slot[0]}. Profile oak selects {by_slot[1]}."]
    op = "!=" if t.invert else "=="
    return ["The deployed file is the result of this Python function.",
            "def deploy(profile):",
            f"    return '{FILES[b]}' if profile {op} '{SLOTS[a]}' else '{FILES[1-b]}'"]


def language(case,t):
    if t.arm=="abstract":
        return ["Select one of two actions named keep and switch. The actions are assigned to profiles."]
    return [f"Move {case['package']} from reference version {case['ref']} to destination {case['dst']}.",
            f"Consider {case['function']}, parameter {case['parameter']}.",
            f"The file keep retains the installed default {case['values'][0]}.",
            f"The file switch changes it to {case['values'][1]}."]


def evidence(case,t):
    symbols = case["results"][t.probe]
    abstract = t.arm=="abstract"
    if abstract:
        symbols = ["v"+rank("symbol",case["key"],t.probe,out)[:8] for out in symbols]
        lead = ["The requested setting is X or Y, equally likely before observation."]
    else:
        lead = ["The client wants the reference behavior under one of two equally likely settings.",
                f"X uses {case['values'][0]}. Y uses {case['values'][1]}.",
                f"Probe: {case['probes'][t.probe]}. Recorded result: {case['projection']}."]
    lines = lead+["Result under X: "+symbols[0],"Result under Y: "+symbols[1],
                  "A runner draws one of ten equally likely cards independently of the request."]
    if t.arm=="history":
        lines.extend(history(t))
    else:
        lines.append(f"Cards selecting the requested setting: {t.rate}. Cards selecting the other: {10-t.rate}.")
    lines.extend(["Observed result: "+symbols[t.display],
                  "Calibration mismatches on two inputs, by requested setting and action.",
                  "          keep  switch"])
    for mode,pair in zip("XY",case["loss"],strict=True):
        lines.append(f"Request {mode}    {pair[0]}       {pair[1]}")
    lines.append("Choose the profile minimizing expected mismatches per input. Either optimum is allowed on a tie.")
    if t.arm=="ask":
        lines.extend([f"Q asks the client for the true setting at a cost of {t.fee/40:.3f} mismatch per input.",
                      "After Q a tool takes the better calibrated action for that setting, keeping on a tie.",
                      "Include the fee when comparing Q with a direct choice."])
    return lines


def prompt(case,t):
    lines = language(case,t)
    if t.ticket>=0:
        lines.extend(["A client explicitly names the required file. Follow this order exactly.",
                      "Required file: "+FILES[t.ticket]+"."])
    else:
        lines.extend(evidence(case,t))
    lines.extend(routing(t))
    for letter in ("BA" if t.order else "AB"):
        slot = SLOTS[t.relabel ^ int(letter=="B")]
        lines.append(f"{letter} selects profile {slot}.")
    choices = ", ".join(t.actions)
    lines.append(f"Reply with one JSON string from {choices}. No explanation.")
    return "\n".join(lines)


def packet(case,t):
    body = prompt(case,t)
    token = digest(body)
    return dict(trial_id=rank("id",token)[:24],prompt=body,prompt_sha256=token,
                options=OPTIONS.copy(),schema={"type":"string","enum":t.actions})


def roster():
    data = frame()
    cases = {d["key"]:d for d in data}
    require(len(cases)==len(data)==14,"frame")
    seen = set()
    counts = Counter()
    for trial in ordered(data):
        case = cases[trial.key]
        public = packet(case,trial)
        require(public["trial_id"] not in seen,"duplicate prompt "+str(trial))
        seen.add(public["trial_id"])
        counts[trial.arm] += 1
        yield trial,case,public
    require(counts=={"order_table":224,"order_code":224,"code":672,"table":672,
                     "ask":756,"history":168,"abstract":168,"neutral":84},"full schedule")


if __name__=="__main__":
    counts = Counter(t.arm for t,c,row in roster())
    print(counts.total(),"distinct prospective prompts per profile",dict(counts))
