"""Compare every printed function example with its own accepted file, treating prompts as data."""
import argparse
import ast
from collections import Counter
import doctest
import json
from pathlib import Path

from ..doc_examples.audit import ADAPTERS
from ..doc_examples.extract import arguments, literal
from ..record import check, digest, dump
from ..sandbox import ReceiptBank
from ..transfer.checks import corpus
from ..upstream.splice import function
from .material import HERE, REPORT, inventory

RECEIPT = HERE / "example_returns.json.gz"
SUMMARY = HERE / "example_returns.json"
PROBLEMS = {"syntax", "wrong_expression", "wrong_output", "wrong_repr", "error"}


def calls(text, uid):
    """One line per example here. Never evaluate a name, import or call in a docstring."""
    entry = corpus()[uid][0]["entry"]
    node = function(ast.parse(text),entry)
    doc = ast.get_docstring(node,clean=False) or ""
    parsed = doctest.DocTestParser().get_examples(doc)
    prompts = [i for i,s in enumerate(doc.splitlines()) if s.lstrip().startswith(">>>")]
    check([ex.lineno for ex in parsed]==prompts,"unrecognized example prompt")
    for ex in parsed:
        source = ex.source.strip()
        check("\n" not in source and not ex.options and not ex.exc_msg,"unsupported directive")
        row = dict(line=node.body[0].lineno+ex.lineno,source=source,display=ex.want.rstrip("\n"))
        check(text.splitlines()[row["line"]-1].strip()==">>> "+source,"example location")
        if uid=="U08" and source=="from colour import rgb2hex" and not ex.want:
            yield dict(row,kind="setup")
            continue
        if not ex.want:
            yield dict(row,kind="missing_output")
            continue
        try:
            expression = ast.parse(source,mode="eval")
        except SyntaxError:
            yield dict(row,kind="syntax")
            continue
        expr = expression.body
        if not (isinstance(expr,ast.Call) and isinstance(expr.func,ast.Name) and expr.func.id==entry):
            names = sorted({n.id for n in ast.walk(expr) if isinstance(n,ast.Name)})
            yield dict(row,kind="wrong_expression",names=names)
            continue
        try:
            x,explicit,helper = arguments(uid,source)
        except ValueError:
            # The generated is_sorted calls also contain signed integer literals.
            if uid!="U04" or len(expr.args)!=1 or not isinstance(expr.args[0],ast.List):
                raise
            values = []
            for item in expr.args[0].elts:
                if isinstance(item,ast.UnaryOp) and isinstance(item.op,ast.USub):
                    value = literal(item.operand)
                    check(type(value) is int,"unsupported signed value")
                    values.append(-value)
                else:
                    values.append(literal(item))
            check(all(type(value) is int for value in values) and len(values)<=12,"unsupported list")
            check(len(expr.keywords)<=1 and all(k.arg=="strict" and type(literal(k.value)) is bool
                                                for k in expr.keywords),"unsupported flag")
            x = [[values],{k.arg:literal(k.value) for k in expr.keywords}]
            explicit,helper = bool(expr.keywords),False
        expected = literal(ast.parse(ex.want.strip(),mode="eval").body)
        yield dict(row,kind="call",input=x,expected=expected,helper=helper,explicit=explicit)


def assess(text,uid,bank):
    examples = list(calls(text,uid))
    for row in examples:
        if row["kind"]!="call":
            continue
        entry,adapter = ADAPTERS[uid]
        check(entry==corpus()[uid][0]["entry"],"wrong adapter")
        program = text+"\n\ndef transform(x):\n"+adapter+f"    return {entry}(*x[0], **x[1])\n"
        out = bank(program,row["input"])
        row["actual"] = out
        if out["status"]!="ok":
            row["kind"] = "error"
            continue
        row["typed"] = dump(out["output"])==dump(row["expected"])
        row["printed"] = repr(out["output"])==row["display"]
        row["kind"] = "wrong_output" if not row["typed"] else "wrong_repr" if not row["printed"] else "passes"
    return examples


def file_counts(rows):
    kinds = Counter(r["kind"] for r in rows)
    return Counter(files=1, prompts=len(rows), with_examples=int(len(rows)>kinds["setup"]),
                   affected=int(bool(set(kinds)&PROBLEMS)), call_errors=int(any(
                       k in kinds for k in ("error","wrong_output","wrong_repr"))),
                   prompt_errors=int(bool({"syntax","wrong_expression"}&set(kinds))),**kinds)


def totals(items):
    c = Counter()
    for item in items:
        c.update(item)
    return c


def run(path,live):
    sources,trials,base = inventory()
    recorded = json.loads(REPORT.read_bytes())
    check(dump(trials)==dump(recorded["trials"]) and dump(base)==dump(recorded["by_wave"]),"mismatched grades")
    bank = ReceiptBank(path,live)
    records, groups = {}, {}
    for key,(uid,y,text) in sorted(sources.items()):
        ref = digest(corpus()[uid][0]["files"][y])
        examples = assess(text,uid,bank)
        records[key] = dict(uid=uid,matched=y,ref=ref,examples=examples)
        groups[key] = file_counts(examples)
    for key,record in records.items():
        ref = record["ref"]
        check(not groups[ref]["affected"] and not groups[ref]["missing_output"],"reference example issue")
        groups[key]["fewer_prompts"] = int(groups[key]["prompts"]<groups[ref]["prompts"])
        groups[key]["prompts_lost"] = max(0,groups[ref]["prompts"]-groups[key]["prompts"])
    by_wave = {}
    for wave in base:
        keys = [r["file"] for r in trials.values() if r["wave"]==wave and "file" in r]
        check(len(keys)==base[wave]["accepted"],"delivery count")
        by_wave[wave] = dict(assignments=base[wave]["assigned"],accepted=len(keys),
                             distinct=totals(groups[k] for k in set(keys)),
                             exposures=totals(groups[k] for k in keys),
                             trials=sorted(t for t,r in trials.items() if r["wave"]==wave
                                           and "file" in r and groups[r["file"]]["affected"]))
    return dict(reference=totals(groups[k] for k in records if k==records[k]["ref"]),
                other=totals(groups[k] for k in records if k!=records[k]["ref"]),
                by_wave=by_wave,records=records,receipts=bank.close())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--execute",type=Path,help="Fresh receipt destination, macOS only")
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    data = run(args.execute or RECEIPT,bool(args.execute))
    if args.write:
        check(not args.execute or args.execute.resolve()==RECEIPT,"only official receipts")
        SUMMARY.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")
    print(dump(data["reference"]),dump(data["other"]))
    print({k:len(v["trials"]) for k,v in data["by_wave"].items()})
    expected = json.loads(SUMMARY.read_bytes())
    if args.execute and args.execute.resolve()!=RECEIPT:
        for r in (data,expected):
            del r["receipts"]
    check(dump(data)==dump(expected),"example results changed")


if __name__=="__main__":
    main()
