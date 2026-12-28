"""Pure CPython 3.11 reference for the proposed evaluation without expert ratings.

Supply complete frozen source projections. No checkout, target execution,
human labels, inference or external dependencies. A projection cannot prove
source completeness or authenticate execution evidence.
"""
import ast
import copy
from collections import Counter
from hashlib import sha256
import keyword
import math
import tokenize
import io
import codecs
import re


class Ineligible(ValueError):
    """A specified filter rejects an observably complete case."""


class EvidenceGap(ValueError):
    """The inputs do not support screening or an ordered execution ledger."""


def _need(ok, message):
    if not ok:
        raise EvidenceGap(message)


def _sha(raw):
    return sha256(raw).hexdigest()


def _path(path):
    _need(type(path) is str and path.endswith(".py") and "\0" not in path
          and "\\" not in path and all(p not in ("", ".", "..") for p in path.split("/")),
          "expected an exact relative Python source path")
    try:
        return path.encode("utf8")
    except UnicodeError:
        raise EvidenceGap("non-UTF8 path") from None


def _parse(raw):
    _need(type(raw) is bytes, "expected source bytes")
    try:
        name, _ = tokenize.detect_encoding(io.BytesIO(raw).readline)
        if codecs.lookup(name).name != "utf-8":
            raise Ineligible("non-UTF-8 cookie or BOM")
        text = raw.decode("utf8")
        return text, ast.parse(text, feature_version=(3, 11))
    except (UnicodeError, SyntaxError, ValueError, LookupError):
        raise Ineligible("outside UTF-8 / 3.11 syntax subset") from None
    except RecursionError:
        raise EvidenceGap("source parser limit") from None


def _body(fn):
    return fn.body[1:] if ast.get_docstring(fn) is not None else fn.body


def _target(path, before, after):
    _path(path)
    parts = path.removesuffix(".py").split("/")
    if parts[0] == "src" and len(parts) > 1:
        parts.pop(0)
    if parts[-1] == "__init__":
        parts.pop()
    if not parts or not all(k.isidentifier() and not keyword.iskeyword(k) for k in parts):
        raise Ineligible("unsupported module layout")
    old, new = (_parse(raw)[1].body for raw in (before, after))
    changes = [(a, b) for a, b in zip(old, new) if ast.dump(a) != ast.dump(b)]
    if len(old) != len(new) or len(changes) != 1:
        raise Ineligible("expected a single changed module statement")
    a, b = changes[0]
    if not (type(a) is type(b) is ast.FunctionDef and a.name == b.name
            and not (a.decorator_list or b.decorator_list)
            and ast.dump(a.args) == ast.dump(b.args)
            and all(_bindings(tree)[a.name] == 1 and not _bindings(tree)["*"] for tree in (old, new))):
        raise Ineligible("expected one unambiguous module function with stable arguments")
    if tuple(map(ast.dump, _body(a))) == tuple(map(ast.dump, _body(b))):
        raise Ineligible("no function-body change")
    return ".".join(parts), a.name


def view(path, before, after):
    """The exact displayed definition under CPython 3.11, never executed."""
    _, name = _target(path, before, after)
    pair = []
    for raw in (before, after):
        fn, = [node for node in _parse(raw)[1].body if isinstance(node, ast.FunctionDef)
               and node.name == name]
        rendered = ast.unparse(fn)
        _need(ast.dump(ast.parse(rendered).body[0]) == ast.dump(fn), "AST round trip")
        pair.append(rendered)
    _need(pair[0] != pair[1], "identical definition displays")
    return tuple(pair)


def _bindings(statements):
    """Conservative binding counts. Ignore names local to sibling definitions."""
    counts = Counter()
    for node in statements:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            counts[node.name] += 1
        else:
            for part in ast.walk(node):
                if isinstance(part, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    counts[part.name] += 1
                elif isinstance(part, ast.alias):
                    counts[part.asname or part.name.split(".")[0]] += 1
                elif isinstance(part, ast.Name) and isinstance(part.ctx, (ast.Store, ast.Del)):
                    counts[part.id] += 1
    return counts


def _imports(tree, module, symbol):
    """Only syntactically direct imports, with a unique local binding."""
    counts = _bindings(tree.body)
    if counts["*"] or counts["pytestmark"]:
        return {}
    targets = {}
    for node in tree.body:
        if not isinstance(node, (ast.Import, ast.ImportFrom)):
            continue
        if isinstance(node, ast.ImportFrom) and node.level:
            continue
        for ref in node.names:
            local = ref.asname or ref.name.split(".")[0]
            if counts[local] != 1:
                continue
            if isinstance(node, ast.Import):
                if ref.name == module:
                    targets[(ref.asname or module)+"."+symbol] = local
            elif node.module == module and ref.name == symbol:
                targets[local] = local
            elif node.module+"."+ref.name == module:
                targets[local+"."+symbol] = local
    return targets


def _literal(node):
    if isinstance(node, ast.Constant):
        return (node.value is None or type(node.value) in (bool, int, str, bytes)
                or type(node.value) is float and math.isfinite(node.value))
    if isinstance(node, (ast.List, ast.Tuple)):
        return all(map(_literal, node.elts))
    if isinstance(node, ast.Dict):
        return all(map(_literal, node.keys)) and all(map(_literal, node.values))
    return (isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub))
            and isinstance(node.operand, ast.Constant)
            and type(node.operand.value) in (int, float) and _literal(node.operand))


def _pattern(fn, imports):
    args = fn.args
    if (fn.decorator_list or fn.returns or args.args or args.posonlyargs or args.kwonlyargs
            or args.vararg or args.kwarg or not fn.name.startswith("test_")):
        return None
    body = _body(fn)
    if len(body) not in (1, 2) or not isinstance(body[-1], ast.Assert) or body[-1].msg is not None:
        return None
    subject = body[-1].test
    if isinstance(subject, ast.UnaryOp) and isinstance(subject.op, ast.Not):
        subject = subject.operand
    if isinstance(subject, ast.Compare):
        if len(subject.ops) != 1:
            return None
        left, right = subject.left, subject.comparators[0]
        if _literal(right):
            subject = left
        elif _literal(left):
            subject = right
        else:
            return None
    if len(body) == 2:
        assign = body[0]
        if not (isinstance(assign, ast.Assign) and len(assign.targets) == 1
                and isinstance(assign.targets[0], ast.Name) and isinstance(subject, ast.Name)
                and subject.id == assign.targets[0].id and subject.id not in imports.values()):
            return None
        subject = assign.value
    if not isinstance(subject, ast.Call) or ast.unparse(subject.func) not in imports:
        return None
    if not (all(map(_literal, subject.args)) and
            all(k.arg and _literal(k.value) for k in subject.keywords)):
        return None
    return subject, body[-1]


def _rows(fn, tree, imports):
    """Expand only one literal parametrize. Select original pytest item by verified row."""
    if not fn.decorator_list:
        yield None, fn, None
        return
    if len(fn.decorator_list) != 1:
        return
    mark = fn.decorator_list[0]
    if not (isinstance(mark, ast.Call) and ast.unparse(mark.func) == "pytest.mark.parametrize"
            and len(mark.args) == 2 and not mark.keywords
            and any(isinstance(node, ast.Import) and any(a.name == "pytest" and not a.asname
                    for a in node.names) for node in tree.body)
            and _bindings(tree.body)["pytest"] == 1 and not fn.args.defaults
            and not fn.args.posonlyargs and not fn.args.kwonlyargs
            and not fn.args.vararg and not fn.args.kwarg):
        return
    keys, rows = mark.args
    if not (isinstance(keys, ast.Constant) and type(keys.value) is str
            and isinstance(rows, (ast.Tuple, ast.List)) and 1 <= len(rows.elts) <= 100):
        return
    names = tuple(x.strip() for x in keys.value.split(","))
    if (names != tuple(a.arg for a in fn.args.args) or len(set(names)) != len(names)
            or set(names).intersection(imports.values()) or _bindings(fn.body).keys() & set(names)
            or any(a.annotation for a in fn.args.args)):
        return
    used = {x.id for b in fn.body for x in ast.walk(b) if isinstance(x, ast.Name)}
    if not set(names) <= used:
        return
    values = []
    for row in rows.elts:
        if not _literal(row):
            return
        if len(names) == 1:
            args = [row]
        elif isinstance(row, (ast.Tuple, ast.List)) and len(row.elts) == len(names):
            args = row.elts
        else:
            return
        values.append(dict(zip(names,args,strict=True)))

    class Expand(ast.NodeTransformer):
        def visit_Name(self, node):
            if node.id in self.env and isinstance(node.ctx, ast.Load):
                return copy.deepcopy(self.env[node.id])
            return node

    for i, env in enumerate(values):
        expansion = Expand()
        expansion.env = env
        clone = copy.deepcopy(fn)
        clone.args.args = []
        clone.decorator_list = []
        clone.body = [expansion.visit(x) for x in clone.body]
        yield i, clone, _sha(ast.dump(rows.elts[i]).encode())


def _inline(call, assertion, symbol):
    # Collapse source aliases and an immediately preceding local assignment.
    expr = copy.deepcopy(call)
    if symbol:
        expr.func = ast.Name(id=symbol, ctx=ast.Load())
    cond = copy.deepcopy(assertion.test)
    value = cond.operand if isinstance(cond,ast.UnaryOp) else cond
    if isinstance(value,ast.Compare):
        if _literal(value.left):
            value.comparators[0] = expr
        else:
            value.left = expr
    elif cond is value:
        cond = expr
    else:
        cond.operand = expr
    return cond


def _effective(call, assertion):
    return ast.dump(_inline(call,assertion,"subject"))


def _tests(sources, module, symbol):
    _need(type(sources) is dict, "test inventory")
    candidates, names, prior, assertions = {}, set(), set(), set()
    for path in sorted(sources, key=_path):
        raw = sources[path]
        _need(type(raw) is bytes, "test bytes")
        *folders, filename = path.split("/")
        if not ({"test", "tests"} & set(folders) and
                (filename.startswith("test_") or filename.endswith("_test.py"))):
            continue
        text, tree = _parse(raw)
        imports = _imports(tree, module, symbol)
        bound = _bindings(tree.body)
        lines = re.findall(rb"[^\r\n]*(?:\r\n|\r|\n|$)", raw)
        for fn in tree.body:
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            names.add((path, fn.name))
            if not isinstance(fn, ast.FunctionDef):
                continue
            for index, expanded, fingerprint in _rows(fn, tree, imports):
                body_id = tuple(map(ast.dump, _body(expanded)))
                prior.add(body_id)
                shape = _pattern(expanded, imports)
                if not shape or bound[fn.name] != 1:
                    continue
                call, assertion = shape
                effective = _effective(call, assertion)
                assertions.add(effective)
                full = b"".join(lines[fn.lineno-1:fn.end_lineno])
                record = dict(path=path, name=fn.name, line=fn.lineno,
                              file_sha256=_sha(raw), test_sha256=_sha(full),
                              row=index, row_sha256=fingerprint,
                              call_line=call.lineno, assert_line=assertion.lineno)
                candidates[path,fn.name,index] = record, body_id, text, call, assertion, effective
    return candidates, names, prior, assertions


def _signals(title, body, module, symbol, item):
    record, _, text, call, assertion, _ = item

    def flat(s):
        return " ".join(s.split())

    def named(token):
        return any(re.search(r"(?<!\w)"+re.escape(token)+r"(?!\w)", s) for s in (title, body))

    def present(token):
        return any(flat(token) in flat(s) for s in (title, body))

    def code_present(token):
        pattern = r"(?<!\w)"+re.escape(flat(token))+r"(?!\w)"
        return any(re.search(pattern, flat(s)) for s in (title, body))

    def same_assert(token):
        # Match whitespace-insensitive spelling, including the assignment collapsed into the call.
        key = re.sub(r"\s+","",token)
        return any(key in re.sub(r"\s+","",x)
                   for x in (title,body))
    assertions = [ast.get_source_segment(text, assertion),ast.unparse(assertion)]
    assertions += ["assert " + ast.unparse(_inline(call,assertion,name)) for name in (None,symbol)]
    args = ast.unparse(call).split("(", 1)[1]
    values = [n.value for node in (call, assertion) for n in ast.walk(node)
              if isinstance(n, ast.Constant)]
    literals = [str(v) for v in values if (type(v) is str and len(v.strip()) >= 3)
                or (type(v) in (float, int) and abs(v) >= 10)]
    return dict(symbol_named=named(symbol), qualified_named=named(module+"."+symbol),
                call_overlap=any(code_present(x) for x in (ast.get_source_segment(text, call),
                                                      ast.unparse(call), symbol+"("+args)),
                literal_overlap=any(map(present, literals)),
                assertion_overlap=any(code_present(x) or same_assert(x) for x in assertions),
                test_named=named(record["name"]))


def select(path, before, after, base_tests, merged_tests, *, title, body):
    """Select by rule tier, path bytes, starting line, identifier and row before issue checks.

    The caller must verify case linkage, source coverage and the frozen text.
    A body may be empty. There is no re-selection after seeing any result.
    """
    _need(type(title) is str and title.strip() and type(body) is str, "issue text")
    module, symbol = _target(path, before, after)
    old, names, prior, effective = _tests(base_tests, module, symbol)
    new, _, _, _ = _tests(merged_tests, module, symbol)
    def key(k):
        return _path(k[0]), new[k][0]["line"], k[1], -1 if k[2] is None else k[2]
    def tier(k):
        return 2 if k[2] is not None else int(k[:2] in names)
    ordered = sorted(new, key=key)
    added = sorted((k for k in ordered if new[k][1] not in prior
                    and new[k][5] not in effective), key=lambda k: (tier(k), key(k)))
    preserved = [k for k in ordered if k in old and base_tests[k[0]] == merged_tests[k[0]] and
                 new[k][0]["test_sha256"] == old[k][0]["test_sha256"]]
    if not added:
        raise Ineligible("no new qualifying assertion")
    common = dict(module=module, symbol=symbol, implementation=path,
                  previous_sha256=_sha(before), merged_sha256=_sha(after))

    def record(key):
        flags = _signals(title, body, module, symbol, new[key])
        return dict(new[key][0], **common, signals=flags)

    primary = record(added[0])
    primary["stratum"] = ("new", "revised", "parameter")[tier(added[0])]
    flags = primary["signals"]
    if flags["test_named"] or flags["assertion_overlap"]:
        raise Ineligible("primary test name or assertion in issue")
    secondary = record(preserved[0]) if preserved else None
    return dict(module=module, symbol=symbol, primary=primary, secondary=secondary, signals=flags)


ORDER = ("previous", "merged", "merged", "previous")
UNKNOWN = ("resource", "harness", "setup", "skip", "missing", "uncertain")
ORIGIN = {"pass": "completed", "assertion": "assert_false", "exception": "target_exception"}
PINNED = ("path", "name", "file_sha256", "test_sha256", "call_line", "assert_line",
          "implementation", "module", "symbol", "row", "row_sha256")


def _observation(test, file, status, proof):
    if status in UNKNOWN:
        _need(proof is None, "keep failure details in the external ledger")
        return None, status
    _need(status in ORIGIN, "unrecognized terminal code")
    if type(proof) is not dict:
        return None, "unverified"
    for key in PINNED:
        if key not in proof or type(proof.get(key)) is not type(test[key]) or proof.get(key) != test[key]:
            return None, "identity"
    if (proof.get("implementation_sha256") != test[file+"_sha256"]
            or proof.get("phase") != "call" or proof.get("origin") != ORIGIN[status]
            or type(proof.get("hits")) is not int or proof["hits"] != 1
            or proof.get("verified") is not True):
        return None, "unverified"
    trace = proof.get("observation_sha256")
    if type(trace) is not str or not re.fullmatch("[0-9a-f]{64}", trace):
        return None, "unverified"
    return (status, trace), None


def reduce_test(test, runs):
    """Collapse four ordered records for one locked function. No imputation.

    Input is a reviewed event projection, never an arbitrary pytest exit code.
    The external runner must establish all terminal causes and evidence.
    """
    _need(type(test) is dict and all(k in test for k in (*PINNED, "previous_sha256", "merged_sha256")),
          "locked test required")
    for key in ("previous_sha256", "merged_sha256", "file_sha256", "test_sha256"):
        _need(type(test[key]) is str and re.fullmatch("[0-9a-f]{64}", test[key]), "digest required")
    _need(test["previous_sha256"] != test["merged_sha256"], "distinct files required")
    for key in ("path", "name", "module", "symbol", "implementation"):
        _need(type(test[key]) is str and test[key], "test identity")
    _need((test["row"] is None and test["row_sha256"] is None)
          or (type(test["row"]) is int and 0 <= test["row"] < 100
              and type(test["row_sha256"]) is str
              and re.fullmatch("[0-9a-f]{64}",test["row_sha256"])), "parameter pin")
    for key in ("call_line", "assert_line"):
        _need(type(test[key]) is int and test[key] > 0, "source position")
    _need(type(runs) in (tuple, list) and len(runs) == 4, "four repeat positions required")
    observed = []
    for row, file in zip(runs, ORDER, strict=True):
        _need(type(row) in (list, tuple) and len(row) == 3 and row[0] == file
              and type(row[1]) is str, "ordered terminal row")
        observed.append(_observation(test, *row))
    results = []
    for a, b in ((0, 3), (1, 2)):
        first, cause = observed[a]
        second, other = observed[b]
        reason = cause or other or ("divergent" if first != second else None)
        results.append((None, reason, None) if reason else
                       (int(first[0] != "pass"), None, first[1]))
    outcomes, reasons, traces = zip(*results)
    return dict(outcomes=outcomes, reasons=reasons, traces=traces)
