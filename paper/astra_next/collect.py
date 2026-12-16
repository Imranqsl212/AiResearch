"""Opt-in sequential dispatch for precommitted local runs. No remote model endpoints."""
import argparse
import gzip
import http.client
import json
from pathlib import Path
import platform
import time
from .record import (RUNS, append, check, check_pair, create, digest, dump, finished,
                     frozen, obj_hash, recover, started, utc, wire)


def local(route, body=None, port=11686):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=150)
    try:
        payload = dump(body).encode() if body is not None else None
        conn.request("POST" if body is not None else "GET", "/api/" + route, payload,
                     {"Content-Type": "application/json"})
        reply = conn.getresponse()
        check(reply.status == 200, f"service returned {reply.status}")
        data = json.loads(reply.read())
        check("error" not in data, "service error")
        return data
    finally:
        conn.close()


def identity(h):
    check(local("version")["version"] == h["ollama"], "service version changed")
    available = [(m["name"], m["digest"]) for m in local("tags")["models"]]
    check((h["model"], h["manifest"]) in available, "missing or different local model")


def send(h, row, start):
    before = time.monotonic()
    res = local("chat", wire(row, h["model"]))
    response = res["message"]["content"]
    check(res["done"] and res["message"]["role"] == "assistant", "incomplete response")
    return dict(start, status="received", response=response, response_sha256=digest(response),
                reported=res["model"], finished_utc=utc(), seconds=round(time.monotonic() - before, 6),
                python=platform.python_version(), input_tokens=res["prompt_eval_count"],
                output_tokens=res.get("eval_count", 0), finish=res["done_reason"],
                load_ns=res.get("load_duration"), prefill_ns=res.get("prompt_eval_duration"),
                decode_ns=res.get("eval_duration"))


def run(path, max_new=None, stop_utc=None):
    h, items = frozen(path)
    archive = path / "events.jsonl.gz"
    live = path / "events.jsonl"
    if archive.exists() or (path / "seal.json").exists():
        finished(path)
        print(path.name, "already closed", flush=True)
        return
    previous = recover(h, items, live.read_bytes() if live.exists() else b"")
    identity(h)
    link = obj_hash(previous[-1] if previous else h)
    earliest = previous[-1]["finished_utc"] if previous else h["frozen_utc"]
    for i in range(len(previous), len(items)):
        if (max_new is not None and i - len(previous) >= max_new) or (stop_utc and utc() >= stop_utc):
            print("paused at", i, flush=True)
            return
        if i % 50 == 0:
            identity(h)
        row = items[i]
        start = started(h, row, link)
        append(live, start)
        try:
            end = send(h, row, start)
        except Exception as err:
            append(live, dict(start, status="uncertain", reason=type(err).__name__, finished_utc=utc()))
            raise
        append(live, end)
        check_pair(h, row, start, end, link, earliest)
        link, earliest = obj_hash(end), end["finished_utc"]
        if i < 2 or (i + 1) % 20 == 0:
            print(path.name, i+1, "/", len(items), utc(), flush=True)
    identity(h)
    data = live.read_bytes()
    recover(h, items, data, True)
    create(archive, gzip.compress(data, mtime=0))
    create(path / "seal.json", dump(dict(freeze=obj_hash(h), events=digest(data), count=h["count"]))+"\n")
    finished(path)
    check(live.read_bytes() == gzip.decompress(archive.read_bytes()), "archive failed round trip")
    live.unlink()  # Temporary uncompressed copy only, after bytewise equality.
    print(path.name, "sealed", len(items), digest(data), utc(), flush=True)


def dispatch(wave, max_new=None, stop_utc=None):
    import fcntl
    path = (RUNS / wave).resolve()
    check(path.parent == RUNS and path.is_dir(), "wave directory")
    with (Path(__file__).parent / "collect.py").open() as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        run(path, max_new, stop_utc)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--local-wave", required=True)
    p.add_argument("--max-new", type=int)
    p.add_argument("--stop-utc")
    args = p.parse_args()
    dispatch(args.local_wave, args.max_new, args.stop_utc)
