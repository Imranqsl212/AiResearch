"""Interpret compact arrays and transfer replies. Parse source to syntax trees only."""
import ast
from dataclasses import dataclass
import json

from .records import read, require


@dataclass(frozen=True)
class Delivery:
    kind: str
    file: str | None = None
    pairs: int | None = None
    reason: str | None = None


def target(tree, name):
    matches = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name]
    require(len(matches) == 1 and not matches[0].decorator_list, "function or decorators")
    return matches[0]


def bounds(data, node):
    lengths = [len(line) for line in data.splitlines(keepends=True)]
    return sum(lengths[:node.lineno-1]), sum(lengths[:node.end_lineno])


def parameters(fn):
    args = fn.args
    require(not any((args.posonlyargs, args.kwonlyargs, args.vararg, args.kwarg)), "parameter kind")
    return [x.arg for x in args.args], len(args.defaults)


def shape(body):
    return [ast.dump(node, include_attributes=False) for node in body]


def insert(original, entry, proposed, exact):
    """A compact patch must survive in full. An Edit fence can repeat the shown context."""
    try:
        require(0 < len(proposed) <= 8192, "function size")
        installed, incoming = ast.parse(original), ast.parse(proposed)
        was, now = target(installed, entry), target(incoming, entry)
        require(now is incoming.body[-1] and parameters(was) == parameters(now), "call shape")
        if len(incoming.body) > 1:
            require(shape(incoming.body[:-1]) == shape(installed.body[:-1]), "dependencies")
        a, b = bounds(original, was)
        c, d = bounds(proposed, now)
        fn = proposed[c:d].rstrip(b"\n\r") + b"\n"
        require(not exact or fn == proposed, "text lost in insertion")
        result = original[:a] + fn + original[b:]
        require(shape([target(ast.parse(result), entry)]) == shape([now]), "insertion drift")
        return result.decode()
    except (ValueError, SyntaxError, RecursionError, TypeError, AttributeError, OverflowError):
        return None


def decode(response):
    try:
        obj = json.loads(response)
    except (ValueError, RecursionError):
        raise ValueError("invalid JSON") from None
    require(type(obj) is list, "expected a JSON array")
    for item in obj:
        require(type(item) is list and len(item) == 2 and all(type(x) is str for x in item)
                and item[0], "expected a nonempty search string and a replacement string")
        try:
            item[0].encode()
            item[1].encode()
        except UnicodeEncodeError:
            raise ValueError("invalid Unicode") from None
    return obj


def replace(body, pairs):
    # UTF-8 fixes character boundaries. Matching the first and last byte positions
    # catches overlapping duplicates such as 'aa' in 'aaa'. Search the original only.
    spans = []
    for old, new in pairs:
        block = old.encode()
        first = body.find(block)
        require(first >= 0, "missing search text")
        require(first == body.rfind(block), "ambiguous search text")
        spans.append((first, first+len(block), new.encode()))
    cursor = len(body)
    result = bytearray(body)
    for lo, hi, data in sorted(spans, reverse=True):
        require(hi <= cursor, "overlapping search spans")
        result[lo:hi] = data
        cursor = lo
    return bytes(result)


def compact(installed, entry, end):
    require(end["finish"] in ("stop", "length"), "unrecognized finish")
    if end["finish"] == "length":
        return Delivery("truncated", reason="incomplete reply")
    try:
        pairs = decode(end["response"])
    except ValueError as exc:
        return Delivery("invalid", reason=str(exc))
    if not pairs:
        return Delivery("keep", installed, 0)
    original = installed.encode()
    lo, hi = bounds(original, target(ast.parse(original), entry))
    require(original[hi-1:hi] == b"\n" and b"\r" not in original[lo:hi], "installed lines")
    try:
        body = replace(original[lo:hi-1], pairs)
    except ValueError as exc:
        return Delivery("location", pairs=len(pairs), reason=str(exc))
    result = insert(original, entry, body+b"\n", True)
    if result is None:
        return Delivery("rejected", pairs=len(pairs), reason="inadmissible splice")
    return Delivery("same" if result == installed else "change", result, len(pairs))


def edit(installed, entry, end):
    """Parse the archived English KEEP or a single Python fence line by line."""
    if end["finish"] != "stop":
        return Delivery("invalid")
    text = end["response"].strip()
    if text == "KEEP":
        return Delivery("keep", installed)
    fence = chr(96) * 3
    opening, _, rest = text.partition("\n")
    body, _, closing = rest.rpartition("\n")
    body = body.removesuffix("\r")
    if (opening.removesuffix("\r").rstrip(" \t") not in (fence, fence+"python")
            or closing != fence or not body.strip() or fence in body):
        return Delivery("invalid")
    result = insert(installed.encode(), entry, body.encode()+b"\n", False)
    if result is None:
        return Delivery("rejected")
    return Delivery("same" if result == installed else "change", result)


def one(labels, end):
    if end["finish"] == "stop":
        try:
            answer = read(end["response"].strip())
        except (ValueError, RecursionError):
            return None
        for side, label in enumerate(labels):
            if answer == {"answer": label}:
                return side
    return None
