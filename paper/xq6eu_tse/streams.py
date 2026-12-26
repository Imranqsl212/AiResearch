"""Offline, independent reconstruction of study payloads, wire hashes and response chains."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
import gzip
import re
from itertools import zip_longest

from design import Task, schedule, text_hash
from records import DEADLINE, REGISTERED, SRC, decode, instant, pin, require, sha, wire

ENGINE = dict(version="0.35.0", size=1427765407,
              sha256="1c114a6b220c5efca2ef2b1e5f01d1e535e26f6cd6d1678c8489325d2835e525")
BINARY = "0b0650a962dda61ec0598141ea11e3b688d225e926c9c00bc2c299d0ed34c4f8"
ADAPTER = "rnj-full-attention-v1"
MODELS = {"gemma": "gemma4:e4b", "rnj": "rnj-1:8b", "olmo": "olmo-3:7b-instruct", "think": "olmo-3:7b-think"}
TRIO = ("gemma", "rnj", "olmo")
MODES = {"main": TRIO, "table": TRIO, "repeat": TRIO, "value": TRIO, "reason": ("think",)}
STARTUP = {"c22h3", "c22m1"}
VALID = "valid"
INVALID = "invalid"
UNKNOWN = {"unlaunched", "interrupted", "unknown"}


@dataclass(frozen=True, slots=True)
class Decision:
    job: str
    index: int
    task: Task
    prompt: str
    request: str = ""
    launched: str = ""
    ended: str = ""
    state: str = "unlaunched"
    raw: str | None = None
    choice: int | None = None
    finish: str = ""
    tokens: int = 0
    prompt_tokens: int = 0

    @property
    def letter(self):
        if self.choice is None:
            return "X" if self.state == INVALID else "?"
        return "AB"[self.choice ^ self.task.flip]


def body(p, mode, text):
    opts = dict(num_ctx=4096, num_predict=768 if mode == "reason" else 24, num_gpu=99,
                num_thread=1, num_batch=128, temperature=0, seed=20261222)
    spec = {"type": "boolean"} if mode == "value" else {"type": "string", "enum": ["A", "B"]}
    msg = dict(model=p["reported"], messages=[dict(role="user", content=text)], stream=False,
               format=spec, keep_alive="1m", options=opts)
    if p["thinking"]:
        msg.update(think=mode == "reason")
    return msg


def configure(src, record, items):
    mode = record["mode"]
    models = {r["tag"]: r for r in src.obj(SRC + "models.json")}
    order = MODELS if mode == "equipment" else MODES[mode]
    lanes = [k for k in order if k in record["offsets"]]
    require(lanes and lanes == record["profiles"] and record["offsets"] == dict.fromkeys(lanes, 0),
            "lane membership or nonzero restart")
    require(len(items) == record["count"] and set(models) == set(MODELS.values()), "model roster")
    obj = dict(mode=mode, engine=ENGINE, binary=BINARY, offsets=record["offsets"], seconds=record["cap"]-220,
               stop=int(instant(DEADLINE).timestamp())-240, inputs=[s for t, s in items],
               assets=[dict(models[MODELS[k]], key=k) for k in lanes])
    if "loader" in record:
        require(lanes == ["rnj"] and record["loader"] == ADAPTER, "unexpected loader")
        obj["loader"] = ADAPTER
    pin(wire(obj), record["study"], record["slug"])
    return obj


def environment(asset, p, devices, loader):
    name = asset["key"]
    require(p["model"] == p["reported"] == asset["tag"] and p["manifest"] == asset["manifest"]
            and p["layers"] == [item["digest"] for item in asset["parts"]], "model identity")
    require(p["engine"] == BINARY and p["version"] == ENGINE["version"] and p["quant"] == "Q4_K_M"
            and devices[str(p["device"])]["name"] == "Tesla T4", "engine or device")
    require(p["thinking"] == ("thinking" in p["capabilities"]) == (name in ("gemma", "think")),
            "reasoning capability")
    require(re.fullmatch("[a-f0-9]{64}", p["tokenizer_info"]), "tokenizer")
    # For the two Olmo tags there is no standalone template in the manifest.
    # Verify the reported string's digest only. Token rendering was not logged.
    layer = asset["layers"].get("template")
    expected = layer["digest"][7:] if layer else text_hash("{{ .Prompt }}")
    require(p["template"] == expected, "template " + name)
    if name == "rnj":
        info = p["loader"]
        require(loader == info["loader"] == ADAPTER and info["layers"] == 32
                and info["mask"] == [0]*32 and info["advertised_window"] == 32768
                and info["option"] == "gemma3.attention.sliding_window=int:0"
                and "sha256:" + info["blob"] == asset["layers"]["model"]["digest"], "Rnj adaptation")
    else:
        require(loader is None and "loader" not in p, "additional loader")


def parse(raw, task, options, boolean=False):
    """Only called for a recorded terminal result. A nonreply is handled upstream."""
    require(isinstance(raw, str), "missing reply field")
    try:
        answer = decode(raw)
    except (ValueError, RecursionError):
        return None
    if boolean:
        require(all(type(x) is bool for x in options) and len(set(options)) == 2, "Boolean arm")
        return options.index(answer) if type(answer) is bool else None
    if isinstance(answer, str) and answer.strip() in {"A", "B"}:
        return int(answer.strip() == "B") ^ task.flip
    return None


def unique_insert(bank, item):
    require(item.task not in bank, "duplicate UID " + item.task.uid())
    bank[item.task] = item


def read_lane(job, panel, items, journal, meta, lane, start, stop):
    pin(journal, lane["digest"], job + " compressed journal")
    content = gzip.decompress(journal)
    require((not content or content.endswith(b"\n")) and content.count(b"\n") <= 2*len(items),
            "truncated or oversized record")
    lines = iter(content.splitlines())
    head = sha(wire(meta))
    profile, mode = meta["profile"], meta["mode"]
    launches = terminals = received = 0
    records = {}
    previous = start
    for i, (task, text) in enumerate(items, start=1):
        params = dict(job=job, index=i, task=task, prompt=text_hash(text))
        entry = next(lines, None)
        if entry is None:
            unique_insert(records, Decision(**params))
            continue
        mark = decode(entry)
        req = body(profile, mode, text)
        require(set(mark) == {"utc", "i", "request", "previous"} and mark["i"] == i
                and mark["previous"] == head and wire(mark) == entry, "launch chain")
        pin(wire(req), mark["request"], job + " " + task.uid())
        launched = instant(mark["utc"])
        require(previous <= launched <= stop and launched.timestamp() < instant(DEADLINE).timestamp()-240,
                "launch clock")
        params.update(request=mark["request"], launched=mark["utc"])
        launches += 1
        line = next(lines, None)
        if line is None:
            unique_insert(records, Decision(**params, state="unknown"))
            continue
        end = decode(line)
        require(set(end) == {"utc", "start", "result", "error"} and end["start"] == sha(entry)
                and wire(end) == line, "terminal chain")
        head = sha(line)
        previous = instant(end["utc"])
        require(launched <= previous <= stop, "out of order")
        terminals += 1
        params.update(ended=end["utc"])
        answer = end["result"]
        if answer is None:
            require(end["error"], "silent terminal")
            unique_insert(records, Decision(**params, state="interrupted"))
            continue
        limit = req["options"]["num_predict"]
        require(end["error"] is None and answer["model"] == profile["reported"] and answer["vram_mib"] > 0
                and 0 < answer["prompt_n"] < 4096-limit and 0 <= answer["generated_n"] <= limit
                and answer["finish"] in ("length", "stop"), "invalid response envelope")
        received += 1
        choice = parse(answer["reply"], task, panel[task.pid].spec["options"], mode == "value")
        unique_insert(records, Decision(**params, raw=answer["reply"], choice=choice, finish=answer["finish"],
                                        state=INVALID if choice is None else VALID,
                                        tokens=answer["generated_n"], prompt_tokens=answer["prompt_n"]))
    require(next(lines, None) is None and (launches, terminals, received, 0) ==
            (lane["starts"], lane["ends"], lane["received"], lane["offset"]), "coverage mismatch")
    return records


def read_all(src, panel):
    bank, fingerprints, clocks = {}, {}, []
    designs = {mode: schedule(panel, mode) for mode in (*MODES, "equipment")}
    bundles = defaultdict(list)
    jobs = src.obj("Inputs/jobs.json")
    require(set(jobs) == {p.split("/")[2] for p in src.digests if p.startswith("Inputs/Runs/")}
            and len(jobs) == len(set(jobs)), "job inventory")
    for job in jobs:
        here = f"Inputs/Runs/{job}/"
        out = here + "result/panel/"
        local = src.obj(here + "local.json")
        mode = local["mode"]
        items = designs[mode]
        config = configure(src, local, items)
        if "bundle" in local:
            bundles[local["bundle"]].append(config)
        machine = src.obj(out + "machine.json")
        result = src.obj(out + "outcome.json")
        receipt = src.obj(here + "submitted.json")
        privacy = src.obj(here + "privacy.json")
        require(receipt["data"] == dict(study=local.get("bundle", local["study"]), version=1)
                and privacy["is_private"] and privacy["enable_gpu"] and not privacy["enable_tpu"],
                "job metadata")
        begin, end = instant(machine["started"]), instant(result["finished"])
        require(instant(REGISTERED) <= instant(local["created"]) <= instant(receipt["utc"])
                <= begin <= end < instant(DEADLINE), "job timing")
        if mode != "equipment":
            require(max(instant(c.ended) for c in panel.values()) <= instant(local["created"]),
                    "data collected before validation")
        require(machine["system"] == "Linux" and machine["architecture"] == "x86_64"
                and machine["study"] == local["study"] == result["study"], "machine identity")
        errors = {"rnj": "RuntimeError"} if job in STARTUP else {}
        require(result["errors"] == errors and set(result["lanes"]) == set(local["profiles"]) - set(errors),
                "unexpected startup history")
        require({k for k in src.digests if k.startswith(out)} == {out + f for f in
                ["machine.json", "outcome.json", *(n + ext for n in result["lanes"]
                                                    for ext in (".json", ".jsonl.gz"))]}, "unlisted lane")
        finished = not errors
        for asset in config["assets"]:
            name = asset["key"]
            timing = dict(job=job, mode=mode, profile=name, submitted=receipt["utc"], worker=machine["python"],
                          started=machine["started"], ended=result["finished"])
            if name in errors:
                clocks.append(dict(**timing, status=errors[name], launches=0, received=0))
                continue
            meta = src.obj(out + name + ".json")
            p = meta["profile"]
            require(meta["mode"] == mode and meta["offset"] == 0 and meta["study"] == local["study"]
                    and meta["preflight"]["model"] == p["reported"] and meta["preflight"]["vram_mib"] > 0,
                    "preflight")
            environment(asset, p, machine["devices"], local.get("loader"))
            fingerprint = {k: v for k, v in p.items() if k != "device"}
            require(fingerprints.setdefault(name, fingerprint) == fingerprint, "profile drift " + name)
            summary = result["lanes"][name]
            decisions = read_lane(job, panel, items, src.raw(out + name + ".jsonl.gz"), meta, summary, begin, end)
            complete = summary["received"] == len(items)
            finished = finished and complete
            clocks.append(dict(**timing, status="ok" if complete else "incomplete",
                               launches=summary["starts"], received=summary["received"]))
            if mode != "equipment":
                require((mode, name) not in bank, "second launch for the same schedule")
                bank[mode, name] = decisions
        require(finished == result["complete"], job + " completeness flag")
    for h, group in bundles.items():
        require([q["mode"] for q in group] == ["table", "repeat", "value"], "variant order")
        envelope = dict(variants=group)
        if "loader" in group[0]:
            envelope["loader"] = ADAPTER
        pin(wire(envelope), h, "suite")
    require(set(bank) == {(mode, key) for mode, profiles in MODES.items() for key in profiles},
            "missing profile")
    return bank, fingerprints, clocks


def coverage(bank):
    for (mode, key), decisions in sorted(bank.items()):
        rows = list(decisions.values())
        counts = Counter(d.state for d in rows)
        yield dict(mode=mode, profile=key, planned=len(rows), launched=sum(bool(d.launched) for d in rows),
                   terminal=sum(bool(d.ended) for d in rows), completed=counts[VALID]+counts[INVALID],
                   valid=counts[VALID], invalid=counts[INVALID], interrupted=counts["interrupted"],
                   unknown=counts["unknown"], unlaunched=counts["unlaunched"],
                   first=min((d.launched for d in rows if d.launched), default=""),
                   last=max((d.ended for d in rows if d.ended), default=""),
                   max_prompt=max(d.prompt_tokens for d in rows), max_generated=max(d.tokens for d in rows))


def compare_ledgers(src, bank):
    """Cross-check saved outputs only after fully reconstructing the raw records."""
    for mode, keys in MODES.items():
        actual = (d for k in keys for d in bank[mode, k].values())
        published = src.csv("Statistics/Prospective/" + mode + "_ledger.csv")
        for d, row in zip_longest(actual, published):
            require(d and row, "row count " + mode)
            expected = dict(sequence=d.index, **d.task._asdict(), prompt_sha256=d.prompt, state=d.state,
                            letter=d.letter, physical="" if d.choice is None else d.choice, launch=d.launched,
                            request=d.request, terminal=d.ended, finish=d.finish)
            profile = row.pop("profile")
            require(profile in keys and bank[mode, profile][d.task] is d and
                    row == {k: str(v) for k, v in expected.items()}, f"{mode} ledger {d.task.uid()}")
