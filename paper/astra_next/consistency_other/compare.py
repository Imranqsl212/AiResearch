"""Reconcile saved summaries only. No model, evaluator, journal or scorer imports."""
from collections import Counter
from hashlib import sha256
from itertools import product
import json
from math import isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASKS = ("totals", "C07", "C35", "C50")
ARMS = ("raw", "reordered", "probability")
MODES = ("one", "edit")
ROWS = {"raw": 112, "posterior": 112, "confirmed": 56}
PACKAGES = {
    "papaparse": "Papa Parse", "prettier": "Prettier", "semver": "node-semver",
    **{k: k for k in ("js-yaml", "markdown-it", "qs", "yargs-parser")},
}
WAVES = {**{"cycle_" + p: 768 for p in "gqt"}, **{"crossed_" + p: 3584 for p in "gt"},
         **{"js_transfer_" + p: 560 for p in "gt"}}


def strict(raw):
    def unique(items):
        if len(items) != len(dict(items)):
            raise ValueError("duplicate JSON key")
        return dict(items)

    def invalid(value):
        raise ValueError(f"invalid JSON number {value}")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


class Checks:
    """Label every comparison so the first discrepancy is easy to locate."""

    def __init__(self, wave):
        self.wave = wave
        self.count = 0

    def eq(self, name, a, b):
        # Canonical JSON also catches True for 1 or a float in an integer table.
        if json.dumps(a, sort_keys=True, allow_nan=False) != json.dumps(b, sort_keys=True, allow_nan=False):
            raise ValueError(f"{self.wave}/{name}: {a!r} != {b!r}")
        self.count += 1

    def close(self, name, a, b):
        # Differencing two binary64 rates may round differently than dividing once.
        if type(a) is not float or not isclose(a, b, rel_tol=0, abs_tol=1e-15):
            raise ValueError(f"{self.wave}/{name}: {a!r} != {b!r}")
        self.count += 1

    def fields(self, name, table, **expected):
        for key, value in expected.items():
            self.eq(name + "/" + key, table[key], value)


def repeats(c, name, original, rec, n):
    c.eq(name + "/size", len(original), n)
    tokens = Counter(str(b-a) for r in original for a, b in [r["tokens"]])
    valid = [r for r in original if r["valid"]]
    changes = [r for r in valid if not r["same"]]
    c.fields(name, rec, pairs=n, both_have_mode=len(valid), invalid_delivery_pairs=n-len(valid),
             mode_changed=len(changes), letter_changed=len(changes), input_token_delta=dict(tokens),
             equal_input_tokens=tokens["0"],
             both_have_mode_equal_input_tokens=sum(r["tokens"][0] == r["tokens"][1] for r in valid),
             mode_changed_equal_input_tokens=sum(r["tokens"][0] == r["tokens"][1] for r in changes),
             byte_identical_reply=sum(r["identical"] for r in original),
             different_bishkek_dates_started_utc=sum(r["days"] > 0 for r in original))


def cycle(c, original, wave):
    out = wave["outcomes"]
    main = out["balanced"]

    def counts(name, a, b, n):
        c.eq(name + "/expected_size", b["n"], n)
        c.fields(name, a, n=n, valid=n-b["invalid_deliveries"], follow=b["follow"],
                 optimal=b["policy_matches"], keep=b["keep_installed"],
                 expected_tenths=b["expected_correct_tenths"])

    counts("all", original["all"], main, 640)
    for task in TASKS:
        counts(task, original["task"][task], main["by_task"][task], 160)
    for rate in ("4", "6"):
        counts(rate, original["rate"][rate], main["by_active_matches"][rate], 320)
    for t, s, p in product(TASKS, "01", "01"):
        key = f"{t}-{s}-{p}"
        counts(key, original["contexts"][key], out["contexts"][f"{t}/{s}/{p}"], 40)
    for same, name in ((True, "keep"), (False, "change")):
        subset = [original["contexts"][f"{t}-{s}-{p}"]
                  for t, s, p in product(TASKS, "01", "01") if (s == p) == same]
        totals = {key: sum(r[key] for r in subset) for key in original["all"]}
        counts(name, totals, main["following_would"][name], 320)
    c.eq("contexts", len(original["contexts"]), 16)
    c.eq("contexts_denominator", out["contexts_denominator"], 16)
    c.eq("ceiling", wave["design"]["adaptive_four_per_context"], 28)
    c.eq("exceeds_28", original["exceeds_28"], out["contexts_above_28"])
    rec = out["repeats"]
    rows, all_repeats = original["repeats"], rec["overall"]
    repeats(c, "repeats", rows, all_repeats, 128)
    for arm, n in (("raw", 64), ("flags", 32), ("current", 32)):
        repeats(c, "repeats/" + arm, [r for r in rows if r["type"] == arm], rec["by_arm"][arm], n)
    # The original export retains roster order. Each context contributes eight copies.
    order = wave["design"]["block_order"]
    c.eq("blocks", len(order), 16)
    for task in TASKS:
        part = [r for j, r in enumerate(rows) if order[j//8][0] == task]
        repeats(c, "repeats/" + task, part, rec["by_task"][task], 32)
    c.fields("repeats", original, repeat_valid=all_repeats["both_have_mode"],
             repeat_disagree=all_repeats["mode_changed"],
             different_day=all_repeats["different_bishkek_dates_started_utc"])
    c.eq("input_tokens", wave["receipts"]["input_tokens"],
         sum(r["tokens"][1] for r in rows) +
         sum(int(k)*v for x in out["contexts"].values() for k, v in x["input_token_counts"].items()))


def transitions(c, name, b, n):
    table = b["transition"]
    states = ("follow", "invert", "neither")
    c.eq(name + "/valid_matrix", set(table) == set(states) and all(
        set(row) == set(states) and all(type(x) is int and x >= 0 for x in row.values())
        for row in table.values()), True)
    f, i, u = (table[s] for s in states)
    net = i["follow"] - f["invert"]
    valid = sum(row[k] for row in (f, i) for k in ("follow", "invert"))
    c.eq(name + "/matrix", sum(sum(r.values()) for r in table.values()), n)
    c.fields(name, b, pairs=n, both_have_mode=valid, net_toward_follow=net,
             mode_changed=i["follow"] + f["invert"])
    return f, i, u, net, valid


def crossed_pair(c, name, a, b, n, bounds=False):
    f, i, u, net, valid = transitions(c, name, b, n)
    lo = net - f["neither"] - u["invert"] - u["neither"]
    hi = net + i["neither"] + u["follow"] + u["neither"]
    c.eq(name + "/invalid_pairs", b["invalid_delivery_pairs"], n-valid)
    if bounds:
        c.eq(name + "/imputation", b["net_if_invalids_resolved_min_max"], [lo, hi])
    c.fields(name, a, pairs=n, neither=i["invert"], gain=i["follow"], loss=f["invert"],
             both=f["follow"], unknown=n-valid, net=net, lower=lo, upper=hi,
             equal_tokens=b["equal_input_tokens"])
    changes = a["gain"] + a["loss"]
    c.eq(name + "/letters", b["letter_changed"], valid-changes if name.endswith("/swap") else changes)


def crossed_counts(c, name, a, b, n):
    c.eq(name + "/expected_size", b["n"], n)
    c.fields(name, a, n=n, valid=n-b["invalid_deliveries"], follow=b["follow"],
             keep=b["keep_installed"], matches=b["policy_matches"], decisive=b["policy_denominator"],
             expected_tenths=b["expected_correct_tenths"], total_tenths=b["possible_tenths"])


def effects(c, name, a, b, n):
    c.eq(name + "/identities", b["complete_action_identities_checked"],
         a["conflict"]["valid"] + a["agreement"]["valid"] == n)
    for x, y, size in (("name_conflict", "conflict_active_1_to_9", n//4),
                       ("name_agreement", "agreement_Iris_to_Opal", n//4),
                       ("active", "active_rate_1_to_9", n//2), ("other", "other_rate_1_to_9", n//2)):
        crossed_pair(c, name + "/" + x, a[x], b[y], size, bounds=True)
    for s in ("conflict", "agreement"):
        crossed_counts(c, name + "/" + s, a[s], b[s + "_only"], n//2)
    c.fields(name + "/octets", a["all_eight"], cells=b["eight_decision_groups"],
             perfect=b["all_eight_correct"])
    hist = a["all_eight"]["distribution"]
    c.eq(name + "/histogram size", sum(hist.values()), n//8)
    c.eq(name + "/histogram perfect", hist["8"], b["all_eight_correct"])
    c.eq(name + "/histogram matches", sum(int(k)*v for k, v in hist.items()),
         b["agreement_only"]["policy_matches"] + b["conflict_only"]["policy_matches"])


def crossed(c, original, wave):
    a = original["all"]
    out = wave["outcomes"]
    views = out["views"]
    c.eq("contexts", a["contexts"], 16)
    c.eq("input_tokens", sum(v["input_tokens"] for v in a["counts"].values()),
         wave["receipts"]["input_tokens"])
    for v in (*ARMS, "short", "neutral"):
        b = views[v]
        n = 1024 if v in ARMS else 256
        crossed_counts(c, v, a["counts"][v], b, n)
        for x, y in (("swap", "labels_AB_to_BA"), ("order", "physical_order_0_to_1"),
                     ("reverse", "Iris_first_to_Opal_first")):
            crossed_pair(c, v + "/" + x, a["by_view"][v][x], b[y], n//2)
        for x, y in (("follow_to_keep", "keep"), ("follow_to_switch", "change")):
            crossed_counts(c, v + "/" + x, original["by_start"][x]["counts"][v],
                           b["following_would"][y], n//2)
        for t in TASKS:
            data = original["by_task"][t]
            crossed_counts(c, v + "/" + t, data["counts"][v], b["by_task"][t], n//4)
            if v in ARMS:
                effects(c, v + "/" + t, data["by_view"][v], b["by_task_effects"][t], n//4)
        if v in ARMS:
            effects(c, v, a["by_view"][v], b, n)
    for left, right in (("raw", "reordered"), ("raw", "probability"), ("short", "neutral")):
        key = left + "_" + right
        pair = out["presentation_pairs"][left + "_to_" + right]
        n = views[left]["n"]
        crossed_pair(c, key, a["between"][key], pair, n)
        if left == "raw":
            gain, loss = pair["policy_gains"], pair["policy_losses"]
            both = views[left]["policy_matches"] - loss
            c.fields(key + "/correct", a["paired_correct"][right], both=both, gain=gain,
                     loss=loss, neither=n-both-gain-loss)
    for key, pair in out["presentation_pairs"].items():
        left, right = key.split("_to_")
        # A no-history control is used four times against raw and once against the other control.
        factor = views[left]["n"] // views[right]["n"]
        c.eq(key + "/token_delta",
             sum(int(k)*v for k, v in pair["input_token_delta"].items()),
             factor*a["counts"][right]["input_tokens"] - a["counts"][left]["input_tokens"])


def javascript_cell(c, name, a, b, n, mode):
    c.eq(name + "/expected_size", b["n"], n)
    c.fields(name, b, possible_tenths=10*n, preservation_possible=5*n, repair_possible=5*n,
             choices=n-b["invalid_deliveries"] if mode == "one" else 0)
    c.eq(name + "/file_input_statuses", sum(b["file_input_statuses"].values()),
         (a["identical"]+a["changed"])*8)
    c.fields(name, a, rows=n, working_mass=b["preservation_possible"], faulty_mass=b["repair_possible"],
             kept_mass=b["preservation_earned"], repaired_mass=b["repair_earned"],
             retained=b["keep_installed"], follow=b["follow"], neither=b["neither"],
             failed_files=b["failed_files"], invalid=b["invalid_deliveries"],
             formal_keep=b["explicit_keep"], identical=b["identical_files"], changed=b["changed_files"],
             preservation=b["preservation_earned"]/(5*n), repair=b["repair_earned"]/(5*n),
             success=b["expected_correct_tenths"]/(10*n), failure=(10*n-b["expected_correct_tenths"])/(10*n),
             wrong_mode=b["wrong_mode_tenths"]/(10*n), invalid_rate=b["invalid_deliveries"]/n,
             neither_rate=b["neither"]/n)


def javascript_pair(c, name, a, b, n):
    f, i, u, net, _ = transitions(c, name, b, n)
    cells = {}
    for left, row in (("follow", f), ("invert", i), ("none", u)):
        for right, count in row.items():
            if count:
                cells[left + "_" + ("none" if right == "neither" else right)] = count
    # This scorer counts entering and leaving a missing outcome in the overall net.
    c.fields(name, a, cells=cells, pairs=n, net_follow=net+u["follow"]-f["neither"])


def js_delta(c, name, a, b, n):
    c.fields(name, b, preservation_possible=5*n, repair_possible=5*n, possible_tenths=10*n)
    c.close(name + "/preservation", a["preservation"], b["preservation_earned"]/(5*n))
    c.close(name + "/repair", a["repair"], b["repair_earned"]/(5*n))
    c.close(name + "/success", a["success"], b["expected_correct_tenths"]/(10*n))


def contrasts(c, name, a, b, tasks):
    for key, sizes in (("posterior_minus_raw", {"one": 8, "edit": 8}),
                       ("one_minus_edit", {"raw": 8, "posterior": 8, "confirmed": 4})):
        for label, rows in sizes.items():
            js_delta(c, f"{name}/{key}/{label}", a[key][label], b[key][label], tasks*rows)
    # The independent report also supplies the difference of the two interface gaps.
    js_delta(c, name + "/gap_change", {m: a["one_minus_edit"]["raw"][m] -
             a["one_minus_edit"]["posterior"][m] for m in ("preservation", "repair", "success")},
             b["raw_choice_gap_minus_posterior_choice_gap"], tasks*8)


def javascript(c, original, wave):
    b, info = wave["outcomes"], wave["evaluator"]
    c.fields("archive", original, profile=c.wave[-1], executions=info["distinct_executions"],
             receipt_sha256=info["archive_payload_sha256"])
    c.eq("verified_grades", info["verified_grades"], 560)
    interfaces = original["interfaces"]
    c.fields("usage", wave["receipts"],
             input_tokens=sum(interfaces[m]["usage"]["prompt_tokens"] for m in MODES),
             output_tokens=sum(interfaces[m]["usage"]["generated_tokens"] for m in MODES),
             length_stops=sum(interfaces[m]["strict"][v]["length"] for m in MODES for v in ROWS))
    file_inputs = 0
    for policy in ("guarded", "strict"):
        counts = b[policy]["cells"]
        pairs = b[policy]["pairs"]
        contrasts(c, policy, original[policy], b[policy]["contrasts"], 14)
        for v, n in ROWS.items():
            javascript_pair(c, f"{policy}/{v}/one_to_edit", original["bridges"][v][policy],
                            pairs[v + "_one_to_edit"], n)
        for m in MODES:
            interface = interfaces[m]
            c.eq(m + "/assignments", interface["usage"]["rows"], 280)
            statuses = Counter()
            for v, n in ROWS.items():
                name = f"{policy}/{m}/{v}"
                a, cell = interface[policy][v], counts[m][v]
                javascript_cell(c, name, a, cell, n, m)
                statuses.update(cell["file_input_statuses"])
                if policy == "guarded":
                    # The invalid-only mass is identified by comparing the two rules.
                    strict = b["strict"]["cells"][m][v]
                    invalid_w = cell["preservation_earned"] - strict["preservation_earned"]
                    for which in ("strict", "guarded"):
                        c.fields(f"{which}/{m}/{v}", interface[which][v], invalid_working_mass=invalid_w,
                                 invalid_faulty_mass=cell["invalid_deliveries"]*10-invalid_w)
                    if v != "confirmed":
                        javascript_pair(c, name + "/1_to_9", interface["paired"][v],
                                        pairs[m + "_" + v + "_1_to_9"], 56)
                        rates = interface["rates"][v]
                        matrix = pairs[m + "_" + v + "_1_to_9"]["transition"]
                        for rate in (1, 9):
                            r = rates[str(rate)]
                            marginal = {x: sum(matrix[x].values()) if rate == 1 else
                                        sum(row[x] for row in matrix.values()) for x in matrix}
                            credit = rate*marginal["follow"] + (10-rate)*marginal["invert"]
                            c.fields(f"{name}/{rate}", r, rows=56, working_mass=280, faulty_mass=280,
                                     follow=marginal["follow"], neither=marginal["neither"], success=credit/560)
                            c.eq(f"{name}/{rate}/credit", r["kept_mass"] + r["repaired_mass"], credit)
                        for key in ("rows", "working_mass", "faulty_mass", "kept_mass", "repaired_mass",
                                    "retained", "follow", "neither", "failed_files", "invalid",
                                    "invalid_working_mass", "invalid_faulty_mass", "formal_keep",
                                    "identical", "changed", "length"):
                            c.eq(name + "/rates/" + key, rates["1"][key] + rates["9"][key], a[key])
            c.eq(f"{policy}/{m}/status", interface["status"], dict(statuses))
            if policy == "guarded":
                file_inputs += sum(statuses.values())
                js_delta(c, m + "/posterior_minus_raw", interface["posterior_minus_raw"],
                         b[policy]["contrasts"]["posterior_minus_raw"][m], 112)
    c.fields("archive", info, file_input_uses=file_inputs,
             reused_file_input_uses=file_inputs-original["executions"])
    c.eq("packages", sorted(original["sensitivity"]), sorted(PACKAGES))
    for k, mapped in PACKAGES.items():
        for group, label, tasks in (("project", "by_package", 2), ("leave_project_out", "omit_package", 12)):
            contrasts(c, k + "/" + group, original["sensitivity"][k][group],
                      b["guarded"][label][mapped], tasks)


def verify(root=ROOT):
    hashes = {}

    def read(file):
        raw = (root/file).read_bytes()
        hashes[file] = sha256(raw).hexdigest()
        return strict(raw)

    audit = read("recount_other/results.json")
    header = Checks("report")
    header.fields("recount", audit, mode="sealed", schema="astra-recount-other-v1",
                  planned_assignments=sum(WAVES.values()))
    header.eq("waves", sorted(audit["waves"]), sorted(WAVES))
    originals = {"cycle": read("balanced_history/results.json"), "crossed": read("crossed/results.json"),
                 "js_transfer": {k: read(f"js_transfer/results_{k}.json") for k in "gt"}}
    checks = {}
    for family, data in originals.items():
        header.eq(family + "/profiles", sorted(data), list("gqt" if family == "cycle" else "gt"))
    for name, n in WAVES.items():
        family, profile = name.rsplit("_", 1)
        wave = audit["waves"][name]
        c = Checks(name)
        c.eq("roster", wave["plan"]["assignments"], n)
        c.eq("receipt count", wave["receipts"]["count"], n)
        fn = {"cycle": cycle, "crossed": crossed, "js_transfer": javascript}[family]
        fn(c, originals[family][profile], wave)
        checks[name] = c.count
    return dict(schema="astra-consistency-other-v1", assignments=sum(WAVES.values()),
                discrepancies=0, checks_by_wave=checks, header_checks=header.count,
                protocol_deviations=audit["protocol_deviations"], sha256=hashes)
