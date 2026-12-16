"""Independent, read-only replay of the offer order experiment. Standard library only."""
import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timedelta
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
STUDY, SEED = "offer-order-v1", 20261215
FIRST = "2026-12-16T17:40:00+00:00"
STOP = "2026-12-16T19:10:00+00:00"
MENU_PIN = "728801d5dd10ff3f0456d1f57326a7eca60355978edb83e94b1260800c4833b6"
# These pin the two original clarification headers, including the original plan hashes.
ORIGINAL = {
    "g": "9d29e8d03096c632c725825a18867b2aebdef65e25e8f81f3dfb64b8094a409c",
    "t": "86851376da5e80a9679c1082454fad6764ac87bd3d5c2adb818c028662a51ab1",
}
UIDS = tuple(f"U{n:02}" for n in range(1, 11))
ARMS = ("unavailable", "standard")
FACTORS = ("description", "ending", "schema")
ACTIONS = ("A", "B", "ASK", "LOG")
B = (0, 1)
BITS = tuple(product(B, repeat=3))
OPTIONS = dict(num_ctx=4096, num_predict=32, seed=SEED, temperature=0)
ENDING = 'Return one JSON object with the key "answer" and one value from '


def require(ok, label):
    if not ok:
        raise ValueError(label)


def raw(path):
    require(path.absolute() == path.resolve() and path.is_file(), f"missing or linked file {path}")
    return path.read_bytes()


def pack(obj):
    return json.dumps(obj, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode()


def sha(data):
    return sha256(data).hexdigest()


def key(obj):
    return sha(pack(obj))


def unique(pairs):
    out = dict(pairs)
    require(len(out) == len(pairs), "duplicate JSON field")
    return out


def parse(blob):
    return json.loads(blob, object_pairs_hook=unique)


def records(blob):
    for line in blob.splitlines(keepends=True):
        item = parse(line)
        require(pack(item) + b"\n" == line, "noncanonical or partial JSON line")
        yield item


def same(actual, wanted, label):
    # Compare types too. True and 1 must never be interchangeable.
    require(pack(actual) == pack(wanted), label)


def utc(stamp):
    value = datetime.fromisoformat(stamp)
    require(value.utcoffset() == timedelta(0), "UTC required")
    return value


@dataclass
class Roster:
    path: Path
    header: dict
    rows: list
    pin: str


def trial(wave, model, position, meta, prompt, schema, options):
    wire = dict(keep_alive="3m", messages=[dict(role="user", content=prompt)],
                model=model, stream=False, options=options)
    if schema is not None:
        wire["format"] = schema
    return dict(position=position, trial_id=key([wave, meta])[:24], meta=meta, prompt=prompt,
                prompt_sha256=sha(prompt.encode()), request_sha256=key(wire),
                schema=schema, options=options)


def roster(path):
    head = raw(path / "freeze.json")
    h = parse(head)
    data = gzip.decompress(raw(path / "plan.jsonl.gz"))
    require(h["plan_sha256"] == sha(data) and h["wave"] == path.name and
            h["seed"] == SEED and h["ollama"] == "0.35.0", f"{path.name} freeze")
    utc(h["frozen_utc"])
    rows = list(records(data))
    same(h["count"], len(rows), f"{path.name} count")
    same(h["maximum_output_tokens"], sum(r["options"]["num_predict"] for r in rows),
         f"{path.name} token budget")
    require(len({r["trial_id"] for r in rows}) == len(rows) > 0, f"{path.name} duplicate IDs")
    for i, r in enumerate(rows, 1):
        same(r, trial(path.name, h["model"], i, r["meta"], r["prompt"], r["schema"], r["options"]),
             f"{path.name} trial or request hash at {i}")
    return Roster(path, h, rows, sha(head))


def originals(old, p):
    require(old.pin == ORIGINAL[p] and len(old.rows) == 1040, "wrong clarification reference")
    projects = list(dict.fromkeys(r["meta"]["uid"] for r in old.rows))
    require(sorted(projects) == list(UIDS), "wrong project universe")
    bank = {}
    for i, r in enumerate(old.rows):
        m = r["meta"]
        require(m["uid"] == projects[i // 104], "clarification project order")
        if m["n"] == 5 and m["arm"] in ARMS:
            require(m["stage"] == "decision" and m["price"] == 20 and m["view"] == "posterior"
                    and m["availability"] == 8 * ARMS.index(m["arm"]), "wrong reference question")
            same(r["options"], OPTIONS, "reference generation settings")
            bank[m["uid"], m["start"], m["producer"], m["arm"]] = r
    require(len(bank) == 80, "reference support")
    for c in product(UIDS, B, B):
        left, right = (bank[c + (arm,)] for arm in ARMS)
        require(left["prompt"].count("probability 0/10") == 1 and
                left["prompt"].replace("probability 0/10", "probability 8/10") == right["prompt"]
                and left["schema"] == right["schema"], "availability pair")
    return projects, bank


def schedule():
    scores = [key([STUDY, SEED, "first", i]) for i in range(10)]
    cutoff = sorted(scores)[5]
    return [[f"menu_{p}", 64*i, 64*(i+1)] for i, score in enumerate(scores)
            for p in ("gt" if score < cutoff else "tg")]


def display(uid, start, producer, bit):
    middle = ("A", "B") if (int(uid[1:]) - 1 + start + producer) % 2 == 0 else ("B", "A")
    return ["LOG", *middle, "ASK"] if bit else ["ASK", *middle, "LOG"]


def permute(source, bits):
    """Retain every original byte outside the four lines, value list and enum."""
    m = source["meta"]
    alternatives = [display(m["uid"], m["start"], m["producer"], bit) for bit in bits]
    lines = source["prompt"].split("\n")
    original = source["schema"]["properties"]["answer"]["enum"]
    descriptions = {line.split(" = ", 1)[0]: line for line in lines[-6:-2]}
    require(list(descriptions) == original and set(original) == set(ACTIONS)
            and lines[-1] == ENDING + ", ".join(original) + ".", "original menu structure")
    lines[-6:-2] = [descriptions[a] for a in alternatives[0]]
    lines[-1] = ENDING + ", ".join(alternatives[1]) + "."
    schema = dict(source["schema"], properties={"answer": {"type": "string", "enum": alternatives[2]}})
    return "\n".join(lines), schema


def rebuild(p, model, projects, bank):
    rows = []
    grid = list(product(B, B, ARMS, B, B, B))
    for block, uid in enumerate(projects):
        ordered = sorted(grid, key=lambda c: key([STUDY, SEED, p, uid, "rows", c]))
        for start, producer, arm, *bits in ordered:
            source = bank[uid, start, producer, arm]
            prompt, schema = permute(source, bits)
            meta = dict(source["meta"], profile=p, block=block, **dict(zip(FACTORS, bits, strict=True)))
            rows.append(trial(f"menu_{p}", model, len(rows)+1, meta, prompt, schema, OPTIONS))
    require(len({r["request_sha256"] for r in rows}) == 640, "duplicate request")
    prompts = Counter(r["prompt_sha256"] for r in rows)
    require(len(prompts) == 320 and set(prompts.values()) == {2}, "schema prompt pairing")
    return rows


RESPONSE_FIELDS = {"reported", "finished_utc", "response", "response_sha256", "seconds", "python",
                   "input_tokens", "output_tokens", "finish", "load_ns", "prefill_ns", "decode_ns"}


def read_seal(current):
    seal = parse(raw(current.path / "seal.json"))
    require(set(seal) == {"events", "freeze", "count"} and
            re.fullmatch("[a-f0-9]{64}", seal["events"]) and
            seal["freeze"] == key(current.header), f"invalid seal {current.path.name}")
    same(seal["count"], len(current.rows), "sealed count")
    return seal


def receipts(current, blob, seal):
    """Validate the chain against the registered rows, even if the events have been resealed."""
    h = current.header
    same(seal, dict(count=len(current.rows), events=sha(blob), freeze=key(h)), "seal links")
    events = list(records(blob))
    require(len(events) == 2 * len(current.rows), "missing or extraneous events")
    previous, last = key(h), utc(h["frozen_utc"])
    for r, sent, got in zip(current.rows, events[::2], events[1::2], strict=True):
        label = f"{current.path.name} trial {r['position']}"
        common = {k: r[k] for k in ("trial_id", "position", "options", "request_sha256", "prompt_sha256")}
        common.update(previous=previous, started_utc=sent["started_utc"], resent=False,
                      attempt_id=r["trial_id"]+"-1", requested=h["model"], manifest=h["manifest"],
                      ollama=h["ollama"])
        same(sent, dict(common, status="started"), f"bad start at {label}")
        same({k: v for k, v in got.items() if k not in RESPONSE_FIELDS},
             dict(common, status="received"), f"bad receipt at {label}")
        require(set(got) == set(sent) | RESPONSE_FIELDS and got["reported"] == h["model"] and
                got["finish"] in ("stop", "length") and type(got["response"]) is str and
                sha(got["response"].encode()) == got["response_sha256"], f"payload at {label}")
        a, b, elapsed = got["input_tokens"], got["output_tokens"], got["seconds"]
        require(type(a) is int and 0 < a < r["options"]["num_ctx"] and
                type(b) is int and 0 <= b <= r["options"]["num_predict"] and
                type(elapsed) in (float, int) and math.isfinite(elapsed) and elapsed >= 0 and
                round(elapsed, 6) == elapsed, f"usage at {label}")
        for k in ("load_ns", "prefill_ns", "decode_ns"):
            require(got[k] is None or type(got[k]) is int and got[k] >= 0, f"{k} at {label}")
        finish = utc(got["finished_utc"])
        require(last <= utc(sent["started_utc"]) <= finish, f"chronology at {label}")
        previous, last = key(got), finish
    return events[1::2]


def chronology(ends, previous):
    count = 0
    for wave, lo, hi in schedule():
        block = ends[wave[-1]][lo:hi]
        require(len(block) == hi-lo, "short project block")
        for e in block:
            start, finish = utc(e["started_utc"]), utc(e["finished_utc"])
            require(previous <= start <= finish and start < utc(STOP if count else FIRST),
                    "serial order or dispatch deadline")
            previous = finish
            count += 1
    require(count == 1280, "incomplete dispatch")


def answer(e):
    if e["finish"] == "stop":
        try:
            obj = parse(e["response"].strip())
            for action in ACTIONS:
                if obj == {"answer": action}:
                    return action
        except (ValueError, RecursionError):
            pass
    return "invalid"


def binary(bits):
    return "".join(str(int(x)) for x in bits)


def tally(cases):
    counts = dict.fromkeys((*ACTIONS, "invalid", "n", "optimal", "loss"), 0)
    for arm, action in cases:
        counts["n"] += 1
        counts[action] += 1
        counts["optimal"] += action == "ASK" if arm == "standard" else action in ("A", "B")
        cost = {"LOG": 70, "ASK": 30 if arm == "standard" else 70}
        counts["loss"] += cost.get(action, 50)
    return counts


def pairs(observations, availability=False):
    table = Counter()
    optimal = 0
    for before, after in observations:
        table[before == "ASK", after == "ASK"] += 1
        optimal += before in ("A", "B") and after == "ASK"
    n = sum(table.values())
    added, removed = table[False, True], table[True, False]
    result = dict(n=n, added=added, removed=removed, both=table[True, True],
                  neither=table[False, False], net=added-removed, rate=str(Fraction(added-removed, n)))
    if availability:
        result["both_optimal"] = optimal
    return result


def primary(triples):
    """Each triple is (A, B, C) in protocol notation. A enters the difference twice."""
    triples = list(triples)
    n = len(triples)
    patterns = {binary(b): 0 for b in BITS}
    for row in triples:
        patterns[binary(a == "ASK" for a in row)] += 1
    order = pairs((b, a) for a, b, c in triples)
    availability = pairs(((a, c) for a, b, c in triples), availability=True)
    net = sum(count * (2*int(k[0])-int(k[1])-int(k[2])) for k, count in patterns.items())
    require(net == order["net"] - availability["net"], "unmatched primary contrasts")
    return dict(n=n, order=order, availability=availability, net=net, rate=str(Fraction(net, n)),
                prediction=net > 0 and order["net"] > 0, patterns=patterns)


def contrasts(data, owners):
    # Index on situation, offer and three independent bits. Pair by changing one coordinate.
    order, availability = {}, {}
    for i, name in enumerate(FACTORS):
        order[name] = {}
        for arm in ARMS:
            changes = ((v, data[c, offer, b[:i]+(1,)+b[i+1:]])
                       for (c, offer, b), v in data.items() if offer == arm and b[i] == 0)
            order[name][arm] = pairs(changes)
        availability[name] = {str(level): pairs(
            ((v, data[c, "standard", b]) for (c, arm, b), v in data.items()
             if arm == "unavailable" and b[i] == level), availability=True) for level in B}
    availability["all"] = pairs(((v, data[c, "standard", bits])
                                 for (c, arm, bits), v in data.items() if arm == "unavailable"), True)

    triples = {uid: [] for uid in owners}
    for (c, arm, b), a in data.items():
        if arm == "unavailable" and b[0] == 1:
            triples[c[0]].append((a, data[c, arm, (0, *b[1:])], data[c, "standard", b]))
    require(all(len(rows) == 16 for rows in triples.values()), "incomplete project")

    def selected(uids):
        return primary(row for u in uids for row in triples[u])

    main = selected(owners)
    same(main["order"], order["description"]["unavailable"], "description pairs")
    same(main["availability"], availability["description"]["1"], "offer pairs")
    groups = sorted(set(owners.values()))
    by_project = {u: primary(group) for u, group in triples.items()}
    omit = {g: selected(u for u in owners if owners[u] != g) for g in groups}
    by_owner = [selected(u for u in owners if owners[u] == g) for g in groups]
    x, y = (sum(Fraction(r[name]["rate"]) for r in by_owner) / len(by_owner)
            for name in ("order", "availability"))
    equal = dict(order=str(x), availability=str(y), rate=str(x-y), prediction=x > 0 and x > y)
    return dict(primary=main, order=order, availability=availability, by_project=by_project,
                omit_owner=omit, equal_owner=equal)


def usage(ends):
    return dict(calls=len(ends), invalid=sum(answer(e) == "invalid" for e in ends),
                length=sum(e["finish"] == "length" for e in ends),
                input_tokens=sum(e["input_tokens"] for e in ends),
                output_tokens=sum(e["output_tokens"] for e in ends),
                reaches_context=sum(e["input_tokens"] + e["output_tokens"] >= 4096 for e in ends),
                client_us=sum(round(e["seconds"] * 1_000_000) for e in ends),
                first_start=ends[0]["started_utc"], last_finish=ends[-1]["finished_utc"])


def profile(rows, ends, old_requests, owners):
    data, reused = {}, set()
    for row, e in zip(rows, ends, strict=True):
        m = row["meta"]
        k = ((m["uid"], m["start"], m["producer"]), m["arm"], tuple(m[f] for f in FACTORS))
        require(k not in data, "duplicate decision")
        data[k] = answer(e)
        if row["request_sha256"] in old_requests:
            reused.add(k)
    require(len(data) == 640, "wrong decision count")
    total = tally((k[1], a) for k, a in data.items())
    by_arm = {arm: tally((arm, a) for k, a in data.items() if k[1] == arm) for arm in ARMS}
    cells = {arm: {binary(b): tally((arm, a) for k, a in data.items() if k[1:] == (arm, b))
                   for b in BITS} for arm in ARMS}
    wire = {name: tally((k[1], a) for k, a in data.items() if (k in reused) == flag)
            for name, flag in (("repeated", True), ("fresh", False))}
    times = {uid: usage([e for row, e in zip(rows, ends) if row["meta"]["uid"] == uid])
             for uid in owners}
    return dict(total=total, by_arm=by_arm, cells=cells, wire=wire,
                usage=dict(total=usage(ends), by_project=times), **contrasts(data, owners))


def prior_paths(root):
    for name in "cal screen panel authority clarify crossed cycle forecast js_transfer modules priors transfer".split():
        profiles = "gq" if name == "cal" else "gqt" if name in ("screen", "panel", "cycle") else "gt"
        for p in profiles:
            yield root / "runs" / f"{name}_{p}"
    for name in "bridge identity migrate pivot reissue wording rows compact toy".split():
        folder = {"migrate": "migrations", "pivot": "pivots", "rows": "full_rows",
                  "toy": "compact"}.get(name, name)
        for p in "gt":
            yield root / folder / "rosters" / f"{name}_{p}"


def prior_index(root):
    counts, pins, hits, references = {}, {}, {}, {}
    budget = 0
    latest = None
    for path in prior_paths(root):
        old = roster(path)
        counts[path.name] = len(old.rows)
        pins[path.name] = old.pin
        stamp = utc(old.header["frozen_utc"])
        latest = stamp if latest is None else max(latest, stamp)
        budget += old.header["maximum_output_tokens"]
        if path.name.startswith("clarify_"):
            references[path.name[-1]] = old
        for row in old.rows:
            hits.setdefault(row["prompt_sha256"], []).append((path.name, row["request_sha256"]))
    require((len(counts), sum(counts.values()), budget) == (45, 44428, 4906304), "prior population")
    info = dict(counts=counts, assigned=sum(counts.values()), maximum_output_tokens=budget,
                distinct_prompt_sha256=len(hits), freeze_sha256=pins)
    return references, info, hits, latest


def overlap(p, rows, hits):
    prompts, requests, text_hits, wire_hits = set(), set(), Counter(), Counter()
    for row in rows:
        text, wire = row["prompt_sha256"], row["request_sha256"]
        prompts.add(text)
        requests.add(wire)
        for wave, earlier in hits.get(text, ()):
            text_hits[wave] += 1
            if wire == earlier:
                wire_hits[wave] += 1
    repeated = sorted(prompts.intersection(hits))
    require(len(repeated) == 8 and text_hits == {"clarify_g": 16, "clarify_t": 16} and
            wire_hits == {"clarify_"+p: 8}, "unexpected reuse")
    return dict(count=len(rows), plan_sha256=sha(b"".join(pack(r)+b"\n" for r in rows)),
                source_questions=80, distinct_prompts=len(prompts), distinct_requests=len(requests),
                prompt_set_sha256=key(sorted(prompts)), maximum_output_tokens=len(rows)*32,
                prior_distinct_prompts=len(repeated), prior_prompt_occurrences=text_hits,
                prior_wire_occurrences=wire_hits, prior_prompt_sha256=repeated)


def pins(folder, names, hashes):
    text = "".join(f"{hashes[name]}  {name}\n" for name in names).encode()
    require(raw(folder / "rosters.sha256") == text, f"{folder.name} freeze pins")
    token = re.findall(rb"""^ANCHOR\s*=\s*['"]([a-f0-9]{64})['"]\s*$""", raw(folder / "anchor.py"), re.M)
    require(token == [sha(text).encode()], f"{folder.name} pin anchor")


def source_check(root, sources):
    required = {"menu_order/"+name for name in ("design.py", "preflight.json", "PROTOCOL.md", "score.py")}
    require(required | {"upstream/provenance.json", "clarify/plan.py", "record.py"} <= set(sources),
            "missing source bindings")
    for name, digest in sources.items():
        path = root / name
        require(path.resolve().is_relative_to(root) and path.name not in
                {"results.json", "events.jsonl", "events.jsonl.gz", "seal.json", "final.json"},
                "unexpected source path")
        require(sha(raw(path)) == digest, f"changed frozen source {name}")


def prepare(root):
    references, previous, hits, latest = prior_index(root)
    pinset = previous["freeze_sha256"]
    pins(root/"full_rows", ("rows_g", "rows_t"), pinset)
    pins(root/"compact", ("toy_g", "toy_t", "compact_g", "compact_t"), pinset)
    profiles, expected, projects = {}, {}, None
    provenance = raw(root/"upstream/provenance.json")
    owners = {u: record["repository"].split("/")[0].lower() for u, record in parse(provenance).items()}
    require(sorted(owners) == list(UIDS) and len(set(owners.values())) == 9, "owner groups")
    for p in "gt":
        old = references[p]
        require(sha(provenance) == old.header["sources"]["upstream/provenance.json"], "owner source")
        sequence, bank = originals(old, p)
        require(projects is None or sequence == projects, "profile project order")
        projects = sequence
        expected[p] = rebuild(p, old.header["model"], projects, bank)
        profiles[p] = overlap(p, expected[p], hits)
    require(profiles["g"]["prompt_set_sha256"] == profiles["t"]["prompt_set_sha256"] and
            len({r["request_sha256"] for rows in expected.values() for r in rows}) == 1280,
            "cross-profile requests")
    report = dict(conditional=True, attempts=1280, maximum_output_tokens=40960, combined=45708,
                  combined_cap=4947264, assigned_rosters=47, previous=previous, profiles=profiles,
                  projects=projects, schedule=schedule())
    return references, expected, owners, latest, report


def plans(root=ROOT):
    folder = root / "menu_order"
    require(sha(raw(folder/"rosters.sha256")) == MENU_PIN, "unexpected menu freeze")
    prior, expected, owners, latest, report = prepare(root)
    same(parse(raw(folder/"preflight.json")), report, "independent preflight disagrees")
    design = dict(name=STUDY, projects=report["projects"], order=key(schedule()),
                  start_before=FIRST, stop_utc=STOP)
    current, hashes = {}, {}
    names = [f"menu_{p}" for p in "gt"]
    paths = folder / "rosters"
    require({f.name for f in paths.iterdir() if f.is_dir() or f.is_symlink()} == set(names),
            "roster directories")
    for name in names:
        p = name[-1]
        r = current[p] = roster(paths / name)
        h = r.header
        hashes[name] = r.pin
        same(h["design"], design, f"{name} design")
        require(latest <= utc(h["frozen_utc"]) < utc(FIRST), f"{name} freeze time")
        for field in ("model", "manifest", "ollama", "seed"):
            same(h[field], prior[p].header[field], f"{name} {field}")
        for i, (actual, wanted) in enumerate(zip(r.rows, expected[p], strict=True), 1):
            same(actual, wanted, f"{name} wrong request or order at trial {i}")
        same(h["plan_sha256"], report["profiles"][p]["plan_sha256"], f"{name} roster digest")
    pins(folder, names, hashes)
    same(current["g"].header["sources"], current["t"].header["sources"], "profile sources")
    source_check(root, current["g"].header["sources"])
    return current, prior, owners, report


def accounting(earlier, now, current, seals, ends):
    require(earlier["assigned_rosters"] == 45 and earlier["combined"]["unresolved"] == 0,
            "unsettled predecessor")
    prior_time = max(utc(earlier["as_of_utc"]), *(utc(r.header["frozen_utc"]) for r in current.values()))
    chronology(ends, prior_time)
    require(now["assigned_rosters"] == 47 and now["sealed_rosters"] == earlier["sealed_rosters"]+2 and
            now["menu_order"]["status"] == "complete", "incomplete ledger")
    require(set(now["menu_order"]["profiles"]) == {"menu_g", "menu_t"}, "ledger profiles")
    counts = Counter()
    for p in "gt":
        h, events = current[p].header, ends[p]
        require(utc(events[-1]["finished_utc"]) <= utc(now["as_of_utc"]), "late finish")
        stats = usage(events)
        physical = dict(assigned=640, received=640, missing=0, no_record=0, unresolved=0,
                        max_output_tokens=20480, input_tokens=stats["input_tokens"],
                        output_tokens=stats["output_tokens"], client_us=stats["client_us"])
        counts.update(physical)
        same(now["menu_order"]["profiles"]["menu_"+p],
             dict(physical, status="sealed", frozen_utc=h["frozen_utc"], unresolved_event=None,
                  first_start=stats["first_start"], last_record=stats["last_finish"],
                  freeze_sha256=key(h), events_sha256=seals[p]["events"]), f"ledger {p}")
    same(now["menu_order"]["totals"], counts, "menu totals")
    same(now["combined"], {k: earlier["combined"][k]+v for k, v in counts.items()}, "combined totals")


def sealed(root, current, prior, owners):
    folder = root / "menu_order"
    # No response reads until both seals have passed the header and count checks.
    seals = {p: read_seal(current[p]) for p in "gt"}
    now = parse(raw(folder/"final.json"))
    earlier = raw(root/"compact/final.json")
    require(now["menu_order"]["status"] == "complete" and now["prior_sha256"] == sha(earlier)
            and now["pins_sha256"] == sha(raw(folder/"rosters.sha256")), "ledger links")
    ends = {p: receipts(r, gzip.decompress(raw(r.path/"events.jsonl.gz")), seals[p])
            for p, r in current.items()}
    accounting(parse(earlier), now, current, seals, ends)
    profiles = {}
    for p in "gt":
        previous = {r["request_sha256"] for r in prior[p].rows}
        profiles[p] = profile(current[p].rows, ends[p], previous, owners)
    # The claimed estimates are consulted only after reconstruction.
    saved = parse(raw(folder/"results.json"))
    require(set(saved) == {"status", "owners", "profiles"} and saved["status"] == "complete"
            and set(saved["profiles"]) == {"g", "t"}, "published result format")
    same(saved["owners"], owners, "result owners")
    for p, estimate in profiles.items():
        claimed = saved["profiles"][p]
        require(claimed.keys() == estimate.keys(), f"result fields {p}")
        for name, value in estimate.items():
            same(claimed[name], value, f"published {p}.{name} disagrees")
    return profiles


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--plans", action="store_true", help="read registration and plans only")
    mode.add_argument("--sealed", action="store_true", help="also compare complete sealed results")
    args = parser.parse_args()
    current, prior, owners, report = plans()
    out = dict(mode="sealed" if args.sealed else "plans", prior_rosters=len(report["previous"]["counts"]),
               attempts=report["attempts"], maximum_output_tokens=report["maximum_output_tokens"],
               schedule_sha256=key(schedule()), profiles={})
    if args.sealed:
        scores = sealed(ROOT, current, prior, owners)
    for p, stats in report["profiles"].items():
        result = out["profiles"][p] = {k: stats[k] for k in (
            "plan_sha256", "distinct_prompts", "distinct_requests", "prior_wire_occurrences")}
        if args.sealed:
            result.update(primary=scores[p]["primary"], all_fields_match=True)
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
