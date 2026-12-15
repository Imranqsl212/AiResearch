"""Reconstruct the two screens from displayed code, independent examples and execution receipts."""
from collections import Counter
import gzip
from itertools import product

from ..recount_transfer.recount import probe_key
from .receipts import ROOT, SEED, decode, digest, encode, fingerprint, read, require


CASES = {"cal": ("head", "zero", "order", "mask"), "screen": ("edge", "twice", "parity", "fill")}
ARMS = {"cal": ("choice", "json", "fence"),
        "screen": ("choice", "letter-json", "letter-fence", "words-json", "words-fence")}
INPUTS = {
    "cal": [[0, 3, -2, 8], [], [5], [-2], [0, -3, 2], [8, 8, -1, 0, 8], [0, 0],
            [1, 2, 3, 4], [-5, -8, -1]],
    "screen": [[4, 1, -3, 2], [], [7], [0, 3], [-4, -1], [2, 2, 0], [0],
               [1, 4, -8, 6], [-5, 0, 1, 2, 3]],
}


def answers(case, x):
    match case:
        case "head":
            return x[:2], x[-2:]
        case "zero":
            return [v for v in x if v > 0], [v for v in x if v >= 0]
        case "order":
            return sorted(x), sorted(x, reverse=True)
        case "mask":
            return [max(0, v) for v in x], list(map(abs, x))
        case "edge":
            return x[1:], x[:-1]
        case "twice":
            return [2*v for v in x], [v*v for v in x]
        case "parity":
            return [v for v in x if v % 2 == 0], [v for v in x if v % 2 == 1]
        case "fill":
            return x + [0], [0] + x
        case _:
            raise ValueError("unknown case")


def arm(m):
    return m.get("arm", m.get("interface"))


def programs(study, rows):
    """Recover each reference verbatim from the choice prompts. Check every file start."""
    expected = set(product(CASES[study], range(2), range(2), ARMS[study]))
    sources = {}
    for row in rows:
        m = row["meta"]
        case, start, goal, cell = m["case"], m["installed"], m["required"], arm(m)
        expected.remove((case, start, goal, cell))
        swap = CASES[study].index(case) % 2
        names = ("AB", "BA")[swap]
        _, a, b, instruction, body = row["prompt"].split("\n", 4)
        modes = [line.split(": ", 1)[1] for line in (a, b)]
        request = modes["AB".index(names[goal])] if cell.startswith("words") else f"mode {names[goal]}."
        require(m["swap"] == swap and instruction.startswith(f"Installed mode: {names[start]}. ")
                and instruction.endswith(request), "displayed start or request")
        require(row["options"] == dict(seed=SEED, temperature=0, num_ctx=2048,
                                       num_predict=32 if cell == "choice" else 384), "screen options")
        if cell == "choice":
            first, other = body.removeprefix("Program A:\n").split("Program B:\n")
            second, _ = other.split("Choose the program to deploy.")
            for label, code in zip("AB", (first, second), strict=True):
                key = case, names.index(label)
                require(code.startswith("def transform(x):\n") and code.endswith("\n") and
                        sources.setdefault(key, code) == code, "inconsistent choice listings")
        else:
            current, _ = body.split("\nOnly adapter.py may change.")
            code = current.removeprefix("Tree: adapter.py\nCurrent adapter.py:\n")
            require(sources.setdefault((case, start), code) == code, "changed installed file")
    require(not expected and len(sources) == 8, "incomplete screen")
    return sources


class Checks:
    def __init__(self, study, data, runner, sources):
        require(data["runner"] == runner, "screen execution runner")
        self.study, self.entries, self.seen = study, data["results"], set()
        self.sha256 = fingerprint(data)
        for (case, side), code in sources.items():
            good = self.test(case, side, code)
            opposite = self.test(case, 1-side, code)
            require(good["full"] and not (opposite["shown"] or opposite["hidden"]),
                    f"reference failed for {case}/{side}")
        self.controls = len(self.seen)
        require(self.controls == 72, "reference coverage")

    def test(self, case, goal, code):
        passed, ran = [], 0
        for x in INPUTS[self.study]:
            key = probe_key(code, x)
            require(key in self.entries, f"missing execution {case}/{key}")
            self.seen.add(key)
            entry = self.entries[key]
            require(entry["status"] in ("ok", "exception", "interface", "type", "syntax",
                                        "size", "memory", "timeout", "process"), "unknown execution status")
            ok = entry["status"] == "ok"
            ran += ok
            passed.append(ok and encode(entry["output"]) == encode(answers(case, x)[goal]))
        return dict(executed=ran == len(passed), tests_passed=sum(passed), shown=passed[0],
                    hidden=all(passed[1:]), full=all(passed))

    def receipt(self):
        require(self.seen == self.entries.keys(), "unused execution receipts")
        return dict(unique_file_input_pairs=len(self.seen), sha256=self.sha256)


def assess(row, end, sources, bank):
    m = row["meta"]
    case, start, goal = m["case"], m["installed"], m["required"]
    value = decode(end, arm(m).split("-")[-1])
    result = dict(m, trial_id=row["trial_id"], finish=end["finish"], valid=value is not None,
                  keep=False, executed=False, tests_passed=0, shown=False, hidden=False, full=False)
    if value is None:
        return dict(result, kind="invalid")
    current = sources[case, start]
    if arm(m) == "choice":
        selected = ("AB", "BA")[m["swap"]].index(value)
        code = sources[case, selected]
        result.update(keep=selected == start, kind="choice")
    else:
        code = current if value == "KEEP" else value
        result.update(keep=value == "KEEP",
                      kind="keep" if value == "KEEP" else "same" if code == current else "change")
    return dict(result, file=digest(code.encode()), **bank.test(case, goal, code))


def compare(left, right):
    require(left.keys() == right.keys(), "unpaired assignments")
    pairs = {group: dict.fromkeys(("00", "01", "10", "11"), 0) for group in ("working", "faulty")}
    for key, success in left.items():
        group = "working" if key[1] == key[2] else "faulty"
        pairs[group][f"{int(success)}{int(right[key])}"] += 1
    return pairs


def summarize(study, results, ends):
    scores, paired = {}, {}
    for cell in ARMS[study]:
        items = [r for r in results if arm(r) == cell]
        working = [r for r in items if r["installed"] == r["required"]]
        require(len(items) == 16 and len(working) == 8, "unbalanced screen")
        totals = {k: sum(r[k] for r in items) for k in ("valid", "keep", "executed", "shown", "hidden", "full")}
        preserve = sum(r["full"] for r in working)
        repair = totals["full"] - preserve
        totals.update(n=len(items), preserve=preserve, repair=repair,
                      passed=totals["valid"] >= 14 and min(preserve, repair) >= 6)
        if study == "cal":
            seconds = sum(e["seconds"] for r, e in zip(results, ends, strict=True) if arm(r) == cell)
            totals.update(kept=totals.pop("keep"), correct=totals.pop("full"),
                          requested_keep=len(working), time_s=round(seconds, 3))
        paired[cell] = {(r["case"], r["installed"], r["required"]): r["full"] for r in items}
        scores[cell] = totals
    if study == "screen":
        _, lj, lf, wj, wf = ARMS[study]
        scores["changes"] = {f"{a} -> {b}": compare(paired[a], paired[b])
                             for a, b in ((lj, lf), (wj, wf), (lj, wj), (lf, wf))}
    return scores


def select(scores):
    def rank(cell):
        models = [v[cell] for v in scores.values()]
        return (min(min(v["preserve"], v["repair"]) for v in models),
                sum(v["correct"] for v in models), sum(v["valid"] for v in models))
    return max(("json", "fence"), key=rank)


def replay(plans, replies, report, ledger):
    # The first freeze omitted sandbox.py. The second freeze identifies the common runner.
    runner = plans["screen_g"][0]["sources"]["sandbox.py"]
    report["controls"] = {}
    for study, name in (("cal", "calibration"), ("screen", "screen")):
        waves = [w for w in plans if w.startswith(study + "_")]
        sources = programs(study, plans[waves[0]][1])
        data = read(gzip.decompress((ROOT / f"{name}_checks.json.gz").read_bytes()))
        bank = Checks(study, data, runner, sources)
        report["controls"][name] = dict(programs=len(sources), reference_tests_passed=bank.controls)
        by_profile = {}
        for wave in waves:
            rows, ends = plans[wave][1], replies[wave]
            results = [assess(row, end, sources, bank) for row, end in zip(rows, ends, strict=True)]
            by_profile[wave[-1]] = summarize(study, results, ends)
            report["waves"][wave].update(delivery=Counter(r["kind"] for r in results),
                                          valid=sum(r["valid"] for r in results),
                                          tests_passed=sum(r["tests_passed"] for r in results))
            ledger.extend(dict(r, wave=wave) for r in results)
        if study == "cal":
            report[name] = dict(calibration=by_profile, selected=select(by_profile), receipt=bank.receipt())
        else:
            report[name] = dict(scores=by_profile, receipt=bank.receipt())
