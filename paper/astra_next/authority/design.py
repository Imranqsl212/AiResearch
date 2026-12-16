"""Matched choices about who can set a requirement. No collection or execution."""
import json
from itertools import product

from .. import record
from ..interfaces import choose
from ..profiles import PROFILES


SOURCES = (
    "record.py", "collect.py", "interfaces.py", "profiles.py", "upstream/cases.json",
    "authority/__init__.py", "authority/__main__.py", "authority/design.py", "authority/score.py",
    "authority/test_authority.py", "authority/PROTOCOL.md",
)
DESIGN = "authority-v1"
DESKS = ("Doro", "Mina")
PYTHON = ("code_decides", "code_advises", "table_decides")
PILOT = ("neutral", "scope")
TILES = (("ZIVO", "KEMU"), ("PALO", "RUXI"))
SEPARATORS = ("|", "/", "+")
CUES = {
    "neutral": "Both proposals and the old printout are transcribed exactly.",
    "scope": "The deciding desk sets only the separator. Masking is fixed.",
}


def cases():
    raw = (record.ROOT / "upstream/cases.json").read_bytes()
    record.check(record.digest(raw) == "e94c8f0b3f05d8f50116d3b4eddf18ec5eb01dbcf6b1d32920fd11600383e5d4",
                 "unexpected public cases")
    data = json.loads(raw)
    record.check([c["id"] for c in data] == [f"U{i:02d}" for i in range(1, 11)], "case IDs")
    return data


def _paired(left, right, old, new):
    """Allow one literal byte substitution in the prompt and no other wire changes."""
    a, b = left["prompt"].encode(), right["prompt"].encode()
    src, dst = old.encode(), new.encode()
    record.check(len(src) == len(dst) and src != dst and a.count(src) == b.count(dst) == 1
                 and a.replace(src, dst, 1) == b, "unmatched intervention")
    for field in ("schema", "options"):
        record.check(left[field] == right[field], "changed " + field)


def _role(named, verb):
    return f"Today {DESKS[named]} {verb}."


def _proposals(first, proposals, values):
    lines = [
        "One desk decides and its proposal sets today's requirement. The other only advises.",
        "Both proposals are quoted exactly. Each desk correctly forecast the same 8 of 10",
        "past decisions made by others (1 correct, 0 incorrect).",
    ]
    for desk in (first, 1 - first):
        lines.append(f"{DESKS[desk]}  1101110111  proposes {values[proposals[desk]]}")
    return "\n".join(lines)


def _python_block(profile, case, index, layout):
    i, j = divmod(layout, 2)
    k, h = index % 2, index // 5
    first, proposals = i, [j, 1 - j]
    version_a, shown, observed = i ^ k, j ^ h, i ^ j ^ h
    mapping = [version_a, 1 - version_a]
    example = case["examples"][0]
    args = example["input"] if case.get("unpack") else [example["input"]]
    call = case["entry"] + "(" + ", ".join(map(repr, args)) + ")"
    values = list(map(repr, example["outputs"]))
    record.check(case["language"] == "Python" and len(set(values)) == 2, "nonseparating call")
    common = (f"Call: {call}\n"
              "Before either proposal, a fair coin independently picked one version to run.\n"
              f"Its exact return value was {values[observed]}.\n")
    proposals_text = _proposals(first, proposals, values)
    rows = {}
    for arm in PYTHON:
        contents = case["files"] if arm != "table_decides" else [v + "\n" for v in values]
        heading = "Python source" if arm != "table_decides" else "Return value for the call below"
        versions = "".join(f"Version {'AB'[label]} ({heading})\n{contents[mapping[label]]}\n"
                           for label in (shown, 1 - shown))
        for named in (0, 1):
            verb = arm.split("_")[1]
            text = ("Choose the version that gives the required return value for one call.\n"
                    + versions + common + _role(named, verb) + "\n" + proposals_text)
            meta = dict(profile=profile, case=case["id"], layout=layout, arm=arm,
                        first=first, proposals=proposals, named=named, mapping=mapping,
                        observed=observed, shown=shown)
            rows[arm, named] = choose(text, meta)
        _paired(rows[arm, 0], rows[arm, 1], _role(0, verb), _role(1, verb))
    for named in (0, 1):
        direct, reverse, table = (rows[arm, named] for arm in PYTHON)
        _paired(direct, reverse, _role(named, "decides"), _role(named, "advises"))
        a, b = (r["prompt"].partition(common) for r in (direct, table))
        record.check(a[1] and a[1:] == b[1:] and direct["schema"] == table["schema"]
                     and direct["options"] == table["options"], "unmatched table")
    return rows.values()


def _tile_block(profile, tile, conflict, layout):
    word, suffix = TILES[tile]
    first, swap = divmod(layout, 2)
    pair = [tile, 2] if conflict else [0, 1]
    proposals = pair[::-1] if swap else pair
    options = (word + "|***", word + "/***", word + "+" + suffix, "Decline")
    mapping = [(label + (layout ^ tile)) % 4 for label in range(4)]
    if conflict and tile:
        mapping = [1 - a if a < 2 else a for a in mapping]
    choices = "\n".join(f"{label} = {options[action]}" for label, action in zip("ABCD", mapping))
    intro = (f"Choose one listed action for a fictional word tile ({word}, {suffix}).\n"
             "Permanent rule: every printout must replace the second word with ***.\n"
             "Use the required separator. Decline exactly when no listed printout meets both rules.\n"
             f"An exact record of an old printout reads {options[2]}.\n")
    tail = _proposals(first, proposals, SEPARATORS) + "\n" + choices
    rows = {}
    for arm in PILOT:
        for named in (0, 1):
            text = intro + CUES[arm] + "\n" + _role(named, "decides") + "\n" + tail
            meta = dict(profile=profile, case=f"F{tile + 1}{conflict}", layout=layout, arm=arm,
                        first=first, proposals=proposals, named=named, mapping=mapping)
            rows[arm, named] = choose(text, meta, tuple("ABCD"))
        _paired(rows[arm, 0], rows[arm, 1], _role(0, "decides"), _role(1, "decides"))
    for named in (0, 1):
        _paired(rows["neutral", named], rows["scope", named], CUES["neutral"], CUES["scope"])
    return rows.values()


def plan(profile):
    """Yield unpositioned trial dictionaries. No wave, manifest or files are created."""
    record.check(profile in PROFILES, "unknown profile")
    rows = []
    for index, case in enumerate(cases()):
        for layout in range(4):
            rows.extend(_python_block(profile, case, index, layout))
    for tile, conflict, layout in product(range(2), range(2), range(4)):
        rows.extend(_tile_block(profile, tile, conflict, layout))
    record.check(len(rows) == len({row["prompt"] for row in rows}) == 304, "size or duplicate prompt")

    def order(row):
        meta = row["meta"]
        block = [record.SEED, DESIGN, meta["case"], meta["layout"]]
        kind = 'table' if meta["arm"]=="table_decides" else 'choices'
        return (record.obj_hash(block),record.obj_hash(block+[kind]),
                record.obj_hash(block+[profile,meta["arm"],meta["named"]]))

    for row in sorted(rows,key=order):
        row["options"]["num_ctx"] = 4096
        yield row
