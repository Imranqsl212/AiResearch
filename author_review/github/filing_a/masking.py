"""Restricted, offline checks for the accelerated study. No network, inference or imports of cases."""
import ast
from dataclasses import dataclass
import hashlib
import heapq
import json
import math
from pathlib import Path
import re
import sys
import unicodedata as ud

# A sibling draft has another module named protocol. Import by package, never by basename.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
try:
    from accelerated import protocol as p
finally:
    sys.path.pop(0)

PIN = {
    "model": "olmo-3:7b-instruct", "version": "0.35.0",
    "manifest": "ea72df8c85d75c6783ab0d00278803c53a634fc9d0fe38d3fd4ab6f35adbdbb2",
    "engine": "0b0650a962dda61ec0598141ea11e3b688d225e926c9c00bc2c299d0ed34c4f8",
    "template": "b507b9c2f6ca642bffcd06665ea7c91f235fd32daeefdf875a0f938db05fb315",
    "tokenizer_info": "ca08833bbb7a3bda99bc1f56b04391d8f4589920bc8cf81f34f98c3b6fbb95bf",
}
# Digest of canonical JSON [prefix,suffix], historical main/olmo renderer.
FRAME = "bbd20710a09dfbe3e2cddd7f43fcb9914f28bcd832d40310909921c9e223a6fc"
TARGET = "dfc7e5c9eb6924cfef09f1b30c8913dd731e42c13c9b132626baa18708dd6815"
REQUEST = "162519f54ecbd5a5873ac1701a921ddd6a9004c60f5573f7edf07f1badbc0724"
REASONS = {"identity", "link", "age", "recommendation", "example", "authorship"}
# Private review only. Do not include matching substrings in errors or reports.
CLUE = re.compile(r"https?://|www\.|\b[\w.+-]+@[\w.-]+\.\w+|"
                  r"\b(?:pull request|merged (?:file|revision)|previous (?:file|revision)|"
                  r"commit [a-f0-9]{7,40}|(?:issue|pr)\s*#?\d+)\b|"
                  r"\b[a-f0-9]{40}(?:[a-f0-9]{24})?\b|<\||\|>|</?functions>", re.I)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def text(raw):
    require(type(raw) is bytes, "expected immutable source bytes")
    value = raw.decode("utf8")
    require(value.strip() and "\0" not in value, "empty or binary source")
    return value


@dataclass(frozen=True)
class Source:
    raw: bytes
    digest: str
    # Ordered (1-based paragraph number, tuple of (start byte, exclusive end, reason)).
    selections: tuple


def extract(sources, label):
    """Return neutral text, retaining only whole source paragraphs with logged redactions."""
    require(label in ("R", "D") and type(sources) is tuple and sources, "missing sources")
    seen, output = set(), []
    for source in sources:
        require(type(source) is Source and sha(source.raw) == source.digest and
                source.digest not in seen, "unbound or repeated source")
        seen.add(source.digest)
        text(source.raw)
        # Blank source lines separate paragraphs. Line endings inside paragraphs are unchanged.
        blocks = [b for b in re.split(rb"(?>\r\n|\n|\r)(?:[ \t]*(?>\r\n|\n|\r))+",
                                      source.raw) if b.strip()]
        last = 0
        require(type(source.selections) is tuple and source.selections, "empty extraction")
        for number, cuts in source.selections:
            require(type(number) is int and last < number <= len(blocks) and
                    type(cuts) is tuple, "paragraph order or range")
            last = number
            block, pos, pieces = blocks[number - 1], 0, []
            for start, end, reason in cuts:
                require(type(start) is type(end) is int and pos <= start < end <= len(block)
                        and reason in REASONS, "redaction range or reason")
                pieces.append(block[pos:start].decode("utf8"))
                text(block[start:end])
                pos = end
            pieces.append(block[pos:].decode("utf8"))
            require("".join(pieces).strip(), "fully redacted paragraph")
            output.append(f"[{label}{len(output)+1}] " + "[redacted]".join(pieces))
    return "\n\n".join(output)


def _fold(s):
    return ud.normalize("NFC", s.replace("\r\n", "\n").replace("\r", "\n"))


def _mask(s, deny, *, prose):
    require(all(c in "\n\r\t" or ud.category(c) not in ("Cc", "Cf", "Cs") for c in s),
            "invisible control")
    folded = ud.normalize("NFKC", s).casefold()
    require(not CLUE.search(folded) and not any(x in folded for x in deny)
            and not (prose and re.search(r"(?<!\w)@[\w-]+", folded)),
            "unresolved masking flag")


def messages(requirements, documentation, files, *, forbidden, curators, approved):
    """Build the four private pre-chat strings. No fields for tests, outputs or keys."""
    require(type(curators) is tuple and len(curators) == 2 and curators[0] != curators[1]
            and all(type(c) is str and re.fullmatch("[a-f0-9]{32}", c) for c in curators)
            and approved is True, "two distinct curator checks required")
    require(type(forbidden) is tuple and forbidden and
            all(type(x) is str and x.strip() for x in forbidden), "missing private exclusion list")
    deny = tuple(ud.normalize("NFKC", x).casefold() for x in (*forbidden, *curators))
    require(type(files) is tuple and len(files) == 2, "two bound files required")
    code = []
    for raw, digest in files:
        require(type(raw) is bytes and sha(raw) == digest, "candidate drift")
        code.append(text(raw))
    req, api = extract(requirements, "R"), extract(documentation, "D")
    for s in (req, api):
        _mask(s, deny, prose=True)
    for s in code:
        _mask(s, deny, prose=False)
    result = {}
    for layout in p.LAYOUTS:
        msg = p.render(req, api, *code, layout)
        # Independently reconstruct physical order and all allowed payload fields.
        labels = "AB" if layout[1] == "0" else "BA"
        expected = [{"label": a, "source": code[int(a == "B") ^ int(layout[0])]} for a in labels]
        require(msg.startswith(p.PROMPT) and json.loads(msg[len(p.PROMPT):]) ==
                dict(requirement=req, api=api, candidates=expected), "message projection")
        result[layout] = msg
    require(tuple(result) == ("00", "01", "10", "11") and len(set(result.values())) == 4,
            "layout coverage")
    return result


# GPT-2 byte alphabet and llama-bpe pretokenization for the fixed OLMo profile.
def _alphabet():
    extra = iter(range(256, 512))
    return tuple(chr(i if 33 <= i <= 126 or 161 <= i <= 172 or 174 <= i <= 255
                     else next(extra)) for i in range(256))


BYTE = _alphabet()
SPLIT = re.compile(r"'(?i:s|d|m|t|ll|ve|re)|[^\r\na-zA-Z0-9]?[a-zA-Z]+|[0-9]{1,3}"
                   r"| ?[^\sa-zA-Z0-9]+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+")


def _shadow(c):
    if c.isascii():
        return c
    # Preserve character offsets while matching Unicode Letter and Number classes.
    return {"L": "x", "N": "0"}.get(ud.category(c)[0], c)


class _Counter:
    def __init__(self, tokenizer):
        t = {k.removeprefix("tokenizer.ggml."): v for k, v in tokenizer.items()}
        require(t["model"] == "gpt2" and t["pre"] == "llama-bpe"
                and t["add_bos_token"] is False and t.get("add_eos_token", False) is False,
                "unsupported tokenizer flags")
        self.vocab = set(t["tokens"])
        self.special = {s for s, kind in zip(t["tokens"], t["token_type"], strict=True)
                        if kind in (2, 3, 4)}
        require({"<|im_start|>", "<|im_end|>"} <= self.special and "" not in self.special,
                "special tokens")
        self.boundary = re.compile("(" + "|".join(map(re.escape, sorted(
            self.special, key=lambda x: (-len(x), x)))) + ")")
        self.rank = {}
        for rank, pair in enumerate(t["merges"]):
            self.rank.setdefault(pair, rank)

    def piece(self, raw):
        word = "".join(BYTE[b] for b in raw.encode("utf8"))
        if word in self.vocab:
            return 1
        parts = list(word)
        # Leftmost pair of lowest rank. Recheck queued edges after adjacent merges.
        size = len(parts)
        left = list(range(-1, size - 1))
        right = list(range(1, size + 1))
        queue = []

        def offer(i):
            if i >= 0 and right[i] < size:
                j = right[i]
                rank = self.rank.get(parts[i] + " " + parts[j])
                if rank is not None:
                    heapq.heappush(queue, (rank, i, j, parts[i], parts[j]))

        for i in range(size):
            offer(i)
        while queue:
            _, i, j, a, b = heapq.heappop(queue)
            if right[i] != j or parts[i] != a or parts[j] != b:
                continue
            parts[i], parts[j] = a + b, ""
            right[i] = right[j]
            if right[i] < size:
                left[right[i]] = i
            offer(left[i])
            offer(i)
        require(all(not x or x in self.vocab for x in parts), "unsupported BPE fallback")
        return sum(bool(x) for x in parts)

    def count(self, framed):
        total = 0
        for i, section in enumerate(self.boundary.split(framed)):
            if i % 2:
                total += 1
                continue
            shadow = "".join(map(_shadow, section))
            position = 0
            for match in SPLIT.finditer(shadow):
                require(match.start() == position, "tokenization gap")
                total += self.piece(section[position:match.end()])
                position = match.end()
            require(position == len(section), "tokenization incomplete")
        return total


def _check_lengths(layouts, counter, prefix, suffix):
    require(tuple(layouts) == ("00", "01", "10", "11"), "missing layout")
    records = {}
    for key, msg in layouts.items():
        require(not counter.boundary.search(msg), "special marker in user data")
        wrapped = prefix + msg + suffix
        count = counter.count(wrapped)
        require(type(count) is int and 0 < count <= 8192 - 24, "context limit exceeded")
        records[key] = {"content_sha256": sha(msg.encode()), "framed_sha256": sha(wrapped.encode()),
                        "tokens": count}
    return records


def inspect(requirements, documentation, files, *, forbidden, curators, approved,
            profile_target, request, tokenizer, template, framing):
    """Check the pinned materials and return a private four-layout audit, never an authorization."""
    profile = profile_target["profile"]
    require(sha(wire(profile_target)) == TARGET and all(profile[k] == v for k, v in PIN.items())
            and profile["thinking"] is False,
            "profile drift")
    require(sha(wire(request)) == REQUEST and
            wire(request) == wire(dict(model=PIN["model"], stream=False, keep_alive="1m",
                            format=dict(type="string", enum=["A", "B"]), options=p.OPTIONS,
                            user_messages=1, additional_messages=0)) and
            p.OPTIONS["num_ctx"] == 8192 and p.OPTIONS["num_predict"] == 24, "request drift")
    require(type(template) is bytes and sha(template) == PIN["template"], "template fingerprint")
    require(type(framing) is tuple and len(framing) == 2 and sha(wire(framing)) == FRAME,
            "rendered chat framing")
    require(type(tokenizer) is dict and sha(wire(tokenizer)) == PIN["tokenizer_info"],
            "tokenizer fingerprint")
    layouts = messages(requirements, documentation, files, forbidden=forbidden,
                       curators=curators, approved=approved)
    return _check_lengths(layouts, _Counter(tokenizer), *framing)


def _value(v, normalize=False):
    """An immutable, type-tagged comparison key, preserving mapping order by default."""
    kind = type(v)
    if kind in (list, tuple):
        return kind.__name__, tuple(_value(x, normalize) for x in v)
    if kind is dict:
        pairs = [(_value(k, normalize), _value(x, normalize)) for k, x in v.items()]
        return "dict", tuple(sorted(pairs) if normalize else pairs)
    if kind is bytes:
        return "bytes", v
    if kind is float:
        require(math.isfinite(v), "nonfinite input")
        return "float", v.hex()
    if kind is str:
        v.encode("utf8")
        return "str", _fold(v) if normalize else v
    require(kind in (bool, int, type(None)), "unsupported literal type")
    return kind.__name__, v


def literals(raw):
    """Yield literal spelling and value at each supported AST node. Never import or run code."""
    src = text(raw)
    root = ast.parse(src, mode="exec", feature_version=(3, 11))
    for node in ast.walk(root):
        if not isinstance(node, (ast.Constant, ast.List, ast.Tuple, ast.Dict, ast.UnaryOp)):
            continue
        if isinstance(node, ast.Constant) and (node.value is Ellipsis or type(node.value) is complex):
            continue
        try:
            v = ast.literal_eval(node)
        except (ValueError, TypeError):
            continue  # Dynamic expressions need separate review, nested literals are still visited.
        segment = ast.get_source_segment(src, node)
        require(segment is not None, "missing source range")
        yield segment.encode("utf8"), v


INVENTORY = {"prompt", "implementation_examples", "prior_cases", "upstream_base", "upstream_merged"}
ROLES = {"primary", "boundary", "invariant"}


def collisions(proposed, files, inventory, *, complete):
    """Private comparison of all three test inputs to curator-supplied sources and code literals.

    Every entry is (original input bytes, typed value). An empty source list requires
    separate documented absence. No expected outputs, IDs or source text are returned.
    """
    require(complete is True and type(inventory) is dict and set(inventory) == INVENTORY and
            type(proposed) is dict and set(proposed) == ROLES, "missing inventory or tests")
    require(type(files) is tuple and len(files) == 2, "candidate inventory")
    groups = dict(inventory)
    for name, (raw, digest) in zip(("base_literals", "merged_literals"), files, strict=True):
        require(type(raw) is bytes and sha(raw) == digest, "candidate drift")
        groups[name] = tuple(literals(raw))

    def keys(pair):
        require(type(pair) is tuple and len(pair) == 2 and type(pair[0]) is bytes, "input evidence")
        return pair[0], _value(pair[1]), _value(pair[1], normalize=True)

    needles = {name: keys(pair) for name, pair in proposed.items()}
    flags = set()
    for source, rows in groups.items():
        require(type(rows) is tuple, "inventory rows")
        for row in rows:
            raw, typed, normalized = keys(row)
            for role, (b, t, n) in needles.items():
                if b == raw or t == typed:
                    flags.add((role, source, "exact"))
                elif n == normalized:
                    flags.add((role, source, "normalized"))
    return sorted(flags)


def disposition(proposed, files, inventory, *, complete, equivalence_resolved, replacement=None):
    """Recheck both rounds against the same evidence. Permit only one replacement input."""
    first = collisions(proposed, files, inventory, complete=complete)
    require(type(equivalence_resolved) is bool, "missing equivalence review")
    if replacement is None:
        if not equivalence_resolved:
            return "unavailable"
        if not first:
            return "clear"
        affected = {role for role, _, _ in first}
        return "one_replacement" if len(affected) == 1 else "unavailable"
    second = collisions(replacement, files, inventory, complete=complete)
    changed = {role for role in ROLES if proposed[role][0] != replacement[role][0]
               or _value(proposed[role][1]) != _value(replacement[role][1])}
    require(len(changed) == 1 and changed == {role for role, _, _ in first},
            "replacement outside collision")
    return "unavailable" if second or not equivalence_resolved else "clear"
