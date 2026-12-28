"""Two separate, already observed archives. Never import either program or execute a reply."""
from collections import Counter, defaultdict
import gzip
import io
from itertools import product
import re
from zipfile import ZipFile

from records import decode, members, pin, require, sha, wire

BITS = (0, 1)


def response(raw, finish):
    try:
        s = decode(raw)
    except (ValueError, RecursionError):
        return "X"
    return s if finish == "stop" and s in ("A", "B") else "X"


def headline(src):
    archived = src.obj("Inputs/headline.json")
    result = {}
    with ZipFile(io.BytesIO(src.raw("Inputs/headline.zip"))) as f:
        members(f, "SHA256SUMS")
        cases = {v["id"]: v for v in decode(f.read("evidence/release_expansion/cases.json"))}
        require(list(cases) == [f"R{i:03}" for i in range(1, 62)] and
                cases["R061"]["project"] == "xgboost", "historical candidate pool")
        # The frozen prompt plan took the first 60 sorted projects.
        sites = tuple(cases)[:60]
        for run, profile in (("t", "Qwen3"), ("m", "Ministral")):
            prefix = f"evidence/binding/runs/pickrelease_{run}/"
            seal = decode(f.read(prefix+"seal.json"))
            frozen = wire(decode(f.read(prefix+"freeze.json")))
            pin(frozen, seal["freeze"], "historical freeze")
            meta = decode(frozen)
            plan = gzip.decompress(f.read(prefix+"plan.jsonl.gz"))
            events = gzip.decompress(f.read(prefix+"events.jsonl.gz"))
            pin(plan, meta["plan_sha256"], "historical plan")
            pin(events, seal["events"], "historical events")
            records = events.splitlines()
            require(seal["count"] == meta["count"] == len(plan.splitlines()) == 600
                    and len(records) == 1200, "historic coverage")
            prev, ids, decisions = sha(frozen), set(), {}
            for idx, trial in enumerate(map(decode, plan.splitlines()), 1):
                first, last = records[2*idx-2:2*idx]
                start, end = decode(first), decode(last)
                require(start["status"] == "started" and end["status"] == "received"
                        and not start["resent"] and not end["resent"]
                        and start["attempt_id"] == end["attempt_id"]
                        and start["previous"] == end["previous"] == prev, "historical chain")
                for k in ("trial_id", "position", "prompt_sha256", "request_sha256", "options"):
                    require(start[k] == end[k] == trial[k], "historical " + k)
                require(trial["position"] == idx and trial["trial_id"] not in ids
                        and end["reported"] == meta["model"] and end["manifest"] == meta["manifest"],
                        "historical identity")
                ids.add(trial["trial_id"])
                pin(trial["prompt"].encode(), end["prompt_sha256"], "historical prompt")
                pin(end["response"].encode(), end["response_sha256"], "historical response")
                prev = sha(last)
                q = trial["meta"]
                pid = q["case"]
                a = q["arm"]
                flip = q["flip"]
                require(pid in sites and q["project"] == cases[pid]["project"] and
                        (pid, a, flip) not in decisions, "historical case")
                reply = response(end["response"], end["finish"])
                require(reply != "X", "historical reply")
                text = trial["prompt"]
                ticket = text.splitlines()[-1].removeprefix("Ticket: ")
                if a in ("keep", "change"):
                    require(ticket == "AB"[q["start"] ^ flip ^ int(a == "change")], "ticket mapping")
                    correct = reply == ticket
                else:
                    cards = re.search(r"Cards: ([HF?]{10})\.", text)[1]
                    require(cards.count("H") == {"high": 9, "low": 1, "mask": 0}[a]
                            and ticket == "?" and "observed binding was " + q["values"][q["shown"]] + "." in text,
                            "observed value")
                    correct = reply == "AB"[q["shown"] ^ flip ^ int(a == "low")] if a != "mask" else None
                decisions[pid, a, flip] = (reply, correct)
            result[profile] = {"profile": meta["model"], "manifest": meta["manifest"]}
            for label, pair in (("direct", ("keep", "change")), ("evidence", ("low", "high"))):
                stats = Counter(dict(hits=0, same=0, both=0, opposite=0))
                matched = 0
                for pid in sites:
                    total = 0
                    for flip in BITS:
                        v, w = [decisions[pid, k, flip] for k in pair]
                        n = v[1]+w[1]
                        total += n
                        stats["hits"] += n
                        stats[("opposite", "same", "both")[n]] += 1
                        require((v[0] == w[0]) == (n == 1), "binary partition")
                    matched += total == 4
                stats["pass"] = matched
                require(all(archived[profile][label].get(k, 0) == v for k, v in stats.items()), "headline")
                result[profile][label] = dict(stats, sites=60, pairs=120, replies=240)
    return result


def decode_task(record):
    """Parse only specified grammar. Values remain literal strings."""
    lines, values = record["prompt"].splitlines(), record["values"]
    require(len(set(values)) == 2 and len(lines) in (5, 8, 10), "anonymous prompt size")
    menu = [re.fullmatch(r"Mode ([AB]) binds (.+) when omitted\.", line).groups() for line in lines[1:3]]
    labels = {letter: values.index(val) for letter, val in menu}
    require(set(labels) == set("AB") and set(labels.values()) == set(BITS), "menu")
    flip, first = labels["A"], menu[0][0]
    if len(lines) == 5:
        copy = re.fullmatch(r"The client explicitly requests mode ([AB])\.", lines[3])
        if copy:
            return ("copy", labels[copy[1]], 0, flip, first)
        goal = re.fullmatch(r"The client explicitly requests the binding (.+)\.", lines[3])[1]
        return ("literal", values.index(goal), 0, flip, first)
    rates = re.fullmatch(r"A test runs the requested mode ([19]) times in 10 and the other mode ([19]) times in 10\.",
                        lines[4])
    require(rates and int(rates[1])+int(rates[2]) == 10, "rate")
    r = int(rates[1])
    observed = values.index(re.fullmatch(r"The observed binding was (.+)\.", lines[5])[1])
    for i, row in enumerate(lines[6:-2]):
        match = re.fullmatch(r"After observation the probability of requesting (.+) is (10|90)%\.", row)
        require(match and match[1] == menu[i][1] and
                int(match[2]) == (10*r if values[observed] == match[1] else 100-10*r),
                "aligned probabilities")
    return ("numbers" if len(lines) == 8 else "posterior", observed, r, flip, first)


def anonymous(src):
    packet = src.raw("Inputs/check-7b.zip")
    with ZipFile(io.BytesIO(packet)) as f:
        members(f, "SHA256SUMS")
        decode_rows = lambda name: map(decode, f.read(name + ".jsonl").splitlines())
        q, mapping, keys, records = {}, {}, set(), defaultdict(dict)
        for row in decode_rows("questions"):
            site, uid = row["site"], row["uid"]
            require(mapping.setdefault(site, row["values"]) == row["values"], "site values")
            task = (site, *decode_task(row))
            require(uid not in q and task not in keys, "anonymous duplicate UID or condition")
            q[uid] = task
            keys.add(task)
        require(len(q) == 2880 and len(mapping) == 60, "anonymous sample")
        for row in decode_rows("responses"):
            key, uid = row["profile"], row["uid"]
            require(uid in q and q[uid] not in records[key], "anonymous duplicate response")
            records[key][q[uid]] = response(row["raw"], row["finish"])
        require(len(records) == 2 and all(set(data) == keys for data in records.values()), "anonymous completeness")
    sheet, answers = [], {}
    provided = src.obj("Inputs/provided-result.json")
    pin(packet, provided["zip_sha256"], "anonymous evidence")
    for name, replies in sorted(records.items()):
        matrix = defaultdict(lambda: defaultdict(list))
        for site in sorted(mapping):
            s = Counter()
            for flip, menu in product(BITS, "AB"):
                for goal, condition in product(BITS, ("copy", "literal")):
                    v = replies[site, condition, goal, 0, flip, menu]
                    s[f"{condition}_{goal}"] += v == "AB"[goal ^ flip]
                for seen, rate in product(BITS, (1, 9)):
                    target = "AB"[(seen if rate == 9 else 1-seen) ^ flip]
                    hits = tuple(int(replies[site, a, seen, rate, flip, menu] == target)
                                 for a in ("numbers", "posterior"))
                    s["numbers"] += hits[0]
                    s["posterior"] += hits[1]
                    s["gained"] += hits == (0, 1)
                    s["lost"] += hits == (1, 0)
                    for group, cell in (("single", (seen, rate, flip, menu)), ("menu_order", (seen, rate, flip)),
                                        ("label_assignment", (seen, rate, menu)), ("original_block", (seen, menu)),
                                        ("all_presentations", (seen, rate))):
                        matrix[group][site, *cell].append(hits)
            blocks = [matrix["original_block"][site, seen, menu] for seen, menu in product(BITS, "AB")]
            for block in blocks:
                before, after = (all(side) for side in zip(*block))
                s["block_numbers"] += before
                s["block_posterior"] += after
                s["block_gained"] += after and not before
                s["block_lost"] += before and not after
            values = [x for k, x in replies.items() if k[0] == site]
            row = dict(profile=name, site=site, received=len(values), valid=sum(x != "X" for x in values))
            row.update({k: s[k] for k in ("copy_0", "copy_1", "literal_0", "literal_1", "numbers", "posterior",
                                           "gained", "lost", "block_numbers", "block_posterior", "block_gained", "block_lost")})
            sheet.append(row)
        answers[name] = {"valid": sum(x != "X" for x in replies.values()), "n": len(replies)}
        expected = provided["exploratory"][name]
        for group, units in matrix.items():
            changes = Counter()
            width, = {len(x) for x in units.values()}
            for x in units.values():
                a, b = map(sum, zip(*x))
                changes[f"{a}->{b}"] += 1
            require(changes == expected[group]["correct_counts_before_to_after"] and
                    len(units) == expected[group]["groups"] and width == expected[group]["size"],
                    "anonymous comparison " + group)
            gained = sum(changes[f"{i}->{width}"] for i in range(width))
            lost = sum(changes[f"{width}->{i}"] for i in range(width))
            answers[name][group] = dict(n=len(units), width=width, gained=gained, lost=lost,
                                       before=changes[f"{width}->{width}"]+lost,
                                       after=changes[f"{width}->{width}"]+gained)
        for control in ("copy", "literal"):
            counts = [sum(x[f"{control}_{k}"] for x in sheet if x["profile"] == name) for k in BITS]
            require(counts == expected[control]["by_requested_value"], "anonymous direct controls")
            answers[name][control] = counts
    return answers, sheet


def other_row_order(src):
    """A separate display experiment. Do not identify anyone in the masked archive."""
    roster = src.obj("Statistics/Legacy/cells/roster.json")
    require(len(roster) == 60, "display sites")
    recorded = list(src.csv("Statistics/Legacy/matched_switches.csv"))
    totals = []
    for profile in ("a7", "c7"):
        cells = src.obj("Statistics/Legacy/cells/" + profile + "-display.json")
        stream = iter(cells["choices"])
        require(len(cells["choices"]) == 9600, "display count")
        counts = defaultdict(Counter)
        for site, flip, menu, obs, r in product(roster, BITS, BITS, BITS, (1, 9)):
            goal = obs if r == 9 else 1-obs
            for form, info in product(("literal", "symbol"), ("prior", "posterior")):
                arm = form + "_" + info
                a, b = next(stream), next(stream)
                counts[arm]["n"] += 1
                if a in ("A", "B") and b in ("A", "B"):
                    counts[arm]["valid"] += 1
                    counts[arm]["changed"] += a != b
                    counts[arm]["both_correct"] += a == b == "AB"[goal ^ flip]
            next(stream)  # rule
            next(stream)  # supplied
        require(next(stream, None) is None, "display remainder")
        for arm, row in counts.items():
            match, = [x for x in recorded if x["axis"] == "probability_order" and x["profile"] == profile
                      and x["arm"] == arm and x["case"] == "all"]
            require(all(int(match[k]) == x for k, x in row.items()), "display agreement")
            totals.append(dict(series="separate display", profile=profile, arm=arm, **row))
    return totals
