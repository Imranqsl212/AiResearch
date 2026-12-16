"""Test installed docstrings through reviewed references and closed input adapters."""
from collections import Counter
import json
from pathlib import Path
import sys
import tempfile

from .. import sandbox
from ..record import check, digest, dump, obj_hash
from ..transfer.checks import corpus
from .extract import HELPER, UIDS, equivalence, extract, verify_sources

HERE = Path(__file__).resolve().parent
RECEIPTS = HERE / "executions.json.gz"
REPORT = HERE / "report.json"
PINS = HERE / "bindings.json"
POLICIES = ("literal", "preserve_recursive_argument")
# Fixed adapters restore Python values that cannot be serialized in a JSON call.
ADAPTERS = {
    "U03": ("camelize", ""),
    "U04": ("is_sorted", "    if 'key' in x[1]:\n        x[1]['key'] = int\n"),
    "U08": ("rgb2hex", "    x[0][0] = tuple(x[0][0])\n"),
    "U10": ("redundant", "    if 'key' in x[1]:\n        x[1]['key'] = str.lower\n"),
}


def reviewed(uid, side):
    """No docstring expression, edited program or answer is accepted as code."""
    case, meta = corpus()[uid]
    entry, adapter = ADAPTERS[uid]
    source = case["files"][side]
    check(case["entry"] == entry and digest(source) == meta["variants"][side]["file_sha256"],
          "unrecognized reference")
    return source + "\n\ndef transform(x):\n" + adapter + f"    return {entry}(*x[0], **x[1])\n"


def checked(bank, uid, side, args):
    receipt = bank(reviewed(uid, side), args)
    check(receipt.get("status") == "ok" and set(receipt) == {"status", "output"},
          f"invalid reference result {uid}-{side}")
    return receipt["output"]


def direction(bank, uid, side):
    data = extract(uid, side)
    same = {policy: equivalence(uid, side, policy == POLICIES[1]) for policy in POLICIES}
    for row in data["examples"]:
        if row["kind"] == "setup":
            continue
        args = row["input"]
        before = checked(bank, uid, side, args)
        other = checked(bank, uid, 1 - side, args)
        check(dump(before) == dump(row["expected"]) and repr(before) == repr(row["expected"]),
              "example already disagrees with its installation")
        row.update(installed_output=before, opposite_output=other)
        for policy in POLICIES:
            if same[policy]:
                row[policy] = "matches" if dump(other) == dump(before) else "different_value"
            else:
                # The only inequivalent edit sends a nonempty string back into
                # the same false branch, without a base case or input change.
                check(uid == "U03" and side == 0 and policy == "literal" and
                      args[0][0] and args[0][1:] in ([], [False]) and not args[1], "unknown cycle")
                row[policy] = "recursive_cycle"
    data["equivalent_to_opposite"] = same
    data["stale_default_statement"] = data["default_statement"] is not None
    return data


def summarize(rows):
    examples = [e for row in rows for e in row["examples"]]
    calls = [e for e in examples if e["kind"] != "setup"]
    coverage = dict(directions=len(rows), with_calls=sum(any(e["kind"] != "setup" for e in r["examples"])
                                                       for r in rows),
                    setup=len(examples) - len(calls), calls=len(calls),
                    resolved_inputs=sum(e["kind"] == "helper" for e in calls),
                    option_explicit=sum(e["option_explicit"] for e in calls),
                    stale_default_statements=sum(r["stale_default_statement"] for r in rows),
                    no_calls_or_default_claim=sum(not r["examples"] and not r["default_statement"]
                                                  for r in rows))
    result = dict(coverage=coverage)
    for policy in POLICIES:
        failures = [e for e in calls if e[policy] != "matches"]
        bad = [any(e["kind"] != "setup" and e[policy] != "matches" for e in r["examples"]) for r in rows]
        kinds = Counter(e[policy] for e in calls)
        result[policy] = dict(matching=kinds["matches"], different_values=kinds["different_value"],
                              recursive_cycles=kinds["recursive_cycle"], failing_calls=len(failures),
                              failing_direct_calls=sum(e["kind"] == "direct" for e in failures),
                              failing_explicit_calls=sum(e["option_explicit"] for e in failures),
                              directions_with_failing_calls=sum(bad),
                              directions_flagged=sum(fail or r["stale_default_statement"]
                                                     for fail, r in zip(bad, rows, strict=True)))
    return result


def derive(bank):
    projects = {}
    for uid in UIDS:
        case, meta = corpus()[uid]
        info, = meta["sources"]
        check([v["kind"] for v in meta["variants"]] == ["exact", "counterfactual_default"],
              "unexpected source pair")
        pair = [direction(bank, uid, i) for i in (0, 1)]
        projects[uid] = dict(entry=case["entry"], option=meta["option"]["name"], source=info["source"],
                             tag=info["tag"], notice="../upstream/" + meta["notice"], starts=pair)
    rows = [row for item in projects.values() for row in item["starts"]]
    summary = dict(all=summarize(rows), upstream=summarize(rows[::2]),
                   counterfactual=summarize(rows[1::2]))
    stats = bank.close()
    return dict(projects=projects, helper=HELPER, summary=summary,
                receipt_count=stats["unique_file_input_pairs"], outputs_sha256=obj_hash(bank.entries))


def bindings():
    files = ["doc_examples/" + s for s in (
        "__init__.py", "extract.py", "audit.py", "__main__.py", "report.json", "executions.json.gz")]
    files += ["upstream/cases.json", "upstream/provenance.json", "upstream/verification.json",
              "upstream/splice.py", "transfer/checks.py", "sandbox.py", "record.py"]
    files += ["upstream/" + corpus()[u][1]["notice"] for u in UIDS]
    return {p: digest((HERE.parent / p).read_bytes()) for p in sorted(files)}


def encode(data):
    return (json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def recollect(path):
    check(sys.version_info[:2] == (3, 11), "use CPython 3.11 for isolated replay")
    return derive(sandbox.ReceiptBank(path, live=True))


def verify(cache=None, execute_isolated=False):
    check(encode(bindings()) == PINS.read_bytes(), "source or receipt binding changed")
    if cache is not None:
        verify_sources(Path(cache))
    bank = sandbox.ReceiptBank(RECEIPTS)
    check(bank.data["platform"] == "Darwin" and bank.data["python"].startswith("3.11."),
          "unexpected isolated interpreter")
    data = derive(bank)
    check(encode(data) == REPORT.read_bytes(), "documentation audit changed")
    if execute_isolated:
        with tempfile.TemporaryDirectory() as tmp:
            check(recollect(Path(tmp) / RECEIPTS.name) == data, "isolated outcomes changed")
    return data
