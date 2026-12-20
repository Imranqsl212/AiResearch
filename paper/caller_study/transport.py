"""Private, local, serial Ollama transport. Explicit opt-in, no pulls or external endpoints."""
from __future__ import annotations

import contextlib
from collections import deque
import hashlib
import http.client
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import threading
import time

from .guard import Mac, check, critical, hold, short_critical, short_hold, single_capacity, stamp

FAMILIES = {"s":"smollm2:360m-instruct-q4_K_M", "g":"granite4:350m", "q":"qwen2.5-coder:1.5b"}
ENGINE_SHA = "cf9b082d34870a20864046d34e9e0c88418eaf3d97e0fe7c0460ca04ceec4edd"
MANIFESTS = {
    "s":"4ca41655e80ee494d564982eb1480e01af4ca817575c149b54f4c2aa0d225cc8",
    "g":"5eee845b49c4b72ef9e385463a1e2ea9f6f937e08b019f3bbecec12bc1927221",
    "q":"d7372fd828518a4d38b1eb196c673c31a85f2ed302b3d1e406c4c2d1b64a0668",
}
WEIGHTS = {
    "s":"9ab1ce2cb2faca2f83ec775648ae5bb5493184469d1efd3efdd8191ff78b4d8e",
    "g":"431e956cac90a7e4d36a9b37bb086c413491c598bb51f90ada8e0c75d0219645",
    "q":"29d8c98fa6b098e200069bfb88b9508dc3e85586d20cba59f8dda9a808165104"
}
ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ROOT / ".research-state" / "caller-lab"
OLLAMA = Path("/opt/homebrew/bin/ollama").resolve()

# Retain the ordinary checks and reserve extra memory before a cold load.
# Values are (free plus inactive pages in MiB, memory_pressure -Q percentage).
COLD_FLOOR = {"s":(1850,48),"g":(2300,55),"q":(2550,60)}


def room(samples,family,after):
    mib,pct = COLD_FLOOR[family]
    return len(samples)==3 and all(t>after and not flags and s["free_inactive_mib"]>=mib
                                  and s["available_pct"]>=pct and s["pressure"]==1 and
                                  s["out_mib_s"]==0 for t,flags,s in samples)


def encode(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",",":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_hash(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src,"sha256").hexdigest()


def append(path, row, durable=False):
    with path.open("ab", buffering=0) as out:
        raw = encode(row)+b"\n"
        check(out.write(raw)==len(raw),"short write")
        if durable:
            os.fsync(out.fileno())


def identify(base, family):
    model = FAMILIES[family]
    name, tag = model.split(":")
    manifest = base / "manifests" / "registry.ollama.ai" / "library" / name / tag
    check(file_hash(manifest)==MANIFESTS[family], "wrong manifest")
    spec = json.loads(manifest.read_bytes())
    hashes = {}
    for entry in [spec["config"], *spec["layers"]]:
        kind = entry["mediaType"].rsplit(".",1)[-1]
        blob = base / "blobs" / entry["digest"].replace(":", "-")
        actual = file_hash(blob)
        check("sha256:"+actual==entry["digest"] and blob.stat().st_size==entry["size"], "blob digest")
        hashes[kind] = actual
    check(hashes["model"]==WEIGHTS[family], "wrong GGUF")
    return {"model":model, "manifest":file_hash(manifest), "layers":hashes}


class Guarded:
    """Background sampler. Defer between calls. Abort a call on critical state."""
    def __init__(self, store, label, until, *, interval=3):
        self.store = store
        self.store.mkdir(parents=True, exist_ok=True)
        self.health = store/(label+"-health.jsonl")
        self.until = until
        self.short = os.environ.get("ASTRA_SHORT_SERIES")=="1"
        self.singles = os.environ.get("ASTRA_SINGLE_CALLS")=="1"
        check(not self.singles or (self.short and label.startswith(("isolated-","source-"))),
              "single-call mode only for offline Python workers")
        self.one = False
        self.admission = None
        self.interval = min(1.25,interval) if self.short else interval
        self.active = None
        self.quit = threading.Event()
        self.halt = threading.Event()
        self.go = threading.Event()
        self.problem = ""
        self.latest = None
        self.checked_at = -1
        self.recent = deque(maxlen=3)
        self._watch = threading.Thread(target=self._poll, daemon=True)
        self.sampler = Mac()

    def _poll(self):
        previous = None
        consecutive = 0
        spare = 0
        try:
            while not self.quit.wait(self.interval):
                server = self.active
                group = server.pid if server and server.poll() is None else None
                sample = self.sampler.sample(group)
                current = time.monotonic()
                flags = short_hold(sample) if self.short else hold(sample)
                if sample["interval"] > 2*self.interval+3:
                    flags.append("stale")
                if time.time() >= self.until:
                    self.problem = "hard deadline"
                if critical(sample) or (self.short and short_critical(sample)):
                    self.problem = "emergency/" + ",".join(flags)
                if self.problem:
                    self.halt.set()
                    self.go.clear()
                    self.stop_service()
                consecutive = 0 if flags or self.problem else consecutive+1
                spare = (spare+1 if self.singles and not self.problem and
                         single_capacity(sample,flags) else 0)
                self.one = spare>=10 and consecutive<10
                self.admission = ("single" if self.one else "normal" if consecutive>=10 else None)
                self.latest, self.checked_at = sample, current
                self.recent.append((current,tuple(flags),sample))
                append(self.health, {**sample, "short":self.short, "single":self.one,
                                     "hold":flags, "abort":self.problem})
                if self.halt.is_set():
                    return
                if self.admission:
                    self.go.set()
                else:
                    self.go.clear()
                state = 'single' if self.one else 'hold' if flags else 'ready' if self.go.is_set() else 'cooling'
                if state != previous and (previous is None or state != "cooling"):
                    print(sample["utc"], state, *flags, "cpu", sample["busy_pct"],"thermal",
                          sample["thermal"], "memory level",sample["pressure"],flush=True)
                    previous=state
        except BaseException as e:
            self.problem = "monitor unavailable: "+repr(e)
            self.halt.set()
            self.go.clear()
            self.stop_service()

    def stop_service(self):
        srv = self.active
        if srv is not None and srv.poll() is None:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(srv.pid, signal.SIGTERM)

    def wait_green(self):
        while True:
            if self.halt.is_set() or time.time() >= self.until:
                raise RuntimeError(self.problem or "deadline")
            if self.go.wait(timeout=0.6):
                status = self.admission
                if (status and not self.halt.is_set() and self.go.is_set() and
                        time.monotonic()-self.checked_at < self.interval+2):
                    return status=="single"
                self.go.clear()

    def rest(self, seconds):
        if self.singles and seconds>=1:
            seconds = max(seconds,6)
        if self.halt.wait(timeout=seconds):
            raise RuntimeError(self.problem)
        self.wait_green()

    def wait_for_load(self,family,after=-1):
        announced = False
        while True:
            self.wait_green()
            if room(tuple(self.recent),family,after):
                return
            if not announced:
                print(stamp(),"checking cold-load reserve",family,COLD_FLOOR[family],flush=True)
                announced = True
            if self.halt.wait(.45):
                raise RuntimeError(self.problem or "halted")

    def series_break(self):
        if self.short:
            self.rest(6)

    def before_worker(self,previous_end):
        solo = self.wait_green()
        if solo:
            gap = 6-(time.monotonic()-previous_end)
            if gap>0:
                self.rest(gap)
            self.wait_green()
        return solo

    def __enter__(self):
        self._watch.start()
        return self

    def __exit__(self, *unused):
        self.quit.set()
        self.stop_service()
        self._watch.join(10)


class Local:
    def __init__(self, guard, home=PRIVATE, threads=1, gpu=0):
        self.guard = guard
        check(not guard.singles,"no model in single-call mode")
        check(threads == 1 and gpu == 0,"one CPU worker only")
        self.home = home
        self.threads = threads
        self.gpu = gpu
        self.process = None
        self.checked_model_at = -1
        self.last_reply_at = float("-inf")

    def __enter__(self):
        self.guard.wait_green()
        check(file_hash(OLLAMA)==ENGINE_SHA, "unexpected engine")
        self.guard.wait_green()
        with socket.socket() as reservation:
            reservation.bind(("127.0.0.1",0))
            self.port = reservation.getsockname()[1]
        home = self.home / "runtime"
        home.mkdir(exist_ok=True, mode=0o700)
        env = dict(HOME=str(home), PATH="/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin",
                   TMPDIR=os.environ.get("TMPDIR", "/tmp"), OLLAMA_MODELS=str(self.home/"models"),
                   OLLAMA_HOST="127.0.0.1:"+str(self.port), OLLAMA_NO_CLOUD="1", OLLAMA_NOPRUNE="1",
                   OLLAMA_NUM_PARALLEL="1", OLLAMA_MAX_LOADED_MODELS="1", OLLAMA_MAX_QUEUE="1",
                   OLLAMA_KEEP_ALIVE="8s", OLLAMA_CONTEXT_LENGTH="2048",
                   VECLIB_MAXIMUM_THREADS=str(self.threads), GOMAXPROCS="2")
        args = ["/usr/sbin/taskpolicy","-b","/usr/bin/nice","-n","15",str(OLLAMA),"serve"]
        with (self.home/"server.log").open("ab") as out:
            self.process = subprocess.Popen(args,env=env, cwd=home, stdin=subprocess.DEVNULL,
                                            stdout=out, stderr=out, start_new_session=True)
        self.guard.active = self.process
        try:
            for _ in range(80):
                check(self.process.poll() is None,"server exited")
                try:
                    self.version = self.api("version")["version"]
                    return self
                except ConnectionRefusedError:
                    time.sleep(.25)
            raise TimeoutError("local server")
        except BaseException:
            self.__exit__()
            raise

    def __exit__(self,*unused):
        self.guard.stop_service()
        if self.process:
            try:
                self.process.wait(timeout=8)
            except subprocess.TimeoutExpired:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(self.process.pid, signal.SIGKILL)
                self.process.wait(timeout=3)
        self.guard.active = None

    def api(self, endpoint, payload=None, timeout=55):
        check(self.process.poll() is None, "private service unavailable")
        conn = http.client.HTTPConnection("127.0.0.1",self.port,timeout=timeout)
        with contextlib.closing(conn):
            conn.request("GET" if payload is None else "POST","/api/"+endpoint,
                         body=None if payload is None else encode(payload), headers={"Content-Type":"application/json"})
            resp = conn.getresponse()
            raw = resp.read(32*1024**2)
            if resp.status!=200:
                raise RuntimeError((endpoint,resp.status,raw[:180]))
            return json.loads(raw)

    def fingerprint(self, family):
        self.guard.wait_for_load(family)
        profile = identify(self.home/"models",family)
        entry, = [m for m in self.api("tags")["models"] if m["digest"]==profile["manifest"]]
        self.guard.wait_for_load(family)
        full = self.api("show",{"model":entry["name"],"verbose":True})
        tokenizer = {k:v for k,v in full["model_info"].items() if k.startswith("tokenizer.")}
        check(tokenizer.get("tokenizer.ggml.tokens"), "missing tokenizer")
        result = dict(profile, reported=entry["name"], tokenizer=sha(encode(tokenizer)),
                    template=sha(full["template"].encode()), engine=file_hash(OLLAMA), version=self.version,
                    quant=full["details"]["quantization_level"])
        del full,tokenizer
        self.checked_model_at = time.monotonic()
        self.last_reply_at = float("-inf")
        return result

    def payload(self, name, content, labels, seed=20261220, temperature=0):
        return payload(name,content,labels,seed,temperature,16)

    def ready(self,profile):
        self.guard.wait_green()
        family, = [f for f,d in MANIFESTS.items() if d==profile["manifest"]]
        if time.monotonic()-self.last_reply_at<6:
            live = self.api("ps")["models"]
            if (len(live)==1 and live[0]["digest"]==profile["manifest"] and
                    live[0]["size_vram"]==0 and time.monotonic()-self.last_reply_at<6):
                self.guard.wait_green()
                if time.monotonic()-self.last_reply_at<6:
                    return
        self.guard.wait_for_load(family,self.checked_model_at)

    def observe(self, body, profile):
        self.ready(profile)
        t0 = time.monotonic()
        result = self.api("chat",body)
        check(result["done"] and result["model"]==profile["reported"],"completion identity")
        live, = self.api("ps")["models"]
        check(live["digest"]==profile["manifest"], "unexpected resident profile")
        if self.gpu==0:
            check(live["size_vram"]==0, "unexpected GPU use")
        check(0<result["prompt_eval_count"]<2048-body["options"]["num_predict"],"context")
        check(not result["message"].get("thinking"), "unexpected reasoning")
        self.last_reply_at = time.monotonic()
        return dict(model=result["model"],reply=result["message"]["content"],
                    finish=result.get("done_reason",""),prompt_n=result["prompt_eval_count"],
                    generated_n=result["eval_count"],prompt_ns=result.get("prompt_eval_duration",0),
                    total_ns=result.get("total_duration",0),ms=round(1000*(time.monotonic()-t0)),
                    vram_mib=round(live["size_vram"]/2**20))

    def evict(self, profile):
        live = self.api("ps")["models"]
        self.last_reply_at = float("-inf")
        if not live:
            return
        check(len(live)==1 and live[0]["digest"]==profile["manifest"],"eviction identity")
        self.api("generate",{"model":profile["reported"],"keep_alive":0,"stream":False})
        for _ in range(20):
            if not self.api("ps")["models"]:
                return
            time.sleep(.3)
        raise RuntimeError("eviction not confirmed")


def payload(name, content, labels, seed, temperature, limit):
    check(limit in (16,24) and len(content.encode())+limit+512<2048,"conservative size limit")
    return dict(model=name,stream=False,keep_alive="8s",
                messages=[dict(role="user",content=content)],
                format=dict(type="string",enum=list(labels)),
                options=dict(seed=seed,temperature=temperature,num_ctx=2048,num_predict=limit,
                             num_gpu=0,num_thread=1,num_batch=128))
