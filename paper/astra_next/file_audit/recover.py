"""Post-hoc splice sensitivity. Only --execute-in may execute an isolated program."""
import argparse
import ast
from collections import Counter
from pathlib import Path

from ..interfaces import parse
from ..record import check, create, digest, dump
from ..transfer.checks import checks, corpus, excerpt
from ..transfer.grade import Bank, narrow, records
from ..upstream.splice import function, span

HERE = Path(__file__).resolve().parent
PROGRAM = "84a012f50b7b9887b5ebfbaee6278a9e63aa08c1d6ecce0c385de5394aad7242"


def extract(uid, s, text):
    """Drop a partial copy of installed imports. Keep the original function checks."""
    case = corpus()[uid][0]
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    target = function(tree, case["entry"])
    check(tree.body[-1] is target, "unexpected suffix")
    check(all(isinstance(n, (ast.Import, ast.ImportFrom)) for n in tree.body[:-1]), "not imports")
    body = span(text.encode(), target)[1].decode()
    restored = excerpt(uid, s, body)
    check(restored is not None and narrow(restored), "ineligible recovery")
    return restored


def counts(uid, s, stats):
    probes = checks(uid)
    bad = set(stats["errors"][1-s])
    return {group: [sum(i not in bad for i in chosen), len(chosen)]
            for group in sorted({p[0] for p in probes})
            for chosen in [[i for i, p in enumerate(probes) if p[0] == group]]}


def audit(root=None):
    bank = Bank(root, HERE/"recovered.json.gz")
    denied, affected, syntax = Counter(), [], Counter()
    used = {}
    for k in ("g", "t"):
        for row, end in records(k):
            m = row["meta"]
            if m["mode"] != "edit":
                continue
            uid, s = m["uid"], m["start"]
            text = parse(end, "fence")
            check(text is not None, "unexpected unparsed reply")
            if excerpt(uid, s, text) is not None:
                continue
            denied[k] += 1
            code = extract(uid, s, text)
            if code is None:
                syntax[digest(text)] += 1
                continue
            check((k, uid, s, digest(code)) == ("g", "U04", 1, PROGRAM), "unexpected program")
            stats, integration = bank.evaluate(uid, s, code)
            used[PROGRAM] = dict(case=uid, start=s, candidate=digest(text),
                                 alternative_passes=counts(uid, s, stats),
                                 checks=stats, integration=integration)
            affected.append(row["trial_id"])
    check(denied == {"g": 36, "t": 27} and len(set(affected)) == 36
          and sorted(syntax.values()) == [1, 12, 14], "wrong denied counts")
    out = dict(executions=bank.close(), denied=denied, unparseable=syntax, salvaged=affected,
               programs=used)
    data = dump(out)+"\n"
    dest = HERE/"recovery.json"
    if root is not None:
        create(dest, data)
    check(data == dest.read_text(), "changed sensitivity result")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute-in", type=Path)
    result = audit(parser.parse_args().execute_in)
    print(result["executions"])
    item = result["programs"][PROGRAM]
    print("Opposite target", item["alternative_passes"], item["integration"])
