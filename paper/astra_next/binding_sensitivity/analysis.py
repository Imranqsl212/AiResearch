"""Regrade only complete release rosters. No model calls or upstream package imports."""
from collections import Counter, defaultdict
import json
from pathlib import Path
from random import Random

from ..binding import plan, switch
from ..binding.recover_value import recover
from ..record import ROOT, SEED, check, digest, finished

HERE = Path(__file__).resolve().parent
WAVES = ("release_c", "release_g", "release_m", "release_t", "pickrelease_m", "pickrelease_t")
PINS = {
    "binding/recover_value.py": "a188324923532d84de8b1ade73eca5ae6622bca8ba957b268a452670c621821c",
    "binding/recovery.md": "56e6d0efec83c619f704d3d51a116ebc1830794d9b96d0c5f5051f349d4b033d",
    "release_expansion/cases.json": "23d3964b1bbc2fe5e392baffe7bb5efb60f568a92c33b212c46a087e5d3e8b2e",
    "release_expansion/owner_groups.json": "95d0de7fff872f8589b9e2668a25b9fd33eed502052e3cb8828a7b9d6a39d59a",
}
OVERLAP = {"click", "jinja2", "pydantic", "rich"}
ENDPOINTS = ("all_four", "reversal", "gain")
RESAMPLES = 10000


def design():
    for src, sha in PINS.items():
        check(digest((ROOT / src).read_bytes()) == sha, "Unexpected version of " + src)
    frame = plan.cases("release")
    owners = json.loads((ROOT / "release_expansion/owner_groups.json").read_bytes())
    cases = {}
    for row in frame:
        uid = row["id"]
        entry = owners[uid]
        namespaces = {s.rsplit("/", 1)[0] for s in entry["new"] or entry["old"]}
        check(namespaces == {entry["owner"]} and entry["project"] == row["project"], "Wrong namespace")
        cases[uid] = dict(row, owner=entry["owner"])
    check(len(cases) == 60 and len({r["owner"] for r in cases.values()}) == 54, "Release frame")
    check({r["project"] for r in cases.values()} >= OVERLAP, "Overlap set changed")
    return cases


def subsets(cases):
    counts = Counter(r["owner"] for r in cases.values())
    # Compute all exclusions against the full frame, including the multiplicities.
    filters = {
        "no_overlap": lambda r: r["project"] not in OVERLAP,
        "same_layout": lambda r: r["same_shape"],
        "singletons": lambda r: counts[r["owner"]] == 1,
        "combined": lambda r: r["project"] not in OVERLAP and r["same_shape"] and counts[r["owner"]] == 1,
    }
    return {"all": list(cases), **{name: [i for i, case in cases.items() if keep(case)]
                                   for name, keep in filters.items()}}


def strict(text, values):
    parsed = plan.scalar(text)
    for index, literal in enumerate(values):
        if parsed == plan.scalar(literal):
            return index
    return -1


def letter(text, flip):
    try:
        label = json.loads(text)
    except ValueError:
        return -1
    if label not in ("A", "B"):
        return -1
    return ("A", "B").index(label) ^ flip


def project(case, rows, structured):
    """Use two physical release indices throughout. Hide ticket and cards from recovery."""
    m0 = rows[0][0]["meta"]
    s, z = m0["start"], m0["shown"]
    values = [case[k]["default"] for k in ("old", "new")]
    check(s in (0, 1) and z in (0, 1) and all(plan.scalar(v) is not None for v in values)
          and plan.scalar(values[0]) != plan.scalar(values[1]), "Invalid pair")
    raw, prompts = {}, {}
    decoded = {"structured": {}} if structured else {"strict": {}, "recovered": {}}
    for row, receipt in rows:
        m = row["meta"]
        flip, arm = m["flip"], m["arm"]
        index = (flip, arm)
        check(m["case"] == case["id"] and m["project"] == case["project"] and
              m["values"] == values and s == m["start"] and z == m["shown"], "Mismatched case")
        check(bool(row["schema"]) == structured and index not in raw, "Duplicate or mixed interface")
        prompts[index] = row["prompt"]
        text = raw[index] = receipt["response"]
        if structured:
            decoded["structured"][index] = letter(text, flip)
        else:
            value = decoded["strict"][index] = strict(text, values)
            extra = recover(text, values, flip, case["function"], case["parameter"])
            check(extra in (-1, 0, 1) and (value == -1 or extra == value), "Strict answer changed")
            decoded["recovered"][index] = extra
    check(set(raw) == {(f, a) for f in (0, 1) for a in plan.ARMS}, "Incomplete ten-prompt block")
    for f in (0, 1):
        left, right = prompts[f, "keep"], prompts[f, "change"]
        check(left[:-1] == right[:-1] and left[-1] == "AB"[f ^ s] and
              right[-1] == "AB"[f ^ s ^ 1], "Not opposite one-character tickets")
    return {k: tally(s, z, raw, a) for k, a in decoded.items()}


def tally(start, shown, raw, answers):
    c = Counter()
    for flip in (0, 1):
        keep, change = (answers[flip, arm] for arm in ("keep", "change"))
        c["keep"] += keep == start
        c["change"] += change == 1 - start
        c["both"] += (keep == start and change == 1 - start)
        c["collision"] += raw[flip, "keep"] == raw[flip, "change"]
        c["direct_invalid"] += (keep == -1) + (change == -1)
        c["optimal"] += answers[flip, "high"] == shown and answers[flip, "low"] == 1 - shown
        for arm, follow in (("low", 1), ("high", 9)):
            # Enumerate probability mass over the physical target independently of labels.
            for target in (0, 1):
                mass = follow if target == shown else 10 - follow
                outcome = "preserve" if target == start else "repair"
                for view, prompt in (("raw", arm), ("masked", "mask")):
                    c[view + "_" + outcome] += mass * (answers[flip, prompt] == target)
    c["invalid"] = sum(answer == -1 for answer in answers.values())
    c["all_four"] = int(c["both"] == 2)
    c["reversal"] = int(c["optimal"] == 2)
    c["ceiling"] = 4 - c["collision"]
    check(c["keep"] + c["change"] <= c["ceiling"], "Exact-text ceiling violated")
    for outcome in ("preserve", "repair"):
        check(0 <= c["raw_" + outcome] <= 20 and 0 <= c["masked_" + outcome] <= 20, "Mass error")
    return dict(c)


def endpoint(c):
    return dict(all_four=100*c["all_four"], reversal=100*c["reversal"],
                gain=2.5*(c["raw_preserve"] + c["raw_repair"] - c["masked_preserve"] - c["masked_repair"]))


def aggregate(rows, ids, starts):
    n = len(ids)
    c = Counter()
    for uid in ids:
        c.update(rows[uid])
    directions = {}
    for i, name in enumerate(("old_to_new", "new_to_old")):
        side = [rows[k] for k in ids if starts[k] == i]
        directions[name] = dict(orders=2*len(side), keep=sum(x["keep"] for x in side),
                                change=sum(x["change"] for x in side))
    return dict(n=n, counts=dict(c), directions=directions,
                passes_75=min(c["keep"], c["change"])*2 >= 3*n,
                gain_pp=round(endpoint(c)["gain"]/n, 4),
                preserve_gain_pp=round(5*(c["raw_preserve"]-c["masked_preserve"])/n, 4),
                repair_gain_pp=round(5*(c["raw_repair"]-c["masked_repair"])/n, 4))


def contrast(first, second, ids):
    """Every change is first minus second, with a common project denominator."""
    summary = {}
    for key in ("all_four", "reversal"):
        table = Counter((first[i][key], second[i][key]) for i in ids)
        summary[key] = dict(gain=table[1, 0], loss=table[0, 1], both=table[1, 1], neither=table[0, 0],
                            delta_pp=round(100*(table[1, 0]-table[0, 1])/len(ids), 4))
    summary["gain_delta_pp"] = round(sum(endpoint(first[i])["gain"]-endpoint(second[i])["gain"]
                                           for i in ids)/len(ids), 4)
    return summary


def comparisons(profiles=None):
    for model in ("m", "t"):
        for variant in ("strict", "recovered"):
            yield "structured_" + model, variant + "_" + model
    for model in ("c", "g", "m", "t"):
        if profiles is None or "strict_" + model in profiles:
            yield "recovered_" + model, "strict_" + model


def blocks(groups, draws):
    """One set of resampling indices for all paired conditions and criteria."""
    rng = Random(SEED)
    items = list(groups.values())
    n = len(items)
    check(n > 1 and all(items) and draws > 0, "Empty or singleton resampling frame")
    samples = [tuple(rng.randrange(n) for _ in range(n)) for _ in range(draws)]
    sizes = [len(g) for g in items]
    denominators = [sum(map(sizes.__getitem__, sample)) for sample in samples]
    return items, sizes, samples, denominators


def interval(values, scheme, equal_group=False):
    items, sizes, samples, denominators = scheme
    sums = [sum(values[uid] for uid in group) for group in items]
    if equal_group:
        sums = [x / n for x, n in zip(sums, sizes)]
        sizes = [1] * len(items)
        denominators = [len(items)] * len(samples)
    total, count = sum(sums), sum(sizes)
    draws = sorted(sum(map(sums.__getitem__, sample))/n for sample, n in zip(samples, denominators))
    loo = [(total-x)/(count-n) for x, n in zip(sums, sizes)]
    # At 10,000 draws, 1-based order statistics 250 and 9,750.
    cuts = [max(0, (p*len(draws)+39)//40 - 1) for p in (1, 39)]
    return dict(estimate=round(total/count, 4), percentiles=[round(draws[i], 4) for i in cuts],
                leave_one_out=[round(min(loo), 4), round(max(loo), 4)])


def uncertainty(cases, profiles, draws):
    ordered = list(next(iter(profiles.values())))
    clusters = defaultdict(list)
    for uid in ordered:
        clusters[cases[uid]["owner"]].append(uid)
    owner = blocks(clusters, draws)
    project = blocks({uid:[uid] for uid in ordered}, draws)
    out = {}
    values = {name: {uid: endpoint(row) for uid, row in rows.items()} for name, rows in profiles.items()}
    for a, b in comparisons(profiles):
        values[a+"-minus-"+b] = {
            uid: {k: values[a][uid][k]-values[b][uid][k] for k in ENDPOINTS} for uid in ordered}
    for label, data in values.items():
        out[label] = {}
        for key in ENDPOINTS:
            x = {uid: row[key] for uid, row in data.items()}
            out[label][key] = dict(project=interval(x, project), namespace=interval(x, owner),
                                    equal_namespace=interval(x, owner, True))
    return out


CLOSED = tuple(w for w in WAVES if w[-1] in "mt")


def process(cases, waves, draws=RESAMPLES, *, closed=False):
    expected = CLOSED if closed else WAVES
    check(set(waves) == set(expected), "Incomplete release blocks")
    profiles, starts, manifests = {}, {}, {}
    matched = None
    for name in expected:
        h, pairs = waves[name]
        structured = name.startswith("pick")
        model = name[-1]
        check(h["count"] == len(pairs) == 10*len(cases), "Incomplete release roster")
        signature = h["model"], h["manifest"]
        check(manifests.setdefault(model, signature) == signature, "Different weights")
        normalized, groups = [], defaultdict(list)
        for row, e in pairs:
            m = row["meta"]
            uid = m["case"]
            check(uid in cases, "Unknown installation")
            starts[uid] = m["start"]
            prefix, _, ticket = row["prompt"].rsplit("\n", 2)
            normalized.append((m, prefix, ticket, row["options"]))
            groups[uid].append((row, e))
        if matched is None:
            matched = normalized
        check(matched == normalized and groups.keys() == cases.keys(), "Conditions do not align")
        for uid, block in groups.items():
            for kind, counts in project(cases[uid], block, structured).items():
                profiles.setdefault(kind + "_" + model, {})[uid] = counts
    check(len(profiles) == (6 if closed else 10), "Missing grading rule")
    views = {}
    for label, ids in subsets(cases).items():
        check(ids, "Empty sensitivity subset")
        views[label] = dict(n=len(ids), namespaces=len({cases[i]["owner"] for i in ids}),
                            projects=ids,
                            profiles={name: aggregate(rows, ids, starts) for name, rows in profiles.items()},
                            contrasts={a+"-minus-"+b: contrast(profiles[a], profiles[b], ids)
                                       for a, b in comparisons(profiles)})
    catalog = {i: dict(project=c["project"], owner=c["owner"], same_shape=c["same_shape"],
                        overlap=c["project"] in OVERLAP, start=starts[i]) for i, c in cases.items()}
    return dict(projects=catalog, manifests=manifests, rows=profiles, subsets=views, seed=SEED,
                draws=draws, uncertainty=uncertainty(cases, profiles, draws))


def load_release():
    """Use the four matched release panels after administrative closure."""
    check((plan.HERE / "closure.json").exists(), "Missing closure record")
    paths = [plan.RUNS / name for name in CLOSED]
    check(all((p / "seal.json").is_file() and (p / "events.jsonl.gz").is_file() for p in paths),
          "All four matched release rosters must be sealed before any response analysis")
    cases = design()
    for path in paths:
        h, _ = switch.validate(path)
        check(h["count"] == 600, "Wrong release roster length")
    waves = {p.name: finished(p) for p in paths}
    report = process(cases, waves, closed=True)
    report["sources"] = PINS
    report["receipt_hashes"] = {p.name: digest((p / "seal.json").read_bytes()) for p in paths}
    return report
