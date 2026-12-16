"""Reference-only controls on the two releases, the option pairs and literal changes."""
import ast
from collections import Counter

from ..record import check
from ..transfer.checks import corpus
from ..upstream.splice import function
from .shapes import inspect


def fence(source):
    sep = chr(96)*3
    return dict(response=sep+"python\n"+source.rstrip("\n")+"\n"+sep,finish="stop")


def change_literal(uid, start):
    case,info = corpus()[uid]
    option = info["option"]
    text = case["files"][start]
    node = function(ast.parse(text),case["entry"])
    args = node.args
    default, = (v for a,v in zip(args.args[-len(args.defaults):],args.defaults,strict=True)
                if a.arg==option["name"])
    check(isinstance(default,ast.Constant) and default.lineno==default.end_lineno,"expected literal")
    raw = text.encode()
    offset = sum(map(len,raw.splitlines(keepends=True)[:default.lineno-1]))
    a,b = offset+default.col_offset,offset+default.end_col_offset
    check(raw[a:b]==repr(option["values"][start]).encode(),"default drift")
    return (raw[:a]+repr(option["values"][1-start]).encode()+raw[b:]).decode()


def controls():
    rows = []
    for uid,(case,info) in corpus().items():
        for start in range(2):
            check(inspect(uid,start,fence(case["files"][start]))[0]=="identical","identity")
            opposite = inspect(uid,start,fence(case["files"][1-start]))
            check("opposite_exact" in opposite[1] and "opposite_without_doc" in opposite[1],"opposite")
            row = dict(uid=uid,start=start,opposite_shape=opposite[0],opposite_signs=list(opposite[1]))
            if "option" in info:
                simple = inspect(uid,start,fence(change_literal(uid,start)))
                check(simple[0]=="option_only" and "one_token_option" in simple[1],"default toggle")
                row["toggle_matches_opposite_without_doc"] = "opposite_without_doc" in simple[1]
            rows.append(row)
    counts = dict(Counter(r["opposite_shape"] for r in rows))
    check(counts=={"body":6,"option_only":14},"reference shape drift")
    check([r["uid"] for r in rows if r.get("toggle_matches_opposite_without_doc") is False]==["U03"]*2,
          "recursive control")
    return dict(self_copies=len(rows),opposite_counts=counts,defaults_tested=16,rows=rows)
