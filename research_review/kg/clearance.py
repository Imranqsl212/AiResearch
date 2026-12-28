"""Check a proposed KG chronology offline. No enrollment or execution capability."""
import re
from datetime import datetime, timezone

CHECKS = ('ethics_ai', 'privacy_notice', 'source_rights', 'data_protection',
          'resources', 'acquisition_permission')
START = datetime(2027, 1, 18, tzinfo=timezone.utc)
END = datetime(2027, 2, 1, tzinfo=timezone.utc)


def chronology(records, *, verified_a, expected_index, as_of):
    """Return missing entries. Empty means only that dated references reconcile.

    verified_a must be the output of timeline.receipt for A. Individual entries
    record the final recheck in preparation, even for an earlier determination.
    """
    def utc(value):
        if type(value) is not datetime or value.utcoffset() is None:
            raise ValueError("timezone required")
        return value.astimezone(timezone.utc)

    if not datetime(2026, 12, 27, tzinfo=timezone.utc) <= utc(verified_a) < START:
        raise ValueError("outside A")
    now = utc(as_of)
    if now < utc(verified_a):
        raise ValueError("before verified A")
    def digest(value):
        return type(value) is str and re.fullmatch('[0-9a-f]{64}', value)
    if not digest(expected_index) or type(records) is not dict or set(records) != set(CHECKS):
        raise ValueError("scope")
    missing = []
    times = []
    for name in CHECKS:
        row = records[name]
        if row is None:
            missing.append(name)
            continue
        if (type(row) is not dict or set(row) != {'index', 'time', 'receipt', 'affirmed'}
                or row['index'] != expected_index or not digest(row['receipt'])
                or row['affirmed'] is not True):
            raise ValueError("invalid or negative record")
        stamp = utc(row['time'])
        if not START <= stamp < END or stamp > now:
            raise ValueError("outside preparation or in the future")
        if name == CHECKS[-1]:
            if missing or stamp <= max(times) or any(
                    records[k]['receipt'] == row['receipt'] for k in CHECKS[:-1]):
                raise ValueError("a separate authorization must follow all checks")
        times.append(stamp)
    return tuple(missing)
