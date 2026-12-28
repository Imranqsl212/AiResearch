"""SYNTHETIC DATA. Challenge the A-KG offline length check using a toy vocabulary.

No acquisition, no weights or engine, no request transport. Exercise the exact
draft counter code and the eight displays. This cannot establish host agreement.
"""
from hashlib import sha256
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unicodedata import category

HERE = Path(__file__).resolve().parent
V1 = HERE.parent / "author_review/github/no_experts"
BASE = "047ff355fb88069f9aa8076088d060adb4cb30b8a566e8e85845d7c3596759a2"
STAGED = "4478d656b015a3953b1ddfb89c3750efeefbc69ed4bd038bf863064160c549c7"
DISPLAY = "4ee5818f9e325c2a60c95ea81b314246996226fc00e2488113965286be449601"
TAG = "SYNTHETIC DATA"
START, END = "<|im_start|>", "<|im_end|>"
PREFIX = START + "system\n" + TAG + END + "\n" + START + "user\n"
SUFFIX = END + "\n" + START + "assistant\n"
LIMIT = 8192 - 24


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_source():
    raw = (V1/"tokens.py").read_bytes()
    # Same filename-only change as v2/build.py. No edited code is executed.
    staged = raw.replace(b'with_name("manifest.json")', b'with_name("design.json")')
    require(sha256(raw).hexdigest() == BASE and sha256(staged).hexdigest() == STAGED,
            "draft counter changed")
    require(sha256((HERE/"v2/protocol.py").read_bytes()).hexdigest() == DISPLAY,
            "display source changed")


check_source()
sys.path[:0] = [str(HERE), str(V1)]
from v2 import protocol
import tokens
del sys.path[:2]
require(Path(tokens.__file__).resolve() == V1/"tokens.py" and
        Path(protocol.__file__).resolve() == HERE/"v2/protocol.py", "unexpected imports")


def word(data):
    """Reference byte encoding using an explicit list of the omitted code points."""
    holes = (*range(33), *range(127, 161), 173)
    return "".join(chr(256 + holes.index(x) if x in holes else x) for x in data)


# Includes a merge across the final punctuation and the JSON separator between
# candidates. All ranks and IDs are invented. Some inputs use a permuted rank.
PAIRS = ((b"a", b"b"), (b"b", b"c"), (b"a", b"a"), (b"aa", b"a"),
         (b" ", b"x"), (b"\r", b"\n"), (b"\xc3", b"\x9f"),
         (b"]", b'"'), (b']"', b"}"), (b']"}', b","))


def toy(pairs=PAIRS, extra=()):
    names = [word(bytes([i])) for i in range(256)]
    ranks = []
    for left, right in pairs:
        a, b = word(left), word(right)
        require(a in names and b in names, "unbuilt component")
        ranks.append(a+" "+b)
        if a+b not in names:
            names.append(a+b)
    names.extend(map(word, extra))
    require(len(set(names+[START, END])) == len(names)+2, "duplicate symbol")
    return dict(model="gpt2", pre="llama-bpe", add_bos_token=False,
                tokens=names+[START, END], token_type=[1]*len(names)+[3,4], merges=ranks)


def segments(text):
    """Independent scanner for ordinary text, without the draft's regexp or shadow."""
    i, n = 0, len(text)

    def is_letter(j):
        return j < n and category(text[j])[0] == "L"

    def is_number(j):
        return j < n and category(text[j])[0] == "N"

    def punct(j):
        return j < n and not (text[j].isspace() or is_letter(j) or is_number(j))

    while i < n:
        start = i
        c = text[i]
        # The shadow replaces every non-ASCII letter with x before contractions.
        contraction = next((s for s in ("'s","'d","'m","'t","'ll","'ve","'re")
                            if c == "'" and text[i:i+len(s)].lower() == s), None)
        if contraction:
            i += len(contraction)
        elif is_letter(i) or (not is_number(i) and c not in "\r\n" and is_letter(i+1)):
            i += 1
            while is_letter(i):
                i += 1
        elif is_number(i):
            while i-start < 3 and is_number(i):
                i += 1
        elif punct(i) or (c == " " and punct(i+1)):
            i += 1
            while punct(i):
                i += 1
            while i < n and text[i] in "\r\n":
                i += 1
        else:
            last_break = None
            while i < n and text[i].isspace():
                if text[i] in "\r\n":
                    last_break = i+1
                i += 1
            if last_break is not None:
                i = last_break
            elif i < n and i-start > 1:
                i -= 1
        require(i > start, "no progress")
        yield text[start:i]


def reference(text, meta):
    """Independently choose the minimum ranked boundary after every merge."""
    ids = {symbol: i for i, symbol in enumerate(meta["tokens"])}
    require(len(ids) == len(meta["tokens"]), "nonunique vocabulary")
    specials = [s for s,k in zip(meta["tokens"], meta["token_type"], strict=True)
                if k in (2,3,4)]
    require(all(specials), "empty special")
    ranks = {}
    for index, pair in enumerate(meta["merges"]):
        ranks.setdefault(tuple(pair.split(" ")), index)
    offset = 0
    while offset < len(text):
        matches = [(text.find(s, offset), -len(s), s) for s in specials]
        pos, _, marker = min((e for e in matches if e[0] >= 0), default=(len(text),0,None))
        for raw in segments(text[offset:pos]):
            encoded = word(raw.encode("utf8"))
            bits = list(encoded)
            if encoded in ids:
                bits = [encoded]
            else:
                while True:
                    best = min(((ranks[p], i) for i,p in enumerate(zip(bits,bits[1:]))
                                if p in ranks), default=None)
                    if best is None:
                        break
                    i = best[1]
                    bits[i:i+2] = [bits[i]+bits[i+1]]
            yield raw, tuple(ids[s] for s in bits)
        if marker is None:
            return
        yield marker, (ids[marker],)
        offset = pos + len(marker)


def trace(text, meta):
    """Observe final parts from the *unchanged* draft method in this thread."""
    counter = tokens._Counter(meta)
    ids = {s:i for i,s in enumerate(meta["tokens"])}
    require(len(ids) == len(meta["tokens"]), "nonunique vocabulary")
    emitted = []
    delimiter = counter.boundary

    def split(s):
        for n, piece in enumerate(delimiter.split(s)):
            if n % 2:
                emitted.append((piece, (ids[piece],)))
            yield piece

    def record(frame, event, result):
        if event == "return" and frame.f_code is tokens._Counter.piece.__code__:
            local = frame.f_locals
            if local["self"] is counter and result is not None:
                parts = local.get("parts", [local["word"]])
                result_ids = tuple(ids[x] for x in parts if x)
                require(len(result_ids) == result, "inconsistent return")
                emitted.append((local["raw"], result_ids))

    counter.boundary = SimpleNamespace(split=split)
    old = sys.getprofile()
    require(old is None, "run in a separate unprofiled process")
    try:
        sys.setprofile(record)
        count = counter.count(text)
    finally:
        sys.setprofile(old)
    require(sum(len(ids) for _,ids in emitted) == count == tokens._Counter(meta).count(text),
            "counter mismatch")
    return emitted


def verify_stream(text, observed, meta):
    require("".join(s for s,_ in observed) == text, "framing or input loss")
    require(observed == list(reference(text, meta)), "segments or IDs disagree")
    return tuple(j for _, ids in observed for j in ids)


def displays(padding=0):
    require(type(padding) is int and 0 <= padding <= LIMIT, "padding")
    text = ('SYNTHETIC DATA. Step on ß, 三, 𝟛 and e\u0301.\r\n"abc" \\ ' +
            "0 "*(padding//2) + "0"[:padding%2])
    case = SimpleNamespace(
        path="src/fiction/example.py", before=b"def step(value):\n    return value\n",
        after=b"def step(value):\n    return []\n",
        base_tests={}, merged_tests={"tests/test_check.py":
            b"from fiction.example import step\ndef test_added():\n    assert step(0) == []\n"},
        title="Check step", body=text, merge_sha="f"*40, pr=7, revisions=("1"*40,))
    return protocol.displays(case)[1]


def audit(messages):
    meta = toy()
    results = tokens.check_lengths(messages, tokens._Counter(meta), PREFIX, SUFFIX)
    counts = {}
    for k, msg in sorted(messages.items()):
        framed = PREFIX + msg + SUFFIX
        ids = verify_stream(framed, trace(framed,meta), meta)
        require(results[k] == dict(content_sha256=sha256(msg.encode()).hexdigest(),
                                   framed_sha256=sha256(framed.encode()).hexdigest(),
                                   tokens=len(ids), fits=len(ids) <= LIMIT), "budget disagreement")
        counts[".".join(k)] = len(ids)
    return dict(counts=counts, all_fit=all(r["fits"] for r in results.values()))


def exercise():
    short = audit(displays())
    # Every padding character costs one token in this toy vocabulary.
    n = LIMIT - max(short["counts"].values())
    edge = audit(displays(n))
    over = audit(displays(n+1))
    require(edge["all_fit"] and not over["all_fit"], "missing boundary crossing")
    return dict(origin=TAG, host_verified=False, permit_acquisition=False, limit=LIMIT,
                short=short, boundary=edge, extra=over)


if __name__ == "__main__":
    print(json.dumps(exercise(), indent=2, sort_keys=True))
