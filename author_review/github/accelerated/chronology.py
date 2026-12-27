"""Pure timestamp checks for the prospective study. No acquisition or inference.

The caller must establish source coverage, immutable versions, issue-specific
authority, attribution and the relevant revision census independently. A valid
ordering does not authenticate a clock or rule out unobserved private work.
"""
from datetime import datetime, timezone

if __package__:
    from . import protocol
else:
    import protocol


def _utc(value):
    if type(value) is not datetime or value.utcoffset() is None:
        raise ValueError("expected a timezone-aware timestamp")
    try:
        return value.astimezone(timezone.utc)
    except OverflowError as exc:
        raise ValueError("timestamp outside UTC range") from exc


def validate(approved, *, issue, pr, merge, closure, authority, statement, paragraph,
             api, revisions, unique_closing, no_reopening, full_history):
    """Return (earliest implementation in UTC, IDs without a recovered push).

    statement dates the public, issue-specific requirement or endorsement.
    paragraph dates the exact text it affirms, which may predate the issue.
    api dates the actual excerpt used. All timestamps are aware datetimes.

    Map each revision ID to (author time, committer time, all push times).
    Supply an explicit empty sequence if no push clock was recovered.
    full_history attests all relevant revisions and no unresolved earlier
    version. unique_closing attests an explicit, unique closing relation to
    this PR. no_reopening covers the rest of the observation interval.
    Raise ValueError on incomplete or incompatible inputs. The external
    screening ledger distinguishes missing evidence from an exclusion.
    """
    start, end = protocol.frame(_utc(approved))
    issue, pr, merge, closure = map(_utc, (issue, pr, merge, closure))
    authority, statement, paragraph, api = map(_utc, (authority, statement, paragraph, api))
    protocol.require(unique_closing is True and no_reopening is True,
                     "unverified final closing relation")
    protocol.require(start <= issue < pr < merge <= closure < end,
                     "event order or observation window")
    protocol.require(authority < statement and issue <= statement and paragraph <= statement,
                     "authority or issue-specific statement chronology")
    protocol.require(full_history is True and type(revisions) is dict and revisions,
                     "incomplete implementation history")

    clocks = []
    missing = []
    for key, row in revisions.items():
        protocol.require(type(key) is str and key.strip() and
                         type(row) in (tuple, list) and len(row) == 3, "revision record")
        author, committer = map(_utc, row[:2])
        protocol.require(max(author, committer) <= merge, "revision clock after merge")
        pushes = row[2]
        protocol.require(type(pushes) in (tuple, list), "explicit push coverage required")
        if not pushes:
            missing.append(key)
        clocks.extend((author, committer))
        clocks.extend(map(_utc, pushes))

    earliest = min(clocks)
    protocol.require(max(statement, api) < earliest, "implementation predates or ties evidence")
    return earliest, tuple(sorted(missing))
