"""Recover the frozen prompts and literal destinations without importing a model client."""
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
import gzip
import json
from pathlib import Path

from paper.astra_next.binding import plan, switch
from paper.astra_next.binding.recover_value import recover as read_proposal
from paper.astra_next.record import (check, digest, finished, lines, obj_hash,
                                    recover, started)

HERE = Path(__file__).resolve().parent
EDITION = HERE.parent
SOURCE = EDITION.parent / "astra_next"
FOLDER = SOURCE / "binding" / "runs"
SIDS = ("old", "new")
NONRELEASE = ("dev_c", "dev_g", "dev_m", "dev_t", "pickdev_m", "pickdev_t")
COMPLETE = ("release_t", "pickrelease_t", "release_m", "pickrelease_m")
PARTIAL = "release_c"
EMPTY = "release_g"
PROFILES = {"t": "Qwen3", "m": "Ministral", "c": "Coder", "g": "Granite"}
PREVIOUS = frozenset({"click", "jinja2", "pydantic", "rich"})
INVALID = -1


def read(rel):
    return json.loads((SOURCE / rel).read_bytes())


def read_frame():
    all_cases = read("release_expansion/cases.json")
    check(len(all_cases) == 61 and [c["id"] for c in all_cases] ==
          [f"R{i:03}" for i in range(1, 62)], "release ids")
    projects = [row["project"] for row in all_cases]
    check(len(set(projects)) == 61 and projects == sorted(projects), "distribution order")
    owners = read("release_expansion/owner_groups.json")
    context = read("release_expansion/context.json")
    frame = {}
    for c in all_cases[:60]:
        key = c["id"]
        info = owners[key]
        namespaces = {s.rsplit("/", 1)[0] for s in (info["new"] or info["old"])}
        check(namespaces == {info["owner"]} and info["project"] == c["project"], "namespace")
        old, new = (context[key][s] for s in SIDS)
        frame[key] = dict(c, owner=info["owner"], matched_tree=old["masked"] == new["masked"],
                          read_both=bool(old["reads"] and new["reads"]),
                          overlap=c["project"] in PREVIOUS)
    sizes = Counter(c["owner"] for c in frame.values())
    for c in frame.values():
        c["unique_owner"] = sizes[c["owner"]] == 1
        c["combined"] = c["unique_owner"] and c["same_shape"] and not c["overlap"]
    check(len(sizes) == 54 and len(frame) == 60, "scope")
    return frame


def prefixed(folder, header, roster):
    raw = gzip.decompress((folder / "prefix.jsonl.gz").read_bytes())
    closed = read("binding/closure.json")["release_c"]
    check(obj_hash(header) == closed["freeze"] and digest(raw) == closed["events"], "partial seal")
    items = raw.splitlines(keepends=True)
    check(len(items) == 541 and not (folder / "seal.json").exists(), "wrong prefix boundary")
    last = json.loads(items.pop())
    received = recover(header, roster, b"".join(items))
    check(last == started(header, roster[len(received)], obj_hash(received[-1]), last["started_utc"])
          and last["trial_id"] == closed["unresolved"] and lines([last]) == raw[-len(lines([last])):],
          "unresolved start")
    check(datetime.fromisoformat(last["started_utc"]) >= datetime.fromisoformat(received[-1]["finished_utc"]),
          "start predates earlier receipt")
    return list(zip(roster[:len(received)], received, strict=True))


@dataclass(frozen=True)
class Answer:
    raw: str
    value: int
    recovered: int
    end: str
    tokens: int
    trial: str
    position: int


@dataclass
class Block:
    code: str
    case: str
    start: int
    shown: int
    cards: dict
    answers: dict

    def target(self, arm):
        return {"keep": self.start, "change": 1-self.start,
                "high": self.shown, "low": 1-self.shown}[arm]


def interpret(row, end, case):
    meta = row["meta"]
    options = [plan.scalar(case[s]["default"]) for s in SIDS]
    check(None not in options and options[0] != options[1], "unusable menu")
    raw = end["response"]
    chosen = switch.apply(meta, raw) if row["schema"] else raw
    key = plan.scalar(chosen)
    side = options.index(key) if key in options else INVALID
    recovered = side if row["schema"] or side != INVALID else read_proposal(
        raw, meta["values"], meta["flip"], case["function"], case["parameter"])
    return Answer(raw, side, recovered, end["finish"], end["input_tokens"], row["trial_id"], row["position"])


def development(pairs, reference):
    """Keep the synthetic fixtures separate even when the same menus recur."""
    cases = {c["id"]: c for c in plan.development()}
    answers, collisions = {}, {}
    totals = Counter(keep=0, change=0, both=0, both_labels=0, unmatched=0)
    for row, reply in pairs:
        m = row["meta"]
        case, flip, arm = m["case"], m["flip"], m["arm"]
        answer = interpret(row, reply, cases[case])
        totals["unmatched"] += answer.value == INVALID
        if arm in ("keep", "change"):
            k = case, flip, arm
            check(k not in answers, "duplicate development order")
            answers[k] = answer.value == (m["start"] ^ int(arm == "change"))
            totals[arm] += answers[k]
            collisions[k] = answer.raw
    for case in cases:
        both = [answers[case, f, "change"] and answers[case, f, "keep"] for f in (0, 1)]
        totals["both"] += sum(both)
        totals["both_labels"] += all(both)
        totals["collision"] += sum(collisions[case, f, "change"] == collisions[case, f, "keep"]
                                   for f in (0, 1))
    check(all(v == reference[k] for k, v in totals.items()), "fixture totals")
    return dict(totals)


def load():
    """Read completed trials only. Preserve an unresolved start and an unstarted roster."""
    frame = read_frame()
    check({p.name for p in FOLDER.iterdir() if p.is_dir() and not p.name.startswith(".")} ==
          set(NONRELEASE + COMPLETE + (PARTIAL, EMPTY)), "roster inventory")
    inventory, models, waves = {}, {}, {}
    prior = read("binding/results.json")
    base_order = None
    for wave in NONRELEASE + COMPLETE + (PARTIAL, EMPTY):
        folder = FOLDER / wave
        header, roster = switch.validate(folder)
        fingerprint = (header["manifest"], header["model"], header["ollama"])
        check(models.setdefault(wave[-1], fingerprint) == fingerprint, "model changed")
        dev = wave in NONRELEASE
        check(header["count"] == len(roster) == (40 if dev else 600), "wrong size")
        settings = dict(num_ctx=2048, num_predict=24, seed=20261215, temperature=0)
        check(all(row["options"] == settings for row in roster), "different sampling options")
        if wave == PARTIAL:
            pairs = prefixed(folder, header, roster)
        elif wave == EMPTY:
            check(not any((folder / n).exists() for n in
                          ("seal.json","events.jsonl.gz","events.jsonl","prefix.jsonl.gz")), "unplanned data")
            pairs = []
        else:
            h, pairs = finished(folder)
            check(h == header and [r for r,_ in pairs] == roster, "header and receipt disagreement")
        check(len(pairs) == (270 if wave == PARTIAL else 0 if wave == EMPTY else header["count"]),
              "coverage")
        elapsed = [e for _, e in pairs]
        unresolved = int(wave == PARTIAL)
        inventory[wave] = dict(planned=len(roster), responses=len(pairs), unresolved=unresolved,
            unstarted=len(roster)-len(pairs)-unresolved, profile=header["model"],
            manifest=header["manifest"], frozen=header["frozen_utc"], runtime=header["ollama"],
            options=settings,
            first=elapsed[0]["started_utc"] if elapsed else None,
            last=elapsed[-1]["finished_utc"] if elapsed else None,
            length=sum(e["finish"] == "length" for e in elapsed),
            input_tokens=sum(e["input_tokens"] for e in elapsed),
            output_tokens=sum(e["output_tokens"] for e in elapsed))
        if wave in prior:
            previous = prior[wave]["usage"]
            check(all(inventory[wave][k] == previous[k] for k in
                      ("responses", "input_tokens", "output_tokens")) and
                  inventory[wave]["length"] == previous["truncated"], "usage ledger")
        if dev:
            inventory[wave]["fixtures"] = development(pairs, prior[wave]["counts"])
            continue
        # Allow just the reply instruction and schema to vary by interface.
        order = [(r["meta"], *r["prompt"].rsplit("\n", 2)[::2], r["options"]) for r in roster]
        if base_order is None:
            base_order = order
        check(order == base_order, "different roster assignment")
        if wave == EMPTY:
            continue
        blocks = {}
        for r,e in pairs:
            m = r["meta"]
            uid = m["case"]
            case = frame[uid]
            check(m["project"] == case["project"], "project id")
            if uid not in blocks:
                blocks[uid] = Block(wave, uid, m["start"], m["shown"], {}, {})
            b = blocks[uid]
            check((b.start,b.shown) == (m["start"],m["shown"]), "different installation or display")
            key = m["flip"],m["arm"]
            check(key not in b.answers, "duplicate answer")
            b.answers[key] = interpret(r,e,case)
            trace = r["prompt"].split("Cards: ")[-1][:10]
            check(trace == b.cards.setdefault(m["arm"],trace), "relabeling changed evidence")
        check(all(set(b.answers) == {(f,a) for f in (0,1) for a in plan.ARMS}
                  for b in blocks.values()), "incomplete block")
        if wave in COMPLETE:
            check(blocks.keys() == frame.keys(), "incomplete release panel")
            check(set(Counter((b.start,b.shown) for b in blocks.values()).values()) == {15},
                  "incorrect allocation")
        waves[wave] = blocks
    releases = [v for k,v in inventory.items() if k not in NONRELEASE]
    check(max(v["frozen"] for v in releases) < min(v["first"] for v in releases if v["first"]),
          "release collection before freeze")
    check(sum(v["responses"] for k,v in inventory.items() if k in NONRELEASE) == 240,
          "development count")
    check(max(inventory[k]["last"] for k in NONRELEASE) <
          min(v["first"] for v in releases if v["first"]), "release calls predate development")
    totals = {k:sum(v[k] for v in releases) for k in ("planned","responses","unresolved","unstarted")}
    check((totals["planned"],totals["responses"],totals["unresolved"],totals["unstarted"]) ==
          (3600,2670,1,929), "release ledger")
    return frame, inventory, waves


if __name__ == "__main__":
    cases, records, panels = load()
    print(len(cases), "distributions,", len(records), "rosters,", sum(len(v) for v in panels.values()),
          "complete release blocks")
