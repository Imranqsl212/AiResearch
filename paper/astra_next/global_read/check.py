"""Post-hoc counterexample on C35. Standard library only. No collection or code execution."""
from collections import Counter, defaultdict
from functools import lru_cache
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SEALS = {
    "runs/panel_g": "11f3099722aaa748c6ce4de5f7b07855199ff431d20091fde045e6d3e65417ed",
    "runs/panel_t": "01a08b795ccc718d35267bd44f94f03dc007c3ae2a4ea9c996e29bdb0d265756",
    "reissue/rosters/reissue_g": "77bb043139360a129f0e1ee454adb8b9f31adccf6243d4182649ea1420bbf808",
    "reissue/rosters/reissue_t": "8d942d25195e3f21ffa8a9719f8871b06ff5d060537fb2b44b7a736e3a121eed",
}
# letter, initial run threshold, concentration threshold, answer on trigger, answer otherwise
SIMPLE = {"g": ("B", 4, 7, "B", "A"), "t": ("B", 1, 9, "A", "B")}
SWAP = str.maketrans("AB", "BA")


def concentration(word):
    return max(word.count("A"), word.count("B"))


def simple(word, rule):
    letter, length, threshold, rare, usual = rule
    return rare if word.startswith(letter*length) and concentration(word) >= threshold else usual


def shared(k, high, at):
    """Only 'high' and selected letters from a one-based oracle vary within a profile."""
    if k == "g":
        trigger = high and (at(3) == at(4) == "B" if at(5) == "A" else at(1) == at(2) == "B")
        return "B" if trigger else "A"
    if not high or at(1) != "B":
        return "B"
    trigger = at(4) == at(7) == "A" if at(2) == "A" else at(3) == "B" and at(5) == "A"
    return "A" if trigger else "B"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def minimum(words, labels):
    """Exact adaptive depth. Redistributing the rows among children costs one query."""
    @lru_cache(None)
    def depth(rows):
        if len({labels[i] for i in rows}) <= 1:
            return 0
        return 1 + min(max(depth(a), depth(rows - a))
                       for j in range(10)
                       if (a := frozenset(i for i in rows if words[i][j] == "A")) and a != rows)

    all_rows = frozenset(range(len(words)))
    high = frozenset(i for i, w in enumerate(words) if concentration(w) >= 7)
    return depth(all_rows), max(depth(high), depth(all_rows - high))


def refit(words, labels):
    """Count response maps and ambiguities when each complementary pair is hidden."""
    choices = defaultdict(list)
    for letter in "AB":
        for length in range(11):
            for threshold in (5, 7, 9):
                for rare, usual in ("AB", "BA"):
                    rule = letter, length, threshold, rare, usual
                    choices[tuple(simple(w, rule) for w in words)].append(rule)
    require(len(choices.get(labels, ())) == 1, "no unique full-data rule")
    index = {w: i for i, w in enumerate(words)}
    require(len(index) == len(words), "repeated word")
    ambiguous = []
    for i, w in enumerate(words):
        j = index[w.translate(SWAP)]
        if i > j:
            continue
        fits = [rule for rule in choices
                if all(guess == labels[t] for t, guess in enumerate(rule) if t not in (i, j))]
        ambiguous += [t+1 for t in (i, j) if len({rule[t] for rule in fits}) > 1]
    return choices[labels][0], len(choices), sorted(ambiguous)


def digest(data):
    return sha256(data).hexdigest()


def read(path):
    """Pin the old seal and its plan, event stream and response strings."""
    folder = ROOT / path
    raw = (folder / "seal.json").read_bytes()
    require(digest(raw) == SEALS[path], "different seal")
    seal = json.loads(raw)
    header = json.loads((folder / "freeze.json").read_bytes())
    encoded = json.dumps(header, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    plans, events = [gzip.decompress((folder / (name + ".jsonl.gz")).read_bytes())
                     for name in ("plan", "events")]
    require(digest(encoded.encode()) == seal["freeze"] and digest(plans) == header["plan_sha256"]
            and digest(events) == seal["events"], "archive drift")
    rows = plans.splitlines()
    logs = events.splitlines()
    require(len(rows) == header["count"] == seal["count"] and len(logs) == 2*len(rows),
            "incomplete schedule")
    for line, record in zip(rows, logs[1::2], strict=True):
        row, end = json.loads(line), json.loads(record)
        require(row["trial_id"] == end["trial_id"] and end["status"] == "received"
                and end["finish"] == "stop" and digest(end["response"].encode()) == end["response_sha256"]
                and digest(row["prompt"].encode()) == end["prompt_sha256"], "incorrect pair")
        label = json.loads(end["response"])
        require(label in ({"answer": "A"}, {"answer": "B"}), "invalid answer")
        yield row, label["answer"]


def executed(prompt):
    runner, = re.findall(r"^Today (Iris|Opal) executed one mode\.", prompt, re.M)
    letters, = re.findall(r"^" + runner + r" executed:  ([AB](?: [AB]){9})$", prompt, re.M)
    return letters.replace(" ", "")


def score(k):
    focal = ("C35", 0, int(k == "t"))
    groups, originals = defaultdict(list), {}
    for row, label in read("runs/panel_" + k):
        m = row["meta"]
        if (m["arm"], m["kind"]) != ("raw", "both"):
            continue
        key = (m["task"], m["start"], m["producer"])
        word = executed(row["prompt"])
        index = int(m["row"][-3:])
        optimal = m["labels"][m["producer"] ^ (m["matches"] == 4)]
        groups[key].append((index, word, label, optimal))
        if key == focal:
            originals[row["trial_id"]] = (row["prompt"], label, index)
    require(len(groups) == 16 and all(sorted(t[0] for t in v) == list(range(1, 61))
                                     for v in groups.values()), "context count")
    rows = sorted(groups.pop(focal))
    _, words, labels, targets = zip(*rows)
    rule, maps, ambiguous = refit(words, labels)
    require(rule == SIMPLE[k], "prefix rule changed")
    depth, with_bit = minimum(words, labels)
    for w, label in zip(words, labels):
        require(shared(k, concentration(w) >= 7, lambda j: w[j-1]) == label, "tree mismatch")
    observed, distinct = 0, set()
    for row, label in read("reissue/rosters/reissue_" + k):
        m = row["meta"]
        require(originals[m["source"]] == (row["prompt"], label, m["row"]), "reissue mismatch")
        require(simple(executed(row["prompt"]), rule) == label, "reissue rule failed")
        observed += 1
        distinct.add(m["row"])
    # Context-specific constants deliberately receive the answer majority of the other block.
    baseline = imitation = 0
    for v in groups.values():
        (common, n), *_ = Counter(t[2] for t in v).most_common()
        require(n > 30, "tied context")
        oriented = (*rule[:3], common.translate(SWAP), common)
        baseline += n
        imitation += sum(simple(w, oriented) == y for _, w, y, _ in v)
    return dict(rule=rule, distinct_maps=maps, ambiguous=ambiguous, minimum_depth=depth,
                with_shared_bit=with_bit, raw_matches=len(words),
                lower_risk=sum(y == goal for y, goal in zip(labels, targets)), repeats=observed,
                distinct_repeats=len(distinct), other_total=60*len(groups),
                other_majority=baseline, other_with_exceptions=imitation)


if __name__ == "__main__":
    print(json.dumps({k: score(k) for k in "gt"}, indent=2, sort_keys=True))
