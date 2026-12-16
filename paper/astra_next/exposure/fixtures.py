"""Compare static call sites and expected values. No project modules are imported."""
import ast
from collections import Counter
from dataclasses import dataclass
import doctest

from . import arguments, digest, dump, require


def function(text, name):
    node, = [n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == name]
    return node


def span(node):
    return [node.lineno, node.end_lineno]


def lines(text, first, last):
    return "".join(text.splitlines(keepends=True)[first-1:last])


def typed(value):
    """In particular, False, 0, 0.0 and the string '0' are different."""
    if isinstance(value, (list, tuple)):
        return type(value).__name__, tuple(map(typed, value))
    if isinstance(value, dict):
        return "dict", tuple((k, typed(v)) for k, v in sorted(value.items()))
    return type(value).__name__, value


@dataclass(frozen=True)
class Example:
    index: int
    first: int
    last: int
    source: str
    want: str

    def call(self, entry):
        tree = ast.parse(self.source)
        if len(tree.body) == 1 and isinstance(tree.body[0], ast.Expr):
            call = tree.body[0].value
            if isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == entry:
                return call
        return None

    def literal(self, entry):
        call = self.call(entry)
        if not call or not self.want or any(k.arg is None for k in call.keywords):
            return None
        try:
            return ([ast.literal_eval(n) for n in call.args],
                    {k.arg: ast.literal_eval(k.value) for k in call.keywords},
                    ast.literal_eval(self.want))
        except (ValueError, SyntaxError):
            return None  # e.g. underscore("IOError"), key=str.lower


def examples(text, node):
    doc = ast.get_docstring(node, clean=False)
    out = []
    for i, ex in enumerate(doctest.DocTestParser().get_examples(doc or ""), 1):
        first = node.body[0].lineno + ex.lineno
        last = first + len(ex.source.splitlines()) + len(ex.want.splitlines()) - 1
        require(lines(text, first, first).strip() == ">>> " + ex.source.splitlines()[0],
                "ambiguous doctest line")
        out.append(Example(i, first, last, ex.source.rstrip("\n"), ex.want.rstrip("\n")))
    return out


def rewrite(old, new, node, option):
    """Check the only edit in a worked example is explicitly passing the old default."""
    if old.source == new.source and old.want == new.want:
        return "verbatim"
    a, b = old.call(node.name), new.call(node.name)
    require(a and b and old.want == new.want, "changed example or return value")
    if len(b.args) == len(a.args) + 1:
        require(node.args.args[len(a.args)].arg == option["name"], "unexpected positional argument")
        value = b.args.pop()
    else:
        index, = [i for i, k in enumerate(b.keywords) if k.arg == option["name"]]
        value = b.keywords.pop(index).value
    require(typed(ast.literal_eval(value)) == typed(option["values"][0]) and ast.dump(a) == ast.dump(b),
            "example edits go beyond an explicit old default")
    return "explicit_old_default"


def fixtures(case, record, holdout, extra, small):
    """Reconstruct the call inventory, counting two labels for a call only once."""
    data = {}
    seen = set()

    def insert(key, args, kwargs, outputs):
        ident = dump([args, kwargs])
        require(ident not in seen and key not in data and len(outputs) == 2, "repeated or unpaired call")
        seen.add(ident)
        data[key] = (args, kwargs, outputs)

    for i, ex in enumerate(case["examples"]):
        args = arguments(case, ex)
        insert("shown" if not i else f"hidden/{i}", args, {}, ex["outputs"])
        if "option" in record:
            opt = record["option"]
            for j, v in enumerate(opt["values"]):
                insert(f"override/{i}/{j}", args, {opt["name"]: v}, [ex["outputs"][j]] * 2)
    for i, ex in enumerate(holdout):
        insert(f"independent/{i}", ex["args"], ex["kwargs"], ex["outputs"])
    for name, ex in extra.items():
        insert(f"extra/{name}", *ex)
    for ex in small:
        require(dump(extra[ex["origin"]]) == dump([ex[k] for k in ("args", "kwargs", "outputs")]),
                "supplement is not a subset")
    return data


def compare(literal, fixture, rgb=False):
    """Keep exact typed calls, equal RGB channel values and argument reuse distinct."""
    args, kw, want = literal
    xs, opts, outputs = fixture
    if typed(args) != typed(xs):
        if not (rgb and len(args) == len(xs) == 1 and
                all(type(v) in (list, tuple) and len(v) == 3 and
                    all(type(t) in (int, float) for t in v) for v in (args[0], xs[0])) and
                list(args[0]) == list(xs[0])):
            return None
        prefix = "rgb_channels"
    else:
        prefix = "typed"
    sides = [i for i, y in enumerate(outputs) if typed(y) == typed(want)]
    if typed(kw) != typed(opts):
        prefix += "_different_options"
    return dict(match=prefix, equal_value_sides=sides)


def source_literals(text):
    """Only whole literal expressions, excluding docstrings. No substring search."""
    mod = ast.parse(text)
    docs = {n.body[0].value for n in [mod, *mod.body]
            if isinstance(n, (ast.FunctionDef, ast.Module)) and ast.get_docstring(n) is not None}
    out = {}
    for node in ast.walk(mod):
        if node in docs or not isinstance(node, (ast.Constant, ast.List, ast.Tuple, ast.UnaryOp)):
            continue
        try:
            value = ast.literal_eval(node)
        except ValueError:
            continue
        out.setdefault(typed(value), set()).add(node.lineno)
    return out


def align_fixtures(case, data, by_side):
    """Coverage counts use a union over source variants, not a count of prompt repetitions."""
    u = case["id"]
    literals = [source_literals(src) for src in case["files"]]
    demos, demo_values = [], set()
    for s, examples_ in enumerate(by_side):
        for e in examples_:
            triple = e.literal(case["entry"])
            if triple is not None:
                demos.append((s, e.index, triple))
            if e.want and e.call(case["entry"]):
                demo_values.add(typed(ast.literal_eval(e.want)))
    counts, matches, weak = {}, [], {}
    shown_args, _, shown_outputs = data["shown"]
    for key, fixture in data.items():
        group = key.split("/")[0]
        args, kw, outputs = fixture
        row = counts.setdefault(group, Counter())
        row["calls"] += 1
        row["separate"] += int(typed(outputs[0]) != typed(outputs[1]))
        row["args_as_shown"] += int(typed(args) == typed(shown_args))
        row["named"] += int(bool(kw))
        row["same_output_as_shown_either_side"] += int(any(typed(v) == typed(y) for v in outputs
                                                           for y in shown_outputs))
        row["same_value_as_any_doc_example"] += int(any(typed(v) in demo_values for v in outputs))
        locations = [sorted(pool.get(typed(args[0]), ())) for pool in literals]
        if any(locations):
            row["first_arg_literal"] += 1
            weak[key] = locations
        flags = set()
        for side, index, triple in demos:
            hit = compare(triple, fixture, u == "U08")
            if hit is not None:
                matches.append(dict(fixture=key, source=side, example=index, **hit))
                if hit["equal_value_sides"]:
                    flags.add(hit["match"])
        row.update(flags)
    return dict(groups=counts, doc_matches=matches, first_arg_literal_lines=weak)


def summarize_sources(case, record, refs, selectors):
    uid, entry = case["id"], case["entry"]
    nodes = [function(src, entry) for src in case["files"]]
    docs = [examples(src, node) for src, node in zip(case["files"], nodes)]
    variants = []
    for s, (node, text, variant) in enumerate(zip(nodes, case["files"], record["variants"])):
        require(digest(text) == variant["file_sha256"], "source hash")
        if variant["kind"] == "exact":
            source = record["sources"][variant["source_index"]]
            require(digest(lines(text, *span(node))) == source["function_sha256"], "function hash")
        if "option" in record:
            i = [a.arg for a in node.args.args].index(record["option"]["name"]) - len(node.args.args)
            require(i < 0 and typed(ast.literal_eval(node.args.defaults[i])) ==
                    typed(record["option"]["values"][s]), "option default")
        variants.append(dict(kind=variant["kind"], sha256=variant["file_sha256"], function=span(node),
                             docstring=span(node.body[0]), literal_calls=sum(
                                 e.literal(entry) is not None for e in docs[s])))
    changed = []
    if "option" in record:
        a, b = case["files"]
        for i, (x, y) in enumerate(zip(a.splitlines(), b.splitlines(), strict=True), 1):
            if x != y:
                part = ("signature" if i < nodes[0].body[0].lineno else
                        "docstring" if i <= nodes[0].body[0].end_lineno else "body")
                changed.append(dict(line=i, part=part, original=x.strip(), counterfactual=y.strip()))
    tests = {}
    for i, source in enumerate(record["sources"]):
        first, second = refs[f"{uid}-{i}"]
        a, b = first["tests"], second["tests"]
        require(a.keys() == b.keys() and all(a[k]["called"] == b[k]["called"] for k in a),
                "reference coverage differs")
        require([first, second][i]["module"] == source["module_sha256"], "release module")
        tests[str(i)] = dict(nodes=len(a), called=sum(r["called"] for r in a.values()),
                             different=sum(a[k]["result"] != b[k]["result"] for k in a))
    worked = []
    for ex, other in zip(*docs, strict=True):
        item = dict(index=ex.index, lines=[ex.first, ex.last], source=ex.source, want=ex.want,
                    literal=ex.literal(entry) is not None,
                    counterpart=rewrite(ex, other, nodes[0], record["option"]))
        require((ex.first, ex.last) == (other.first, other.last), "example moved")
        if not selectors[uid]:
            path = record["sources"][0]["path"]
            key = f"{path}::{entry}::{ex.index}"
            outcomes = [r["tests"][key] for r in refs[f"{uid}-0"]]
            require(all(r["called"] == bool(ex.call(entry)) for r in outcomes), "doctest exposure")
            item.update(node=key, called=outcomes[0]["called"],
                        required_by=[i for i, r in enumerate(outcomes) if r["result"] == "passed"])
        worked.append(item)
    if not selectors[uid]:
        require(tests["0"]["nodes"] == len(worked), "incomplete doctest coverage")
    return dict(variants=variants, option=record.get("option"), changed_lines=changed,
                worked_examples=worked, references=tests), docs


def anchor_spans(record, anchors, case, modules):
    """Locate anchor ranges in released functions and full modules by path and revision."""
    hits = {}
    for name, anchor in anchors.items():
        i = anchor["source_index"]
        src = record["sources"][i]
        if anchor["path"] != src["path"]:
            continue
        require(anchor["sha256"] == src["module_sha256"], "anchor module")
        start, stop = anchor["lines"]
        first, last = src["lines"]
        a, b = max(first, start), min(last, stop)
        full = modules["installed"]
        if a > b and not full:
            continue
        item = dict(revision=i, path=anchor["path"], anchor=[start, stop], kind=anchor["kind"])
        if a <= b:
            item["function_intersection"] = [a, b]
        if full:
            require(digest(full[i]) == anchor["sha256"] and
                    digest(lines(full[i], start, stop)) == anchor["span_sha256"], "module anchor bytes")
            item["full_module"] = True
        if a <= b:
            text = case["files"][i]
            offset = function(text, case["entry"]).lineno - first
            if start + offset >= 1 and stop <= last:
                require(digest(lines(text, start + offset, stop + offset)) == anchor["span_sha256"],
                        "excerpt anchor bytes")
                item["full_excerpt"] = True
        hits[name] = item
    return dict(count=len(anchors), release_overlap=hits)
