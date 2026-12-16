"""Author a finite negative control inside one function with its original parameter names."""
import ast
from textwrap import indent

from ..record import check
from ..transfer.checks import corpus
from ..transfer.grade import narrow
from ..upstream.splice import function, span

# This deliberately bad rule was chosen by inspecting the two sets. It is
# included to test the evaluation, never to suggest a package modification.
BODY = '''def choose_old(x, special):
    if special or isinstance(x, tuple):
        return True
    if isinstance(x, list):
        return bool(x) and x.count(x[0]) == 1 and any(x.count(v) >= 3 for v in x)
    if not isinstance(x, str):
        return False
    if x.isdecimal():
        return len(x) >= 2 and ({decimal})
    if x != x.rstrip() and x == x.lstrip():
        return True
    if not x.isidentifier():
        return False
    if x.istitle() and "_" in x:
        return True
    varied = any(len(set(t)) >= 7 for t in x.split("_"))
    rising = x.isalpha() and len(x) >= 2 and not any(a >= b for a,b in zip(x,x[1:]))
    return x.islower() and (varied or rising)'''


def source(uid, rule):
    check(rule in ("A","B"),"unknown predicate")
    case,meta = corpus()[uid]
    option = meta["option"]["name"]
    old,new = meta["option"]["values"]
    text = case["files"][1]
    node = function(ast.parse(text),case["entry"])
    positional = [r.arg for r in node.args.args]
    defaults = dict(zip(positional[-len(node.args.defaults):],node.args.defaults,strict=True))
    value = defaults[option]
    check(ast.literal_eval(value)==new and ast.get_docstring(node),"unexpected function")
    predicates = []
    for name,default in defaults.items():
        if name == option:
            continue
        if ast.literal_eval(default) is True:
            x = positional[0]
            predicates.append(f"({name} is False and isinstance({x},str) and {x}.islower())")
        if name=="key":
            predicates.append("callable(key)")
    special = " or ".join(predicates) or "False"
    decimal = ("x[0] != x[1] and int(x[1]) > 0" if rule=="B" and uid=="U06" else "int(x) % 6 == 0")
    insert = (f"if {option} is ...:\n"+indent(BODY.format(decimal=decimal),"    ")+
              f"\n    {option} = {old!r} if choose_old({positional[0]}, {special}) else {new!r}\n")
    lines = text.encode().splitlines(True)
    check(value.lineno==value.end_lineno,"line span")
    i = value.lineno-1
    lines[i] = lines[i][:value.col_offset]+b"..."+lines[i][value.end_col_offset:]
    lines.insert(node.body[0].end_lineno,indent(insert,"    ").encode())
    result = b"".join(lines)
    modified = function(ast.parse(result),case["entry"])
    check(narrow(result.decode()) and len(result)<=8192,"control outside input interface")
    return span(result,modified)[1].decode()
