"""Offline comparison of two complete, curator-verified Git delta inventories.

No network, file loading or execution. This does not authenticate a repository,
establish completeness of the input or decide whether the curator classified
a file correctly. Those checks require independent provenance evidence.
"""
import re

if __package__:
    from .protocol import require
else:
    from protocol import require


def _oid(value, length=40):
    return type(value) is str and re.fullmatch(f"[0-9a-f]{{{length}}}", value) is not None


def _inventory(rows):
    # Binary, mode and path changes must be reviewed before classifying files.
    out = {}
    for path, kind, before, after in rows:
        require(type(path) is str and path and not any(x in path for x in ("\0", "\\"))
                and all(x not in ("", ".", "..") for x in path.split("/"))
                and path not in out, "ambiguous path")
        path.encode("utf-8")
        require(kind in ("implementation", "documentation", "test"), "unexpected change")
        require(before != after, "unchanged file in delta")
        for entry in (before, after):
            require(entry is None or (type(entry) is tuple and len(entry) == 2
                    and entry[0] == "100644" and _oid(entry[1], 64)), "blob evidence")
        if kind == "implementation":
            require(path.endswith(".py") and before and after, "non-replacement")
        out[path] = kind, before, after
    return out


def compare(*, strategy, target_before, parents, final_head, merge, independent_base,
            pr_delta, merged_delta):
    """Return the implementation path and its before/after SHA-256.

    target_before is the verified pre-integration default-branch tip. parents
    is the merge result's ordered parent sequence. independent_base is the
    documented finding that the base contains no part of this PR and that
    the integration is a single, unstacked change. A flag cannot prove that.
    Both delta inputs must be prevalidated from separate immutable Git trees.
    """
    require(independent_base is True, "ambiguous pre-PR tree")
    require(all(_oid(x) for x in (target_before, final_head, merge))
            and len({target_before, final_head, merge}) == 3, "revision identity")
    require(strategy in ("merge", "squash"), "unsupported integration")
    expected = (target_before, final_head) if strategy == "merge" else (target_before,)
    require(type(parents) in (list, tuple) and tuple(parents) == expected,
            "parent list differs from verified integration")
    previous, integrated = _inventory(pr_delta), _inventory(merged_delta)
    require(previous == integrated, "PR and integrated net changes differ")
    candidates = [(path, old[1], new[1]) for path, (kind, old, new) in previous.items()
                  if kind == "implementation"]
    require(len(candidates) == 1, "one existing implementation file required")
    return candidates[0]
