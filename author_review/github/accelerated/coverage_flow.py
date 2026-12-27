"""Offline census of a permitted, independently attested listing capture.

Only metadata projections. No transport, authentication, file access, API
client or collection facility. Ordering cannot establish server coverage.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta
import re

if __package__:
    from . import protocol as p
    from .timeline import window
else:
    import protocol as p
    from timeline import window


@dataclass(frozen=True)
class Page:
    repo: int
    cursor: str | None
    following: str | None
    retrieved: datetime
    sha256: str
    rows: tuple  # (repository-local PR number, UTC creation time), newest first


def _utc(value):
    return type(value) is datetime and value.utcoffset() == timedelta(0)


def listing(approved, repo, pages, *, verified):
    """Check a cursor chain and return in-window PR keys or None for a gap.

    verified requires external checks of visibility, identity, query version,
    creation sort, unfiltered listing, pagination stability and full retrieval.
    Preserve raw receipts even on a rejected chain. A normal null result is an
    incomplete source. An empty tuple is a verified empty candidate frame.
    """
    start, end = p.frame(approved)
    p.require(type(repo) is int and repo > 0 and type(verified) is bool, "repository attestation")
    if not verified:
        return None
    cursor, seen, observed, within = None, set(), set(), []
    previous = None
    last, cutoff = window("acquire")
    closed = False
    for page in pages:
        p.require(isinstance(page, Page) and type(page.repo) is int and page.repo == repo,
                  "wrong listing source")
        p.require(not closed and page.cursor == cursor and cursor not in seen, "listing discontinuity")
        seen.add(cursor)
        cursor = page.following
        p.require(cursor is None or type(cursor) is str and cursor.strip() and cursor not in seen,
                  "missing or repeated cursor")
        p.require(type(page.sha256) is str and re.fullmatch("[a-f0-9]{64}", page.sha256)
                  and _utc(page.retrieved) and last <= page.retrieved < cutoff,
                  "missing receipt or retrieval outside window")
        last = page.retrieved
        p.require(type(page.rows) is tuple and (page.rows or cursor is None), "empty interior page")
        older = bool(page.rows)
        for number, created in page.rows:
            p.require(type(number) is int and number > 0 and number not in observed, "PR duplication")
            p.require(_utc(created) and created <= last and (previous is None or created <= previous),
                      "listing time order")
            previous = created
            observed.add(number)
            older &= created < start
            if start <= created < end:
                within.append((repo, number))
        closed = cursor is None or older
    return tuple(within) if closed else None


def stable_listing(approved, repo, first, second, *, verified):
    """Compare two completed captures. Return None for drift or a missing pass.

    Receipts and disjoint transport events must be confirmed externally.
    Order equal-time records by descending repository-local number.
    """
    lo, hi = p.frame(approved)
    snapshots = []
    first, second = tuple(first), tuple(second)
    for pages in (first, second):
        ids = listing(approved, repo, pages, verified=verified)
        if ids is None:
            return None
        snapshots.append(sorted(((when, n) for page in pages for n, when in page.rows
                                 if lo <= when < hi), reverse=True))
    p.require(first[-1].retrieved <= second[0].retrieved, "overlapping captures")
    if snapshots[0] != snapshots[1]:
        return None
    return tuple((repo,n) for when,n in snapshots[0])


def frame_flow(frame_ids, listings, adjudicated, *, global_stop):
    """Check the 30-ID acquisition ledger before cross-repository deduplication.

    Keys of adjudicated are repositories whose sources have explicit final
    coverage dispositions, including confirmed local gaps. Values are maps
    for all listed in-window PRs or None for incomplete coverage. Here 'pass'
    means only that pre-duplication structural checks passed. Client outcomes
    and expert contract review occur later. Never infer a missing decision.
    """
    ids = tuple(frame_ids)
    p.require(len(ids) == len(set(ids)) == 30 and all(type(i) is int and i > 0 for i in ids)
              and type(listings) is dict and set(listings) == set(ids)
              and type(adjudicated) is dict and set(adjudicated) <= set(ids)
              and all(type(i) is int for i in (*listings,*adjudicated))
              and type(global_stop) is bool, "frame identity")
    complete, unavailable, pending, candidates = [], [], [], []
    for repo in ids:
        listing_keys = listings[repo]
        if repo not in adjudicated:
            pending.append(repo)
            continue
        decisions = adjudicated[repo]
        if decisions is None:
            unavailable.append(repo)
            continue
        def local(k):
            return (type(k) is tuple and len(k) == 2 and type(k[0]) is int and k[0] == repo
                    and type(k[1]) is int and k[1] > 0)

        p.require(type(listing_keys) is tuple and all(local(k) for k in listing_keys)
            and len(set(listing_keys)) == len(listing_keys), "unverified listing")
        p.require(type(decisions) is dict and all(local(k) for k in decisions)
                  and set(decisions) == set(listing_keys)
                  and all(x in ("pass","exclude","gap") for x in decisions.values()),
                  "missing or unlisted disposition")
        if "gap" in decisions.values():
            unavailable.append(repo)
            continue
        complete.append(repo)
        candidates.extend(k for k in listing_keys if decisions[k] == "pass")
    p.require(global_stop or not pending, "unfinished source flow")
    return dict(complete=complete, unavailable=unavailable, pending=pending,
                feasibility_only=bool(pending) or not complete,
                structural=None if pending or not complete else tuple(candidates))
