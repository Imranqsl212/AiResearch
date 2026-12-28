"""Pure grouping of curator-screened structural entries under rule 6.

Curators establish prior exposure, coverage, revision provenance and explicit
links before this step. There is no input for test availability or outcomes.
"""
from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256

if __package__:
    from .chronology import _utc
    from .protocol import require
    from .revision import _oid
else:
    from chronology import _utc
    from protocol import require
    from revision import _oid


@dataclass(frozen=True)
class Entry:
    repo: int
    pr: int
    issue: int
    merged: datetime
    merge_sha: str
    revisions: tuple[str, ...]  # Implementation commits only, never shared ancestors.
    before: bytes
    after: bytes


def _digest(source):
    require(type(source) is bytes and b"\0" not in source, "expected UTF-8 bytes")
    source.decode("utf-8")
    return sha256(source.replace(b"\r\n", b"\n").replace(b"\r", b"\n")).digest()


def group(entries, links):
    """Map opaque row IDs to a retained ID, or None for an unresolved group.

    Supply a dict of Entry objects and (row, row, kind) links among these
    entries. Conflicting accounts of one PR, issue or merge block the entire
    connected group. Only identical copies of one PR use row ID to break ties.
    """
    require(type(entries) is dict and type(links) in (list, tuple), "structural census")
    neighbors = {k: set() for k in entries}
    first, order, conflicts = {}, {}, set()

    def connect(key, row, identity=None):
        other, original = first.setdefault(key, (row, identity))
        neighbors[row].add(other)
        neighbors[other].add(row)
        if identity != original:
            conflicts.add(row)

    for row, e in entries.items():
        require(type(row) is str and row.strip() and type(e) is Entry, "structural row")
        require(all(type(i) is int and i > 0 for i in (e.repo, e.issue, e.pr)), "source IDs")
        require(_oid(e.merge_sha) and type(e.revisions) is tuple and e.revisions
                and all(_oid(c) for c in e.revisions), "revision census")
        pair = _digest(e.before), _digest(e.after)
        require(e.before != e.after, "unchanged implementation")
        order[row] = (_utc(e.merged), e.repo, e.pr, row)
        # GitHub issues and pull requests share one repository number space.
        identity = (e.pr, e.issue, order[row][0], e.merge_sha, frozenset(e.revisions))
        for kind, number in (("pr", e.pr), ("issue", e.issue)):
            connect(("number", e.repo, number), row, (kind, identity))
        connect(("merge", e.merge_sha), row, (e.before, e.after))
        for commit in (*e.revisions, e.merge_sha):
            connect(("commit", commit), row)
        connect(("pair", pair), row)

    for edge in links:
        require(type(edge) in (list, tuple) and len(edge) == 3, "reference edge")
        a, b, kind = edge
        require(all(type(k) is str and k in entries for k in (a, b)) and a != b
                and kind in ("issue", "pr", "cherry_pick", "backport"), "unverified link")
        neighbors[a].add(b)
        neighbors[b].add(a)

    result = {}
    for row in sorted(entries):
        if row in result:
            continue
        component, pending = set(), [row]
        while pending:
            node = pending.pop()
            if node not in component:
                component.add(node)
                pending.extend(neighbors[node])
        winner = None if component & conflicts else min(component, key=order.get)
        result.update(dict.fromkeys(sorted(component), winner))
    return result
