"""Read-only audit of dual tallies and the original forecast experiment."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
import gzip
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
# Hash the original header bytes, which bind the models, manifests, cases and plans.
FORECAST = {
    "t": "f0446d1bcbef3e5e43379cd0698766a162a780479d57d030f4e806875e47352a",
    "g": "e9589b79098d8ddeb70dae1775c9c4274d41d755211aa89e374bbc680941f552",
}
DUAL_PIN = "3f73318619b2c04891ab82445376a8658a8a45286d06b27512b6e861661610f0"
UIDS = tuple(f"U{i:02}" for i in range(1, 11))
OLD_RATES = (1, 4, 5, 6, 9)
RATES = (1, 4, 6, 9)
STATS = ("agreements", "mismatches")
SLOTS = tuple(product("AB", STATS))
VIEWS = ("raw", "count")
VALUES = [str(i) for i in range(11)]
SCHEMA = dict(type="object", properties={"answer": dict(type="string", enum=VALUES)},
              required=["answer"], additionalProperties=False)
OPTIONS = dict(num_ctx=4096, num_predict=32, temperature=0, seed=20261215)
DEFINITIONS = ("Agreements count cards that run the requested mode. "
               "Mismatches count cards that run the opposite mode.")
QUESTION = "Estimate the probability that today's client requires mode A."
FIRST = "2026-12-16T18:15:00+00:00"
STOP = "2026-12-16T19:45:00+00:00"


def require(ok, why):
    if not ok:
        raise ValueError(why)


def read(path):
    require(path.absolute() == path.resolve() and path.is_file(), f"missing or linked file {path}")
    return path.read_bytes()


def sha(data):
    return sha256(data).hexdigest()


def pack(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode()


def digest(obj):
    return sha(pack(obj))


def same(actual, expected, label):
    # Distinguish integers, booleans and floats even when Python compares them equal.
    require(pack(actual) == pack(expected), label)


def unique(items):
    obj = dict(items)
    require(len(obj) == len(items), "duplicate JSON key")
    return obj


def parse(data):
    return json.loads(data, object_pairs_hook=unique)


def records(data):
    for line in data.splitlines(keepends=True):
        obj = parse(line)
        require(pack(obj) + b"\n" == line, "partial or noncanonical record")
        yield obj


def utc(stamp):
    value = datetime.fromisoformat(stamp)
    require(value.utcoffset() == timedelta(0), "non-UTC time")
    return value


@dataclass
class Roster:
    path: Path
    header: dict
    rows: list
    pin: str


def roster(path, count):
    blob = read(path / "freeze.json")
    header = parse(blob)
    data = gzip.decompress(read(path / "plan.jsonl.gz"))
    same({k: header[k] for k in ("wave", "count", "seed", "maximum_output_tokens", "plan_sha256")},
         dict(wave=path.name, count=count, seed=OPTIONS["seed"], maximum_output_tokens=32*count,
              plan_sha256=sha(data)), f"{path.name} freeze")
    utc(header["frozen_utc"])
    rows = list(records(data))
    for i, row in enumerate(rows, 1):
        prompt, meta = row["prompt"], row["meta"]
        wire = dict(model=header["model"], messages=[dict(role="user", content=prompt)],
                    options=OPTIONS, format=SCHEMA, stream=False, keep_alive="3m")
        same(row, dict(position=i, meta=meta, trial_id=digest([path.name, meta])[:24],
                       prompt=prompt, prompt_sha256=sha(prompt.encode()), options=OPTIONS,
                       schema=SCHEMA, request_sha256=digest(wire)), f"{path.name} trial {i}")
    require(len(rows) == count and all(len({r[field] for r in rows}) == count for field in
            ("trial_id", "prompt_sha256", "request_sha256")), f"{path.name} incomplete or duplicate")
    return Roster(path, header, rows, sha(blob))


def identify(row, case):
    """Match each frozen text to its source contracts, file, example output and active cards."""
    text, meta = row["prompt"], row["meta"]
    modes = {line: label for label, line in re.findall(r"^Mode ([AB]): (.+)$", text, re.M)}
    labels = "".join(modes[line] for line in case["contracts"])
    require(labels in ("AB", "BA"), "contract labels")
    installed, = re.findall(r"^The installed mode is ([AB])\.", text, re.M)
    start = labels.index(installed)
    require("\n" + case["files"][start].rstrip() + "\nBefore the run " in text, "installed code")
    (runner, output), = re.findall(r"^Today (Iris|Opal) ran a mode\. Its true output \(JSON\) was (.+)\.$",
                                  text, re.M)
    outputs = [pack(value).decode() for value in case["examples"][0]["outputs"]]
    producer = outputs.index(output)
    request, executed = [line.split() for line in re.findall(
        rf"^{runner} (?:requested|executed): +([AB ]+)$", text, re.M)]
    require(len(request) == len(executed) == 10, "card history")
    n = sum(a == b for a, b in zip(request, executed, strict=True))
    tally, = re.findall(rf"^{runner} matches out of 10: ([?0-9]+)$", text, re.M)
    require(tally in ("?", str(n)) and text.splitlines()[-1].startswith(QUESTION), "forecast tally")
    view = "raw" if tally == "?" else "count"
    same(meta, dict(uid=case["id"], start=start, producer=producer, labels=labels, n=n, view=view),
         "forecast metadata")
    return (case["id"], start, producer, n), view, runner


def originals(root):
    data = read(root / "upstream/cases.json")
    cases = {c["id"]: c for c in parse(data)}
    require(sorted(cases) == list(UIDS) and all(c["language"] == "Python" for c in cases.values()),
            "original cases")
    old, banks = {}, {}
    for p, pin in FORECAST.items():
        r = old[p] = roster(root / "runs" / f"forecast_{p}", 400)
        require(r.pin == pin and r.header["sources"]["upstream/cases.json"] == sha(data),
                f"forecast_{p} reference digest")
        index = {}
        for row in r.rows:
            key, view, runner = identify(row, cases[row["meta"]["uid"]])
            require((key, view) not in index, "duplicate reference")
            index[key, view] = row, runner
        bank = banks[p] = {}
        for key in product(UIDS, range(2), range(2), OLD_RATES):
            require(all((key, view) in index for view in VIEWS), "incomplete reference")
            (raw, name), (count, _) = (index[key, view] for view in VIEWS)
            marker = f"\n{name} matches out of 10: ?\n"
            require(raw["prompt"].count(marker) == 1 and raw["prompt"].replace(
                marker, marker.replace("?", str(key[-1]))) == count["prompt"], "Raw / Count pair")
            bank[key] = raw["prompt"], marker, raw["meta"]["labels"]
    require(banks["t"] == banks["g"], "forecast profiles disagree")
    return old, banks


def expected(key, source, target, stat):
    uid, start, producer, n = key
    text, marker, labels = source
    runner = marker.split()[0]
    digit = n if stat == "agreements" else 10-n
    lines = (f"\nThe mode executed today was {labels[producer]}.\n{DEFINITIONS}\n"
             f"{runner} {stat} out of 10: {digit}\n")
    head, question = text.replace(marker, lines).rsplit("\n", 1)
    changed = question.replace(QUESTION, QUESTION[:-2] + target + ".", 1)
    return dict(uid=uid, start=start, producer=producer, labels=labels, n=n,
                target=target, stat=stat), head + "\n" + changed


def check_blocks(rows, bank):
    order = [row["meta"]["uid"] for row in rows[::64]]
    require(sorted(order) == list(UIDS) and len(rows) == 640, "project order")
    for i, uid in enumerate(order):
        wanted = {}
        for key in product((uid,), range(2), range(2), RATES):
            for target, stat in SLOTS:
                meta, prompt = expected(key, bank[key], target, stat)
                wanted[pack(meta)] = prompt
        for row in rows[i*64:(i+1)*64]:
            key = pack(row["meta"])
            require(key in wanted, f"{uid} duplicate, misplaced or unexpected assignment")
            require(row["prompt"] == wanted.pop(key), f"{uid} changed prompt at {row['position']}")
        require(not wanted, f"{uid} missing cells")
    return order


def check_sources(root, sources):
    needed = {"dual_tally/PROTOCOL.md", "dual_tally/design.py", "dual_tally/score.py",
              "record.py", "forecast/study.py", "upstream/cases.json"}
    require(needed <= sources.keys(), "missing source bindings")
    allowed = {"trees/tree_index.json", "upstream/cases.json", "upstream/provenance.json",
               "upstream/verification.json", "dual_tally/preflight.json"}
    for name, pin in sources.items():
        path = root / name
        require(path.resolve().is_relative_to(root) and
                (path.suffix in {".py", ".md"} or path.name == "rosters.sha256" or name in allowed),
                f"unexpected source {name}")
        require(sha(read(path)) == pin, f"source drift {name}")


def plans(root=ROOT):
    old, banks = originals(root)
    folder = root / "dual_tally"
    pins = read(folder / "rosters.sha256")
    anchor = re.findall(rb"""^ANCHOR\s*=\s*['"]([0-9a-f]{64})['"]\s*$""",
                        read(folder / "anchor.py"), re.M)
    require(anchor == [sha(pins).encode()] and sha(pins) == DUAL_PIN, "dual roster anchor")
    current, orders, lines = {}, {}, []
    for p in FORECAST:
        r = current[p] = roster(folder / "rosters" / f"dual_{p}", 640)
        lines.append(f"{r.pin}  dual_{p}\n".encode())
        for k in ("model", "manifest", "ollama", "seed"):
            same(r.header[k], old[p].header[k], f"dual_{p} {k}")
        require(utc(old[p].header["frozen_utc"]) <= utc(r.header["frozen_utc"]) < utc(FIRST),
                "freeze chronology")
        orders[p] = check_blocks(r.rows, banks[p])
        design = r.header["design"]
        require(re.fullmatch("[0-9a-f]{64}", design["order"]), "dispatch digest")
        same(design, dict(name="dual-tally-v1", order=design["order"], projects=orders[p],
                          start_before=FIRST, stop_utc=STOP), "registration design")
    require(sorted(pins.splitlines(keepends=True)) == sorted(lines), "dual roster pins")
    requests = {r["request_sha256"] for wave in current.values() for r in wave.rows}
    require(orders["g"] == orders["t"] and len(requests) == 1280, "cross-profile balance")
    for k in ("sources", "frozen_utc", "design"):
        same(current["t"].header[k], current["g"].header[k], f"different {k}")
    check_sources(root, current["t"].header["sources"])
    return current


RECEIPT = {"reported", "finish", "finished_utc", "input_tokens", "output_tokens", "seconds",
           "python", "load_ns", "prefill_ns", "decode_ns", "response", "response_sha256"}


def start(header, row, stamp, previous):
    return dict(trial_id=row["trial_id"], attempt_id=row["trial_id"]+"-1", previous=previous,
                requested=header["model"], manifest=header["manifest"], ollama=header["ollama"],
                request_sha256=row["request_sha256"], prompt_sha256=row["prompt_sha256"],
                options=OPTIONS, position=row["position"], started_utc=stamp,
                status="started", resent=False)


def from_pairs(wave, supplied):
    """Recover the unique canonical event stream for caller-supplied finished() pairs."""
    header, pairs = supplied
    same(header, wave.header, "wrong supplied header")
    events = []
    previous = digest(header)
    for expected_row, (row, end) in zip(wave.rows, pairs, strict=True):
        same(row, expected_row, "wrong supplied assignment")
        events.extend((start(header, row, end["started_utc"], previous), end))
        previous = digest(end)
    return b"".join(pack(event) + b"\n" for event in events)


def receipts(wave, data):
    events = list(records(data))
    require(len(events) == 2 * len(wave.rows), "incomplete event stream")
    header = wave.header
    previous, last = digest(header), utc(header["frozen_utc"])
    for row, sent, end in zip(wave.rows, events[::2], events[1::2], strict=True):
        label = f"{wave.path.name} trial {row['position']}"
        same(sent, start(header, row, sent["started_utc"], previous), f"start at {label}")
        require(set(end) == set(sent) | RECEIPT, f"receipt fields at {label}")
        same({k: end[k] for k in sent}, dict(sent, status="received"), f"receipt at {label}")
        require(end["reported"] == header["model"] and end["finish"] in ("stop", "length")
                and type(end["response"]) is str and sha(end["response"].encode()) ==
                end["response_sha256"], f"payload at {label}")
        a, b, duration = end["input_tokens"], end["output_tokens"], end["seconds"]
        require(type(a) is int and 0 < a < OPTIONS["num_ctx"] and type(b) is int
                and 0 <= b <= OPTIONS["num_predict"] and type(duration) in (int, float)
                and math.isfinite(duration) and duration >= 0, f"usage at {label}")
        for k in ("load_ns", "prefill_ns", "decode_ns"):
            require(end[k] is None or type(end[k]) is int and end[k] >= 0, f"{k} at {label}")
        finish = utc(end["finished_utc"])
        require(last <= utc(sent["started_utc"]) <= finish, f"chronology at {label}")
        previous, last = digest(end), finish
    return events[1::2]


def closed(rosters, supplied=None):
    """Check *both* seals against the registrations before touching either response stream."""
    require(set(rosters) == set(FORECAST), "both profiles required")
    seals = {}
    for p, r in rosters.items():
        seal = seals[p] = parse(read(r.path / "seal.json"))
        require(set(seal) == {"events", "count", "freeze"} and seal["freeze"] == digest(r.header)
                and re.fullmatch("[0-9a-f]{64}", seal["events"]), f"bad seal {r.path.name}")
        same(seal["count"], len(r.rows), "sealed count")
    if supplied is not None:
        require(set(supplied) == {r.path.name for r in rosters.values()}, "wrong supplied waves")
    ends = {}
    for p, r in rosters.items():
        data = (gzip.decompress(read(r.path / "events.jsonl.gz")) if supplied is None else
                from_pairs(r, supplied[r.path.name]))
        require(sha(data) == seals[p]["events"], f"events digest {r.path.name}")
        ends[p] = receipts(r, data)
    return ends


def dispatch(rosters, ends):
    last = max(utc(r.header["frozen_utc"]) for r in rosters.values())
    first = Counter()
    actual = []
    for i in range(0, 640, 64):
        order = sorted(ends, key=lambda p: utc(ends[p][i]["started_utc"]))
        first[order[0]] += 1
        for p in order:
            require(last <= utc(ends[p][i]["started_utc"]), "overlapping or interleaved blocks")
            require(utc(ends[p][i]["started_utc"]) < utc(STOP if actual else FIRST) and
                    utc(ends[p][i+63]["started_utc"]) < utc(STOP), "dispatch deadline")
            actual.append([rosters[p].path.name, i, i+64])
            last = utc(ends[p][i+63]["finished_utc"])
    require(first == {"g": 5, "t": 5}, "unbalanced first profile")
    require(digest(actual) == rosters["t"].header["design"]["order"], "wrong dispatch order")


def answer(end):
    if end["finish"] == "stop":
        try:
            obj = parse(end["response"].strip())
            if type(obj) is dict and obj.keys() == {"answer"} and obj["answer"] in VALUES:
                return int(obj["answer"])
        except (ValueError, RecursionError):
            pass
    return None


def probability(observed, n, target="A"):
    """Count the cards on which the queried request produces today's observed mode."""
    opposite = "B" if target == "A" else "A"
    deck = target * n + opposite * (10-n)
    return deck.count(observed)


def brier100(p, f):
    # Average over the ten possible cards, scoring each binary outcome in hundredths.
    total = p * (10-f)**2 + (10-p) * f**2
    require(total % 10 == 0, "nonintegral Brier sum")
    return total // 10


def summarize(entries):
    counts = dict.fromkeys(("quartets", "printed", "correct", "constant", "both_sums",
                            "both_stable", "valid", "exact", "copied", "Brier100",
                            "aligned_exact", "opposed_exact"), 0)
    for quartet in entries:
        require(quartet.keys() == set(SLOTS), "incomplete quartet")
        counts["quartets"] += 1
        forecasts = {}
        exact = copied = 0
        for slot, (p, digit, f) in quartet.items():
            if f is None:
                continue
            forecasts[slot] = f
            counts["valid"] += 1
            counts["Brier100"] += brier100(p, f)
            copied += f == digit
            if f == p:
                exact += 1
                counts["aligned_exact" if p == digit else "opposed_exact"] += 1
        counts["exact"] += exact
        counts["copied"] += copied
        if len(forecasts) == 4:
            counts["correct"] += exact == 4
            counts["printed"] += copied == 4
            counts["constant"] += len(set(forecasts.values())) == 1
            counts["both_sums"] += all(forecasts["A", s] + forecasts["B", s] == 10 for s in STATS)
            counts["both_stable"] += all(forecasts[a, STATS[0]] == forecasts[a, STATS[1]] for a in "AB")
    return counts


def profile(rows, ends):
    groups = defaultdict(dict)
    for row, end in zip(rows, ends, strict=True):
        m = row["meta"]
        # Use the question and tally that were actually shown. The plan check has
        # already matched every byte against the reference and the assignment.
        _, executed, _, tally, _, _, question = row["prompt"].rsplit("\n", 6)
        producer = executed[-2]
        slots = groups[m["uid"], m["start"], producer, m["n"]]
        target = question.partition(" requires mode ")[2][0]
        slot = target, tally.split()[1]
        require(slot not in slots, "duplicate quartet slot")
        digit = int(tally.split()[-1])
        slots[slot] = probability(producer, m["n"], target), digit, answer(end)
    return dict(all=summarize(groups.values()),
                projects={uid: summarize(q for k, q in groups.items() if k[0] == uid) for uid in UIDS},
                producers={a: summarize(q for k, q in groups.items() if k[2] == a) for a in "AB"},
                rates={str(n): summarize(q for k, q in groups.items() if k[-1] == n) for n in RATES})


def compare(actual, claimed, name):
    if "quartets" in actual:
        for field, number in actual.items():
            require(field in claimed, f"missing {name}.{field}")
            same(claimed[field], number, f"disagreement at {name}.{field}")
    elif "all" in actual:
        require({"all", "projects", "rates"} <= claimed.keys(), f"missing groups in {name}")
        for key in actual.keys() & claimed.keys():
            compare(actual[key], claimed[key], f"{name}.{key}")
        if "majority" in claimed:
            same(claimed["majority"], 2*actual["all"]["printed"] > actual["all"]["quartets"],
                 f"wrong majority in {name}")
    else:
        require(set(actual) == set(claimed), f"wrong groups in {name}")
        for key in actual:
            compare(actual[key], claimed[key], f"{name}.{key}")


def sealed(root=ROOT):
    rosters = plans(root)
    ends = closed(rosters)
    dispatch(rosters, ends)
    scores = {p: profile(r.rows, ends[p]) for p, r in rosters.items()}
    compare(scores, parse(read(root / "dual_tally/results.json")), "results")
    return scores


def forecast_view(items, view):
    """Raw and Count use target A. Only Count exposes the active tally."""
    def tally(producer=None, rates=OLD_RATES):
        rows = [(n, p, f) for label, n, p, f in items
                if (producer is None or label == producer) and n in rates]
        valid = [(n, p, f) for n, p, f in rows if f is not None]
        return dict(n=len(rows), valid=len(valid), exact=sum(f == p for _, p, f in valid),
                    copied=sum(f == n for n, _, f in valid) if view == "count" else None,
                    rate_hits=sum(f == n for n, _, f in valid),
                    reinterpreted100=sum(brier100(n, f) for n, _, f in valid),
                    Brier100=sum(brier100(p, f) for _, p, f in valid))

    def rates(producer=None):
        return {str(n): tally(producer, (n,)) for n in OLD_RATES}

    return dict(all=tally(), eligible=tally(rates=RATES), producers={a: tally(a) for a in "AB"},
                rates=rates(), by_producer_rate={a: rates(a) for a in "AB"})


def retrospective(sealed=None, root=ROOT):
    """Accept both forecast_* finished() results, or read the two sealed forecast archives."""
    old, _ = originals(root)
    ends = closed(old, sealed)
    scores = {}
    for p, r in old.items():
        groups = defaultdict(list)
        for row, end in zip(r.rows, ends[p], strict=True):
            m = row["meta"]
            label = m["labels"][m["producer"]]
            groups[m["view"]].append((label, m["n"], probability(label, m["n"]), answer(end)))
        scores[p] = {view: forecast_view(groups[view], view) for view in VIEWS}
    return scores


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plans", action="store_true", help="only registrations, cases and plans")
    modes.add_argument("--sealed", action="store_true", help="compare both complete dual archives")
    modes.add_argument("--retrospective", action="store_true", help="audit original forecast archives only")
    args = parser.parse_args()
    if args.plans:
        out = {p: dict(count=len(r.rows), plan_sha256=r.header["plan_sha256"],
                       projects=[row["meta"]["uid"] for row in r.rows[::64]]) for p, r in plans().items()}
    elif args.retrospective:
        out = retrospective()
    else:
        out = sealed()
    print(json.dumps(out, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
