"""Apply literal replacements using only the installed excerpt and the reply."""
import ast
import json

from ..upstream import splice


class Invalid(ValueError):
    """Malformed or incomplete reply."""


class Location(ValueError):
    """Missing, ambiguous or overlapping search text."""


class Rejected(ValueError):
    """A proposed function violates the insertion rule."""


def decode(end):
    """An empty list means KEEP. A pair gives literal old text and new text."""
    if end["finish"] != "stop":
        raise Invalid("incomplete reply")
    if not isinstance(end["response"], str):
        raise Invalid("expected response text")
    try:
        pairs = json.loads(end["response"])
    except (ValueError, RecursionError) as exc:
        raise Invalid("invalid JSON") from exc
    if not isinstance(pairs, list):
        raise Invalid("expected a JSON array")
    for pair in pairs:
        if (not isinstance(pair, list) or len(pair) != 2 or
                not all(isinstance(text, str) for text in pair) or not pair[0]):
            raise Invalid("expected a nonempty search string and a replacement string")
        try:
            for text in pair:
                text.encode()
        except UnicodeError as exc:
            raise Invalid("invalid Unicode") from exc
    return pairs


def substitute(text, pairs):
    """Locate every search in the original text, including overlapping occurrences."""
    edits = []
    for old, new in pairs:
        start = text.find(old)
        if not old or start < 0:
            raise Location("missing search text")
        if text.find(old, start + 1) >= 0:
            raise Location("ambiguous search text")
        edits.append((start, start + len(old), new))
    out = []
    cursor = 0
    for start, stop, new in sorted(edits):
        if start < cursor:
            raise Location("overlapping search spans")
        out.extend((text[cursor:start], new))
        cursor = stop
    out.append(text[cursor:])
    return "".join(out)


def split(installed, entry):
    """The displayed function has a fixed terminal LF outside the search area."""
    raw = installed.encode()
    node = splice.function(ast.parse(raw), entry)
    before, body, after = splice.span(raw, node)
    splice.check(body.endswith(b"\n") and b"\r" not in body, "expected LF source lines")
    return (before, node, after), body[:-1].decode()


def deliver(installed, entry, end):
    """Return the inserted excerpt or raise Invalid, Location or Rejected."""
    pairs = decode(end)
    if not pairs:
        return installed
    parts, body = split(installed, entry)
    candidate = (substitute(body, pairs) + "\n").encode()
    try:
        updated = splice.splice(parts, installed.encode(), candidate)
        # A leading comment or duplicated context could silently disappear at insertion.
        splice.check(updated == parts[0] + candidate + parts[2], "lost text at splice")
    except (ValueError, SyntaxError, RecursionError, OverflowError, TypeError,
            UnicodeError, AttributeError) as exc:
        raise Rejected("inadmissible splice") from exc
    return updated.decode()
