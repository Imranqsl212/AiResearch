"""Check exact, minimum-byte literal patches for the pinned Python excerpts."""
from array import array
import ast
from difflib import SequenceMatcher
from itertools import accumulate
import json
from pathlib import Path

from ..upstream import splice
from .patch import deliver, split


def wire(pairs):
    return json.dumps(pairs, ensure_ascii=False, separators=(",", ":"))


def byte_costs(text):
    # Quotes cost two bytes per string and are charged in the pair overhead.
    return list(accumulate((len(wire(c).encode()) - 2 for c in text), initial=0))


def unique_ends(s):
    """Exclusive end of the shortest unique search starting here, or len(s)+1."""
    ends = []
    for start in range(len(s)):
        low, high = start, len(s) + 1
        while high - low > 1:
            mid = (low + high) // 2
            needle = s[start:mid]
            if s.find(needle) == s.rfind(needle):
                high = mid
            else:
                low = mid
        ends.append(high)
    return ends


def shortest(s, t):
    """Minimize compact UTF-8 JSON length. Only the witness generator sees t."""
    if s == t:
        return []
    if not s:
        raise ValueError("no nonempty search text")
    m, n = len(s), len(t)
    ends = unique_ends(s)
    a, b = byte_costs(s), byte_costs(t)
    # One full replacement bounds all finite continuation costs on this grid.
    infinity = a[m] + b[n] + 9
    # F(i,j) = minimum remaining pair costs + escaped prefix lengths a[i]+b[j].
    # R(i,j) = min F(k,l) over k >= i and l >= j. Keep just two rows of F.
    rect = [None] * m + [array("I", [a[m]+b[n]]) * (n+1)]
    below = [infinity] * n + [a[m]+b[n]]
    for i in range(m-1, -1, -1):
        copy_credit = 2 * (a[i+1] - a[i])
        bottom = rect[i+1]
        change = rect[ends[i]] if ends[i] <= m else None
        row = array("I", [infinity]) * (n+1)
        f = [infinity] * (n+1)
        right = infinity
        for j in range(n, -1, -1):
            cost = change[j] + 8 if change is not None else infinity
            if (j < n and s[i] == t[j] and below[j+1] < infinity and
                    below[j+1] - copy_credit < cost):
                cost = below[j+1] - copy_credit
            f[j] = cost
            if cost < right:
                right = cost
            if bottom[j] < right:
                right = bottom[j]
            row[j] = right
        rect[i], below = row, f
    # Recover a witness by scanning the possible copied prefixes. At each
    # rectangle minimum walk to an attaining cell, preferring longer searches.
    pairs = []
    i = j = 0
    while s[i:] != t[j:]:
        best = infinity
        start = None
        while i < m:
            if ends[i] <= m:
                cost = 8 + rect[ends[i]][j] - a[i] - b[j]
                if cost < best:
                    best, start = cost, (i, j)
            if j == n or s[i] != t[j]:
                break
            i, j = i+1, j+1
        if start is None:
            raise ValueError("no applicable edit")
        u, v = start
        i, j = ends[u], v
        while i < m and rect[i+1][j] == rect[i][j]:
            i += 1
        while j < n and rect[i][j+1] == rect[i][j]:
            j += 1
        pairs.append([s[u:i], t[v:j]])
    splice.check(len(wire(pairs).encode()) == 1 + below[0], "traceback cost")
    return pairs


def retain_docstring(source, target, entry):
    """Construct a separate option control with the starting documentation."""
    def parts(text):
        fn = splice.function(ast.parse(text), entry)
        splice.check(ast.get_docstring(fn) is not None, "expected function documentation")
        return splice.span(text.encode(), fn.body[0])

    prefix, _, suffix = parts(target)
    modified = (prefix + parts(source)[1] + suffix).decode()
    nodes = [splice.function(ast.parse(t), entry) for t in (target, modified)]
    for node in nodes:
        del node.body[0]
    splice.check(ast.dump(nodes[0]) == ast.dump(nodes[1]), "changed other syntax")
    return modified


def whole_lines(source, target):
    """More readable witnesses for this grid, using changed lines as anchors."""
    s, t = source.splitlines(keepends=True), target.splitlines(keepends=True)
    pairs = []
    for tag, i, j, k, l in SequenceMatcher(None, s, t, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if tag == "insert":
            splice.check(i and k and s[i-1] == t[k-1], "no preceding line")
            i, k = i-1, k-1
        pairs.append(["".join(s[i:j]), "".join(t[k:l])])
    return pairs


def verify(source, target, entry, generator):
    """Reconstruct the entire file two ways. Keep generated answers private."""
    original, goal = split(source, entry)[1], split(target, entry)[1]
    pairs = generator(original, goal)
    splice.check(sum(len(old) for old, _ in pairs) < len(original), "full rewrite")
    for edits, expected in (([], source), (pairs, target), (pairs[::-1], target)):
        reply = dict(finish="stop", response=wire(edits))
        result = deliver(source, entry, reply)
        splice.check(result.encode() == expected.encode(), "excerpt mismatch")
    # Independent right-to-left application to raw bytes without the parser.
    raw = original.encode()
    spans = []
    for old, new in pairs:
        at = raw.index(old.encode())
        splice.check(at == raw.rindex(old.encode()), "ambiguous literal")
        spans.append((at, at + len(old.encode()), new.encode()))
    boundary = len(raw)
    for begin, end, replacement in sorted(spans, reverse=True):
        splice.check(end <= boundary, "overlap")
        raw = raw[:begin] + replacement + raw[end:]
        boundary = begin
    splice.check(raw == goal.encode(), "function mismatch")
    return len(pairs), len(wire(pairs).encode())


def check_grid():
    corpus = splice.load()
    splice.check(sorted(corpus) == [f"U{i:02}" for i in range(1, 11)], "project grid")
    for uid, (case, record) in sorted(corpus.items()):
        entry = case["entry"]
        for text, variant in zip(case["files"], record["variants"], strict=True):
            splice.check(splice.digest(text.encode()) == variant["file_sha256"], "excerpt pin")
        for start in (0, 1):
            source, target = case["files"][::1 - 2*start]
            exact = verify(source, target, entry, shortest)
            lines = verify(source, target, entry, whole_lines)
            splice.check(exact[1] <= lines[1], "shorter line witness")
            same_doc = None
            if uid not in ("U01", "U02"):
                alt = retain_docstring(source, target, entry)
                same_doc = exact if alt == target else verify(source, alt, entry, shortest)
            yield dict(project=uid, start=start, pairs=exact[0], bytes=exact[1],
                       line_bytes=lines[1], line_pairs=lines[0],
                       old_doc_bytes=same_doc[1] if same_doc else None,
                       old_doc_pairs=same_doc[0] if same_doc else None)


def table(rows):
    lines = []
    for i in range(0, len(rows), 2):
        sides = rows[i:i+2]
        cells = [sides[0]["project"]]
        for stem in ("", "line_", "old_doc_"):
            lengths = [r[stem+"bytes"] for r in sides]
            counts = [r[stem+"pairs"] for r in sides]
            cells.append("—" if lengths == [None, None] else
                         " / ".join(f"{n} ({k})" for n, k in zip(lengths, counts, strict=True)))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    rows = list(check_grid())
    splice.check(table(rows) in Path(__file__).with_name("README.md").read_text(), "table drift")
    print(json.dumps(rows, indent=2))
