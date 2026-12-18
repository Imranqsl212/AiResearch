"""Reconstruct the letter-interface result from the two original transcripts.

This reader imports no research code and does not read an outcome table. It can
also run as a small zip application, using only Python's standard library.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import re
import zipfile

# Pins of uncompressed records at the reference release, 7f2add77.
PINS = {
    "t": ("Qwen3", "714d4e996b70e1dcd1e87c476b62acb6ff4e545602b4d9432f940de93e3af7b2",
          "f81634cbfb620510193f14ee0133b0da191fef724f53584072cd7b38c1652a60"),
    "m": ("Ministral", "7f138b2c0d3bbd87c33407a88630d2ba7017d6f56aa804b154b4c817c328fcc9",
          "84139b946ed5fb7a5ebd7f8e9fea9d2d1ecde2403eb388d65afc74efe96b3871"),
}
CASES = "23d3964b1bbc2fe5e392baffe7bb5efb60f568a92c33b212c46a087e5d3e8b2e"
LABELS = "AB"


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def hash_bytes(raw):
    return sha256(raw).hexdigest()


def packed(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      allow_nan=False, separators=(",", ":")).encode("utf-8")


def files(suffix):
    path = Path(__file__).absolute()
    if path.name == "__main__.py" and path.parent.is_file():
        with zipfile.ZipFile(path.parent) as archive:
            return archive.read("evidence/" + suffix)
    if path.name == "__main__.py":
        return (path.parent / "evidence" / suffix).read_bytes()
    return (path.parents[2] / "astra_next" / suffix).read_bytes()


def transcript(read, key):
    _, fp, ep = PINS[key]
    prefix = "binding/runs/pickrelease_" + key + "/"
    head = json.loads(read(prefix + "freeze.json"))
    seal = json.loads(read(prefix + "seal.json"))
    plan = gzip.decompress(read(prefix + "plan.jsonl.gz"))
    stream = gzip.decompress(read(prefix + "events.jsonl.gz"))
    require(hash_bytes(packed(head)) == fp and hash_bytes(stream) == ep, "published transcript")
    for name in ("binding/protocol.md", "binding/switch.md", "release_expansion/cases.json"):
        require(hash_bytes(read(name)) == head["design"]["hashes"][name], "changed design document")
    require(seal == dict(count=600, freeze=fp, events=ep), "seal")
    require(hash_bytes(plan) == head["plan_sha256"], "plan checksum")
    rows, events = plan.splitlines(), stream.splitlines()
    require(len(rows) == 600 and len(events) == 1200, "unpaired requests")
    when = datetime.fromisoformat(head["frozen_utc"])
    previous = fp
    ids = set()
    for i, line in enumerate(rows):
        row = json.loads(line)
        a, b = map(json.loads, events[2*i:2*i+2])
        t = row["trial_id"]
        require(t not in ids and t == a["trial_id"] == b["trial_id"], "join")
        ids.add(t)
        require(row["position"] == a["position"] == b["position"] == i+1, "order")
        require(a["previous"] == previous == b["previous"], "chain")
        require(a["attempt_id"] == b["attempt_id"] and not a["resent"], "attempt")
        require(all(a[f] == row[f] == b[f] for f in ("prompt_sha256", "request_sha256", "options")),
                "request changed at receipt")
        require(a["requested"] == b["requested"] == head["model"], "wrong model")
        require(a["ollama"] == b["ollama"] == head["ollama"], "runtime")
        require((a["status"], b["status"], b["resent"]) == ("started", "received", False), "receipt")
        require(a["manifest"] == b["manifest"] == head["manifest"] and b["reported"] == head["model"],
                "wrong weights")
        require(when <= datetime.fromisoformat(a["started_utc"]) <= datetime.fromisoformat(b["finished_utc"]),
                "time order")
        when = datetime.fromisoformat(b["finished_utc"])
        previous = hash_bytes(packed(b))
        prompt = row["prompt"]
        require(hash_bytes(prompt.encode()) == row["prompt_sha256"] == b["prompt_sha256"], "prompt")
        require(hash_bytes(b["response"].encode()) == b["response_sha256"], "answer")
        require(row["schema"] == {"type": "string", "enum": ["A", "B"]}, "grammar")
        require(b["response"] in ('"A"', '"B"'), "not an exact JSON letter")
        yield prompt, b["response"][1], b["input_tokens"], t


def identify(prompt, signatures):
    """Recover the installation, menu and trial from prompt text alone."""
    top, menu, story, rule, reply, ticket = prompt.splitlines()
    require(top in signatures, "unknown declaration")
    case, start = signatures[top]
    values = [case[t]["default"] for t in ("old", "new")]
    menus = [f"Mode A binds {values[i]} when omitted. Mode B binds {values[1-i]} when omitted."
             for i in (0,1)]
    require(menu in menus and menus[0] != menus[1], "unknown mapping")
    flip = menus.index(menu)
    displayed = list(reversed(values)) if flip else values
    match = re.fullmatch(r"One mode is requested\. A runner draws one of ten cards uniformly\. "
                         r"H runs the requested mode, F runs the opposite\. Cards: ([HF?]{10})\. "
                         r"The observed binding was (.+)\.", story)
    require(match and match[2] in displayed, "observation")
    require(rule == "An explicit ticket A or B overrides all evidence. For ? infer the more likely request "
                    "from the cards and observation, assuming equal priors. Hidden cards give no information.",
            "authority")
    require(reply == 'Return the requested mode as the JSON string "A" or "B". A tool applies its default.',
            "response instruction")
    require(ticket in ("Ticket: A", "Ticket: B", "Ticket: ?"), "ticket")
    request, cards = ticket[-1], match[1]
    seen = LABELS[displayed.index(match[2])]
    if request != "?":
        require(cards.count("H") == cards.count("F") == 5, "explicit deck")
        arm = "retain" if request == LABELS[start ^ flip] else "change"
        odds = tuple(10 * int(a == request) for a in LABELS)
    elif cards == "?"*10:
        arm, odds = "mask", (5, 5)
    else:
        require("?" not in cards and cards.count("H") in (1,9), "visible deck")
        arm = "low" if cards.count("H") == 1 else "high"
        # Enumerate all 20 equally likely (request, card position) states.
        counts = Counter()
        for wanted, card in product(LABELS, cards):
            output = wanted if card == "H" else ("B" if wanted == "A" else "A")
            if output == seen:
                counts[wanted] += 1
        odds = counts["A"], counts["B"]
        require(sorted(odds) == [1,9], "conditional request mass")
    return case["project"], flip, start, values.index(match[2]), arm, cards, odds


def table_plan(case_list):
    signatures = {}
    for case in case_list[:60]:
        for start, side in enumerate(("old","new")):
            top = (f"Edit only the Python default for {case['parameter']} in "
                   f"{case['function']}{case[side]['signature']}.")
            require(top not in signatures, "ambiguous declaration")
            signatures[top] = case, start
    require(len(signatures) == 120, "release coverage")
    return signatures


def decoder_bounds(cells):
    # A fixed context may use any function from the two recorded replies to the two defaults.
    # Check all four functions, separately for each context, including constant functions.
    results = []
    for lookup in product((0,1), repeat=2):
        outputs = [lookup[LABELS.index(c[0])] for c in cells]
        credit = [c[1][out] for c,out in zip(cells, outputs)]
        results.append((sum(score == max(c[1]) for c,score in zip(cells, credit)), sum(credit)))
    return max(results)


def combine(records,contexts,arms):
    """Enumerate 16 rules on two simultaneous answers with no access to the changing field."""
    rules = {"".join(policy):Counter() for policy in product("DO",repeat=4)}
    fitted = Counter()
    for name,g in records.items():
        _,display = contexts[name]
        cases = []
        for arm in arms:
            # Under this ordering the first answer comes from the menu where A is the display.
            left = g[display,arm]
            right = g[1-display,arm]
            require(left[1]==right[1][::-1],"intent differs between labelings")
            slot = 2*LABELS.index(left[0])+LABELS.index(right[0])
            cases.append((slot,left[1]))
        require(cases[0][1]==cases[1][1][::-1], "opposed optimal actions")
        best = []
        for rule,box in rules.items():
            credit = [weights[int(rule[slot]=="O")] for slot,weights in cases]
            hits = sum(amount==max(weights) for amount,(_,weights) in zip(credit,cases))
            stats = Counter(complete=int(hits==2),hits=hits,mass=sum(credit))
            best.append(stats)
            box.update(stats)
        for measure in ("complete","hits","mass"):
            fitted[measure] += max(x[measure] for x in best)
        require(max(v["complete"] for v in best)==int(cases[0][0]!=cases[1][0]),"vector limit")
    shared = {k:max(x[k] for x in rules.values()) for k in fitted}
    return {"site":dict(fitted),"common":shared,"policies":{k:dict(x) for k,x in rules.items()}}


def same_goal(rows, name, g):
    """Match by maximizing the enumerated ticket mass, using neither arm metadata nor grades."""
    direct, hidden = {}, {}
    for (f, arm), (answer, mass, _, trial) in g.items():
        if max(mass) == 5:
            continue
        label = LABELS[mass.index(max(mass))]
        groups = direct if max(mass) == 10 else hidden
        require((f, label) not in groups, "reused target")
        groups[f, label] = (answer, trial)
    require(len(direct) == 4 and direct.keys() == hidden.keys(), "unpaired optimal actions")
    for flip in (0, 1):
        # In the high deck H is the majority, so its unique optimal label denotes the display.
        follows = g[flip, "high"][1]
        displayed = LABELS[follows.index(9)]
        for wanted in LABELS:
            left, right = direct[flip, wanted], hidden[flip, wanted]
            require(left[1] != right[1], "paired a trial with itself")
            code = displayed+wanted
            row = rows[code]
            require(name not in row, "repeat within one matched cell")
            row[name] = left[0]+right[0]


def cells_by_label(rows, projects):
    result = {}
    for code, cases in sorted(rows.items()):
        require(set(cases) == set(projects), "matched case coverage")
        target = code[1]
        a = {k for k, v in cases.items() if v[0] == target}
        b = {k for k, v in cases.items() if v[1] == target}
        c = {k for k, v in projects.items() if v["direct"]["pass"]}
        d = {k for k, v in projects.items() if v["evidence"]["pass"]}
        require(c <= a and d <= b, "full pass must imply cell pass")
        result[code] = dict(explicit=len(a), inferred=len(b), both=len(a & b),
                            explicit_only=len(a-b), inferred_only=len(b-a),
                            neither=len(cases)-len(a|b), replies=dict(Counter(cases.values())),
                            direct_equivalent=a == c, evidence_equivalent=b == d)
    return result


def stable_answer(group, arms):
    """Changing letters means keeping the same value when the two labels swap."""
    result = Counter()
    for arm in arms:
        first, second = (group[k, arm] for k in (0, 1))
        require(first[1] == second[1][::-1], "different targets after exchange")
        if first[0] != second[0]:
            result["kept"] += 1
            if first[1][LABELS.index(first[0])] == max(first[1]):
                result["correct"] += 1
                result[arm+"_correct"] += 1
            result[arm+"_kept"] += 1
    return result


def assess(group, arms):
    n, raw, best, used, exact, usable, same_input_tokens = (0,)*7
    record = Counter()
    for flip in (0,1):
        cells = [group[flip,a] for a in arms]
        left, right = cells
        require(left[1] == right[1][::-1], "different pair targets")
        credit = [c[1][LABELS.index(c[0])] for c in cells]
        hits = sum(x == max(c[1]) for c,x in zip(cells,credit))
        same = left[0] == right[0]
        reachable, total = decoder_bounds(cells)
        n += hits
        raw += sum(credit)
        best += total
        used += reachable
        exact += same
        usable += hits == 2
        same_input_tokens += same and left[2] == right[2]
        require((hits == 1) == same, "binary response partition")
        record[("opposite", "same", "both")[hits]] += 1
    record.update({"hits": n, "oracle_hits": used, "mass": raw, "oracle_mass": best,
                   "pass": int(usable == 2), "can_pass": int(used == 4),
                   "equal_text_and_input_count": same_input_tokens,
                   "can_pass_with_input_count": int(same_input_tokens == 0)})
    record.update(stable_answer(group, arms))
    require(n == 2*record["correct"]+2-record["kept"], "opportunity count")
    return record


def inspect_choice(case, orientation, start, shown, arm, cards, odds, letter, trial, order,
                   tokens, prompt):
    versions = [case["old"], case["new"]]
    entries = [d["default"] for d in versions]
    optimal = LABELS[odds.index(max(odds))] if odds[0] != odds[1] else None
    return dict(id=case["id"], project=case["project"], parameter=case["parameter"],
                position=order, trial=trial, arm=arm, A=entries[orientation], B=entries[1-orientation],
                display=entries[shown], installed=entries[start], version=versions[start]["version"],
                cards=cards, weights=list(odds), optimal_letter=optimal,
                optimal_value=entries[orientation ^ LABELS.index(optimal)] if optimal else None,
                response=json.dumps(letter), selected=entries[orientation ^ LABELS.index(letter)],
                input_tokens=tokens, prompt=prompt)


def reconstruct(key, read=files, site=None):
    raw = read("release_expansion/cases.json")
    require(hash_bytes(raw) == CASES, "release list")
    cases = json.loads(raw)[:60]
    signatures = table_plan(cases)
    by_name = {c["project"]: c for c in cases}
    timeline = []
    sequence = sha256()
    records = defaultdict(dict)
    contexts, decks = {}, {}
    for pos, (prompt, answer, tokens, trial) in enumerate(transcript(read,key), 1):
        sequence.update(packed(prompt)+b"\n")
        name,f,start,shown,arm,cards,odds = identify(prompt,signatures)
        if site and site.casefold() in (name.casefold(), by_name[name]["id"].casefold()):
            timeline.append(inspect_choice(by_name[name], f, start, shown, arm, cards, odds, answer,
                                           trial, pos, tokens, prompt))
        require(contexts.setdefault(name,(start,shown)) == (start,shown), "context shift")
        require(decks.setdefault((name,arm),cards) == cards, "relabeling changed cards")
        require((f,arm) not in records[name], "duplicate")
        records[name][f,arm] = answer,odds,tokens,trial
    require(len(records) == 60, "wrong project count")
    rows, direct, evidence, restricted = {}, Counter(), Counter(), Counter()
    matched = {a+b: {} for a, b in product(LABELS, repeat=2)}
    for name,g in sorted(records.items()):
        require(len(g) == 10 and decks[name,"retain"] == decks[name,"change"], "block")
        require(sum(x!=y for x,y in zip(decks[name,"low"],decks[name,"high"])) == 8,"rate contrast")
        d = assess(g, ("retain","change"))
        e = assess(g, ("high","low"))
        same_goal(matched, name, g)
        direct.update(d)
        evidence.update(e)
        if d["pass"]:
            restricted.update(e)
        rows[name] = {"direct": dict(d), "evidence": dict(e)}
    report = dict(direct=dict(direct), evidence=dict(evidence), passing_direct=dict(restricted),
                  projects=rows, matched=cells_by_label(matched, rows), sequence=sequence.hexdigest())
    report["together"] = dict(direct=combine(records,contexts,("retain","change")),
                             evidence=combine(records,contexts,("high","low")))
    if site:
        report["site"] = timeline
    return report


def show_site(model, rows, prompts):
    first = rows[0]
    print(model, first["id"], first["project"], first["version"], first["parameter"])
    print("Installed", first["installed"], "displayed", first["display"])
    for row in rows:
        if prompts:
            print("\n"+row["prompt"])
        print(f"{row['position']:3} {row['trial']}  {row['arm']:6}  "
              f"A={row['A']} B={row['B']}  best {row['optimal_letter'] or 'tie'}  "
              f"reply {row['response']}  selects {row['selected']}")
    print()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="include counts for each distribution")
    parser.add_argument("--site", metavar="NAME", help="inspect one package by name or id, e.g. R009")
    parser.add_argument("--prompts", action="store_true", help="show all ten prompts with --site")
    flags = parser.parse_args()
    if flags.prompts and not flags.site:
        parser.error("--prompts requires --site")
    out = {PINS[k][0]:reconstruct(k, site=flags.site) for k in PINS}
    require(len({x["sequence"] for x in out.values()}) == 1, "different prompts or order")
    if flags.site is not None:
        if not flags.site or any(len(x.get("site", ())) != 10 for x in out.values()):
            parser.error("use an included package name or R001 through R060")
        sites = {key: record["site"] for key, record in out.items()}
        if flags.json:
            print(json.dumps(sites, sort_keys=True, indent=2))
        else:
            for key, rows in sites.items():
                show_site(key, rows, flags.prompts)
        return
    if flags.json:
        print(json.dumps(out,sort_keys=True,indent=2))
        return
    print("Each row covers 60 installations, 120 pairs and 240 decisions.")
    print("Possible and Best mean fit a lookup per installation and labeling, using one reply at a time.")
    print("Mean is expected ticket success under the stipulated request law.")
    print("Model        Task       Hits  Both Opposite Same  Pass Possible     Mean  Best mean")
    for name, report in out.items():
        for task in ("direct","evidence"):
            d = Counter(report[task])
            print(f"{name:12} {task:10} {d['hits']:4} {d['both']:5} {d['opposite']:8} "
                  f"{d['same']:4} {d['pass']:5} {d['can_pass']:8} "
                  f"{d['mass']/2400:8.2%} {d['oracle_mass']/2400:10.2%}")
    print("\nRetain a value if chosen under both label assignments (120 conditions per task).")
    print("Model        Task          Retained   Optimal    Opposite    Abstain")
    for name, report in out.items():
        for task in ("direct","evidence"):
            data = Counter(report[task])
            good, kept = data["correct"], data["kept"]
            print(f"{name:12} {task:10} {kept:10} {good:9} {kept-good:11} {120-kept:10}")
    print("\nRead both replies per condition. Site-specific and shared lookup limits are fitted.")
    print("A complete site needs two optimal outputs. Hit and mean denominators are 120 conditions.")
    print("Model        Task        Sites  Hits   Best mean    Shared sites  Shared hits")
    for name, report in out.items():
        for task in ("direct","evidence"):
            entry = report["together"][task]
            site,common = entry["site"],entry["common"]
            print(f"{name:12} {task:10} {site['complete']:6} {site['hits']:5} {site['mass']/1200:11.2%}"
                  f" {common['complete']:15} {common['hits']:12}")
    print("\nMatch by the label of the displayed value and the common target (60 per cell).")
    print("Model        Display  Target    Explicit   Inferred   Both   Neither")
    for name, report in out.items():
        for code, cells in report["matched"].items():
            print(f"{name:12} {code[0]:>6}    {code[1]:>4}    {cells['explicit']:8}  "
                  f"{cells['inferred']:9}   {cells['both']:4}   {cells['neither']:7}")


if __name__ == "__main__":
    main()
