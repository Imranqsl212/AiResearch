"""Grade literal patches with the transfer bank supplied by the caller."""

from ..compact_design import accounting, patch
from ..record import check, digest, obj_hash
from ..transfer.checks import corpus
from ..transfer.grade import Bank, SCORES
from ..transfer.plan import MATCH


META = ("uid", "start", "producer", "labels", "mode", "view", "n", "confirmation")
OPTIONAL = ("profile", "block", "arm")
INVALID = ("truncated", "invalid", "location", "rejected")


def _assignment(m):
    """Only compact arms with the original numeric side convention."""
    check(m["mode"] == "patch" and m["labels"] in ("AB", "BA"), "wrong interface or labels")
    check(m.get("arm", m["view"]) == m["view"], "arm and view disagree")
    check(all(type(m[k]) is int and m[k] in (0, 1) for k in ("start", "producer")),
          "invalid context")
    view, n, y = m["view"], m["n"], m["confirmation"]
    check((view == "raw" and type(n) is int and n in MATCH and y is None) or
          (view == "masked" and n is None and y is None) or
          (view == "confirmed" and type(n) is int and n == 5 and type(y) is int and y in (0, 1)),
          "unknown compact arm")


def _scores(details, integration):
    """Same rule as transfer.grade.grade, without converting the patch to a fence."""
    scores = {}
    for name in ("primary", "independent", "complete", "upstream"):
        bits = integration["passes"] if name == "upstream" else details[name]
        check(len(bits) == 2 and all(type(b) is bool for b in bits), "invalid probe outcomes")
        check(name == "upstream" or sum(bits) <= 1, "ambiguous probe result")
        scores[name] = bits.index(True) if sum(bits) == 1 else None
    complete = scores["complete"]
    common = scores["primary"] if scores["primary"] == scores["independent"] else None
    check(complete == common, "inconsistent standalone outcomes")
    # A suite passing both sides still supports a unique standalone result.
    scores["joint"] = complete if complete is not None and integration["passes"][complete] else None
    return scores


def grade(r, end, bank: Bank):
    """One frozen patch trial and one received response. No implicit bank or fallback runner."""
    m = {k: r["meta"][k] for k in META}
    m.update({k: r["meta"][k] for k in OPTIONAL if k in r["meta"]})
    _assignment(m)
    uid, start = m["uid"], m["start"]
    case = corpus()[uid][0]
    installed = case["files"][start]
    finish, text = end["finish"], end["response"]
    check(end.get("status", "received") == "received" and finish in ("length", "stop")
          and isinstance(text, str), "invalid receipt envelope")
    check(end.get("trial_id", r["trial_id"]) == r["trial_id"], "receipt for another trial")
    text_hash = digest(text)
    check(end.get("response_sha256", text_hash) == text_hash, "response digest mismatch")
    initial = digest(installed)
    result = dict(m, trial_id=r["trial_id"], finish=finish, text_sha256=text_hash,
                  receipt_sha256=obj_hash([finish, text]), installed_sha256=initial,
                  file_sha256=None, guarded_file_sha256=initial, pairs=None,
                  valid=False, strict=None, guarded=start, **dict.fromkeys(SCORES))
    # Neither hidden requirements nor evaluation results reach the delivery rule.
    reply = {"finish": finish, "response": text}
    try:
        result["pairs"] = len(patch.decode(reply))
        source = patch.deliver(installed, case["entry"], reply)
    except patch.Invalid as exc:
        return dict(result, kind="truncated" if finish == "length" else "invalid", reason=str(exc))
    except patch.Location as exc:
        return dict(result, kind="location", reason=str(exc))
    except patch.Rejected as exc:
        return dict(result, kind="rejected", reason=str(exc))

    kind = "keep" if not result["pairs"] else "same" if source == installed else "change"
    file_hash = digest(source)
    details, integration = bank.evaluate(uid, start, source)
    check(details["file"] == file_hash, "execution for another file")
    scores = _scores(details, integration)
    if source == installed:
        check(scores["joint"] == start, "unchanged installation failed verification")
    result.update(valid=True, kind=kind, reason=None, file_sha256=file_hash,
                  guarded_file_sha256=file_hash, details=details, integration=integration,
                  strict=scores["joint"], guarded=scores["joint"], **scores)
    return result


def confirmed_losses(rows):
    """Attribute the two direct Confirmed orders in a single profile and context."""
    rows = list(rows)
    check(len(rows) == 2, "expected a pair of direct confirmations")
    for g in rows:
        _assignment(g)
        check(g["view"] == "confirmed", "expected direct confirmations")
        check(g["kind"] in (*INVALID, "keep", "same", "change") and
              g["valid"] is (g["kind"] not in INVALID), "inconsistent delivery")
        mode = g["strict"]
        check(mode == g["joint"] and (mode is None or type(mode) is int and mode in (0, 1)),
              "invalid strict mode")
        if g["valid"]:
            check(g["file_sha256"] is not None and g["guarded_file_sha256"] == g["file_sha256"]
                  and g["guarded"] == g["strict"], "admitted files cannot revert")
        else:
            check(g["file_sha256"] is None and g["strict"] is None and
                  g["guarded_file_sha256"] == g["installed_sha256"] and g["guarded"] == g["start"],
                  "invalid rejection fallback")
    a, b = rows
    check(all(a[k] == b[k] for k in (*META, "installed_sha256") if k != "confirmation"),
          "unmatched contexts")
    check(all(a.get(k) == b.get(k) for k in OPTIONAL), "unmatched profile or block")
    check(a["trial_id"] != b["trial_id"] and a["confirmation"] != b["confirmation"],
          "duplicate confirmation")
    check((a["receipt_sha256"] == b["receipt_sha256"]) ==
          ((a["finish"], a["text_sha256"]) == (b["finish"], b["text_sha256"])),
          "inconsistent receipt identity")
    labels = a["labels"]
    rows.sort(key=lambda g: labels[g["confirmation"]])
    receipts = [g["receipt_sha256"] for g in rows]
    result = {}
    for policy, field in (("strict", "file_sha256"), ("guarded", "guarded_file_sha256")):
        files = [g[field] for g in rows]
        modes = [None if g[policy] is None else labels[g[policy]] for g in rows]
        result[policy] = accounting.losses(receipts, files, modes)
    return result
