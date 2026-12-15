"""Query the two module ledgers and join the matching excerpt assignments."""

from collections import Counter
from .tables import CONTEXT, join, outcomes, select, side
from .trace import connect, index, require, same


PROJECTS = ("U01", "U07", "U09")
KEY = (*CONTEXT, "view", "n", "confirmation")


def locations(ledger, originals, source):
    units = {}
    rows = []
    for r in ledger:
        uid, revision, order = r["uid"], r["revision"], r["order"]
        info = source[uid]["revisions"][revision]
        paths = info["paths"][::1 if order == "asc" else -1]
        files = {f"{i:02}": path for i, path in enumerate(paths, 1)}
        choice = r["chosen"]
        require(choice is None or choice in files, r["trial_id"] + " path")
        require(r["finish"] == "stop" or (r["finish"] == "length" and choice is None),
                r["trial_id"] + " finish")
        expected = f"{paths.index(info['target'])+1:02}"
        key = f"{uid}-{revision}"
        record = dict(uid=uid, revision=revision, order=order, mode="locate", trial_id=r["trial_id"],
                      choices=len(files), chosen=choice, selected=files.get(choice), correct=expected == choice,
                      expected=expected)
        same(record, originals[key][order], r["trial_id"] + "/location")
        same(dict(record, wave=r["wave"], finish=r["finish"], valid=choice is not None),
             r, r["trial_id"] + "/path")
        units.setdefault(key, {})[order] = record
        rows.append(record)
    pairs = [(v["asc"], v["desc"]) for v in units.values() if "desc" in v]
    trivial = [r for r in rows if r["choices"] == 1]
    require((len(units), len(trivial), len(pairs), len(rows)) == (12, 2, 10, 22), "path roster")
    totals = dict(trivial=len(trivial), trivial_hits=sum(r["correct"] for r in trivial),
                  multicandidate=len(pairs)*2, hits=sum(r["correct"] for pair in pairs for r in pair),
                  revisions=len(pairs), both=sum(x["correct"] and y["correct"] for x, y in pairs),
                  stable=sum(x["selected"] is not None and x["selected"] == y["selected"] for x, y in pairs),
                  invalid=sum(x["chosen"] is None for x in rows))
    return dict(units=units, totals=totals)


def views(rows):
    out = {}
    for v in ("masked", "raw", "posterior", "confirmed"):
        part = select(rows, view=v)
        cell = dict(guarded=outcomes(part), strict=outcomes(part, False),
                    delivery=Counter(r["kind"] for r in part))
        if v in ("raw", "posterior"):
            for n in (1, 9):
                cell[str(n)] = outcomes(select(part, n=n))
        out[v] = cell
    return out


def module_tables(paths, edits, extracts, origin):
    keys = {tuple(r[k] for k in KEY) for r in edits}
    excerpt = [r for r in extracts if r["mode"] == "edit" and tuple(r[k] for k in KEY) in keys]
    require(len(excerpt) == len(edits) == 84, "module denominator")
    moves = Counter()
    for before, after in join(excerpt, edits, KEY):
        x, y = side(before), side(after)
        if x == y:
            change = "neither" if x is None else "same"
        else:
            change = "lost" if y is None else "gained" if x is None else "changed"
        moves[f"{after['view']}_{change}"] += 1
    systems = dict(excerpt=excerpt, open=edits)
    for order in ("asc", "desc"):
        routed = []
        for row in edits:
            uid = row["uid"]
            rev = origin[uid]["variants"][row["start"]]["source_index"]
            key = f"{uid}-{rev}"
            if paths["units"][key][order]["correct"]:
                routed.append(row)
            else:
                routed.append(dict(row, kind="not_sent", valid=False, joint=None))
        systems[order] = routed
    return dict(location=paths, targeting=Counter(r["destination"] for r in edits),
                transitions=moves, results={k: views(v) for k, v in systems.items()},
                projects={u: {k: views(select(v, uid=u)) for k, v in systems.items()} for u in PROJECTS})


def compare(wave, original, grades, ledger, info, report, extracts, source, origin):
    index(ledger, wave)
    locate = select(ledger, mode="locate")
    edits = select(ledger, mode="edit")
    paths = locations(locate, original["location"]["units"], source)
    connected = connect(grades, edits, wave)
    require(len(ledger) == len(locate) + len(connected) == 106, wave + " denominator")
    expected = module_tables(paths, edits, extracts, origin)
    same(expected, original, wave + "/original")
    same(expected, report, wave + "/independent")
    counters = dict(locations=22, edits=84, assignments=106,
                    length=sum(r["finish"] == "length" for r in ledger),
                    edit_delivery=Counter(r["kind"] for r in connected),
                    valid_edits=sum(r["valid"] for r in connected),
                    valid_locations=sum(r["chosen"] is not None for r in locate))
    same(counters, {k: info[k] for k in counters}, wave + "/counters")
