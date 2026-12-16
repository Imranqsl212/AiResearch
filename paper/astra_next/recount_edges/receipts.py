"""Read pinned plans and complete sealed waves. No live-log path is accepted."""
import gzip
import math
import re

from ..recount_transfer.recount import ROOT, SEED, digest, encode, fingerprint, instant, read, require


# Byte digests of the seven original freeze.json files, including each plan hash.
PINS = {
    "cal_q": "69e95e35ceb3e0819e77c07d2d1301406e2373dc7d960ff058cc23cd2d5536d9",
    "cal_g": "4df1c8ffa4b79fc1bb4f8c50576469fecd06d4fc7fc17bb535cdf97568c8232f",
    "screen_q": "6fff43ea79926c79f9bcc33fecad92408b60804e74a1f330d5cc2d8ef533132d",
    "screen_g": "02e8d18a1c89a4f3502ae8c1303d6a8fe592aef2895547e8fcad5e9260be8aa5",
    "screen_t": "f22102c5bc9ae07e5b2bd5b50113b2a0da137b83e782944b2be32ad32cf7ee71",
    "modules_t": "750e01270ecbc62e622d77aac6fbfe4c1eafde5232645526f3785e4d363ae22a",
    "modules_g": "ef9d0100fe0c949122ea33a89759bc720b3b4720fcc06a4166d1b097b69aaf28",
}


def load_plan(wave):
    directory = ROOT / "runs" / wave
    header = (directory / "freeze.json").read_bytes()
    require(digest(header) == PINS[wave], f"{wave} freeze changed")
    h = read(header)
    raw = gzip.decompress((directory / "plan.jsonl.gz").read_bytes())
    require(h["wave"] == wave and h["seed"] == SEED and
            digest(raw) == h["plan_sha256"], f"{wave} plan digest")
    rows = [read(line) for line in raw.splitlines()]
    require(len({r["prompt"] for r in rows}) == len({r["trial_id"] for r in rows})
            == len(rows) == h["count"], f"{wave} assignment uniqueness")
    require(sum(r["options"]["num_predict"] for r in rows) == h["maximum_output_tokens"],
            f"{wave} token budget")
    for pos, row in enumerate(rows, 1):
        body = dict(model=h["model"], options=row["options"], stream=False, keep_alive="3m",
                    messages=[dict(role="user", content=row["prompt"])])
        if row["schema"] is not None:
            body["format"] = row["schema"]
        require(row["position"] == pos and row["trial_id"] == fingerprint([wave, row["meta"]])[:24]
                and row["prompt_sha256"] == digest(row["prompt"].encode())
                and row["request_sha256"] == fingerprint(body), f"{wave} request {pos}")
    return h, rows


def sealed(directory, h, rows):
    seal = read((directory / "seal.json").read_bytes())
    raw = gzip.decompress((directory / "events.jsonl.gz").read_bytes())
    link = fingerprint(h)
    require(encode(seal) == encode(dict(freeze=link, events=digest(raw), count=h["count"])),
            "seal mismatch")
    lines = raw.splitlines(keepends=True)
    require(len(lines) == 2 * len(rows) == 2 * h["count"], "partial event pairs")
    earliest = instant(h["frozen_utc"])
    ends = []
    for row, a, b in zip(rows, lines[::2], lines[1::2], strict=True):
        start, end = read(a), read(b)
        shared = {k: row[k] for k in ("position", "trial_id", "prompt_sha256", "request_sha256", "options")}
        shared.update(attempt_id=row["trial_id"] + "-1", previous=link, resent=False,
                      requested=h["model"], ollama=h["ollama"], manifest=h["manifest"],
                      started_utc=start["started_utc"])
        label = f"{h['wave']} position {row['position']}"
        require(a == encode(dict(shared, status="started")) + b"\n" and b == encode(end) + b"\n"
                and encode({k: end[k] for k in shared}) == encode(shared)
                and end["status"] == "received" and end["reported"] == h["model"], f"{label} chain")
        require(end["finish"] in ("stop", "length") and isinstance(end["response"], str) and
                digest(end["response"].encode()) == end["response_sha256"], f"{label} response")
        require(type(end["input_tokens"]) is type(end["output_tokens"]) is int and
                0 < end["input_tokens"] < row["options"]["num_ctx"] and
                0 <= end["output_tokens"] <= row["options"]["num_predict"] and
                type(end["seconds"]) in (int, float) and math.isfinite(end["seconds"]) and
                end["seconds"] >= 0, f"{label} budget")
        finish = instant(end["finished_utc"])
        require(earliest <= instant(start["started_utc"]) <= finish, f"{label} UTC order")
        earliest, link = finish, fingerprint(end)
        ends.append(end)
    return seal, ends


def decode(end, transport, labels=("A", "B")):
    """Return exactly the delivered string or None. Keep interior file whitespace."""
    if end["finish"] != "stop":
        return None
    text = end["response"].strip()
    if transport == "fence":
        if text == "KEEP":
            return text
        match = re.fullmatch(r"```(?:python)?[ \t]*\r?\n(.+?)\r?\n```", text, re.S)
        if match and match[1].strip() and "```" not in match[1]:
            return match[1] + "\n"
        return None
    field = "file" if transport == "json" else "answer"
    try:
        obj = read(text)
        if type(obj) is not dict or set(obj) != {field} or type(obj[field]) is not str:
            return None
        value = obj[field]
        if field == "answer":
            return value if value in labels else None
        if value.strip() and len(value.encode()) <= 8192 and "```" not in value:
            return value
    except (ValueError, RecursionError):
        pass
    return None
