"""Read in-memory source spans from a verified public tree. Never extract to disk."""
import ast
from pathlib import PurePosixPath
import re
import tarfile

from . import ROOT, digest, dump, parse, require
from .fixtures import span, typed


def public_files(folder, tree, wanted):
    commit = tree["commit"]
    require(re.fullmatch("[0-9a-f]{40}", commit), "invalid public revision")
    path = folder / (commit + ".tar.gz")
    require(path.is_file() and not path.is_symlink(), f"missing {commit}.tar.gz")
    hashes, chosen = {}, {}
    total = 0
    with tarfile.open(path, mode="r:gz") as tar:
        for member in tar:
            if not member.isfile():
                continue
            parts = PurePosixPath(member.name).parts
            require(len(parts) > 1 and parts[0].endswith("-" + commit) and ".." not in parts,
                    "invalid archive path")
            name = "/".join(parts[1:])
            total += member.size
            require(name not in hashes and member.size <= 32 * 1024**2 and total <= 256 * 1024**2,
                    "unexpected archive member")
            with tar.extractfile(member) as stream:
                data = stream.read()
            hashes[name] = digest(data)
            if name in wanted:
                chosen[name] = data
    inventory = "".join(f"{hashes[k]}  {k}\n" for k in sorted(hashes))
    require(digest(inventory) == tree["tree_sha256"] and hashes[tree["path"]] == tree["module_sha256"],
            "public source tree mismatch")
    require(chosen.keys() == set(wanted), "missing test source")
    return chosen


def functions(raw):
    """Resolve class-qualified test names, including their decorators."""
    module = ast.parse(raw)
    definitions = {}
    for n in module.body:
        if isinstance(n, ast.FunctionDef):
            definitions[n.name] = n
        elif isinstance(n, ast.ClassDef):
            for k in n.body:
                if isinstance(k, ast.FunctionDef):
                    definitions[n.name + "::" + k.name] = k
    return definitions


def proof(raw, node):
    begin = min([node.lineno] + [a.lineno for a in getattr(node, "decorator_list", [])])
    data = b"".join(raw.splitlines(keepends=True)[begin-1:node.end_lineno])
    return [begin, node.end_lineno, digest(data)]


def fingerprint(value):
    return digest(dump(typed(value)))


def fact(node, args, kwargs, expected):
    """Share only hashes, line ranges and a few categorical facts."""
    return dict(lines=span(node), first=fingerprint(args[0]), value=fingerprint(expected),
                call=fingerprint([args, kwargs]))


def require_call(test, target, pattern):
    calls = [n for n in ast.walk(test) if isinstance(n, ast.Call)
             and isinstance(n.func, (ast.Name, ast.Attribute))
             and ast.unparse(n.func).split(".")[-1] == target]
    require(len(calls) == 1, "ambiguous target call")
    expected = ast.parse(pattern, mode="eval").body
    require(ast.dump(calls[0]) == ast.dump(expected), "unrecognized target call")


def literal(node):
    return ast.literal_eval(node)


def parameter(test, identifier):
    """Read the literal pytest parameter or the value row before Click's marker transform."""
    decorated = test.decorator_list[0].args[1]
    if isinstance(decorated, ast.Name):
        raise ValueError("unresolved parameter table")
    for row in decorated.elts:
        if isinstance(row, ast.Call):
            label, = [literal(k.value) for k in row.keywords if k.arg == "id"]
            if label == identifier:
                return row, [literal(a) for a in row.args]
        else:
            values = list(literal(row))
            if "-".join(map(str, values)) == identifier:
                return row, values
    raise ValueError(f"no static pytest row for {identifier!r}")


def classify(uid, test, ident, raw, definitions, helper_spans):
    """Only recognize the pinned idioms. Do not evaluate any test or target."""
    name = test.name
    if uid == "U01":
        require_call(test, "to_snake", "to_snake(value)")
        row, (value, expected) = parameter(test, ident)
        return "direct", [fact(row, [value], {}, expected)]
    if uid == "U02":
        if name in ("test_auto_shorthelp", "test_removing_multiline_marker"):
            return "cli", []
        require_call(test, "make_default_short_help", "click.utils.make_default_short_help(value, max_length)")
        mode, label = ident.rsplit("-", 1)
        row, (value, limit, expected) = parameter(test, label)
        if mode == "":
            return "direct", [fact(row, [value, limit], {}, expected)]
        require(mode == "no-wrap mark", "unknown Click marker")
        transform = test.decorator_list[1].args[1].elts[1].args[0]
        require(ast.dump(transform) == ast.dump(ast.parse(
            r'lambda text: "\n\b\n" + "  ".join(text.split(" ")) + "\n"', mode="eval").body),
            "unknown Click transform")
        # Literal, independently specified string substitution. Never call the lambda.
        return "marker_derived", [fact(row, ["\n\b\n" + value.replace(" ", "  ") + "\n", limit], {}, expected)]
    if uid == "U03":
        if name == "test_camelize":
            require_call(test, "camelize", "inflection.camelize(underscore)")
            table, = [n for n in ast.parse(raw).body if isinstance(n, ast.Assign)
                      and ast.unparse(n.targets[0]) == "CAMEL_TO_UNDERSCORE"]
            helper_spans["identifier_table"] = proof(raw, table)
            row, = [item for item in table.value.elts if "-".join(literal(item)) == ident]
            expected, value = literal(row)
            return "direct", [fact(row, [value], {}, expected)]
        expr = test.body[0].test
        call, = expr.comparators
        require(call.func.attr == "camelize" and not call.keywords, "unexpected casing test")
        return "direct", [fact(expr, [literal(n) for n in call.args], {}, literal(expr.left))]
    if uid == "U04":
        require_call(test, "is_sorted", "mi.is_sorted(iter(iterable), key=key, reverse=reverse, strict=strict)")
        loop, = test.body
        require(isinstance(loop, ast.For), "unexpected sorting test")
        values = []
        for row in loop.iter.elts:
            data, options, expected = row.elts
            item = dict(lines=span(row), value=fingerprint(literal(expected)))
            try:
                item["first"] = fingerprint(literal(data))
            except ValueError:
                require(any(isinstance(n, ast.Call) for n in ast.walk(data)), "unrecognized list")
            values.append(item)
        return "iterator", values
    if uid == "U05":
        if name == "testInvalidBooleansParsing":
            expr = test.body[0].value
            require(expr.func.attr == "assertRaises" and expr.args[1].attr == "parseBoolValue", "raises")
            return "raises", [dict(lines=span(expr), first=fingerprint(literal(expr.args[2])))]
        helper = definitions["TestConfigParsing::assertParses"]
        require_call(helper, "parseBoolValue", "markdown.util.parseBoolValue(value, False)")
        helper_spans["assertParses"] = proof(raw, helper)
        helper_spans["unselected_preserve"] = proof(raw, definitions["TestConfigParsing::testPreserveNone"])
        items = []
        for expr in test.body:
            require(expr.value.func.attr == "assertParses", "unexpected Boolean helper")
            value, expected = map(literal, expr.value.args)
            items.append(fact(expr, [value, False], {}, expected))
        return "helper", items
    if uid == "U06":
        # Test expectations are rendered strings. Do not cast them into direct call results.
        if name in ("test_int", "test_int_base"):
            row, values = parameter(test, ident)
            return "template", [dict(lines=span(row), first=fingerprint(values[0]),
                                     value=fingerprint(values[-1]))]
        require(name in ("test_int_default", "test_int_special_method"), "unknown template")
        expr = test.body[-1].test
        item = dict(lines=span(expr), value=fingerprint(literal(expr.comparators[0])))
        if name == "test_int_default":
            item["first"] = fingerprint(literal(expr.left.keywords[0].value))
        return "template", [item]
    if uid == "U07":
        setup = definitions["UtilsTests::setUp"]
        helper_spans["setUp"] = proof(raw, setup)
        value = literal(setup.body[0].value)
        expr = test.body[0].test
        if name == "test_lowerstrip":
            require(expr.left.func.id == "lowerstrip", "unexpected wrapper")
            return "wrapper", [dict(lines=span(expr), first=fingerprint(value),
                                    value=fingerprint(literal(expr.comparators[0])))]
        require(expr.left.func.id == "strip_punc" and ast.unparse(expr.left.args[0]) == "self.text", "setup")
        return "direct", [fact(expr, [value], {k.arg: literal(k.value) for k in expr.left.keywords},
                               literal(expr.comparators[0]))]
    require(uid == "U09", "unrecognized case")
    if not name.startswith("test_smart_truncate"):
        body = test.body[int(ast.get_docstring(test) is not None):]
        require(len(body) % 3 == 0, "unexpected slugify setup")
        rows = []
        for j in range(0, len(body), 3):
            assign, statement, assertion = body[j:j + 3]
            require(statement.value.func.id == "slugify" and assertion.value.func.attr == "assertEqual" and
                    ast.unparse(statement.value.args[0]) == "txt", "unexpected slugify inputs")
            rows.append(dict(lines=[assign.lineno, assertion.end_lineno], first=fingerprint(literal(assign.value)),
                             value=fingerprint(literal(assertion.value.args[1]))))
        return "wrapper", rows
    assign, statement, assertion = test.body
    value = literal(assign.value)
    call = statement.value
    require(call.func.id == "smart_truncate" and ast.unparse(call.args[0]) == "txt"
            and ast.unparse(assertion.value) == "self.assertEqual(r, txt)", "truncate assertion")
    return "direct", [fact(call, [value], {k.arg: literal(k.value) for k in call.keywords}, value)]


def extract(folder):
    index_raw = (ROOT / "trees/tree_index.json").read_bytes()
    ref_raw = (ROOT / "trees/references.json").read_bytes()
    require(digest(index_raw) ==
            "94bb68d593cfc702a6cad72e807645823027a44ba517e0310afb1fc18bb811d3", "unpinned trees")
    require(digest(ref_raw) ==
            "706576ac86d9a24203dec4ffe636af388ba73db69611ee4105c64c63ae582dc9", "unpinned references")
    index, refs = parse(index_raw), parse(ref_raw)
    result = {}
    for revision, (a, b) in refs.items():
        uid = revision[:3]
        if uid in ("U08", "U10"):
            continue
        tree = index[revision]
        selected = sorted(a["tests"])
        require(b["tests"].keys() == a["tests"].keys(), "reference mismatch")
        files = public_files(folder, tree, {key.split("::")[0] for key in selected})
        definitions = {path: functions(raw) for path, raw in files.items()}
        spans, helpers, called = {}, {}, {}
        for rank, nodeid in enumerate(selected):
            base, _, ident = nodeid.partition("[")
            path, name = base.split("::", 1)
            test = definitions[path][name]
            if base not in spans:
                spans[base] = proof(files[path], test)
            if a["tests"][nodeid]["called"]:
                kind, data = classify(uid, test, ident.removesuffix("]"), files[path], definitions[path], helpers)
                called[str(rank)] = [kind, data]
        result[revision] = dict(tree_sha256=tree["tree_sha256"], nodes_sha256=digest(dump(selected)),
            files={k: digest(v) for k, v in files.items()}, spans=spans, helpers=helpers, called=called)
    return result


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    print(dump(extract(parser.parse_args().folder)))
