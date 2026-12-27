"""Draft GitHub study. Pure functions for a cleared, deduplicated frame and one task.

No collector, requests, file I/O, live configuration or XQ6EU observations.
The curator first screens authority, timing, eligibility, copies and conflicts.
"""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
import re


def rank_key(repo_id, issue_number, merge_sha):
    if any(type(x) is not int or x < 1 for x in (repo_id, issue_number)):
        raise ValueError("positive integer identifiers required")
    if not isinstance(merge_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", merge_sha):
        raise ValueError("expected full lowercase Git commit ID in the proposed frame")
    return sha256(f"{repo_id}/{issue_number}/{merge_sha}".encode("utf8")).hexdigest()


def selection(eligible):
    """Return all ranks. Use protocol.screen for masked review. Never fill a failed slot."""
    seen, changes, keys = set(), set(), set()
    by_repo = defaultdict(list)
    for repo, issue, commit in eligible:
        key = rank_key(repo, issue, commit)
        if (repo, issue) in seen or commit in changes or key in keys:
            raise ValueError("unresolved repeated issue, merge or rank")
        seen.add((repo, issue))
        changes.add(commit)
        keys.add(key)
        by_repo[repo].append((key, issue, commit))
    if len(by_repo) > 30:
        raise ValueError("more repositories than the proposed frame")
    return [(repo, rank, issue, commit, key) for repo in sorted(by_repo)
            for rank, (key, issue, commit) in enumerate(sorted(by_repo[repo]), 1)]


def task_bounds(previous, merged, choices):
    """Closed interval for previous-file loss minus mean decision loss.

    A violation is 1, acceptance is 0 and None denotes unknown. Physical
    decisions are previous or merged, invalid selects neither, None is missing.
    """
    for bit in (previous, merged):
        if bit is not None and (type(bit) is not int or bit not in (0, 1)):
            raise ValueError("expected 0, 1 or None")
    if len(choices) != 4 or any(x not in ("previous", "merged", "invalid", None)
                                for x in choices):
        raise ValueError("four physical decisions required")
    outcomes = ((0, 1) if x is None else (x,) for x in (previous, merged))
    limits = []
    for p, m in product(*outcomes):
        loss = {"previous": p, "merged": m, "invalid": 1}
        # Every missing response can be either file or an invalid answer.
        observed = sum(loss[x] for x in choices if x is not None)
        missing = sum(x is None for x in choices)
        limits.extend(p - Fraction(observed + missing * v, 4) for v in (1, min(p, m)))
    return min(limits), max(limits)
