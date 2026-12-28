"""SYNTHETIC DATA. In-memory A-KG response receipt stress test.

No client, service, real ledger import, model, filesystem output or executable
candidate. The only study inputs are the draft constants and its invented cases.
A local digest tests internal consistency, never identity, authenticity or consent.
"""
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import sys

V2 = Path(__file__).resolve().with_name("v2")
sys.path.insert(0, str(V2))
import synthetic as fixture
from ledger import binding, pack, replay, unique
from frame import digest, wire
from protocol import category, displays, require
from provenance import FRAME, validate
sys.path.pop(0)


TAG = "SYNTHETIC DATA"
SOURCE = "fabricated receipt exercise v1"
# The meter cases use the same toy event checks but their own source and
# verdict commitments. They never go through the two built-in generators.
METER = ("meter-A", "meter-adopt")
ZERO = "0"*64
# Stipulated clocks, not timestamps of activity. No time validation against today.
START = datetime(2027, 3, 8, 1, tzinfo=timezone.utc)
PIN = "618e0655d41889125ba5677ba1a706394937be65406424941cdf3dd0acf7af98"
SOURCE_PIN = "72711fc918cb3ccb2c1ec99f3d596e954b02b98439705f27c0e45dd26ada0546"


def sha(b):
    return sha256(b).hexdigest()


def timestamp(ms):
    return (START + timedelta(milliseconds=ms)).isoformat(timespec="milliseconds")


def configuration():
    data = (V2/"design.json").read_bytes()
    require(sha(data) == SOURCE_PIN, "draft source differs")
    design = json.loads(data, object_pairs_hook=unique, parse_constant=reject_number)
    require(digest(design) == PIN, "canonical attachment differs")
    return design


@dataclass(frozen=True)
class Slot:
    uid: str
    body: bytes
    count: int       # deliberately arbitrary, NOT an actual token count
    model: str
    profile: str


@dataclass(frozen=True)
class Event:
    domain: str
    uid: str
    phase: str
    ms: int
    utc: str
    request: str
    profile: str
    raw: bytes
    code: int | None


def precommit(scenario, study, slots):
    ids = [[v.uid, sha(v.body), v.count, v.model, v.profile] for v in slots]
    return scenario, study, digest([TAG, SOURCE, scenario, PIN, study, ids])


def prepare(scenario):
    """Cross-check invented request bytes against the draft's canonical mapping."""
    require(scenario in ("label", "mixed"), "fixture scope")
    n = 2 if scenario == "label" else 30
    spec = configuration()
    request = spec["request"]
    require((request.pop("user_messages"), request.pop("additional_messages")) == (1, 0)
            and request["stream"] is False and request["options"]["num_predict"] == 24
            and request["options"]["num_ctx"] == 8192, "draft constraints")
    profile = digest(spec["profile_target"])
    bundle = fixture.catalog(n, scenario)
    locks, _, bind, _ = bundle
    messages = {}
    for code, (repo, _) in locks.items():
        invented = fixture.source(FRAME.index(repo), scenario)
        require(TAG in invented["versions"][0][-1], "non-fixture")
        messages[code] = displays(validate(invented))[1]
    slots = []
    for uid, expected in bind.items():
        code, arm, layout = uid.split(".")
        message = dict(role="user", content=messages[code][arm, layout])
        body = wire(dict(request, messages=[message]))
        require(sha(body) == expected, "fixture body mismatch")
        slots.append(Slot(uid, body, 400 + len(slots), request["model"], profile))
    source = precommit(scenario, binding(TAG, scenario, *bundle), slots)
    return source, tuple(slots), bundle


def envelope(slot, content='"A"', *, limit=False):
    """Toy byte representation. This is not a full server schema."""
    return wire(dict(model=slot.model, done=True, done_reason="length" if limit else "stop",
                     message=dict(role="assistant", content=content),
                     prompt_eval_count=slot.count, eval_count=24 if limit else 3))


def reject_number(_):
    raise ValueError("nonfinite")


def interpret(slot, code, raw):
    """Only a verified terminal's inner string is passed to the decision decoder."""
    if type(code) is not int or code != 200:
        return None, "transport"
    try:
        d = json.loads(raw.decode("utf8"), object_pairs_hook=unique, parse_constant=reject_number)
    except (ValueError, RecursionError):
        return None, "malformed envelope"
    if type(d) is not dict or set(d) != {
            "model", "done", "done_reason", "message", "eval_count", "prompt_eval_count"}:
        return None, "envelope schema"
    if d["done"] is not True or d["done_reason"] not in ("stop", "length"):
        return None, "not a terminal"
    if d["model"] != slot.model:
        return None, "wrong model"
    if type(d["prompt_eval_count"]) is not int or d["prompt_eval_count"] != slot.count:
        return None, "input count"
    out = d["eval_count"]
    if type(out) is not int or not 1 <= out <= 24 or (d["done_reason"] == "length" and out != 24):
        return None, "output count"
    m = d["message"]
    if (type(m) is not dict or set(m) != {"role", "content"} or m["role"] != "assistant"
            or type(m["content"]) is not str):
        return None, "assistant schema"
    try:
        m["content"].encode("utf8")
    except UnicodeError:
        return None, "malformed envelope"
    return m["content"], "terminal"


def event(slot, phase, ms, raw=b"", code=None):
    return Event(TAG, slot.uid, phase, ms, timestamp(ms), sha(slot.body), slot.profile, raw, code)


def fixture_order():
    """The built-in mixed exercise uses insertion order in the lock map."""
    def key(i):
        c = fixture.source(i, "mixed")
        data = "/".join(map(str, (c["repo"], c["issue"], c["merge_sha"])))
        return sha(data.encode("ascii")), c["pr"]

    order = sorted(range(30), key=key)
    return tuple(fixture.fingerprint(["code", FRAME[i]])[:32] for i in order)


def fabricate(slots, scenario, *, stop=None, cause=None):
    """Only the two built-in cases. A sealed stop is explicit, never inferred."""
    require(scenario in ("label", "mixed"), "fixture scope")
    require((stop is None and cause is None) or
            (type(stop) is int and 0 <= stop < len(slots)
             and cause in ("budget", "ambiguous", "interrupted", "broken",
                           "mismatch", "invalid", "valid_limit")), "fixture branch")
    # The mixed fixture alternates by selection rank. Derive the letter from
    # the assigned physical file and the layout.
    ranks = {code: i for i, code in enumerate(fixture_order())} if scenario == "mixed" else {}
    events = []
    for i, slot in enumerate(slots):
        when = 10*i
        mode = cause if i == stop else None
        if mode == "budget":
            events.append(event(slot, mode, when))
            break
        events.append(event(slot, "intent", when, slot.body))
        if mode == "ambiguous":
            events.append(event(slot, mode, when+1))
            break
        events.append(event(slot, "send", when+1, slot.body))
        if mode == "interrupted":
            events.append(event(slot, mode, when+2))
            break
        code, arm, bits = slot.uid.split(".")
        merged = (arm == "shown") ^ (scenario == "mixed" and bool(ranks[code] % 2))
        a = scenario == "label" or merged == (bits[0] == "1")
        decision = '"A"' if a else '"B"'
        raw = envelope(slot, "A" if mode == "invalid" else decision,
                       limit=mode in ("invalid", "valid_limit"))
        if mode == "broken":
            raw = raw[:-1]
        if mode == "mismatch":
            raw = wire(dict(json.loads(raw), prompt_eval_count=slot.count-1))
        events.append(event(slot, "terminal", when+2, raw, 200))
        if mode in ("broken", "mismatch"):
            break
    return tuple(events)


def receipt(source, events):
    """Commit raw bytes, order, count and scope separately from normalized rows."""
    root = ZERO
    for i, e in enumerate(events):
        root = digest([TAG, SOURCE, source, root, i, e.domain, e.uid, e.phase, e.ms,
                       e.utc, e.request, e.profile, len(e.raw), sha(e.raw), e.code])
    return digest([TAG, SOURCE, source, len(events), root])


def reconcile(source, slots, records, seal):
    """Reconcile a complete set of fixtures or a positively recorded stop."""
    require(type(source) is tuple and len(source) == 3 and source[0] in ("label", "mixed", *METER)
            and type(slots) is tuple and source == precommit(*source[:2], slots),
            "changed synthetic plan")
    require(type(records) is tuple and all(type(e) is Event and type(e.raw) is bytes
                                          for e in records), "raw types")
    require(receipt(source, records) == seal, "broken raw receipt")
    events = iter(records)
    clock, reason = -1, None
    projected = []

    def consume(allowed):
        nonlocal clock
        e = next(events, None)
        require(e is not None and e.domain == TAG and e.uid == slot.uid and e.phase in allowed,
                "missing, foreign, repeated or displaced event")
        require(e.request == sha(slot.body) and e.profile == slot.profile, "receipt association")
        require(type(e.ms) is int and clock < e.ms < 4*3600*1000
                and e.utc == timestamp(e.ms), "clock")
        clock = e.ms
        if e.phase != "terminal":
            expected = slot.body if e.phase in ("intent", "send") else b""
            require(e.raw == expected and e.code is None, "request bytes or stop marker")
        return e

    for slot in slots:
        state, content = "unsent", None
        if reason is None:
            first = consume(("intent", "budget"))
            if first.phase == "budget":
                reason = first.phase
            elif consume(("send", "ambiguous")).phase == "ambiguous":
                require(clock-first.ms <= 60000, "uncharged timeout")
                reason, state = "ambiguous", "unknown"
            else:
                e = consume(("terminal", "interrupted"))
                require(e.ms-first.ms <= 60000, "uncharged timeout")
                if e.phase == "interrupted":
                    reason, state = e.phase, e.phase
                else:
                    content, cause = interpret(slot, e.code, e.raw)
                    if content is None:
                        reason, state = cause, "unknown"
                    else:
                        state = "completed"
        projected.append(dict(kind="answer", uid=slot.uid, request=sha(slot.body),
                              state=state, content=content))
    require(next(events, None) is None, "event after stop or schedule")
    return projected, reason


def outcome(scenario="label", *, stop=None, cause=None):
    source, slots, bundle = prepare(scenario)
    records = fabricate(slots, scenario, stop=stop, cause=cause)
    seal = receipt(source, records)
    answers, why = reconcile(source, slots, records, seal)
    rows = fixture.fixture(scenario, full_size=scenario == "mixed")
    if stop is None or cause == "valid_limit":
        require(answers == rows[:len(slots)], "draft projection disagreement")
    # Deliberately stipulated test verdicts, including after a response stop.
    # A real integrity failure could halt all dependent steps instead.
    rows[:len(slots)] = answers
    study = binding(TAG, scenario, *bundle)
    require(study == source[1], "changed normalized inputs")
    blob, last = pack(TAG, study, scenario, rows)
    end = digest([TAG, study, scenario, len(rows), last])
    # Even fully normalized records, with content rather than envelopes, must
    # match the independent pins and pass all nested structural checks.
    summary = replay(blob, *bundle, domain=TAG, study=study, scenario=scenario, seal=end)
    counts = Counter(category(a["content"], a["uid"][-2:]) if a["state"] == "completed"
                     else a["state"] for a in answers)
    return dict(domain=TAG, fixture=scenario, challenge=cause, index=stop, stop=why,
                planned=len(slots), send_records=sum(e.phase == "send" for e in records),
                charges=sum(e.phase in ("send", "ambiguous") for e in records),
                states=dict(counts), gain=list(map(str, summary["panel"]["gain"])),
                raw_root=seal, projection_root=end)


def order_check():
    """Demonstrate why comparing a panel mean is weaker than checking every UID."""
    source, slots, bundle = prepare("mixed")
    locks, _, bind, tests = bundle
    chosen = fixture_order()
    require(tuple(locks) == chosen, "insertion order changed")
    base = fixture.fixture("mixed", full_size=True)
    study = source[1]
    orders = dict(selection=chosen,
                  roster=sorted(locks, key=lambda c: FRAME.index(locks[c][0])),
                  first_message=tuple(dict.fromkeys(s.uid.split(".")[0] for s in slots)),
                  canonical_keys=tuple(json.loads(wire(locks))))
    rows = {}
    for name, codes in orders.items():
        require(len(codes) == len(set(codes)) == 30 and set(codes) == set(locks),
                "fabricated task order")
        changed = []
        for pos, (uid, _) in enumerate(bind.items()):
            item = base[pos]
            code = uid.split(".")[0]
            changed.append(dict(item, content=fixture.response(uid, "mixed", codes.index(code))))
        rest = base[len(bind):]
        require([r["uid"] for r in rest] == tests, "test membership")
        blob, last = pack(TAG, study, "mixed", changed+rest)
        seal = digest([TAG, study, "mixed", len(base), last])
        result = replay(blob, *bundle, domain=TAG, study=study, scenario="mixed", seal=seal)
        shifts = Counter(old["uid"].split(".")[0] for old, new in
                         zip(base[:len(bind)], changed, strict=True) if old != new)
        rows[name] = dict(repositories=len(shifts), replies=sum(shifts.values()),
                          gain=list(map(str, result["panel"]["gain"])), projection_root=seal)
    return dict(domain=TAG, fixture="mixed", order_comparison=rows)


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("No external data or arguments accepted")
    items = [outcome(), outcome("mixed")]
    items += [outcome(stop=15, cause=k) for k in
              ("valid_limit", "invalid", "mismatch", "broken", "interrupted", "ambiguous", "budget")]
    items.append(order_check())
    print(json.dumps(items, indent=2, sort_keys=True))
