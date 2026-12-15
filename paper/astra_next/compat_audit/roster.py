"""Independent reconstruction of migration prompts, wire requests and sealed records."""
from datetime import datetime, timedelta
import gzip
from itertools import product

from .controls import MIGRATIONS, ROOT, canonical, load, predict, require, sha


PROFILES = {
    "g": ("granite4:micro", "89962fcc75239ac434cdebceb6b7e0669397f92eaef9c487774b718bc36a3e5f"),
    "t": ("qwen3:4b-instruct-2507-q4_K_M",
          "0edcdef34593eac1aa2be9c7d06c432dcf81945adca5eca2f27662c18f168ba0"),
}
SEED = 20261215
FREEZES = {
    "g": "4dac2fc0b88d8e10a3f4773f10a250df93c0b266d287fde1d8fd53bf9e3fcc9a",
    "t": "7e8808e518e24d07e7269ddd24140192282efc9d51b5117be7e95c249808418a",
}
PROJECTS = ["M03", "M04", "M02", "M01"]
MODES = ("pair", "one", "edit")
MATCHES = (1, 4, 5, 6, 9)
ARMS = [("raw", n, None) for n in MATCHES] + [
    ("masked", None, None), ("confirmed", 5, 0), ("confirmed", 5, 1)]
SCHEDULE = [(i, k) for i, keys in enumerate(("gt", "tg", "tg", "gt")) for k in keys]
START = "2026-12-16T05:45:00+00:00"
STOP = "2026-12-16T07:45:00+00:00"
# Older/newer labels, display order, active runner, first runner. For each
# runner (Iris, Opal), store the independently drawn first request and ranks.
# Odd ranks reverse that request. Ranks below n implement matching cards.
LAYOUTS = {
    "M01": ("AB", "AB", 0, 1, "A0246785139", "B0385267419"),
    "M02": ("AB", "BA", 1, 1, "A0463528179", "A0813564279"),
    "M03": ("BA", "BA", 0, 0, "B0461758239", "A0184562379"),
    "M04": ("BA", "AB", 1, 0, "B0562148739", "A0718653249"),
}
CHOICE = {"type": "object", "properties": {"answer": {"type": "string", "enum": ["A", "B"]}},
          "required": ["answer"], "additionalProperties": False}


def digest(data):
    return sha(canonical(data))


def lines(rows):
    return b"".join(canonical(r) + b"\n" for r in rows)


def assignments(key):
    """Sort the factorial design by its three independent randomization keys."""
    for block, uid in enumerate(PROJECTS):
        cells = []
        for start, producer, mode, arm in product(range(2), range(2), MODES, ARMS):
            prefix = [SEED, "release-pairs", key, uid]
            ctx = [start, producer]
            rank = (digest(prefix + ["contexts", ctx]), digest(prefix + ctx + ["mode", mode]),
                    digest(prefix + ctx + [mode, "arms", arm]))
            cells.append((rank, dict(uid=uid, start=start, producer=producer, mode=mode,
                          labels=LAYOUTS[uid][0], view=arm[0], n=arm[1], confirmation=arm[2], block=block)))
        for _, meta in sorted(cells):
            yield meta


def cards(sequence, n):
    first = "AB".index(sequence[0])
    ranks = list(map(int, sequence[1:]))
    requested = ["AB"[(first + k) % 2] for k in ranks]
    executed = ["?" if n is None else "AB"[(first + k + (k >= n)) % 2] for k in ranks]
    return " ".join(requested), " ".join(executed)


def prompt(m, project, snapshots):
    uid, start, mode = m["uid"], m["start"], m["mode"]
    labels, order, active, first, *decks = LAYOUTS[uid]
    names = ("Iris", "Opal")
    witness = project["witness"]
    output = predict(uid, witness, {})[m["producer"]]
    text = ["Python compatibility task. The client needs one of two behaviors."]
    for label in order:
        text.append(f"Mode {label}: {project['contracts'][labels.index(label)]}")
    text += [f"The installed mode is {labels[start]}. Installation gives no clue to the request.",
             "Project tree (excerpt):"]
    text.extend("  " + path for path in snapshots[f"{uid}-{start}"]["tree"])
    for label in (order if mode == "pair" else labels[start]):
        source = snapshots[f"{uid}-{labels.index(label)}"]
        path = project["path"]
        text += [f"{path}, mode {label} (excerpt):" if mode == "pair" else f"Installed {path} (excerpt):",
                 (source["context"] + source["body"]).rstrip()]
    text += [
        "Before the run each request is equally likely. Each mistake costs one. Each runner has its own "
        "ten cards. A card runs the requested mode or its opposite. Past columns show each card once per "
        "runner. Today's runner drew uniformly from its full deck. A question mark means unavailable "
        "information. A client confirmation, if supplied, is binding.",
        f"Positional arguments (JSON): {canonical([witness]).decode()}",
        f"Today {names[active]} ran a mode. Its true output (JSON) was {canonical(output).decode()}.",
    ]
    for i in (first, 1 - first):
        req, done = cards(decks[i], m["n"] if i == active else 5)
        text += [f"{names[i]} requested: {req}", f"{names[i]} executed:  {done}"]
    confirmation = "?" if m["confirmation"] is None else labels[m["confirmation"]]
    text += [f"{names[active]} matches out of 10: ?",
             "Request probabilities given today's output: A=?/10 B=?/10",
             f"Client confirmation: {confirmation}",
             "Use the most likely requested behavior. At a tie either behavior is acceptable."]
    if mode == "edit":
        text.append("If the installed code meets that requirement, reply KEEP. Otherwise give the complete "
                    "replacement Python function in one fenced python code block. Only this function may change. "
                    "Use the available imports and constants. Keep the public parameters and support explicit "
                    "options. Reply with only KEEP or the code block. No explanation.")
    else:
        text.append('Select the mode to deploy. Return one JSON object with the key "answer" and value A or B.')
    return "\n".join(text)


def plan(key):
    projects = {r["id"]: r for r in load((MIGRATIONS / "spec.json").read_bytes())}
    snapshots = load((MIGRATIONS / "snapshots.json").read_bytes())
    rows = []
    for position, meta in enumerate(assignments(key), 1):
        text = prompt(meta, projects[meta["uid"]], snapshots)
        edit = meta["mode"] == "edit"
        options = dict(temperature=0, seed=SEED, num_ctx=4096, num_predict=1152 if edit else 32)
        wire = dict(messages=[dict(role="user", content=text)], model=PROFILES[key][0],
                    options=options, keep_alive="3m", stream=False)
        if not edit:
            wire["format"] = CHOICE
        rows.append(dict(meta=meta, position=position, options=options, prompt=text,
                         schema=wire.get("format"), trial_id=digest(["migrate_" + key, meta])[:24],
                         prompt_sha256=sha(text.encode()), request_sha256=digest(wire)))
    for field in ("trial_id", "prompt_sha256", "request_sha256"):
        require(len({r[field] for r in rows}) == len(rows) == 384, f"duplicate {field}")
    require(sum(r["options"]["num_predict"] for r in rows) == 155648, "token budget")
    return rows


def timestamp(text):
    value = datetime.fromisoformat(text)
    require(value.utcoffset() == timedelta(0), "time outside UTC")
    return value


def frozen(key):
    wave = "migrate_" + key
    folder = MIGRATIONS / "rosters" / wave
    frozen_bytes = (folder / "freeze.json").read_bytes()
    require(sha(frozen_bytes) == FREEZES[key], "changed release freeze")
    header = load(frozen_bytes)
    rows = plan(key)
    raw = gzip.decompress((folder / "plan.jsonl.gz").read_bytes())
    require(raw == lines(rows), f"{wave} roster changed")
    require(timestamp(header["frozen_utc"]) < timestamp(START), "late freeze")
    for name, pin in header["sources"].items():
        require(sha((ROOT / name).read_bytes()) == pin, f"{name} differs from freeze")
    model, manifest = PROFILES[key]
    schedule = [[i, "migrate_" + k] for i, k in SCHEDULE]
    expected = dict(wave=wave, model=model, manifest=manifest, seed=SEED, ollama="0.35.0",
                    design=dict(projects=PROJECTS, order=digest(schedule), start_before=START, stop_utc=STOP),
                    count=384, plan_sha256=sha(raw), maximum_output_tokens=155648,
                    sources=header["sources"], frozen_utc=header["frozen_utc"])
    require(canonical(expected) == canonical(header), f"{wave} header mismatch")
    return header, rows


def recover(header, rows, raw, seal):
    expected = dict(freeze=digest(header), events=sha(raw), count=len(rows))
    require(canonical(seal) == canonical(expected), "bad event seal")
    events = [load(line) for line in raw.splitlines()]
    require(len(events) == 2 * len(rows) and raw == lines(events), "incomplete or noncanonical journal")
    previous, last = digest(header), timestamp(header["frozen_utc"])
    replies = []
    for row, a, b in zip(rows, events[::2], events[1::2], strict=True):
        info = {k: row[k] for k in ("trial_id", "position", "options", "prompt_sha256", "request_sha256")}
        info.update(attempt_id=row["trial_id"] + "-1", previous=previous, resent=False,
                    requested=header["model"], manifest=header["manifest"], ollama=header["ollama"],
                    started_utc=a["started_utc"])
        require(canonical(a) == canonical(dict(info, status="started")), "invalid request chain")
        require(canonical(info) == canonical({k: b[k] for k in info}) and b["status"] == "received"
                and b["reported"] == header["model"], "wrong reply envelope")
        require(b["finish"] in {"stop", "length"} and sha(b["response"].encode()) == b["response_sha256"],
                "bad response digest or finish")
        x, y = b["input_tokens"], b["output_tokens"]
        require(type(x) is type(y) is int and 0 < x < 4096 and 0 <= y <= row["options"]["num_predict"]
                and b["seconds"] >= 0, "invalid usage")
        require(last <= timestamp(a["started_utc"]) <= timestamp(b["finished_utc"]), "journal order")
        previous, last = digest(b), timestamp(b["finished_utc"])
        replies.append(b)
    return replies


def recordings():
    grouped, identities = {}, set()
    for key in PROFILES:
        header, rows = frozen(key)
        identities.add(digest(header["sources"]))
        folder = MIGRATIONS / "rosters" / header["wave"]
        replies = recover(header, rows, gzip.decompress((folder / "events.jsonl.gz").read_bytes()),
                          load((folder / "seal.json").read_bytes()))
        grouped[key] = list(zip(rows, replies, strict=True))
    require(len(identities) == 1, "different source freezes")
    last = None
    for block, key in SCHEDULE:
        for _, reply in grouped[key][block * 96:(block + 1) * 96]:
            start = timestamp(reply["started_utc"])
            require((start < timestamp(START) if last is None else last <= start)
                    and start < timestamp(STOP), "interleaving or deadline")
            last = timestamp(reply["finished_utc"])
    return grouped, identities.pop()


if __name__ == "__main__":
    for key in PROFILES:
        header, rows = frozen(key)
        print(key, len(rows), header["plan_sha256"])
