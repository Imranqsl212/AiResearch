"""Read fixed docstrings as data. No docstring or expression is evaluated."""
import ast
from copy import deepcopy
import doctest
import re

from ..record import check, digest
from ..transfer.checks import corpus
from ..upstream.splice import function, span

UIDS = tuple(f"U{i:02d}" for i in range(3, 11))
KEYS = {"U04": "int", "U10": "str.lower"}
# A single resolved argument. The companion itself is absent from the excerpt.
HELPER = dict(source="https://github.com/jpvanhal/inflection/blob/"
                     "b00d4d348b32ef5823221b20ee4cbd1d2d924462/inflection/__init__.py#L397-L416",
              sha256="cb83adc1f96878f7417d9fc0cc9fe06abe6f17df0777e4f2f078f3930b3a6610",
              argument="IOError", intermediate="IO_Error", resolved="io_error")


def verify_sources(cache):
    """Optional second path through the full, already downloaded module bytes."""
    for uid in UIDS:
        case, meta = corpus()[uid]
        info, = meta["sources"]
        path = cache / meta["repository"] / info["revision"]
        raw = (path / info["path"]).read_bytes()
        check(digest(raw) == info["module_sha256"], "upstream module changed")
        entry = function(ast.parse(raw), case["entry"])
        snippet = case["files"][0].encode()
        exact = span(snippet, function(ast.parse(snippet), case["entry"]))[1]
        check(span(raw, entry)[1] == exact, "different installed docstring or body")
        if uid == "U03":
            helper = function(ast.parse(raw), "underscore")
            check([helper.lineno, helper.end_lineno] == [397, 416] and
                  digest(span(raw, helper)[1]) == HELPER["sha256"], "source of resolved input")


def literal(node, depth=0):
    """Only small lists and scalar values occurring in the pinned examples."""
    if isinstance(node, ast.Constant) and type(node.value) in (str, int, bool, float):
        return node.value
    if isinstance(node, ast.List) and len(node.elts) <= 12 and depth < 2:
        return [literal(x, depth + 1) for x in node.elts]
    raise ValueError("unsupported documented literal")


def arguments(uid, source):
    """Map approved call shapes to positional and named data for the fixed wrappers."""
    case, meta = corpus()[uid]
    expr = ast.parse(source, mode="eval").body
    check(isinstance(expr, ast.Call) and isinstance(expr.func, ast.Name) and
          expr.func.id == case["entry"] and len(expr.args) in ((1, 2) if uid == "U03" else (1,)),
          "unexpected target expression")
    x = expr.args[0]
    resolved = False
    if uid == "U03" and isinstance(x, ast.Call):
        allowed = ast.parse('underscore("IOError")', mode="eval").body
        check(ast.dump(x) == ast.dump(allowed), "unknown helper")
        first, resolved = HELPER["resolved"], True
    elif uid == "U08":
        check(isinstance(x, ast.Tuple) and len(x.elts) == 3, "RGB tuple")
        first = [literal(c) for c in x.elts]
        check(all(type(c) is float and 0 <= c <= 1 for c in first), "RGB values")
    else:
        first = literal(x)
    args = [first] + [literal(a) for a in expr.args[1:]]
    if uid == "U03":
        check(type(first) is str and first and (len(args) == 1 or type(args[1]) is bool),
              "nonempty camelize input")
    kwargs = {}
    option = meta["option"]["name"]
    for kw in expr.keywords:
        check(kw.arg and kw.arg not in kwargs, "keyword expansion or duplicate")
        if kw.arg == "key" and uid in KEYS:
            expected = ast.parse(KEYS[uid], mode="eval").body
            check(ast.dump(kw.value) == ast.dump(expected), "unexpected key expression")
            kwargs[kw.arg] = KEYS[uid]
        else:
            check(kw.arg == option or (uid == "U04" and kw.arg == "reverse"), "unexpected keyword")
            value = literal(kw.value)
            check(type(value) is bool, "boolean option")
            kwargs[kw.arg] = value
    check(len(args) == 1 or option not in kwargs, "option supplied twice")
    return [args, kwargs], len(args) == 2 or option in kwargs, resolved


def prose(uid, doc, default):
    """Closed inventory of explicit default claims for the option under study."""
    text = " ".join(doc.split())
    if uid == "U03":
        phrase = f"Defaults to {chr(96)}{default}{chr(96)}."
    elif uid == "U06":
        phrase = f"default base ({default})"
    elif uid == "U10":
        phrase = ("The default returns groups of all values with redundancies" if default else
                  "By default returns non-unique/duplicate values as a list of the *first* redundant value")
    else:
        check(not re.search(r"\bdefaults?\b", text, re.I), "unreviewed default statement")
        return None
    check(text.count(phrase) == 1, "unrecognized explicit default claim")
    return phrase


def extract(uid, side):
    case, meta = corpus()[uid]
    text = case["files"][side]
    check(digest(text) == meta["variants"][side]["file_sha256"], "bad reference file")
    node = function(ast.parse(text), case["entry"])
    doc = ast.get_docstring(node, clean=False)
    default = meta["option"]["values"][side]
    rows = []
    for n, ex in enumerate(doctest.DocTestParser().get_examples(doc), 1):
        check(not ex.options and not ex.exc_msg, "unsupported doctest feature")
        source = ex.source.strip()
        line = node.body[0].lineno + ex.lineno
        check(text.splitlines()[line - 1].strip() == ">>> " + source, "example locator")
        row = dict(number=n, excerpt_line=line, source=source)
        if uid == "U08" and source == "from colour import rgb2hex" and ex.want == "":
            rows.append(dict(row, kind="setup"))
            continue
        args, explicit, resolved = arguments(uid, source)
        value = literal(ast.parse(ex.want.strip(), mode="eval").body)
        check(repr(value) + "\n" == ex.want, "expected display differs from literal")
        rows.append(dict(row, kind="helper" if resolved else "direct", input=args,
                         option_explicit=explicit, expected=value))
    return dict(installed=default, opposite=meta["option"]["values"][1 - side], examples=rows,
                default_statement=prose(uid, doc, default))


def equivalence(uid, side, preserve):
    """Compare executable ASTs after a literal flip. Never execute the edited source."""
    case, meta = corpus()[uid]
    option = meta["option"]
    installed, opposite = (ast.parse(case["files"][i]) for i in (side, 1 - side))
    old = function(installed, case["entry"])
    new = function(opposite, case["entry"])

    def value(node):
        args = node.args
        literal_node, = (v for a, v in zip(args.args[-len(args.defaults):], args.defaults, strict=True)
                         if a.arg == option["name"])
        check(isinstance(literal_node, ast.Constant), "expected constant default")
        return literal_node

    before, after = value(old), value(new)
    check([repr(before.value), repr(after.value)] ==
          [repr(option["values"][i]) for i in (side, 1 - side)], "declared default")
    for node in (old, new):
        check(ast.get_docstring(node) is not None, "missing docstring")
        del node.body[0]
    if uid == "U03":
        # Canonicalize the inner call only for the AST comparison. An omitted
        # argument binds the post-edit default unless the repair captures it.
        for node in (old, new):
            call, = (n for n in ast.walk(node) if isinstance(n, ast.Call) and
                     isinstance(n.func, ast.Name) and n.func.id == "camelize")
            check(not call.keywords and isinstance(call.args[0], ast.Name) and
                  call.args[0].id == "string", "recursive argument")
            if len(call.args) == 1:
                branch = node.body[0]
                expected = ast.parse("result = string[0].lower() + camelize(string)[1:]").body[0].value
                check(len(node.body) == 1 and isinstance(branch, ast.If) and
                      ast.unparse(branch.test) == "uppercase_first_letter" and len(branch.orelse) == 1 and
                      isinstance(branch.orelse[0], ast.Return) and
                      ast.dump(branch.orelse[0].value) == ast.dump(expected), "recursive branch")
                call.args.append(deepcopy(before if node is old and preserve else after))
            else:
                check(len(call.args) == 2 and literal(call.args[1]) is True, "explicit recursive argument")
    before.value = after.value
    same = ast.dump(installed) == ast.dump(opposite)
    check(same == (uid != "U03" or side == 1 or preserve), "unexplained executable difference")
    return same
