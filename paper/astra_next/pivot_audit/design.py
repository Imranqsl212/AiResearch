"""Decode the public assignments. Nothing in this file opens a receipt."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import gzip
from hashlib import sha256
from itertools import product
import json
from math import factorial
from pathlib import Path
import re
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
CASES = "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4"
PINS = {
    "pivot_g": "7bfe0d79260b8b90aa80ca0b59fe0110d58af4951c1ca2c9ead8a6a58b688d74",
    "pivot_t": "90bd008e7b0b2183d4feb8f60645d2fc7117b59ee39f2b4fb6f069e29c8576d1",
    "priors_g": "470ccf42e9081320b0fdad260fb2ed6c2a9ca8f38952ba23fbbc50bd1ddfae0d",
    "priors_t": "eeb0248c9cb44656dc77e457021733b33f54080d35bad325e86274677f9f1761",
}
FAMILIES = ("prior", "regression", "miss", "source", "concentration", "persistence")
AXES = ("arm", "producer", "history")
CORNERS = tuple(product((0, 1), repeat=3))
NAMES = ("AB", "BA")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def dump(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(b):
    return sha256(b).hexdigest()


def cases():
    raw = (ROOT / "upstream/cases.json").read_bytes()
    check(digest(raw) == CASES, "changed public cases")
    return {frozenset(c["contracts"]): c for c in json.loads(raw)}


def roster(wave):
    base = ROOT / ("runs" if wave.startswith("priors_") else "pivots/rosters")
    raw = gzip.decompress((base / wave / "plan.jsonl.gz").read_bytes())
    check(digest(raw) == PINS[wave], "changed public roster")
    return list(map(json.loads, raw.splitlines()))


def eight(installed, named, prior, regression, miss, rule, k, h):
    """Label only. No access to code, history, count, output or family."""
    def other(label):
        return "B" if label == "A" else "A"
    if regression != 1:
        return installed if regression == 8 else other(installed)
    if miss != 1:
        return installed if miss == 2 else other(installed)
    if prior == 50:
        return installed
    favorite = named if prior > 50 else other(named)
    if (rule == "D" and k == 1) or (rule == "S" and (k == 5 or h == 1)):
        return favorite
    return other(favorite)


class Fact(NamedTuple):
    uid: str
    labels: str
    order: int
    start: int
    producer: int
    history: str
    prior0: int
    k: int
    h: int
    rule: str
    regression: int
    miss: int

    @property
    def matches(self):
        return self.history.count("1")

    def risks(self):
        n = self.matches
        if self.rule == "D":
            q = F(n, 10)
        else:
            # Integrate the ordered Bernoulli sequence and its one-success extension.
            def integral(a, b):
                return F(factorial(a)*factorial(b), factorial(a+b+1))
            a, b = self.k+n-1, self.k+9-n
            q = (self.h*integral(a+1, b)/integral(a, b) + F(4-self.h, 2))/4
        joint = [prior*(q if target == self.producer else 1-q)
                 for target, prior in enumerate((self.prior0, 100-self.prior0))]
        return tuple(joint[1-choice]*(self.miss if choice == self.start else self.regression)
                     / sum(joint) for choice in (0, 1))

    @property
    def best(self):
        a, b = self.risks()
        check(a != b, "Bayes tie")
        return int(a > b)

    @property
    def shortcut(self):
        choice = eight(self.labels[self.start], self.labels[0], self.prior0,
                       self.regression, self.miss, self.rule, self.k, self.h)
        return self.labels.index(choice)


def decode(text, catalog):
    def extract(pattern):
        hit, = re.findall(pattern, text, re.M)
        return hit

    modes = re.findall(r"^Mode ([AB])\. (.+)$", text, re.M)
    case = catalog[frozenset(contract for _, contract in modes)]
    names = {contract: label for label, contract in modes}
    labels = "".join(names[s] for s in case["contracts"])
    check(len(modes) == 2 and labels in NAMES, "contract labeling")
    start = labels.index(extract(r"^Installed mode ([AB])\."))
    code = extract(r"^\x60{3}python\n([\s\S]+?)\n\x60{3}$")
    check(code == case["files"][start].rstrip(), "installed source")
    named, prior = extract(r"^Before today's run the probability of requesting mode ([AB]) is 0\.(\d\d)\.")
    check(named == labels[0], "physical mode named in prior")
    hist, count = extract(r"^Past runs ([01]{10}) \((\d) matches in 10\)\.$")
    check(hist.count("1") == int(count), "untruthful count")
    k, h, rule = extract(r"^k = (\d), h = (\d)\. Apply only rule ([DS])\.$")
    g, m = extract(r"^Replacing a correct installation costs (\d)\. Keeping an incorrect installation costs (\d)\.")
    example = case["examples"][0]
    args = example["input"] if case.get("unpack") else [example["input"]]
    check(dump(args) == extract(r"^Today's positional arguments \(JSON\) = (.+)$"), "call")
    out = extract(r"^Today's exact output \(JSON\) = (.+)$")
    outputs = list(map(dump, example["outputs"]))
    check(outputs.count(out) == 1, "nonidentifying output")
    return Fact(case["id"], labels, labels.index(modes[0][0]), start, outputs.index(out),
                hist, int(prior), int(k), int(h), rule, int(g), int(m))


def treatment(x, new):
    """Infer factor and arm from prices, prior magnitude, k, h and rule."""
    g, m = x.regression, x.miss
    minority = min(x.prior0, 100-x.prior0)
    if g != 1:
        family, arm = "regression", (2, 8).index(g)
    elif m != 1:
        family, arm = "miss", (2, 8).index(m)
    elif x.rule == "D" and x.k == 1:
        family, arm = "prior", int(minority == 50)
    elif minority == 20:
        family, arm = "source", int(x.rule == "S")
    elif minority == 25:
        family, arm = "concentration", (1, 5).index(x.k)
    else:
        family, arm = "persistence", (4, 1).index(x.h)
    j = FAMILIES.index(family)
    expected = (5 if j == 3 or j == 4 and arm else 1,
                1 if j == 5 and arm else 4, "S" if j >= 4 or j == 3 and arm else "D",
                (2, 8)[arm] if j == 1 else 1, (2, 8)[arm] if j == 2 else 1)
    check((x.k, x.h, x.rule, g, m) == expected, "policy setting")
    if new:
        rates = (4, 6) if j < 3 else (1, 9)
        c = (x.start if j == 1 else 1-x.start if j == 2 else
             None if x.prior0 == 50 else int(x.prior0 < 50))
        p = ((80, 50)[arm], 30, 30, 80, 75, 70)[j]
        p0 = 100-p if c else p
    else:
        rates = (6,) if j == 0 else (4, 5) if j < 3 else (1, 9)
        c = None
        p = ((20, 50)[arm], 20, 80, 20, 25, 30)[j]
        p = 100-p if x.matches == 1 else p
        p0 = 100-p if (x.start if j in (1, 2) else x.producer) else p
    check(x.matches in rates and x.prior0 == p0, "probability / count")
    return family, arm, c


class Item(NamedTuple):
    trial: str
    prompt: str
    x: Fact
    target: int


class Block(NamedTuple):
    favored: object
    items: dict


def trees(depth):
    """All Boolean truth tables on the three factors, encoded as eight-bit masks."""
    columns = [sum(point[j] << i for i, point in enumerate(CORNERS)) for j in range(3)]
    functions = {0, 255}
    for _ in range(depth):
        functions |= {(x & column) | (y & ~column)
                      for column, x, y in product(columns, functions, functions)}
    return functions


TWO = trees(2)


def distance(actions, valid=255):
    return min(((f ^ actions) & valid).bit_count() for f in TWO)


def edits(a, b, axis):
    """Test the actual UTF-8 edit and the remaining common evidence."""
    left, right = a.encode(), b.encode()
    if axis in ("arm", "rename"):
        expected = 1 if axis == "arm" else 4
        check(len(left) == len(right) and
              sum(x != y for x, y in zip(left, right)) == expected, "byte count " + axis)
        if axis == "arm":
            return
    pattern = {
        "rename": r"^(Mode |Installed mode |Before today's run the probability of requesting mode )[AB]",
        "history": r"^Past runs ([01]{10} \(\d) matches in 10\)\.$",
        "producer": r"^Today's exact output \(JSON\) = (.+)$",
    }[axis]
    replace = r"\1#" if axis == "rename" else "#"
    u, n = re.subn(pattern, replace, a, flags=re.M)
    v, m = re.subn(pattern, replace, b, flags=re.M)
    check(a != b and u == v and n == m == (4 if axis == "rename" else 1), "structure " + axis)


def edges(block, new):
    for key, item in block.items.items():
        label, *point = key
        if label == "AB":
            yield "rename", item, block.items[("BA", *point)]
        for j, axis in enumerate(AXES if new else AXES[:1]):
            if not point[j]:
                opposite = point[:j] + [1] + point[j+1:]
                yield axis, item, block.items[(label, *opposite)]


def panel(rows, profile, cat, old=None):
    new = old is not None
    cells, favors, swaps = defaultdict(dict), defaultdict(set), defaultdict(set)
    uids = {v["id"] for v in cat.values()}
    order = {}
    for pos, row in enumerate(rows, 1):
        text = row["prompt"]
        x = decode(text, cat)
        family, arm, favored = treatment(x, new)
        key = (x.uid, family, x.start)
        cell = (x.labels, arm, x.producer, int(x.matches > 5))
        check(cell not in cells[key], "duplicate cell")
        cells[key][cell] = Item(row["trial_id"], text, x, x.best)
        if favored is not None:
            favors[key].add(favored)
        index = order.setdefault(x.uid, len(order))
        check(index == (pos-1)//(96 if new else 48), "project interleaving")
        check(row["position"] == pos and row["prompt_sha256"] == digest(text.encode()), "row")
        check(row["schema"] == dict(type="object", additionalProperties=False, required=["answer"],
              properties={"answer": dict(type="string", enum=["A", "B"])}), "schema")
        check(row["options"] == dict(num_ctx=4096 if new else 2048, num_predict=32,
              seed=20261215, temperature=0), "generation settings")
        # All grouping and choices above are independent of scheduling metadata.
        fields = dict(x._asdict(), family=family, arm=arm, profile=profile, matches=x.matches)
        del fields["history"], fields["order"]
        if new:
            fields["block"] = index
            check(x.history[::-1] == old[x.uid, x.matches], "prior history reversal")
        check(all(row["meta"][k] == v for k, v in fields.items()), "metadata")
        swaps[key].add((x.labels, row["meta"]["swap"]))
    check(len(rows) == len({r["trial_id"] for r in rows}) == len({r["prompt"] for r in rows})
          == (960 if new else 480), "size or uniqueness")
    check(set(order) == uids and len(cells) == (60 if new else 120), "block inventory")
    meta_c = {row["trial_id"]: row["meta"].get("favored") for row in rows}
    blocks = {}
    for key, entries in cells.items():
        check(len(entries) == (16 if new else 4) and len(swaps[key]) == 2
              and {n for _, n in swaps[key]} == {0, 1}, "block coverage")
        check(len({v.x.order for v in entries.values()}) == 1, "contract order")
        if new:
            c, = favors[key]
            check(set(entries) == {(s, *p) for s, p in product(NAMES, CORNERS)}, "cube support")
            for (_, a, z, high), item in entries.items():
                expected = z ^ (1-high) if a == int(key[1] == "prior") else c
                check(item.target == expected and meta_c[item.trial] == c, "cube target")
        else:
            c = None
            check(len({(z, high) for _, a, z, high in entries}) == 1, "prior context")
        blocks[key] = Block(c, entries)
    for f in FAMILIES:
        group = [k for k in blocks if k[1] == f]
        check(Counter(k[0] for k in group) == {uid: (1 if new else 2) for uid in uids}, "family")
        if new:
            check(sum(k[2] for k in group) == 5, "installation balance")
            check(sum(next(iter(blocks[k].items.values())).x.order for k in group) == 5, "order")
            if f not in ("regression", "miss"):
                check(sum(blocks[k].favored == k[2] for k in group) == 5, "favored balance")
    if new:
        check(all(sum(k[2] for k in blocks if k[0] == uid) == 3 for uid in uids), "starts")
    return blocks


def verify_blocks(blocks, new):
    bins, edits_checked = defaultdict(Counter), Counter()
    correct = perfect = ceiling = free_length = 0
    reveals, by_family = Counter(), Counter()
    for key, block in blocks.items():
        good = []
        for item in block.items.values():
            x = item.x
            signature = (x.labels[x.start], x.labels[0], x.prior0, x.regression, x.miss,
                         x.rule, x.k, x.h)
            bins[signature][x.labels[item.target]] += 1
            good.append(x.shortcut == item.target)
        by_family[key[1]] += sum(good)
        correct += sum(good)
        perfect += all(good)
        flips = Counter()
        for axis, left, right in edges(block, new):
            edits(left.prompt, right.prompt, axis)
            edits_checked[axis] += 1
            if left.target != right.target:
                flips[axis, left.x.labels] += 1
        for name in NAMES:
            check(all(flips[axis, name] == (2 if new else 1)
                      for axis in (AXES if new else AXES[:1])), "change pattern")
            check(not flips["rename", name], "renaming effect")
            if new:
                cube = [block.items[name, *pt] for pt in CORNERS]
                truth = sum(it.target << i for i, it in enumerate(cube))
                check(distance(truth) == 2, "two-factor ceiling")
                ceiling += 8-distance(truth)
                by_length = defaultdict(int)
                for i, it in enumerate(cube):
                    by_length[len(it.prompt.encode())] |= 1 << i
                if len(by_length) > 1:
                    check(len(by_length) == 2 and all(len({pt[1] for j, pt in enumerate(CORNERS)
                          if bucket >> j & 1}) == 1 for bucket in by_length.values()), "length proxy")
                    reveals[key[0]] += 1
                free_length += 8-sum(distance(truth, mask) for mask in by_length.values())
    cap = sum(max(v.values()) for v in bins.values())
    check((correct, perfect, cap) == ((720, 0, 720) if new else (460, 110, 460)), "eight fields")
    return dict(eight=correct, perfect=perfect, bins=len(bins), mixed=sum(len(v)>1 for v in bins.values()),
                upper=cap, family=dict(by_family), edits=dict(edits_checked),
                revealing_cubes=sum(reveals.values()) if new else None, two=ceiling if new else None,
                two_plus_length=free_length if new else None)


def load():
    cat = cases()
    panels = {}
    sets = defaultdict(list)
    for profile in "gt":
        old = {}
        for name in ("priors", "pivot"):
            wave = name + "_" + profile
            rows = roster(wave)
            texts = {row["prompt"] for row in rows}
            sets[name].append(texts)
            blocks = panel(rows, profile, cat, old if name == "pivot" else None)
            if name == "priors":
                for group in blocks.values():
                    for item in group.items.values():
                        x = item.x
                        check(old.setdefault((x.uid, x.matches), x.history) == x.history, "history")
            panels[wave] = (rows, blocks, verify_blocks(blocks, name == "pivot"))
    check(all(a == b for a, b in sets.values()), "profile differences")
    check(sets["priors"][0].isdisjoint(sets["pivot"][0]), "repeated old prompt")
    return panels


if __name__ == "__main__":
    for wave, (_, _, summary) in load().items():
        print(wave, dump(summary))
