"""Read only small public registry metadata for the OSF-pinned manifests.

No model, projector, draft, license or other large binary is requested. Do not
instantiate a server, run a template, collect answers or overwrite past receipts.
The default path verifies the frozen offline observations.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from records import HERE, LOCK, ROOT, SRC, decode, pin, pretty, require, sha

RECEIPT = HERE/"evidence/model_metadata.json"
CONFIG = "v1+json"
TAGS = ("olmo-3:7b-instruct","rnj-1:8b","gemma4:e4b","olmo-3:7b-think")
KINDS = (CONFIG,"template","params")
LIMIT = 8192


def manifest(asset):
    # Preserve key order and fields such as the upstream 'from' attribute.
    config,*layers = asset["parts"]
    result = dict(schemaVersion=2,mediaType="application/vnd.docker.distribution.manifest.v2+json",
                  config=config,layers=layers)
    # These are present after the layers in the source Gemma manifest. The
    # study's parts list alone omits both. Check against the full digest.
    if asset["tag"]=="gemma4:e4b":
        result.update(runner="llamacpp",format="gguf")
    raw = json.dumps(result,ensure_ascii=True,separators=(",",":")).encode()
    pin(raw,asset["manifest"],asset["tag"])
    return raw


def targets():
    source = (ROOT/SRC/"models.json").read_bytes()
    pin(source, LOCK["models.json"], "models.json")
    assets = decode(source)
    require(tuple(x["tag"] for x in assets)==TAGS, "fixed four tags")
    for data in assets:
        name,tag = data["tag"].split(":")
        base = "https://registry.ollama.ai/v2/library/"+name
        require(base==data["registry"] and data["manifest_path"]=="manifests/"+tag, "registry path")
        yield (data["tag"],"manifest",base+"/"+data["manifest_path"],data["manifest"],len(manifest(data)))
        for key in KINDS:
            layer = data["layers"].get(key)
            if not layer:
                continue
            n,code = layer["bytes"],layer["digest"]
            require(0<n<=2048 and re.fullmatch("sha256:[a-f0-9]{64}",code), "small descriptor")
            require(any(x["size"]==n and x["digest"]==code for x in data["parts"]),"manifest membership")
            yield data["tag"],key,base+"/blobs/"+code,code[7:],n


def capture(item):
    tag,kind,url,expected,n = item
    start = datetime.now(timezone.utc).isoformat()
    command = ["curl","-q","--proto","=https","--proto-redir","=https","--location",
               "--max-redirs","4","--max-filesize",str(LIMIT),"--silent","--show-error",
               "--fail","--connect-timeout","10","--max-time","25","--retry","1",url]
    result = subprocess.run(command,capture_output=True,timeout=60)
    if result.returncode:
        raise ValueError(f"{tag} {kind}, curl {result.returncode}: "+result.stderr.decode(errors="replace")[:150])
    content = result.stdout
    require(len(content)<=LIMIT, "oversize registry response")
    equal = len(content)==n and sha(content)==expected
    entry = dict(tag=tag,kind=kind,url=url,started=start,observed_sha256=sha(content),bytes=len(content),match=equal)
    if equal and kind in (CONFIG,"params"):
        # Configuration and decoding parameter facts, in exact wire order.
        decode(content)
        entry["json_text"] = content.decode()
    print(tag,kind,len(content),"match",equal,flush=True)
    return entry


def measure(path):
    require(not path.exists(),"supply an unused destination")
    records = []
    for item in targets():
        records.append(capture(item))
    with path.open("xb") as f:
        f.write(pretty(records))
    return records


def validate(data):
    runtime = {r["model"]:r for r in decode((HERE/"results/runtime.json").read_bytes()).values()}
    require(set(runtime)==set(TAGS), "runtime tags")
    lookup = {}
    for (tag,kind,url,expected,n),entry in zip(targets(),data,strict=True):
        require([tag,kind,url]==[entry[x] for x in ("tag","kind","url")],"registry item")
        require(entry["match"] is True and entry["observed_sha256"]==expected
                and entry["bytes"]==n,"registry difference for "+tag+" "+kind)
        require(datetime.fromisoformat(entry["started"]).utcoffset().total_seconds()==0, "non-UTC")
        if kind in (CONFIG,"params"):
            raw = entry["json_text"].encode()
            pin(raw,expected,"stored metadata "+tag)
            lookup[tag,kind] = decode(raw)
        else:
            require(kind in ("manifest","template") and "json_text" not in entry, "unexpected content")
            require(runtime[tag][kind]==expected,"worker and registry "+kind)
    for tag,renderer in zip(TAGS,("olmo3",None,"gemma4","olmo3-think"),strict=True):
        profile = runtime[tag]
        config = lookup[tag,CONFIG]
        require(config.get("renderer")==config.get("parser")==renderer, "renderer/parser name")
        require(config["file_type"]==profile["quant"]=="Q4_K_M" and config["model_format"]=="gguf"
                and profile["version"]=="0.35.0", "reported quantization or version")
        if renderer:
            require(profile["template"]==sha(b"{{ .Prompt }}"),"reported placeholder")
        require("temperature" in lookup[tag,"params"], "missing default")
    return lookup


ENGINE_COMMIT = "cc4069396f3ad2c370c53eed2e4a42ac13adab84"
TOKENIZER_COMMIT = "161755f29e415e2c33efe906e91843c068efd664"
SOURCE = HERE/"evidence/ollama_source.json"
MARKER = HERE/"evidence/marker.json"
MARKER_FILES = ("llm/llama_server.go","llm/llama_server_test.go")
ENGINE_FILES = ("server/images.go", "server/routes.go", "server/prompt.go",
                "model/renderers/renderer.go", "model/renderers/olmo3.go",
                "model/renderers/olmo3_think.go", "model/renderers/gemma4.go", "LLAMA_CPP_VERSION")
TOKENIZER_FILES = ("src/llama-vocab.cpp","src/unicode.cpp")


def facts():
    """Compare release and source projections. Build and runtime remain distinct."""
    from streams import BINARY, ENGINE
    release = decode(SOURCE.read_bytes())
    api = release["release"]
    require(release["commit"]==ENGINE_COMMIT and release["version"]==ENGINE["version"]
            and api["tag"]=="v"+ENGINE["version"] and
            api["api"]=="https://api.github.com/repos/ollama/ollama/releases/tags/"+api["tag"],"Ollama release")
    asset = api["asset"]
    require(asset["digest"]=="sha256:"+ENGINE["sha256"] and asset["size"]==ENGINE["size"] and
            asset["name"]=="ollama-linux-amd64.tar.zst" and asset["browser_download_url"]==
            "https://github.com/ollama/ollama/releases/download/"+api["tag"]+"/"+asset["name"],
            "Ollama engine archive")
    runtime = decode((HERE/"results/runtime.json").read_bytes())
    require(len(runtime)==4 and all(x["engine"]==BINARY for x in runtime.values()),"recorded binary")
    secondary = release["tokenizer_source"]
    require(secondary["commit"]==TOKENIZER_COMMIT and secondary["tag"]=="b11081","tokenizer source")
    pin((secondary["tag"]+"\n").encode(),release["files"][-1]["sha256"],"LLAMA_CPP_VERSION")
    later=decode(MARKER.read_bytes())
    require(later["commit"]==ENGINE_COMMIT,"follow-up runner source")
    for repo,src,paths in (("ollama/ollama",release,ENGINE_FILES),
                           ("ollama/ollama",later,MARKER_FILES),
                           ("ggml-org/llama.cpp",secondary,TOKENIZER_FILES)):
        require(tuple(x["path"] for x in src["files"])==paths,"wrong source roster")
        for item in src["files"]:
            require(0<item["bytes"]<200000 and re.fullmatch("[0-9a-f]{64}",item["sha256"])
                    and re.fullmatch("[0-9a-f]{40}",item["blob"]), "source descriptor")
            url="https://raw.githubusercontent.com/"+repo+"/"+src["commit"]+"/"+item["path"]
            yield Path(item["path"]).name,url,item["sha256"],item["bytes"]
    for tag,kind,url,digest,n in targets():
        if tag=="rnj-1:8b" and kind=="template":
            yield "rnj.template",url,digest,n


def read_sources(folder,online=False):
    """Materialize inert, pinned public text only on explicit request."""
    import hashlib
    if online:
        folder.mkdir(parents=True,exist_ok=True)
    evidence = decode(SOURCE.read_bytes())
    blobs={Path(x["path"]).name:x["blob"]
           for rows in (evidence["files"],evidence["tokenizer_source"]["files"],
                        decode(MARKER.read_bytes())["files"]) for x in rows}
    items = {}
    for key,url,digest,size in facts():
        file = folder/key
        new = not file.exists()
        if online and new:
            command=["curl","-q","--proto","=https","--proto-redir","=https","--location",
                     "--max-redirs","4","--max-filesize","200000","--silent",
                     "--fail","--connect-timeout","10","--max-time","25","--retry","1",url]
            result = subprocess.run(command,capture_output=True,timeout=60)
            require(result.returncode==0,f"{key} curl {result.returncode}")
            raw=result.stdout
        else:
            raw=file.read_bytes()
        require(len(raw)==size, "source length "+key)
        pin(raw,digest,key)
        if key in blobs:
            obj=f"blob {size}\0".encode()+raw
            require(hashlib.sha1(obj).hexdigest()==blobs[key],"Git blob "+key)
        if new:
            with file.open("xb") as f:
                f.write(raw)
        items[key]=raw.decode()
        if online:
            print("Verified",key,flush=True)
    return items


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--measure",type=Path,help="read only pinned public metadata into a new file")
    p.add_argument("--receipt",type=Path,default=RECEIPT,help="offline receipt to check")
    p.add_argument("--sources",type=Path,help="fetch and verify fixed public source texts in a scratch directory")
    args=p.parse_args()
    require(len(list(facts()))==13,"source count")
    if args.sources:
        read_sources(args.sources,online=True)
    data = measure(args.measure) if args.measure else decode(args.receipt.read_bytes())
    lookup = validate(data)
    print(len(data),"matched registry objects,",sum(x["bytes"] for x in data),"response bytes")
    for tag in TAGS:
        print(tag, "renderer",lookup[tag,CONFIG].get("renderer"),"default temperature",
              lookup[tag,"params"]["temperature"])
    print("Configuration metadata only. No weights or token streams verified by this check.")


if __name__=="__main__":
    main()
