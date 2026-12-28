"""Read-only independent check of the exploratory XQ6EU tables (CPython 3.11).

The frozen S8 ledger supplies the design coordinates and links to the logs.
Re-decode the logs and condition by enumerating equally likely latent states.
No project imports, archived program execution, writes or network access.
"""
import csv
import gzip
import hashlib
import io
import json
import math
import random
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
S8 = HERE.parent / "caller_study/output/Intent/S8_File.zip"
DIGEST = "dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023"
RESULTS = HERE / "results"
PROFILES = ("gemma", "olmo", "rnj")
PROJECTS = tuple(f"P{n:02}" for n in range(1, 31))
ARMS = ("hidden", "stated", "posterior")
BITS = (0, 1)
BLOCK = 40 * 4 * 8  # equiprobable states, menus with assignments, tests
PANEL = BLOCK * 90


def check(condition, label):
    if not condition:
        raise ValueError(str(label))


def table(name, keys):
    rows = {}
    with (RESULTS / (name + ".csv")).open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            key = tuple(row[k] for k in keys.split())
            check(key not in rows, (name, "duplicate", key))
            rows[key] = row
    return rows


def evidence():
    with S8.open("rb") as raw:
        check(hashlib.file_digest(raw, "sha256").hexdigest() == DIGEST, "S8 SHA-256")
    replies, calls = {}, {}
    with ZipFile(S8) as archive:
        data = archive.read("Statistics/Prospective/main_ledger.csv")
        ledger = list(csv.DictReader(io.StringIO(data.decode())))
        check(len(ledger) == 6228, "ledger size")
        for profile in PROFILES:
            run = "c22m2" if profile == "rnj" else "c22m1"
            path = f"Inputs/Runs/{run}/result/panel/{profile}.jsonl.gz"
            lines = gzip.decompress(archive.read(path)).splitlines()
            rows = [r for r in ledger if r["profile"] == profile]
            check(len(lines) == 4152 and len(rows) == 2076, profile)
            rows.sort(key=lambda r: int(r["sequence"]))
            for pos, row in enumerate(rows, 1):
                start, end = lines[2*pos-2:2*pos]
                launch, result = json.loads(start), json.loads(end)
                check(pos == int(row["sequence"]) == launch["i"]
                      and launch["request"] == row["request"]
                      and result["start"] == hashlib.sha256(start).hexdigest(),
                      ("request", profile, pos))
                letter = json.loads(result["result"]["reply"])
                check(letter in ("A", "B") and letter == row["letter"]
                      and result["error"] is None and row["state"] == "valid",
                      ("reply", profile, pos))
                if row["arm"] not in ARMS:
                    continue
                key = (profile, row["pid"], row["arm"],
                       *(int(row[n]) for n in ("obs", "rate", "flip", "menu", "first")))
                file = int(row["flip"]) if letter == "A" else 1-int(row["flip"])
                check(key not in replies and file == int(row["physical"]), key)
                replies[key] = letter, file
        check(len(replies) == 4788, "inference coverage")

        # Keep the type tag and digest. Native Python equality merges True and 1.
        for pid in PROJECTS:
            a, b = (json.loads(archive.read(f"Inputs/Executions/{pid}-{i}.json")) for i in BITS)
            files = a["client_files"]
            check(files == b["client_files"] and files["client0.py"] != files["client1.py"]
                  and json.dumps(a["calls"]) == json.dumps(b["calls"])
                  and len(a["calls"]) == 10 and a["pid"] == b["pid"] == pid, pid)
            calls[pid] = []
            for i, c in enumerate(a["calls"]):
                check(i == c["index"] and len(c["selected"]) == 2
                      and json.dumps(c["selected"]) == json.dumps(c["explicit"]), (pid, i))
                calls[pid].append(tuple(map(json.dumps, c["selected"])))
    return replies, calls


def worlds(calls):
    # Repeated entries carry multiplicity. Keep an identical ordering of
    # latent requests for the two ends of each presentation comparison.
    states = defaultdict(list)
    for pid, truth, rate, draw in product(PROJECTS, BITS, (1, 9), range(10)):
        used = truth if draw < rate else 1-truth
        o = 2 if len(set(calls[pid][0])) == 1 else used
        states[pid, o, rate].append(truth)
        states[pid, o, -1].append(truth)
    return states


def check_parts(parts):
    rows = table("h1_decomposition", "axis level")
    check(parts.keys() == rows.keys(), "strata")
    for key, counts in parts.items():
        row = rows[key]
        for col in ("pairs", "switched", "calls", "changed_calls"):
            check(int(row[col]) == counts[col], (key, col))
        for col in ("mass", "hidden_mass", "stated_mass", "contribution"):
            check(F(row[col+"_exact"]) == F(counts[col], PANEL), (key, col))
        mass = counts["mass"]
        check_pct(row, "mass_pct", F(mass, PANEL))
        check_pct(row, "contribution_pp", F(counts["contribution"], PANEL))
        for field, col in (("hidden_pct", "hidden_mass"), ("stated_pct", "stated_mass"),
                           ("delta_pp", "contribution")):
            if mass:
                check_pct(row, field, F(counts[col], mass))
            else:
                check(row[field] == "", (key, field))


def check_pct(row, field, value):
    check(abs(F(row[field])-100*value) <= F(1, 10**10), (field, value, row))


def check_policies(policies):
    rows = table("counterfactual_results", "policy")
    hidden = F(sum(policies["hidden"].values()), PANEL)
    stated = F(sum(policies["panel"].values()), PANEL)
    for name, sums in policies.items():
        row = rows.pop((name,))
        denominator = PANEL // 3 if name in PROFILES else PANEL
        cost = F(sum(sums.values()), denominator)
        for field, value in (("loss_exact", cost), ("vs_stated_exact", stated-cost),
                             ("vs_hidden_exact", hidden-cost)):
            check(F(row[field]) == value, (name, field))
        check_pct(row, "vs_stated_pp", stated-cost)
        check_pct(row, "vs_hidden_pp", hidden-cost)
        check_pct(row, "stated_pct", cost)
        check_pct(row, "low_rate_pct", F(2*sums[1], denominator))
        check_pct(row, "high_rate_pct", F(2*sums[9], denominator))
    check(not rows, "extra counterfactual rows")


def sensitivity(units, operations, sizes):
    # Condition on the documented dependency components and operation labels.
    # This checks their arithmetic, without reclassifying the package graph.
    rows = table("sensitivity_results", "scope")
    count = len(rows)
    sites = set(PROJECTS)

    def average(values):
        values = list(values)
        return sum(values)/len(values)

    def estimate(group=sites, profiles=PROFILES):
        return average(units[p, j][0]-units[p, j][1] for p, j in product(profiles, group))

    def verify(label, group=sites, profiles=PROFILES, bounds=None, point=None):
        row = rows.pop((label,))
        check(int(row["projects"]) == len(group) and set(row["profiles"].split()) == set(profiles), label)
        if bounds is None:
            point = estimate(group, profiles) if point is None else point
            check(F(row["exact"]) == point, label)
            check_pct(row, "delta_pp", point)
            bounds = (point, point)
        else:
            check(row["exact"] == row["delta_pp"] == "", label)
        for field, value in zip(("low", "high"), bounds):
            check(F(row[field+"_exact"]) == value, label)
            check_pct(row, field+"_pp", value)

    for label in ("registered", "valid_pairs", "invalid_as_unknown", "equal_repository_owner"):
        verify(label)
    for p in PROFILES:
        remaining = set(PROFILES)-{p}
        verify("omit_"+p, profiles=remaining)
        if p == "rnj":
            fixed = estimate(profiles=remaining)*2
            verify("unadapted_loader", bounds=((fixed-1)/3, (fixed+1)/3))
    for j in sites:
        verify("omit_"+j, sites-{j})
    groups = [{"P06", "P07", "P08", "P21", "P24"}, {"P09", "P28"}]
    groups.extend([{j} for j in sites-set.union(*groups)])
    for group in groups:
        verify("omit_group_"+"_".join(sorted(group)), sites-group)
    verify("equal_dependency_block", point=average(map(estimate, groups)))
    methods = defaultdict(set)
    for j, name in operations.items():
        methods[name].add(j)
    for name, group in methods.items():
        verify("omit_operation_"+name, sites-group)
        verify("only_operation_"+name, group)
    verify("equal_operation", point=average(map(estimate, methods.values())))
    distinct = {j for j in sites if sizes[j] == 16}
    verify("distinct", distinct)
    verify("shared", sites-distinct)
    verify("equal_prompt_within_arm", point=average(estimate({j}) for j in sites for _ in range(sizes[j])))
    # For each attainable extreme the double weights go to all sites on
    # one side of the weighted mean. Scan the possible cut points.
    xs = sorted(estimate({j}) for j in sites)
    candidates = [average(xs+ys) for k in range(31) for ys in (xs[:k], xs[k:])]
    verify("relative_weight_2", bounds=(min(candidates), max(candidates)))
    # Verify a global sign certificate at each *claimed* endpoint, without
    # sorting projects or calculating an optimal weighted average. For each
    # profile vertex choose the largest allowed multiplier on every favorable
    # residual and the smallest on every adverse one. A zero maximum proves
    # both the bound and its attainability, since all denominators are positive.
    for scope, limit in (("relative_profile_2", 1), ("relative_product_2", 2)):
        bounds = []
        for field, sign in (("low_exact", -1), ("high_exact", 1)):
            bound = F(rows[scope,][field])
            bounds.append(bound)
            residuals = []
            for w in product((1, 2), repeat=len(PROFILES)):
                terms = [sign*sum(k*(units[p, j][0]-units[p, j][1]-bound)
                                  for k, p in zip(w, PROFILES)) for j in sites]
                residuals.append(sum(max(x, limit*x) for x in terms))
            check(max(residuals) == 0, (scope, field, "unattainable or non-extremal"))
        verify(scope, bounds=tuple(bounds))
    check(not rows, "extra sensitivity rows")
    print(f"Checked {count} sensitivity rows.")


def check_operation_stress(units, operations):
    """Derive the law from unordered occupancy patterns and profile-level risks."""
    rows = table("operation_stress", "scope")
    check(set(rows) == {("panel",)}, "one post hoc operation summary")
    row = rows["panel",]
    labels = sorted(set(operations.values()))
    n = len(labels)
    counts = Counter(operations.values())
    sums = Counter()
    for (profile, pid), (h,s,*_) in units.items():
        sums[operations[pid]] += (h-s)/len(PROFILES)
    for name in labels:
        check(int(row[name+"_projects"]) == counts[name]
              and F(row[name+"_sum_exact"]) == sums[name], ("operation total", name))
    dist, encoded = Counter(), 0
    for pattern in combinations_with_replacement(labels, n):
        freq = Counter(pattern)
        mult = math.factorial(n) // math.prod(math.factorial(v) for v in freq.values())
        x = sum(v*sums[k] for k,v in freq.items()) / sum(v*counts[k] for k,v in freq.items())
        dist[x] += mult
        if x >= 0 and freq["encode"]:
            encoded += mult
    check(sum(dist.values()) == n**n, "multinomial resample mass")
    for field, value in dict(families=n, draws=n**n, tied=dist[0],
                             nonnegative=sum(c for x,c in dist.items() if x>=0),
                             nonnegative_with_encode=encoded).items():
        check(int(row[field]) == value, ("operation stress", field))
    for side, q in (("low",1), ("high",39)):
        x = F(row[side+"_exact"])
        below = sum(count for y,count in dist.items() if y < x)
        check(40*below < q*n**n <= 40*(below+dist[x]), ("operation quantile", side))
        check_pct(row, side+"_pp", x)
    print(f"Checked {n**n} whole-family draws via multinomial counts.")


def mechanism(replies, calls, states):
    parts, units = defaultdict(Counter), {}
    policies = defaultdict(Counter)
    improvable, sizes = Counter(), Counter()
    # Fixed retrospective coding in H1_MECHANISM_ANALYSIS.md.
    operations = {f"P{i:02}": name for name, ids in dict(
        encode=(3, 4, 5, 6, 7, 8, 11, 20, 22, 29), display=(2, 15, 23, 24, 25, 26),
        normalize=(9, 10, 13, 28), interpret=(14, 16, 17, 18, 27, 30),
        compute=(1, 12, 19, 21)).items() for i in ids}
    for key in product(("invalid", "valid"), repeat=2):
        parts["validity", "_".join(key)] = Counter()
    for profile, pid in product(PROFILES, PROJECTS):
        hidden, stated = defaultdict(Counter), defaultdict(Counter)
        total = [0, 0, 0]
        tests = calls[pid][2:]
        for (project, o, r), truths in states.items():
            if project != pid or r == -1:
                continue
            costs = [sum(pair[choice] != pair[t] for pair in tests for t in truths)
                     for choice in BITS]
            for f, m in product(BITS, repeat=2):
                x = replies[profile, pid, "hidden", o, -1, f, m, -1][1]
                y = replies[profile, pid, "stated", o, r, f, m, -1][1]
                h, s = costs[x], costs[y]
                improvable[profile, pid] += s > min(costs)
                if profile == PROFILES[0]:
                    sizes[pid] += 1
                total[0] += h
                total[1] += s
                posterior = 0
                for i in BITS:
                    posterior += costs[replies[profile, pid, "posterior", o, r, f, m, i][1]]
                    hidden[o][i] += costs[i]
                    stated[o, r][i] += costs[i]
                total[2] += posterior
                rate = "low" if r == 1 else "high"
                axes = dict(overall="all", project=pid, profile=profile, rate=rate,
                            profile_rate=f"{profile}_{rate}", assignment=f"A_file{f}",
                            layout=f"A{f}_first{f ^ m}", menu_file=f"file{f ^ m}",
                            menu_letter="AB"[m], calibration="shared" if o == 2 else "distinct",
                            direction="improved" if h > s else "worse" if s > h else "equal",
                            check="both_pass" if len(set(calls[pid][1])) == 1 else "distinguishes")
                modal = "tie"
                if truths.count(0) != truths.count(1):
                    matches = [truths.count(i) > len(truths)/2 for i in (x, y)]
                    modal = ("neither", "hidden", "stated", "both")[matches[0]+2*matches[1]]
                axes.update(transition=f"{x}_to_{y}", file="same" if x == y else "switch",
                            observation="shared" if o == 2 else f"file{o}", modal=modal,
                            operation=operations[pid], validity="valid_valid")
                # A pair may belong to several input-level strata. Count a
                # switch once per stratum, with each differing call separate.
                seen = set()
                for n, pair in enumerate(tests, 1):
                    distinct = pair[0] != pair[1]
                    changed = pair[x] != pair[y]
                    exception = any(json.loads(a)[0] == "raises" for a in pair)
                    levels = dict(input=str(n), candidates="different" if distinct else "same",
                                  behavior="changed" if changed else "same",
                                  call_type="exception" if exception else "returns")
                    ch = sum(pair[x] != pair[t] for t in truths)
                    cs = sum(pair[y] != pair[t] for t in truths)
                    for axis in (*axes.items(), *levels.items()):
                        parts[axis].update(pairs=int(axis not in seen), calls=1,
                                           switched=int(x != y and axis not in seen),
                                           changed_calls=changed, mass=len(truths),
                                           hidden_mass=ch, stated_mass=cs, contribution=ch-cs)
                        seen.add(axis)
                observe, opposite = (o, 1-o) if o != 2 else (0, 0)
                actions = dict(first_menu=f ^ m, second_menu=1-(f ^ m), A=f, B=1-f,
                               observe=observe, opposite=opposite, file0=0, file1=1,
                               rate_rule=observe if r == 9 else opposite,
                               hidden=x, panel=y)
                actions[profile] = y
                for name, choice in actions.items():
                    policies[name][r] += costs[choice]
                policies["posterior"][r] += F(posterior, 2)
                policies["known_request"][r] += 0  # each file reproduces its own reference
        # For each information set choose one action *after* summing its costs.
        best_h, best_s = (sum(min(c.values()) for c in groups.values())
                          for groups in (hidden, stated))
        check(total[0] == best_h, ("hidden minimum", profile, pid))
        units[profile, pid] = (F(total[0], BLOCK), F(total[1], BLOCK),
                               F(total[2], 2*BLOCK), F(best_s, BLOCK))

    check_parts(parts)
    check_policies(policies)
    rows = table("theoretical_headroom", "profile project")
    for profile, pid in product((*PROFILES, "panel"), (*PROJECTS, "all")):
        row = rows.pop((profile, pid))
        keys = [(p, j) for p, j in units if profile in (p, "panel") and pid in (j, "all")]
        v = [units[k] for k in keys]
        sites = {j for _, j in keys}
        check(int(row["projects"]) == len(sites)
              and int(row["projects_with_value"]) == sum(sizes[j] == 16 for j in sites)
              and int(row["stated_decisions"]) == sum(sizes[j] for _, j in keys)
              and int(row["informative"]) == sum(sizes[j] for _, j in keys if sizes[j] == 16)
              and int(row["improvable"]) == sum(improvable[k] for k in keys), (profile, pid))
        h, s, p, best = (sum(col)/len(v) for col in zip(*v))
        for k, cost in dict(hidden=h, stated=s, posterior=p, bayes=best,
                            available=h-best, realized=h-s, gap=s-best).items():
            check(F(row[k+"_exact"]) == cost, (profile, pid, k))
            check_pct(row, k+("_pp" if k in ("available", "realized", "gap") else "_pct"), cost)
        check_pct(row, "contribution_pp", (h-s)*len(v)/90)
        check_pct(row, "posterior_gap_pp", p-best)
        check_pct(row, "no_info_pct", h)
        check_pct(row, "oracle_pct", 0)
    check(not rows, "extra headroom rows")
    sensitivity(units, operations, sizes)
    check_operation_stress(units, operations)
    print(f"Checked {len(parts)} strata including 6 profile × rate cells, 16 policies and 124 headroom rows.")
    h, s, p, best = (sum(col)/len(units) for col in zip(*units.values()))
    print(f"Panel H={h}, S={s}, P={p}, optimum={best}, H−S={h-s}")
    return units


def contrasts(units):
    # Replay the registered project draw stream once. Use the same whole
    # project index for all profiles, conditions and items within a draw.
    rng = random.Random(20261222)
    draws = [tuple(rng.randrange(30) for _ in PROJECTS) for _ in range(10_000)]
    rows = table("contrasts", "profile left right")
    for name, a in product((*PROFILES, "panel"), BITS):
        key = name, ARMS[a], ARMS[a+1]
        row = rows.pop(key)
        profiles = PROFILES if name == "panel" else (name,)
        deltas = [sum(units[pr, j][a]-units[pr, j][a+1] for pr in profiles) / len(profiles)
                  for j in PROJECTS]
        scale = math.lcm(*(d.denominator for d in deltas))
        values = [int(d*scale) for d in deltas]
        totals = sorted(sum(values[i] for i in draw) for draw in draws)
        for col, total in (("delta", sum(values)), ("low", totals[249]), ("high", totals[9749])):
            check(F(row["exact_"+col]) == F(total, 30*scale), (key, col))
            check_pct(row, col+"_pp", F(total, 30*scale))
        for col, count in (("wins", sum(d > 0 for d in values)), ("ties", values.count(0)),
                           ("losses", sum(d < 0 for d in values))):
            check(int(row[col]) == count, (key, col))
        if name == "panel" and a == 0:
            omissions(values)
    check(not rows, "extra contrast rows")
    print("Checked all 8 contrasts and paired project intervals.")


def omissions(values):
    report = json.loads((RESULTS / "mechanism.json").read_text(encoding="utf8"))["concentration"]
    gains = sum(v for v in values if v > 0)
    losses = -sum(v for v in values if v < 0)
    check(F(report["ratio_exact"]) == F(losses, gains), "weight threshold")
    total = sum(values)
    check(all(sum(sorted(values)[:k]) > total for k in range(8)), "earlier reversal")
    # Direct enumeration, without the generating table's recurrence.
    counts = Counter(map(sum, combinations(values, 8)))
    pos = sum(count for v, count in counts.items() if v < total)
    for key in ("first_nonnegative", "first_positive"):
        row = report[key]
        check((row["omitted"], row["sets"], row["zero"], row["positive"])
              == (8, sum(counts.values()), counts[total], pos), key)
    print(f"Checked {sum(counts.values()):,} eight-project deletions, "
          f"{counts[total]} zero and {pos} positive.")


def presentation(replies, calls, states):
    transitions, visibility, layouts = "presentation_transitions", "check_visibility", "layout_consistency"
    sums = {k: defaultdict(Counter) for k in (transitions, visibility, layouts)}
    groups = defaultdict(list)

    joint = defaultdict(Counter)

    def add(table_name, key, **counts):
        profile, pid, arm, axis = key
        for p, j in product((profile, "panel"), (pid, "all")):
            sums[table_name][p, j, arm, axis].update(n=1, **counts)

    for key, (letter, x) in replies.items():
        profile, pid, arm, o, r, flip, menu, first = key
        truths = states[pid, o, r]
        groups[profile, pid, arm, o, r].append(x)
        separate, tests = calls[pid][1], calls[pid][2:]
        both = separate[0] == separate[1]
        n = sum(a != b for a, b in tests)
        decisive = truths.count(0) != truths.count(1)
        wrong = 2*truths.count(x) < len(truths)

        def tenths(events):
            return F(10*sum(events), len(truths))

        def score(file):
            errors = [sum(pair[file] != pair[t] for pair in tests) for t in truths]
            passed = [separate[file] == separate[t] for t in truths]
            missed = [ok and e > 0 for ok, e in zip(passed, errors)]
            return tenths(errors), tenths(passed), missed

        left, passed, missed = score(x)
        add(visibility, (profile, pid, arm, "selected"), both=both, one=not both, neither=0,
            exposed=both and n > 0, decisive=decisive, nonmodal=wrong,
            nonmodal_masked=wrong and both and n > 0, coincident_nonmodal_calls=wrong*(8-n),
            loss_80=left, pass_10=passed, false_pass_10=tenths(missed))
        # In a binary menu the first setting is the exclusive-or of assignment
        # and first letter. Preserving that setting requires reversing both.
        for axis, bit, f, m, i in (("flip", flip, 1, menu, first),
                                   ("label_only", flip, 1, 1-menu, first),
                                   ("menu", menu, flip, 1, first),
                                   ("first", first, flip, menu, 1)):
            if bit != 0:
                continue
            other, y = replies[profile, pid, arm, o, r, f, m, i]
            right, other_pass, other_missed = score(y)
            new = tenths(b and not a for a, b in zip(missed, other_missed))
            for who in (profile, "panel"):
                joint[who,arm,axis,pid].update(zip(missed,other_missed,strict=True))
            switch = x != y
            masked = switch and both and n > 0
            add(transitions, (profile, pid, arm, axis),
                letters=letter != other, physical=switch, changed=switch,
                same_letter_switch=switch and letter == other,
                new_letter_same_file=x == y and letter != other,
                any_output=switch and n > 0, outputs=n*switch, checked=8,
                unchanged_calls=8-n*switch, unchanged_on_switch=(8-n)*switch,
                mask=masked, masked_calls=n*masked, worse=right > left,
                better=right < left, equal=left == right, equal_switch=switch and left == right,
                decisive=decisive, both_modal=x == y and decisive and not wrong,
                neither_modal=x == y and wrong, stable_wrong_with_pass=x == y and wrong and both and n > 0,
                worse_masked=masked and right > left, better_masked=masked and right < left,
                left_loss_80=left, right_loss_80=right, left_pass_10=passed,
                right_pass_10=other_pass, left_false_pass_10=tenths(missed),
                right_false_pass_10=tenths(other_missed), new_false_pass_10=new)

    for (profile, pid, arm, o, r), choices in groups.items():
        truths = states[pid, o, r]
        stable = len(set(choices)) == 1
        decisive = truths.count(0) != truths.count(1)
        wrong = stable and 2*truths.count(choices[0]) < len(truths)
        both = len(set(calls[pid][1])) == 1
        add(layouts, (profile, pid, arm, "layout"), stable=stable, decisive=decisive,
            stable_decisive=stable and decisive, stable_modal=stable and decisive and not wrong,
            stable_nonmodal=wrong, masked_nonmodal=wrong and both)

    keys = "profile project arm axis"
    checked = 0
    for name, counts in sums.items():
        rows = table(name, keys)
        check(rows.keys() == counts.keys(), name)
        for key, data in counts.items():
            row = rows[key]
            check(set(row) == set(keys.split()) | set(data), (name, "fields"))
            for col, value in data.items():
                check(value == int(row[col]), (name, key, col))
                checked += 1
    print(f"Checked {checked:,} numerical cells in the three presentation tables.")

    # Rebuild the joint event directly from latent states, independently of margins.
    expected = table("false_pass_flows","profile arm axis")
    check(set(expected)=={k[:3] for k in joint},"flow coverage")
    for key, row in expected.items():
        counts = [joint[key+(j,)] for j in PROJECTS]
        cells = [sum(F(c[cell],c.total()) for c in counts)/len(PROJECTS)
                 for cell in product((False,True),repeat=2)]
        a,b,c,d = cells
        values = dict(neither=a, added=b, removed=c, both=d,
                      left=c+d, right=b+d, gross=b+c, net=b-c)
        for name, exact in values.items():
            check(F(row[name+"_exact"])==exact, (key,name))
            check_pct(row,name+"_pct",exact)
    print(f"Checked all {len(expected)} project-weighted false-pass transition distributions.")

if __name__ == "__main__":
    replies, calls = evidence()
    states = worlds(calls)
    contrasts(mechanism(replies, calls, states))
    presentation(replies, calls, states)
