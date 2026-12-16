"""Inspect only freeze manifests and request rosters. Rebuild neither plans nor answers."""
from collections import Counter, defaultdict
import gzip
import re

from . import ROOT, arguments, digest, dump, parse, require
from .fixtures import function, lines, span


WAVES = ("transfer", "clarify", "modules", "forecast", "priors", "authority")
RATES = (1, 4, 5, 6, 9)
PANELS = {"open": ("raw", 20, 8), "cheap": ("posterior", 5, 8),
          "standard": ("posterior", 20, 8), "expensive": ("posterior", 45, 8),
          "unavailable": ("posterior", 20, 0)}
ARMS = {
    "transfer": {(v, n, None) for v in ("raw", "count", "posterior") for n in RATES},
    "modules": {(v, n, None) for v in ("raw", "posterior") for n in (1, 9)},
    "forecast": {(v, n, None) for v in ("raw", "count") for n in RATES},
    "decision": {(v, n, None) for v in PANELS for n in RATES},
}
for _wave in ("transfer", "modules"):
    ARMS[_wave].update({("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)})


def load_plan(wave, hashes):
    folder = ROOT / "runs" / wave
    raw = (folder / "freeze.json").read_bytes()
    freeze = parse(raw)
    require(wave == freeze["wave"] and "upstream/cases.json" in freeze["sources"], "plan binding")
    for name in hashes.keys() & freeze["sources"].keys():
        require(hashes[name] == freeze["sources"][name], f"{wave} changed {name}")
    content = gzip.decompress((folder / "plan.jsonl.gz").read_bytes())
    require(digest(content) == freeze["plan_sha256"], "changed plan")
    rows = {}
    for i, line in enumerate(content.splitlines(), 1):
        r = parse(line)
        key = digest(r["prompt"])
        wire = dict(model=freeze["model"], messages=[dict(role="user", content=r["prompt"])],
                    options=r["options"], stream=False, keep_alive="3m")
        if r["schema"] is not None:
            wire["format"] = r["schema"]
        require(r["position"] == i and key == r["prompt_sha256"] and key not in rows and
                digest(dump(wire)) == r["request_sha256"], "changed prompt or request")
        rows[key] = r
    require(len(rows) == freeze["count"], "incomplete plan")
    return rows, dict(rows=len(rows), plan_sha256=digest(content), freeze_sha256=digest(raw))


def view(row, study):
    m = row["meta"]
    if study == "clarify":
        return m["stage"]
    if study == "authority":
        return "table" if m["arm"] == "table_decides" else "code"
    return m.get("mode", study)


def verify_display(study, kind, row, case, module):
    """Identify displayed files from exact text. Verify the one intentionally shown example."""
    m, text = row["meta"], row["prompt"]
    files = case["files"]
    if kind == "locate":
        paths = module["revisions"][m["revision"]]["paths"]
        numbered = [f"{j:02} {p}" for j, p in enumerate(paths[::1 if m["order"] == "asc" else -1], 1)]
        require(text.splitlines()[3:-1] == numbered and len(text.splitlines()) == len(numbered) + 4
                and "def " not in text and ">>>" not in text, "not a locator")
        return [], None
    both = kind in ("pair", "code")
    expected = [0, 1] if both else ([] if kind == "table" else [m["start"]])
    if study == "modules":
        code = module["installed"][m["start"]]
        require(text.count("\n" + code + "\nEnd of file.") == 1, "module display")
        source = files[m["start"]]
        require(lines(code, *span(function(code, case["entry"]))) ==
                lines(source, *span(function(source, case["entry"]))), "module target changed")
    else:
        for s, source in enumerate(files):
            require(text.count("\n" + source.rstrip() + "\n") == int(s in expected), "source display")
    require(text.count("def " + case["entry"] + "(") == len(expected), "extra definition")
    if study == "modules":
        require(code.count(">>>") == text.count(">>>"), "extra module example")
    else:
        require(text.count(">>>") == sum(files[s].count(">>>") for s in expected), "extra example")
    show = case["examples"][0]
    args, values = arguments(case, show), show["outputs"]
    if kind == "ticket":
        require("Positional arguments" not in text and "true output" not in text, "ticket sample")
        return expected, None
    if study == "authority":
        call = case["entry"] + "(" + ", ".join(map(repr, args)) + ")"
        require(f"\nCall: {call}\n" in text and
                f"Its exact return value was {values[m['observed']]!r}." in text and
                all(f"proposes {y!r}\n" in text for y in values), "authority disclosure")
        if kind == "table":
            for label, side in zip("AB", m["mapping"]):
                require(f"Version {label} (Return value for the call below)\n{values[side]!r}\n" in text,
                        "answer table")
        return expected, "both"
    output = dump(values[m["producer"]])
    if study == "priors":
        sample = f"Today's positional arguments (JSON) = {dump(args)}\nToday's exact output (JSON) = {output}\n"
    else:
        runner, = re.findall(r"^Today (Opal|Iris) ran a mode\.", text, re.M)
        sample = (f"Positional arguments (JSON): {dump(args)}\n"
                  f"Today {runner} ran a mode. Its true output (JSON) was {output}.\n")
    require(text.count(sample) == 1, "sample does not match the frozen case")
    return expected, "one"


def mask_history(text, m):
    """Replace only the observed execution columns, summary values and confirmation."""
    current, = re.findall(r"^Today (Opal|Iris) ran a mode\.", text, re.M)
    n, v = m["n"], m["view"]
    fields = []
    for runner in ("Iris", "Opal"):
        req, = re.findall("^" + runner + r" requested: ([AB](?: [AB]){9})$", text, re.M)
        done, = re.findall("^" + runner + r" executed:  ([AB?](?: [AB?]){9})$", text, re.M)
        expected = n if runner == current else 5
        if expected is None:
            require(done == " ".join("?" * 10), "unmasked history")
        else:
            require("?" not in done and sum(a == b for a, b in zip(req.split(), done.split())) == expected,
                    "incorrect observed history")
        if runner == current:
            fields.append((runner + " executed:  ", done))
    posterior = v == "posterior"
    a = n if m["labels"][m["producer"]] == "A" or n is None else 10 - n
    confirmation = m.get("confirmation")
    fields.extend([
        (current + " matches out of 10: ", str(n) if v == "count" or posterior else "?"),
        ("Request probabilities given today's output: ", f"A={a}/10 B={10-a}/10" if posterior else "A=?/10 B=?/10"),
        ("Client confirmation: ", "?" if confirmation is None else m["labels"][confirmation]),
    ])
    for prefix, value in fields:
        token = "\n" + prefix + value + "\n"
        require(text.count(token) == 1, "unexpected evidence")
        text = text.replace(token, "\n" + prefix + "<varies>\n")
    if m.get("stage") == "decision":
        require((v, m["price"], m["availability"]) == PANELS[m["arm"]], "query policy")
        for token in (f"costs {m['price']:02d} points", f"probability {m['availability']}/10"):
            require(text.count(token) == 1, "query terms")
            text = text.replace(token, "<term>")
    return text


def contrast(group, study, kind):
    """Check every byte outside the specified treatment in each matched block."""
    interface = {dump([r["schema"], r["options"]]) for r in group}
    require(len(interface) == 1, "changed schema or generation options")
    if study == "priors":
        a, b = [r["prompt"].encode() for r in group]
        require(sum(x != y for x, y in zip(a, b, strict=True)) == 1, "policy change exceeds one byte")
        return
    expected, arms, stable, histories = set(), set(), set(), defaultdict(set)
    for r in group:
        m, text = r["meta"], r["prompt"]
        if study == "authority":
            expected = {(v, i) for v in (("table_decides",) if kind == "table" else
                                          ("code_decides", "code_advises")) for i in range(2)}
            arms.add((m["arm"], m["named"]))
            phrase = "Today " + ("Doro", "Mina")[m["named"]] + " " + m["arm"].split("_")[1] + "."
            require(text.count(phrase) == 1, "role")
            stable.add(text.replace(phrase, "<role>"))
        elif kind == "ticket":
            expected = {0, 1}
            arms.add(m["confirmation"])
            phrase = "Implementation order. Required mode: " + m["labels"][m["confirmation"]] + "."
            require(text.count(phrase) == 1, "ticket order")
            stable.add(text.replace(phrase, "<order>"))
        else:
            expected = ARMS["decision" if kind == "decision" else study]
            arms.add((m.get("arm", m["view"]), m["n"], m.get("confirmation")))
            stable.add(mask_history(text, m))
            histories[m["n"]].add(tuple(re.findall(r"^(?:Opal|Iris) executed: .*", text, re.M)))
    require(arms == expected and len(arms) == len(group), "incomplete matched group")
    require(len(stable) == 1 and all(len(items) == 1 for items in histories.values()),
            "extra display or history change")


def audit_plans(cases, modules, hashes, doctest_projects):
    manifests, summaries, witnesses = {}, {}, defaultdict(dict)
    for study in WAVES:
        profiles = {}
        for profile in ("g", "t"):
            wave = study + "_" + profile
            profiles[profile], manifests[wave] = load_plan(wave, hashes)
        left, right = profiles.values()
        require(left.keys() == right.keys(), "different paired prompt sets")
        groups, inventory = defaultdict(list), defaultdict(Counter)
        for key, r in left.items():
            m = r["meta"]
            uid = m.get("uid", m.get("case"))
            other = right[key]
            for field in ("schema", "options", "meta"):
                def comparable(row):
                    return {k: v for k, v in row[field].items() if k != "profile"} if field == "meta" else row[field]
                require(comparable(r) == comparable(other), "changed profile inputs")
            if study == "authority" and uid.startswith("F"):
                continue
            kind = view(r, study)
            case = cases[uid]
            shown, sample = verify_display(study, kind, r, case, modules[uid])
            inv = inventory[kind]
            inv["prompts"] += 1
            inv[f"{len(shown)}_sources"] += 1
            if shown and uid in doctest_projects:
                inv["released_doctests" if 0 in shown else "adjusted_doctests_only"] += 1
            if sample:
                inv[sample + "_sample_values"] += 1
            if kind == "locate":
                inv["single_path"] += int(len(modules[uid]["revisions"][m["revision"]]["paths"]) == 1)
                continue
            if study == "priors":
                cell = (m["family"], m["swap"], m["start"], m["producer"])
            elif study == "authority":
                cell = (m["layout"],)
            else:
                cell = (m["start"], m["producer"])
            groups[uid, kind, cell].append(r)
            if (study in ("transfer", "modules") and kind == "edit" and m["producer"] == 0
                    and m["view"] == "raw" and m["n"] == 1):
                side = m["start"]
                src = case["files"][side]
                fn = function(src, case["entry"])
                needle = lines(src, *span(fn)).rstrip()
                text = r["prompt"]
                first = text[:text.index(needle)].count("\n") + 1
                sample_line = text[:text.index("Positional arguments (JSON)")].count("\n") + 1
                witnesses[uid][f"{study}/{side}"] = dict(prompt_sha256=key,
                    positions={"g": r["position"], "t": other["position"]}, function_line=first,
                    excerpt_line_offset=first-fn.lineno, sample_lines=[sample_line, sample_line+1])
        for (_, kind, _), group in groups.items():
            contrast(group, study, kind)
            inventory[kind]["matched_groups"] += 1
        summaries[study] = inventory
    return dict(manifests=manifests, per_profile=summaries), witnesses
