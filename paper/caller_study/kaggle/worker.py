"""Single-use Linux runner. Only downloads public files pinned by digest.

No user credentials, remote inference APIs, public listening ports or evaluation keys.
The packaged notebook supplies 'study' as a JSON data structure to run().
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timezone
import gzip
import hashlib
import http.client
import json
import os
from pathlib import Path
import platform
import shutil
import signal
import socket
import subprocess
import sys
import tarfile
import tempfile
import time


def check(ok, name):
    if not ok:
        raise ValueError(name)


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00","Z")


def encode(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src,"sha256").hexdigest()


def report(*args):
    print(utc(),*args,flush=True)


def write(path,obj):
    part = path.with_suffix(".part")
    part.write_bytes(encode(obj)+b"\n")
    part.replace(path)


def fetch(url,path,checksum,size=None):
    check(url.startswith(("https://github.com/ollama/ollama/releases/download/",
          "https://registry.ollama.ai/v2/library/")),"unexpected artifact origin")
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        temp = path.with_suffix(".download")
        subprocess.run(["curl","--proto","=https","--proto-redir","=https","--location","--fail",
                        "--silent","--show-error","--connect-timeout","20","--retry","2",
                        "--max-time","600","--output",str(temp),url],check=True,timeout=1350)
        check(digest(temp)==checksum and (size is None or temp.stat().st_size==size),
              "changed artifact "+path.name)
        temp.replace(path)
    else:
        check(digest(path)==checksum,"cached artifact")
    return path


def install(tmp,engine):
    version = engine["version"]
    archive = "ollama-linux-amd64.tar.zst"
    path = fetch("https://github.com/ollama/ollama/releases/download/v"+version+"/"+archive,
                 tmp/archive,engine["sha256"],engine["size"])
    root = tmp/"install"
    root.mkdir()
    if shutil.which("zstd"):
        subprocess.run(["tar","--zstd","-xf",str(path),"-C",str(root)],check=True,timeout=400)
    else:
        try:
            import zstandard
        except ImportError:
            subprocess.run([sys.executable,"-m","pip","install","--quiet","--no-deps",
                            "--only-binary=:all:","zstandard==0.25.0"],check=True,timeout=180)
            import zstandard
        with path.open("rb") as src, zstandard.ZstdDecompressor().stream_reader(src) as chunks:
            with tarfile.open(fileobj=chunks,mode="r|") as archive:
                archive.extractall(root,filter="data")
    path.unlink()
    binary = root/"bin/ollama"
    check(binary.is_file() and os.access(binary,os.X_OK),"engine extraction")
    report("Ollama",version,"archive verified",digest(binary))
    return binary


def models(tmp,entries):
    base = tmp/"models"
    layers = {}
    for e in entries:
        name,tag=e["tag"].split(":")
        loc = base/"manifests/registry.ollama.ai/library"/name/tag
        info = json.loads(fetch(e["registry"]+"/"+e["manifest_path"],loc,e["manifest"]).read_bytes())
        for x in [info["config"],*info["layers"]]:
            k = x["mediaType"].split(".")[-1]
            size,h = x["size"],x["digest"]
            check(e["layers"][k]==dict(bytes=size,digest=h),"layer drift")
            layers[h] = (e["registry"]+"/blobs/"+h,base/"blobs"/h.replace(":","-"),h[7:],size)
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(lambda a:fetch(*a),sorted(layers.values(),key=lambda x:-x[-1])))
    report("All three model manifests and",len(results),"unique layers verified")
    return base


class Service:
    def __init__(self,root,binary,base,device):
        self.device = device
        self.binary = binary
        self.models = base
        self.home = root/("node-"+str(device))
        self.home.mkdir()
        self.log = self.home/"local.log"
        self.proc = None

    def api(self,route,data=None,timeout=120):
        check(self.proc.poll() is None,"engine stopped")
        with closing(http.client.HTTPConnection("127.0.0.1",self.port,timeout=timeout)) as conn:
            conn.request("GET" if data is None else "POST","/api/"+route,
                         body=encode(data) if data is not None else None,
                         headers={"Content-Type":"application/json"})
            resp = conn.getresponse()
            raw = resp.read(48*1024**2)
            if resp.status!=200:
                raise RuntimeError((route,resp.status,raw[:220]))
            return json.loads(raw)

    def start(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            self.port = sock.getsockname()[1]
        env = {k:os.environ[k] for k in ("PATH","LD_LIBRARY_PATH") if k in os.environ}
        env.update(HOME=str(self.home),TMPDIR=str(self.home),OLLAMA_MODELS=str(self.models),
            OLLAMA_HOST="127.0.0.1:"+str(self.port),OLLAMA_NUM_PARALLEL="1",
            OLLAMA_MAX_LOADED_MODELS="1",OLLAMA_MAX_QUEUE="1",OLLAMA_NO_CLOUD="1",
            OLLAMA_KEEP_ALIVE="8s",OLLAMA_CONTEXT_LENGTH="2048",OLLAMA_NOPRUNE="1",
            CUDA_VISIBLE_DEVICES=str(self.device),GOMAXPROCS="2",OMP_NUM_THREADS="1")
        with self.log.open("ab") as out:
            self.proc=subprocess.Popen([str(self.binary),"serve"],cwd=self.home,env=env,
                           stdin=subprocess.DEVNULL,stdout=out,stderr=out,start_new_session=True)
        for i in range(150):
            try:
                self.version = self.api("version")["version"]
                check(self.version=="0.35.0","unexpected version")
                return
            except ConnectionRefusedError:
                time.sleep(.2)
        raise TimeoutError("loopback service")

    def stop(self):
        if self.proc is not None and self.proc.poll() is None:
            try:
                os.killpg(self.proc.pid,signal.SIGTERM)
                self.proc.wait(8)
            except ProcessLookupError:
                pass
            except subprocess.TimeoutExpired:
                os.killpg(self.proc.pid,signal.SIGKILL)
                self.proc.wait(8)

    def fingerprint(self,e):
        tag, = [t for t in self.api("tags")["models"] if t["digest"]==e["manifest"]]
        name = tag["name"]
        check(name.lower()==e["tag"].lower(),"model identity")
        data = self.api("show",dict(model=name,verbose=True))
        tokens = {k:v for k,v in data["model_info"].items() if k.startswith("tokenizer.")}
        check(tokens.get("tokenizer.ggml.tokens"),"no tokenizer")
        return dict(model=e["tag"],manifest=e["manifest"],reported=name,
                    layers={k:v["digest"][7:] for k,v in e["layers"].items()},
                    tokenizer=sha(encode(tokens)),template=sha(data["template"].encode()),
                    engine=digest(self.binary),version=self.version,
                    quant=data["details"]["quantization_level"],device=self.device)

    def chat(self,body,profile):
        t = time.monotonic()
        res = self.api("chat",body)
        ms = round(1000*(time.monotonic()-t))
        live, = self.api("ps")["models"]
        check(live["digest"]==profile["manifest"] and res["model"]==profile["reported"] and
              res["done"] and not res["message"].get("thinking"),"completion identity")
        check(live["size_vram"]>0,"no GPU offload")
        check(0<res["prompt_eval_count"]<2048-body["options"]["num_predict"],"context")
        return dict(model=res["model"],reply=res["message"]["content"],finish=res.get("done_reason",""),
                    prompt_n=res["prompt_eval_count"],generated_n=res["eval_count"],
                    prompt_ns=res.get("prompt_eval_duration",0),total_ns=res["total_duration"],
                    ms=ms,vram_mib=round(live["size_vram"]/2**20))


def request(profile,message,alphabet,options):
    seed,temp,cap=options
    check(len(message.encode())+cap+512<2048 and alphabet in ("AB","ABQ"),"request envelope")
    return dict(model=profile["reported"],messages=[dict(role="user",content=message)],
                format=dict(type="string",enum=list(alphabet)),keep_alive="8s",stream=False,
                options=dict(seed=seed,temperature=temp,num_ctx=2048,num_predict=cap,
                             num_gpu=99,num_thread=1,num_batch=128))


def preflight(node,profile,examples):
    records = []
    for i,text in enumerate(examples):
        body = request(profile,text,"AB",(1043+i,0 if i%2==0 else .6,16))
        r = node.chat(body,profile)
        check(r["finish"]=="stop" and json.loads(r["reply"]) in ("A","B"),"art check")
        records.append(dict(request=sha(encode(body)),result=r))
    report("Technical check passed",profile["model"],"on device",profile["device"],
           "VRAM MiB",records[0]["result"]["vram_mib"],"times ms",[x["result"]["ms"] for x in records])
    return records


def devices():
    cmd = ["nvidia-smi","--query-gpu=index,name,memory.total,driver_version","--format=csv,noheader"]
    check(shutil.which("nvidia-smi"),"No NVIDIA runtime. Confirm Kaggle accelerator and eligibility.")
    g = subprocess.check_output(cmd,timeout=30,text=True)
    inventory = {}
    for line in g.splitlines():
        idx,name,mem,drv = [x.strip() for x in line.split(",")]
        inventory[int(idx)] = dict(name=name,mem=mem,driver=drv)
    check(0 in inventory,"No accelerator")
    return inventory


def check_jobs(config):
    if not config["jobs"]:
        return
    addresses = []
    names = set()
    for s,part,f,uid in config["jobs"]:
        message,labels = config["messages"][uid]
        h = sha(message.encode())
        key = ".".join([s,f,uid])
        check(uid[2:]==h[:24] and key not in names,"item collision")
        names.add(key)
        addresses.append((key,part,h,labels,config["settings"][s]))
    check(len(config["messages"])==4528 and len(names)==15384 and
          sha(encode(addresses))==config["schedule"],"schedule mismatch")


def selected(config,f):
    return [(i,s,part,uid) for i,(s,part,k,uid) in enumerate(config["jobs"],1) if k==f]


def record(out,row):
    raw = encode(row)+b"\n"
    check(out.write(raw)==len(raw),"short write")
    os.fsync(out.fileno())
    return sha(raw[:-1])


def measure(config,root,node,entry,plan,stop,run_id,health):
    family = entry["family"]
    profile = node.fingerprint(entry)
    check(profile==health["profile"],"fingerprint changed")
    env = dict(study=run_id,profile=profile,preflight=health["preflight"])
    write(root/(family+".json"),env)
    prev = sha(encode(env))
    started = time.monotonic()
    done = failed = 0
    total = len(plan)
    if not total:
        return
    path = root/(family+".jsonl")
    with path.open("xb",buffering=0) as out:
        for local,(i,s,p,uid) in enumerate(plan,1):
            if time.monotonic()>=stop:
                report("Time reserve reached",family,done,failed)
                break
            msg,labels = config["messages"][uid]
            body = request(profile,msg,labels,config["settings"][s])
            key = ".".join((s,family,uid))
            first = dict(event="start",key=key,sequence=i,local=local,part=p,utc=utc(),
                         previous=prev,request=sha(encode(body)))
            start_hash = record(out,first)
            try:
                response = node.chat(body,profile)
            except Exception as ex:
                end = dict(event="end",utc=utc(),start=start_hash,result=None,reason="transport")
                record(out,end)
                failed+=1
                report("Attempt retained",family,local,type(ex).__name__,str(ex)[:160])
                break
            end = dict(event="end",utc=utc(),start=start_hash,result=response,reason=None)
            prev = record(out,end)
            done+=1
            if local in (1,10,50) or local%200==0 or local==total:
                elapsed = time.monotonic()-started
                report("Receipts",family,local,"of",total,"elapsed",round(elapsed,1),
                       "s per item",round(elapsed/local,3),"chain",prev[:12])
    report("Finished lane",family,done,failed)


def summarize(root,run_id,error):
    details = {}
    for k in "sgq":
        path = root/(k+".jsonl")
        if not path.exists():
            continue
        starts = ends = n = 0
        for raw in path.open("rb"):
            row = json.loads(raw)
            starts+=row["event"]=="start"
            ends+=row["event"]=="end"
            n+=row.get("result") is not None
        zipped = path.with_suffix(".jsonl.gz")
        with path.open("rb") as src, gzip.open(zipped,"xb",compresslevel=5) as dst:
            shutil.copyfileobj(src,dst)
        with gzip.open(zipped,"rb") as src:
            check(hashlib.file_digest(src,"sha256").hexdigest()==digest(path),"ledger gzip")
        path.unlink()
        details[k] = dict(starts=starts,ends=ends,replies=n,digest=digest(zipped))
    complete = len(details)==3 and all(x["starts"]==x["ends"]==x["replies"]==5128
                                       for x in details.values())
    result = dict(finished=utc(),study=run_id,lanes=details,complete=complete,error=error)
    write(root/"outcome.json",result)
    report("Summary",json.dumps(result,sort_keys=True))


def run(study):
    started = time.monotonic()
    cutoff = started+8*3600+20*60
    root = Path("/kaggle/working/caller")
    root.mkdir(exist_ok=False)
    check(platform.system()=="Linux" and platform.machine()=="x86_64","Linux amd64 required")
    check_jobs(study)
    run_id = sha(encode(study))
    report("Ordered assignments",len(study["jobs"]),run_id)
    gpu = devices()
    report("Devices",gpu)
    write(root/"machine.json",dict(started=utc(),study=run_id,python=sys.version.split()[0],
                architecture=platform.machine(),system=platform.system(),devices=gpu))
    errors = []
    with tempfile.TemporaryDirectory(prefix="caller-") as folder:
        tmp = Path(folder)
        with ThreadPoolExecutor(max_workers=2) as pool:
            exe = pool.submit(install,tmp,study["engine"])
            weights = pool.submit(models,tmp,study["assets"])
            binary,base=exe.result(),weights.result()
        nodes = {}
        try:
            for d in sorted(gpu)[:2]:
                nodes[d]=Service(tmp,binary,base,d)
                nodes[d].start()
            lanes = {0:"q",1:"sg"} if len(nodes)==2 else {0:"sgq"}
            entries = {x["family"]:x for x in study["assets"]}
            ready = {}
            for k in "sgq":
                d, = (i for i,fs in lanes.items() if k in fs)
                node = nodes[d]
                profile = node.fingerprint(entries[k])
                ready[k] = dict(profile=profile,preflight=preflight(node,profile,study["preflight"]))
            report("All equipment checks passed")
            def lane(i,group):
                for k in group:
                    measure(study,root,nodes[i],entries[k],selected(study,k),cutoff,run_id,ready[k])
            with ThreadPoolExecutor(max_workers=len(lanes)) as pool:
                tasks=[pool.submit(lane,i,g) for i,g in lanes.items()]
                for task in tasks:
                    try:
                        task.result()
                    except Exception as ex:
                        errors.append(type(ex).__name__)
                        report("Lane problem",type(ex).__name__,str(ex)[:180])
        except Exception:
            for node in nodes.values():
                if node.log.exists():
                    print(node.log.read_text(errors="replace")[-1650:],flush=True)
            raise
        finally:
            for node in nodes.values():
                node.stop()
            summarize(root,run_id,errors)
