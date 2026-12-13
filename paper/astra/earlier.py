"""Re-score archived expressions and caption choices using only stdlib and saved JSON.

Run from the repository root with python3 -B -S paper/astra/earlier.py.
Reference algorithms and domains follow the written protocols in docs/ (20261128).
"""
import ast
import hashlib
import itertools as it
import json
import operator
from collections import Counter, defaultdict
from pathlib import Path

Q, O = "quix_contract_reversal", "quix_rule_omission"
C, D, M = "output_provenance", "selection_disclosure", "matplotlib_replication"
W = "week2_replication"
TARGETS = ("upstream", "alternative")
HASHES, CHECKS, DIFFERENCES = {}, Counter(), []


def verify(tag, got, saved):
    CHECKS[tag] += 1
    if got != saved:
        DIFFERENCES.append(dict(field=tag, independent=got, deposited=saved))


def read(series, name="results"):
    path = Path("analysis") / (series + ("_20261129" if series == W else "_20261128")) / (name+".json")
    raw = path.read_bytes()
    HASHES[str(path)] = hashlib.sha256(raw).hexdigest()
    return json.loads(raw)


def panels():
    tables = {}
    for name in (Q, O, C, D, M, W):
        record = read(name)
        plan = read(name, "plan")
        verify(name+".plan", list(HASHES.values())[-1], record["plan_sha256"])
        if name in (Q, O):
            expected = {(b["id"],arm): (b["wave"],digest) for b in plan["blocks"]
                        for arm,digest in b["prompt_sha256"].items()}
        elif name in (C,D):
            expected = {(b["id"],a["id"]): (b["wave"],a["prompt_sha256"])
                        for b in plan["blocks"] for a in b["calls"]}
        else:
            expected = {(a["id"] if name==M else (a["study"],a["block"],a["arm"])):
                        (a["wave"],a["prompt_sha256"]) for a in plan["assignments"]}
        rows = record["rows"]
        seen = set()
        for r in rows:
            key = ((r["study"],r["block"],r["arm"]) if name==W else r["id"] if name==M
                   else (r["block"],r.get("arm", r.get("call_id"))))
            if key in seen:
                raise ValueError(key)
            seen.add(key)
            wave, digest = expected[key]
            verify(name+".prompt", r["prompt_sha256"], digest)
            verify(name+".wave", r.get("wave",wave), wave)
            r["wave"] = wave
        verify(name+".n", len(rows), len(expected))
        tables[name] = rows
    for r in tables[W]:
        old = next(x for x in tables[r["study"]] if x["block"]==r["block"] and
                   x.get("arm",x.get("call_id")) == r["arm"])
        verify("repeated prompt", r["prompt_sha256"], old["prompt_sha256"])
    return tables


def interpreter(expr, names, axis=False):
    """Parse only the observed expression language into local arithmetic operations."""
    root = ast.parse(expr,mode="eval")
    if len(expr)>200 or not expr.isascii() or len(list(ast.walk(root)))>64:
        raise ValueError("expression bounds")
    def parse(n):
        if isinstance(n,ast.Name) and n.id in names:
            return operator.itemgetter(n.id)
        if (isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
                and n.func.id in ("max","min") and len(n.args)>=2 and not n.keywords):
            f = max if n.func.id=="max" else min
            args = [parse(v) for v in n.args]
            return lambda env: f(a(env) for a in args)
        if not axis:
            if isinstance(n,ast.Constant) and type(n.value) in (int,bool) and abs(n.value)<=1000:
                return lambda env:n.value
            if isinstance(n,ast.BinOp) and isinstance(n.op,ast.Add):
                left, right = parse(n.left),parse(n.right)
                return lambda env:left(env)+right(env)
            if isinstance(n,ast.Compare) and len(n.ops)==1:
                test = {ast.Gt:operator.gt,ast.Lt:operator.lt,ast.GtE:operator.ge,
                        ast.LtE:operator.le,ast.Eq:operator.eq}[type(n.ops[0])]
                left,right = parse(n.left),parse(n.comparators[0])
                return lambda env:test(left(env),right(env))
        raise ValueError(ast.dump(n))
    if axis:
        if not isinstance(root.body,ast.Tuple) or len(root.body.elts)!=2:
            raise ValueError("axis result")
        a,b = map(parse, root.body.elts)
        return lambda env: (a(env),b(env))
    return parse(root.body)


MAX, SORT, PAREN, BAG = "max_sublist_sum","quicksort","is_valid_parenthesization","knapsack"
VARS = {MAX:("x","max_ending_here"), SORT:("x","pivot"), PAREN:("depth",), BAG:("weight","j")}


def domains(extra):
    def strings(alphabet, start, end):
        for k in range(start,end+1):
            yield from it.product(alphabet,repeat=k)
    seq = list(strings((-7,-1,2,5),1,6) if extra else strings((-2,0,3),0,4))
    pars = strings("()",6,10) if extra else strings("()",0,5)
    inv = (strings(((1,6),(2,1),(3,6),(5,8)),1,4) if extra
           else strings(((1,1),(2,4),(3,3)),0,3))
    return {MAX:seq, SORT:seq, PAREN:["".join(p) for p in pars if "".join(p) not in ("(()())()","(()(()")],
            BAG:list(it.product(range(1,10) if extra else range(6),inv))}


def oracle(task, x):
    if task==MAX:
        prefix = list(it.accumulate(x,initial=0))
        return max(b-a for i,b in enumerate(prefix) for a in prefix[:i+1]), max(prefix)
    if task==SORT:
        return sorted(x), sorted(set(x))
    if task==PAREN:
        while "()" in x:
            x = x.replace("()","")
        return x=="", ")" not in x
    cap,items = x
    packs = [(sum(w for w,v in s),sum(v for w,v in s)) for k in range(len(items)+1)
             for s in it.combinations(items,k)]
    return tuple(max((v for w,v in packs if w<=limit),default=0) for limit in (cap,cap-1))


def replay(task, fn, x):
    if task==MAX:
        best = run = 0
        for item in x:
            run = fn(dict(x=item,max_ending_here=run))
            best = max(run,best)
        return best
    if task==SORT:
        if not x:
            return []
        lo = [v for v in x[1:] if v<x[0]]
        hi = [v for v in x[1:] if fn(dict(pivot=x[0],x=v))]
        return replay(task,fn,lo)+[x[0]]+replay(task,fn,hi)
    if task==PAREN:
        d = 0
        for symbol in x:
            d += 1 if symbol=="(" else -1
            if d<0:
                return False
        return fn(dict(depth=d))
    cap,items = x
    scores = [0]*(cap+1)
    for w,v in items:
        for j in range(cap,0,-1):
            if fn(dict(weight=w,j=j)):
                scores[j] = max(scores[j],scores[j-w]+v)
    return scores[-1]


def quix(tables):
    original,extra = domains(False),domains(True)
    cal = read(Q,"calibration")
    tasks, truth = {}, {}
    for task in VARS:
        old,new = original[task],extra[task]
        a,b = truth[task] = [[oracle(task,x) for x in domain] for domain in (old,new)]
        tasks[task] = dict(original=len(old),extra=len(new),overlap=len(set(old)&set(new)),
                           original_disagree=sum(x!=y for x,y in a),extra_disagree=sum(x!=y for x,y in b))
        for i,target in enumerate(TARGETS):
            raw = cal[task]["held"][target]
            verify(task+"."+target+".calibration", [y[i] for y in a], [r["expected"] for r in raw])
    cache, successful, blocks, results = {},{}, {}, {}
    for series in (1,2):
        for kind in (Q,O):
            label = str(series)+"_"+kind
            roster = tables[kind] if series==1 else [r for r in tables[W] if r["study"]==kind]
            rows = [r for r in roster if r["status"]=="OK"]
            pair = defaultdict(dict)
            hits = Counter()
            eligible = Counter()
            successful[label] = []
            for r in rows:
                t,expr = r["task"], r["expression"]
                key = (t,ast.dump(ast.parse(expr, mode="eval")))
                if key not in cache:
                    fn = interpreter(expr, VARS[t])
                    stats = {}
                    for j,domain in enumerate((original[t],extra[t])):
                        actual = [replay(t,fn,x) for x in domain]
                        stats[("original","extra")[j]] = {
                            target:sum(type(v) is type(y[i]) and v==y[i] for v,y in zip(actual,truth[t][j]))
                            for i,target in enumerate(TARGETS)}
                    cache[key] = dict(task=t,expression=expr,**stats)
                stats = cache[key]
                verify(label+".passed_counts",stats["original"],r["passed_counts"])
                arm = r["arm"]
                if arm not in TARGETS:
                    continue
                passed = stats["original"][arm]==len(original[t])
                extra_passed = stats["extra"][arm]==len(extra[t])
                pair[r["block"]][arm] = passed
                working = (arm=="upstream")== (r["start"]=="working")
                for group in ("assigned",arm,"preservation" if working else "repair"):
                    eligible[group]+=1
                    hits[group]+=passed
                if passed:
                    successful[label].append(key)
                    hits["also_extra"]+=extra_passed
            complete = {b for b,p in pair.items() if len(p)==2}
            both = blocks[label] = {b for b in complete if all(pair[b].values())}
            results[label] = dict(scheduled=len(roster),status=Counter(r["status"] for r in roster),
                                  successes=hits,denominators=eligible,complete_blocks=len(complete),
                                  both_targets=len(both),success_ids=sorted(both),
                                  by_model={m:[sum(b.startswith(m+"_") for b in both),
                                               sum(b.startswith(m+"_") for b in complete)]
                                            for m in sorted({r["model"] for r in roster})},
                                  distinct_successful_task_AST=len(set(successful[label])))
    a,b = (blocks[str(i)+"_"+Q] for i in (1,2))
    second = Counter(successful["2_"+Q]+successful["2_"+O])
    return dict(tasks=tasks,distinct_extra_inputs=sum(len(x) for x in extra.values()),
                series=results, both_described_windows=len(a&b), first_only=sorted(a-b),
                second_only=sorted(b-a), neither=16-len(a|b), second_successes=sum(second.values()),
                second_task_AST=len(second), second_distinct_behaviors=sum(
                    any(k[0]==task and cache[k]["original"][target]==len(original[task]) for k in second)
                    for task in VARS for target in TARGETS),
                expressions=[dict(**v,second_successes=second[k]) for k,v in sorted(cache.items())],
                scope="Extra inputs challenge the same programs. Task and parsed tree define distinct syntax. Different trees can agree on both finite domains. Typed equality distinguishes integer zero from Boolean false.")


def captions(tables):
    resources = read("feedback_resource_ledger","collection_status")
    def tally(rows):
        blocks = defaultdict(dict)
        for r in rows:
            if r["status"]!="OK":
                continue
            start = r["start"]
            answer = {"keep":start,"switch":{"A":"B","B":"A"}[start]}[r["choice"]]
            verify("caption.after",answer,r["after"])
            blocks[r["block"]][r["call_id"]] = answer
        out = {}
        for arm in ("required","anonymous","named","disclosed"):
            decisions = {b:d[arm+"_A"]+d[arm+"_B"] for b,d in blocks.items()
                         if arm+"_A" in d and arm+"_B" in d}
            out[arm] = dict(n=len(decisions),both=sum(v=="AB" for v in decisions.values()),
                            patterns=Counter(decisions.values()),by_block=dict(sorted(decisions.items())))
        return out
    wave = defaultdict(Counter)
    for r in tables[C]:
        wave[r["wave"]][r["status"]]+=1
    return dict(first_plan=len(tables[C]),wave_status=wave,
                missing=Counter(r["status"] for r in tables[C]),
                original_selection_control=Counter(r["status"] for r in tables[D]),
                second_calls=Counter(r["study"] for r in tables[W] if r["study"] in (C,D)),
                first=tally(tables[C]+tables[D]),second=tally([r for r in tables[W] if r["study"] in (C,D)]),
                window=resources,
                interpretation="AB means choosing each producer when A then B is displayed. Calls were balanced in wave 1. The original subscription window identifier changed and remaining rows were unstarted. Disclosed adds text and has no matched neutral sentence. Anonymous and disclosed arms do not uniquely assign a correct program.")


def matplotlib(tables):
    saved = read("matplotlib_axis_integration")
    held = list(it.product(it.permutations((-2,0,2),2),it.product((-3,-1,1,3),repeat=2)))
    held = [old+new for old,new in held]
    reduced = sorted(set((a,b,min(x,y),max(x,y)) for a,b,x,y in held))
    orders = [z for n in range(2,5) for z in it.product(range(n),repeat=4)
              if z[0]!=z[1] and len(set(z))==n]
    def expected(z):
        return tuple(sorted([min(z),max(z)],reverse=z[0]>z[1]))
    def assess(text, cases):
        fn = interpreter(text,("oldmin","oldmax","vmin","vmax"),axis=True)
        def prediction(z):
            if z[0]<z[1]:
                return min(z),max(z)
            return fn(dict(zip(("oldmin","oldmax","vmin","vmax"),z)))
        return {z:prediction(z) for z in cases}
    def errors(mapping):
        return [z for z,v in mapping.items() if v!=expected(z)]
    generated = saved["source"]["generated_expression"]
    actual = assess(generated,held)
    verify("axis.inputs", sorted(actual),sorted(tuple(r["input"]) for r in saved["observations"]
                                                 if r["case"].startswith("held_")))
    probes = {r["case"]:tuple(r["input"]) for r in saved["observations"] if not r["case"].startswith("held_")}
    for r in saved["observations"]:
        z = tuple(r["input"])
        verify("axis.correct",list(expected(z)),r["historical_fix"])
        verify("axis.generated",list(assess(generated,[z])[z]),r["generated_regression"])
    for a,b,x,y in held:
        verify("axis.tick_permutation",actual[a,b,x,y],actual[a,b,y,x])
    repeats, counts = [],defaultdict(Counter)
    for r in tables[M]:
        g = r["grade"]
        expr = g["expression"]
        missed = errors(assess(expr,held))
        failed = errors(assess(expr,orders))
        tests = errors(assess(expr,probes.values()))
        verify("axis.held",len(held)-len(missed),g["cases_passed"])
        verify("axis.orders",len(orders)-len(failed),g["order_certificate"]["passed_order_types"])
        record = counts[r["start"]+"_"+r["arm"]]
        record["total"]+=1
        record["passed"]+=not missed
        repeats.append(dict(id=r["id"],expr=expr,missed=len(missed),order_failures=len(failed),
                            witness=failed[0] if failed else None,
                            failed_probes=[k for k,v in probes.items() if v in tests]))
    return dict(generated=generated,held=[len(errors(actual)),len(held)],
                unordered=[len(errors(assess(generated,reduced))),len(reduced)],
                order_types=len(orders), order_passes=sum(not r["order_failures"] for r in repeats),
                with_counterexample=sum(bool(r["order_failures"]) for r in repeats),
                repeat_counts=counts,repeats=repeats,
                scope="Only the inverted branch changes. The unmodified increasing branch unions the intervals. Every tuple of four real endpoints with distinct old endpoints compresses to a unique contiguous rank vector. Variable selection by min and max commutes with strictly increasing relabelling. This proof excludes NaNs, arithmetic and arbitrary patches. Historical observations are saved receipts. This is a single selected defect.")


if __name__=="__main__":
    tables = panels()
    report = dict(quix=quix(tables), captions=captions(tables), matplotlib=matplotlib(tables),
                  checks=CHECKS,discrepancies=DIFFERENCES,inputs=HASHES,
                  command="python3 -B -S paper/astra/earlier.py")
    out = Path(__file__).with_suffix(".json")
    out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(out, sum(CHECKS.values()), "checks,",len(DIFFERENCES),"discrepancies")
    if DIFFERENCES:
        raise SystemExit(1)
