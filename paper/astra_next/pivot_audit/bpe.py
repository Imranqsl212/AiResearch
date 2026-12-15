"""Independent ASCII prompt lengths from two pinned GGUF prefixes. No inference."""
import argparse
from array import array
from collections import defaultdict
import gzip
import hashlib
import json
from pathlib import Path


BASE = Path(__file__).resolve().parents[1]
BLOBS = BASE.parents[1] / ".research-state/followup/ollama-cache/models/blobs"
# Blob digest, uncompressed public plan digest, pretokenizer, tokens, merges.
PINS = {
    "g": ("6c02683809a8dc4eb05c78d44bc63bcd707703b078998fa58829c858ab337bb0",
          "7bfe0d79260b8b90aa80ca0b59fe0110d58af4951c1ca2c9ead8a6a58b688d74",
          "dbrx", 100352, 100000),
    "t": ("85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9",
          "90bd008e7b0b2183d4feb8f60645d2fc7117b59ee39f2b4fb6f069e29c8576d1",
          "qwen2", 151936, 151387),
}


def check(ok, why):
    if not ok:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def assignments(profile):
    path = BASE / "pivots/rosters" / ("pivot_" + profile) / "plan.jsonl.gz"
    rows = []
    pin = hashlib.sha256()
    with gzip.open(path, "rb") as f:
        for i, line in enumerate(f, 1):
            pin.update(line)
            row = json.loads(line)
            check(row["position"] == i, "plan order")
            rows.append((row["prompt"], row["meta"]))
    check(len(rows) == 960 and pin.hexdigest() == PINS[profile][1], "plan inventory")
    return rows


def pieces(text, pre):
    """Left-to-right scanner for the alphabet of these particular plans."""
    check(pre in ("dbrx", "qwen2"), "unknown pretokenizer")
    check(all(c == "\n" or " " <= c <= "~" for c in text), "outside audited alphabet")
    width = 3 if pre == "dbrx" else 1
    n, i = len(text), 0
    while i < n:
        start, c = i, text[i]
        follows = text[i+1:i+2]
        suffix = None
        if c == "'":
            suffix = next((x for x in ("'s", "'t", "'ll", "'re", "'d", "'m", "'ve")
                           if text[i:i+len(x)].lower() == x), None)
        if suffix:
            i += len(suffix)
        elif c.isalpha() or (not c.isdigit() and c != "\n" and follows.isalpha()):
            i += 1
            while i < n and text[i].isalpha():
                i += 1
        elif c.isdigit():
            i += 1
            while i < n and i-start < width and text[i].isdigit():
                i += 1
        elif not c.isspace() or (c == " " and follows and
                                 not follows.isspace() and not follows.isalnum()):
            i += 1
            while i < n and not text[i].isalnum() and not text[i].isspace():
                i += 1
            while i < n and text[i] == "\n":
                i += 1
        else:
            while i < n and text[i].isspace():
                i += 1
            last = text.rfind("\n", start, i)
            if last >= 0:
                i = last+1
            elif i < n:
                i = max(start+1, i-1)
        yield text[start:i]


def metadata(prefix, profile, parts):
    """Direct keyed lookups in a pinned metadata prefix. Tensors are never mapped."""
    def uint(pos, count=8):
        check(pos+count <= len(prefix), "short GGUF prefix")
        return int.from_bytes(prefix[pos:pos+count], "little")

    def value(name, kind, element=None):
        key = ("tokenizer.ggml." + name).encode()
        marker = len(key).to_bytes(8, "little") + key
        check(prefix.count(marker) == 1, "ambiguous tokenizer key")
        p = prefix.index(marker) + len(marker)
        check(uint(p, 4) == kind, "GGUF type mismatch")
        if element is not None:
            check(kind == 9 and uint(p+4, 4) == element, "array type")
            return p+8
        return p+4

    def string(p):
        end = p+8+uint(p)
        check(end <= len(prefix), "truncated string")
        return prefix[p+8:end], end

    def sequence(key, size):
        p = value(key, 9, 8)
        check(uint(p) == size, "array size")
        p += 8
        for _ in range(size):
            item, p = string(p)
            yield item

    _, _, pre, n_vocab, n_merges = PINS[profile]
    check(prefix[:8] == b"GGUF\x03\0\0\0", "GGUF v3")
    check(string(value("model", 8))[0] == b"gpt2", "model")
    check(string(value("pre", 8))[0] == pre.encode(), "pretokenizer")
    types = value("token_type", 9, 5)
    check(uint(types) == n_vocab, "token type count")
    substrings = {w[i:j] for w in parts for i in range(len(w)) for j in range(i+1, len(w)+1)}
    decoded = {w.replace(" ", "\u0120").replace("\n", "\u010a").encode(): w for w in substrings}
    check(len(decoded) == len(substrings), "byte map")
    vocab = {}
    for index, token in enumerate(sequence("tokens", n_vocab)):
        if token in decoded:
            x = decoded[token]
            check(x not in vocab and uint(types+8+4*index, 4) == 1, "ordinary token required")
            vocab[x] = index
    ranks = {}
    for rank, pair in enumerate(sequence("merges", n_merges)):
        a, b = pair.split(b" ")
        word = decoded.get(a+b)
        if word is not None:
            check(word not in ranks and word in vocab, "nonunique merge or missing token")
            left, right = decoded[a], decoded[b]
            check(left and right and all(len(t) == 1 or t in ranks for t in (left, right)),
                  "noncausal merge ranks")
            ranks[word] = (rank, len(left))
    for word, index in vocab.items():
        if len(word) == 1:
            expected = {" ": 220, "\n": 198}.get(word, ord(word)-33)
            check(index == expected, "base alphabet")
        else:
            check(word in ranks, "unreachable token")
    return vocab, ranks


def segment(word, ranks):
    """Visit all potential substring fusions by rank. Remove cuts of live pairs."""
    active = set(range(len(word)+1))
    events = []
    for i in range(len(word)):
        for j in range(i+2, len(word)+1):
            rule = ranks.get(word[i:j])
            if rule is not None:
                rank, split = rule
                events.append((rank, i, i+split, j))
    for _, i, mid, j in sorted(events):
        if active.intersection(range(i, j+1)) == {i, mid, j}:
            active.remove(mid)
    cuts = sorted(active)
    atoms = [word[i:j] for i, j in zip(cuts, cuts[1:])]
    for x, y in zip(atoms, atoms[1:]):
        rule = ranks.get(x+y)
        check(rule is None or rule[1] != len(x), "active pair remains")
    return atoms


def measure(profile, folder):
    expected, _, pre, _, _ = PINS[profile]
    parts, rows = {}, []
    for text, _ in assignments(profile):
        words = list(pieces(text, pre))
        check("".join(words) == text and "<|" not in text, "unsupported input")
        rows.append(array("H", (parts.setdefault(w, len(parts)) for w in words)))
    with (folder / ("sha256-" + expected)).open("rb") as f:
        check(hashlib.file_digest(f, "sha256").hexdigest() == expected, "blob digest")
        f.seek(0)
        vocab, ranks = metadata(f.read(6 << 20), profile, parts)
    lengths = []
    for word in parts:
        atoms = segment(word, ranks)
        check(all(x in vocab for x in atoms), "token outside vocabulary")
        lengths.append(len(atoms))
    vector = [sum(map(lengths.__getitem__, row)) for row in rows]
    return vector, dict(parts=len(parts), vocabulary_entries=len(vocab), ranks=len(ranks),
                        count=len(vector), total=sum(vector), minimum=min(vector), maximum=max(vector),
                        sha256=sha(json.dumps(vector, separators=(",", ":")).encode()))


def capacities(profile, vector):
    """Optional design-only check. Give each exact length class its own tree."""
    cubes = defaultdict(dict)
    for (text, m), length in zip(assignments(profile), vector, strict=True):
        cube = cubes[m["uid"], m["family"], m["labels"]]
        a, z, high = m["arm"], m["producer"], int(m["matches"] > 5)
        y = z ^ (1-high) if a == int(m["family"] == "prior") else m["favored"]
        cube[4*a+2*z+high] = y, len(text.encode()), length
    check(len(cubes) == 120 and all(len(v) == 8 for v in cubes.values()), "cube coverage")
    trees = {0, 255}
    for _ in range(2):
        trees |= {(x & col) | (y & ~col) for col in (0xaa, 0xcc, 0xf0)
                  for x in trees for y in trees}
    check(len(trees) == 62, "tree masks")
    totals = {}
    for field, cols in (("none", ()), ("bytes", (1,)), ("tokens", (2,)), ("tokens_and_bytes", (1, 2))):
        correct = equal = 0
        revealing = defaultdict(int)
        for (uid, _, _), cube in cubes.items():
            truth = sum(cell[0] << i for i, cell in cube.items())
            masks = defaultdict(int)
            for i, cell in cube.items():
                masks[tuple(cell[j] for j in cols)] |= 1 << i
            if len(masks) == 1:
                equal += 1
            else:
                # z is the middle bit of the corner index.
                check(set(masks.values()) == {0x33, 0xcc}, "unexpected partition")
                revealing[uid] += 1
            best = 8 - sum(min(((x ^ truth) & mask).bit_count() for x in trees)
                           for mask in masks.values())
            check(best == (6 if len(masks) == 1 else 8), "tree ceiling")
            correct += best
        check(all(n == 12 for n in revealing.values()), "within-project variation")
        totals[field] = dict(two_read=correct, equal_length_cubes=equal,
                             producer_revealed=sorted(revealing))
    return totals


def self_test():
    s = "We'll pay 1234.\n  x"
    check(list(pieces(s, "dbrx")) == ["We", "'ll", " pay", " ", "123", "4", ".\n", " ", " x"],
          "lexical controls")
    check(list(pieces("123", "qwen2")) == list("123"), "digit control")
    check(segment("aaaaa", {"aa": (0, 1), "aaaa": (1, 2)}) == ["aaaa", "a"], "overlap")
    check(segment("abcd", {"bc": (0, 1), "ab": (1, 1), "cd": (2, 1)}) == ["a", "bc", "d"],
          "rank competition")


def verify(blobs=BLOBS):
    self_test()
    # Finish independent counting for both profiles before opening the reference.
    counted = {p: measure(p, blobs) for p in PINS}
    raw = (BASE / "pivots/lengths.json").read_bytes()
    reference = json.loads(raw)
    check(set(reference) == set(PINS), "reference waves")
    report = {}
    for p, (actual, stats) in counted.items():
        check(len(reference[p]) == len(actual), "reference length")
        wrong = [i for i, (a, b) in enumerate(zip(actual, reference[p], strict=True), 1)
                 if type(b) is not int or a != b]
        check(not wrong, f"{p}: {len(wrong)} discrepancies, first positions {wrong[:8]}")
        report[p] = dict(stats, mismatches=len(wrong), **capacities(p, actual))
    check(sha(raw) == "fb2f6c169dc769fa4aa039f6bca59eb054697ce3a11984e6b23316d4a6c9833d",
          "reference archive digest")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--blobs", type=Path, default=BLOBS, help="directory of pinned GGUF layers")
    parser.add_argument("--self-test", action="store_true", help="synthetic tests without model files")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("Synthetic checks passed")
    else:
        print(json.dumps(verify(args.blobs), sort_keys=True, indent=2))
