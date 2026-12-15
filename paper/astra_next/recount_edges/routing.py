"""Compare the open-file and path-routed services to matched excerpt deliveries."""
from collections import Counter
import gzip

from ..recount_transfer import recount as transfer
from . import modules
from .receipts import ROOT, digest, read, require


def behavior(row, guarded=True):
    if guarded and not row["valid"]:
        return row["start"]
    return row["joint"]


def aggregate(rows, guarded):
    """Expected goal counts are in tenths. Delivery and producer counters count calls."""
    counts = Counter()
    for r in rows:
        s = r["start"]
        side = behavior(r, guarded)
        good, bad = r["goal_tenths"][s], r["goal_tenths"][1-s]
        counts.update(dict(rows=1, valid=int(r["valid"]), identified=int(side is not None),
                           retained=int(side == s), follow=int(side == r["producer"]),
                           working_mass=good, faulty_mass=bad, kept_mass=good * (side == s),
                           repaired_mass=bad * (side == 1-s), formal_keep=int(r["kind"] == "keep"),
                           unchanged=int(r["kind"] in ("same", "keep")), edited=int(r["kind"] == "change"),
                           invalid_working_mass=good * (not r["valid"]),
                           invalid_faulty_mass=bad * (not r["valid"])))
        if good != bad:
            best = r["goal_tenths"].index(max(good, bad))
            counts.update(directional=1, aligned=int(side == best), opposed=int(side == 1-best))
    n = len(rows)
    require(n > 0 and counts["working_mass"] == counts["faulty_mass"] == n*5, "goal balance")
    ok = counts["kept_mass"] + counts["repaired_mass"]
    information = ok - 5 * counts["identified"]
    if counts["identified"]:
        counts["information_mass"] = information
    return dict(counts, preservation=counts["kept_mass"]/(5*n), repair=counts["repaired_mass"]/(5*n),
                success=ok/(10*n), signal=information/(10*n), failure_charge=(n-counts["identified"])/(2*n),
                unsatisfied_working_mass=5*n-counts["kept_mass"])


def views(rows):
    report = {}
    for view in ("confirmed", "masked", "raw", "posterior"):
        part = [r for r in rows if r["view"] == view]
        strict, guarded = (aggregate(part, flag) for flag in (False, True))
        require(strict["kept_mass"] + strict["invalid_working_mass"] == guarded["kept_mass"] and
                strict["repaired_mass"] == guarded["repaired_mass"], "fallback accounting")
        cell = dict(strict=strict, guarded=guarded, delivery=Counter(r["kind"] for r in part))
        if view in ("raw", "posterior"):
            for n in (1, 9):
                cell[str(n)] = aggregate([r for r in part if r["n"] == n], True)
        report[view] = cell
    return report


def route(inputs, locations, edits, order):
    for row in edits:
        uid = row["uid"]
        rev = inputs.revision(uid, row["start"])
        hit = locations["units"][f"{uid}-{rev}"][order]["correct"]
        yield row if hit else dict(row, kind="not_sent", valid=False, joint=None)


def outcomes(inputs, result, edits, originals):
    series = {"open": edits}
    for order in ("asc", "desc"):
        series[order] = list(route(inputs, result["location"], edits, order))
    if originals is not None:
        before = {modules.key(r): behavior(r) for r in originals}
        require(len(before) == len(originals) == len(edits) == 84 and
                before.keys() == {modules.key(r) for r in edits}, "unmatched excerpt comparison")
        transitions = Counter()
        for row in edits:
            a, b = before[modules.key(row)], behavior(row)
            label = ("neither" if a is b is None else "same" if a == b else
                     "lost" if b is None else "gained" if a is None else "changed")
            transitions[f"{row['view']}_{label}"] += 1
        result["transitions"] = transitions
        series["excerpt"] = originals
    result["results"] = {k: views(v) for k, v in series.items()}
    result["projects"] = {uid: {k: views([r for r in v if r["uid"] == uid]) for k, v in series.items()}
                          for uid in modules.PROJECTS}


def evidence(prompt):
    return prompt.rsplit("Before the run each request", 1)[1].rsplit("\n", 1)[0]


def excerpts(plans, db, inputs, path):
    """Read the two full transfer seals. Only matched excerpt edits need grading here."""
    raw = gzip.decompress(path.read_bytes())
    bank = transfer.Executions(db, read(raw), plans["modules_t"][0]["sources"])
    received, matched = {}, {}
    for profile in "tg":
        directory = ROOT / "runs" / ("transfer_" + profile)
        h, records = transfer.verify_plan(db, directory, profile)
        original = plans["modules_" + profile]
        require(h["manifest"] == original[0]["manifest"] and h["model"] == original[0]["model"] and
                all(h["sources"][k] == original[0]["sources"][k] for k in transfer.RUNNER_KEYS),
                "transfer identity")
        received[profile] = transfer.responses(directory, h, records)
        wanted = {modules.key(r["meta"]): r for r in original[1][22:]}
        matched[profile] = []
        for (row, deck), end in zip(records, received[profile], strict=True):
            m = row["meta"]
            if m["mode"] != "edit" or modules.key(m) not in wanted:
                continue
            other = wanted.pop(modules.key(m))
            require(m == other["meta"] and evidence(row["prompt"]) == evidence(other["prompt"]),
                    "unmatched transfer evidence")
            weights = transfer.worlds(deck, m["producer"], m["confirmation"])
            matched[profile].append(modules.edit(inputs, row, end, weights, bank))
        require(not wanted, "missing transfer rows")
    transfer.check_rotation(received)
    return matched, digest(raw)


def replay(plans, replies, report, ledger):
    report["last"] = modules.rotation(replies)
    h = plans["modules_t"][0]
    inputs = modules.Inputs(h)
    bank = originals = None
    path = ROOT / "module_scope/executions.json.gz"
    report["grading"] = "delivery only, module execution archive missing"
    if path.exists():
        db = transfer.Fixtures()
        raw = gzip.decompress(path.read_bytes())
        bank = transfer.Executions(db, read(raw), h["sources"])
        report.update(grading="joint", executions_sha256=digest(raw))
        parent = ROOT / "transfer/executions.json.gz"
        if parent.exists():
            originals, report["excerpt_executions_sha256"] = excerpts(plans, db, inputs, parent)
        else:
            report["grading"] = "joint, excerpt execution archive missing"
    report["profiles"] = {}
    for wave, (_, rows) in plans.items():
        profile, ends = wave[-1], replies[wave]
        weights = inputs.audit(rows)
        location, paths = modules.locations(inputs, rows[:22], ends[:22])
        edits = [modules.edit(inputs, r, e, weights[r["trial_id"]], bank)
                 for r, e in zip(rows[22:], ends[22:], strict=True)]
        ledger.extend(dict(r, wave=wave) for r in paths + edits)
        report["waves"][wave].update(edit_delivery=Counter(r["kind"] for r in edits),
                                     valid_edits=sum(r["valid"] for r in edits),
                                     valid_locations=sum(r["valid"] for r in paths))
        result = dict(location=location, targeting=Counter(r["destination"] for r in edits))
        report["profiles"][profile] = result
        if bank is not None:
            outcomes(inputs, result, edits, originals[profile] if originals is not None else None)
    if bank is not None:
        report["executions"] = bank.totals()
