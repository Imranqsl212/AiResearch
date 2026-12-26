"""Optional bounded public metadata retrieval. Read the GGUF v3 directory only.

No model runtime or external parser. The first HTTP Range reads the 24-byte
header. Later ranges stay within a lower bound on the end of the tensor index.
Only the prefix through the last metadata item can be saved in scratch space.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import struct
import subprocess
import sys
import time

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from model_metadata import TAGS
from records import HERE, LOCK, ROOT, SRC, decode, pin, pretty, require, sha, wire

TYPES = {0:"B",1:"b",2:"H",3:"h",4:"I",5:"i",6:"f",7:"?",10:"Q",11:"q",12:"d"}
LIMIT = 16*2**20
CHUNK = 3*2**20
MAX_GETS = 40
NAMES = ("olmo","rnj","gemma","think")
BLOBS = HERE/"evidence/gguf.json"


def assets():
    raw = (ROOT/SRC/"models.json").read_bytes()
    pin(raw,LOCK["models.json"],"model list")
    data = decode(raw)
    for k,tag,r in zip(NAMES,TAGS,data,strict=True):
        require(r["tag"]==tag and r["registry"]=="https://registry.ollama.ai/v2/library/"+tag.split(":")[0],
                "registry origin")
        info = r["layers"]["model"]
        require(re.fullmatch("sha256:[a-f0-9]{64}",info["digest"]), "model pin")
        yield k,tag,r["registry"]+"/blobs/"+info["digest"],info["bytes"]


def fetch(url,start,end,size):
    """Never accept a complete object or an unverified partial response."""
    n = end-start+1
    require(0<=start<=end<LIMIT<size and 0<n<=CHUNK, "bounded range")
    # Curl 8.4 and later also abort on an oversized response of unknown length.
    command = ["curl","-q","--proto","=https","--proto-redir","=https","--location","--max-redirs","4",
               "--silent","--fail","--connect-timeout","8","--max-time","35",
               "--range",f"{start}-{end}","--max-filesize",str(n),
               "--write-out","\n%{http_code} %header{content-range}",url]
    result = subprocess.run(command,capture_output=True,timeout=40)
    if result.returncode:
        raise ValueError(f"range {start} to {end}, curl {result.returncode}")
    require(result.stdout[n:]==f"\n206 bytes {start}-{end}/{size}".encode(), "unexpected Content-Range")
    return result.stdout[:n]


class Prefix:
    def __init__(self,get):
        self.get = get
        self.data = bytearray()
        self.at = self.index = self.requests = 0

    def take(self,n,guaranteed=0):
        end = self.at+n
        require(0<=n<=CHUNK and 0<=guaranteed and end+guaranteed<=LIMIT,"oversize metadata")
        if end>len(self.data):
            start = len(self.data)
            stop = min(end+guaranteed+self.index,start+CHUNK,LIMIT)
            require(self.requests<MAX_GETS and stop>=end, "range count or size")
            b = self.get(start,stop-1)
            require(len(b)==stop-start,"short range")
            self.data.extend(b)
            self.requests += 1
        value = self.data[self.at:end]
        self.at = end
        return value

    def number(self,code,guaranteed=0):
        spec = "<"+code
        return struct.unpack(spec,self.take(struct.calcsize(spec),guaranteed))[0]

    def string(self,remaining=0):
        n = self.number("Q",remaining)
        require(n<=2**20, "individual string length")
        return self.take(n,remaining).decode(errors="surrogateescape")

    def metadata(self):
        magic,version,tensors,count=struct.unpack("<4sIQQ",self.take(24))
        require(magic==b"GGUF" and version==3 and 1<=tensors<=10000 and 1<=count<=4096,
                "unsupported GGUF header")
        # Every tensor descriptor contains at least a name length (8), dimension
        # count (4), type (4) and offset (8), all before the first tensor.
        self.index = 24*tensors
        out = {}
        for _ in range(count):
            key = self.string()
            require(key.isascii() and key not in out,"duplicate or non-ASCII key")
            kind = self.number("I")
            if kind==8:
                val = self.string()
            elif kind==9:
                elem,n = self.number("I"),self.number("Q")
                require(elem in (*TYPES,8) and n<=600000,"unsupported metadata array")
                if elem==8:
                    val = [self.string((n-i-1)*8) for i in range(n)]
                else:
                    code = TYPES[elem]
                    length = struct.calcsize("<"+code)*n
                    val = [x[0] for x in struct.iter_unpack("<"+code,self.take(length))]
            else:
                require(kind in TYPES, "unsupported metadata value")
                val = self.number(TYPES[kind])
            out[key] = val
        return tensors,out


def parse(raw):
    """In-memory parse. Supply fewer padding bytes than an actual tensor index."""
    def get(start,end):
        return raw[start:end+1].ljust(end-start+1,b"\0")
    reader=Prefix(get)
    tensors,out=reader.metadata()
    require(reader.at==len(raw),"truncated or trailing metadata")
    return tensors,out


def download(root):
    require(sys.platform in ("darwin","linux"),"check platform limits")
    version = subprocess.check_output(["curl","-q","--version"],text=True).split()[1]
    require(tuple(map(int,version.split(".")[:2]))>=(8,4),"curl 8.4 or newer")
    root.mkdir(exist_ok=True,parents=True)
    for name,tag,url,size in assets():
        saved=root/(name+".header")
        info=root/(name+".json")
        if saved.exists() and info.exists():
            pin(saved.read_bytes(),decode(info.read_bytes())["sha256"],"cached prefix")
            print("Retained",name,flush=True)
            continue
        require(not saved.exists() and not info.exists(),"incomplete prior evidence, use a new folder")
        at=datetime.now(timezone.utc).isoformat()
        ranges=[]
        def get(a,b):
            if ranges:
                time.sleep(0.4)
            raw=fetch(url,a,b,size)
            ranges.append([a,b])
            print(name,len(ranges),a,b,flush=True)
            return raw
        reader=Prefix(get)
        tensors,data=reader.metadata()
        del data
        require(reader.at<=len(reader.data)<=reader.at+24*tensors,
                "read past minimum index boundary")
        raw=bytes(reader.data[:reader.at])
        record=dict(tag=tag,started=at,ended=datetime.now(timezone.utc).isoformat(),
                    bytes=len(raw),sha256=sha(raw),ranges=ranges)
        with saved.open("xb") as f:
            f.write(raw)
        with info.open("xb") as f:
            f.write(pretty(record))
        print(tag,len(raw),"metadata bytes",len(ranges),"bounded requests",flush=True)
        del reader,raw


def token_fields(meta):
    """Worker projection after the server removes the embedded chat template.

    All four frozen score arrays have integral values exactly representable in
    float32. Go JSON encodes these as decimal integers. Do not generalize to
    arbitrary fractional score arrays or invalid UTF-8.
    """
    tok={k:v for k,v in meta.items() if k.startswith("tokenizer.") and k!="tokenizer.chat_template"}
    scores=tok["tokenizer.ggml.scores"]
    n=len(tok["tokenizer.ggml.tokens"])
    require(len(scores)==len(tok["tokenizer.ggml.token_type"])==n and
            all(type(x) is float and x.is_integer() and abs(x)<2**24 for x in scores),
            "unsupported score representation")
    tok["tokenizer.ggml.scores"]=list(map(int,scores))
    return tok


def header(root,name):
    raw=(root/(name+".header")).read_bytes()
    log=decode((root/(name+".json")).read_bytes())
    pin(raw,log["sha256"],name)
    require(len(raw)==log["bytes"],"prefix length")
    count,data=parse(raw)
    tok=token_fields(data)
    embedded=data.get("tokenizer.chat_template","").encode()
    result=dict(profile=name,tensors=count,fields=len(data),architecture=data["general.architecture"],
                tokenizer_fields=len(tok),scores="integral float32",tokenizer_info=sha(wire(tok)),
                tokens=len(tok["tokenizer.ggml.tokens"]),merges=len(tok["tokenizer.ggml.merges"]),
                type=tok["tokenizer.ggml.model"],pre=tok.get("tokenizer.ggml.pre"),
                add_bos=tok["tokenizer.ggml.add_bos_token"],template_bytes=len(embedded),
                embedded_sha256=sha(embedded) if embedded else None)
    if name=="rnj":
        result.update(first65536=sha(raw[:65536]),
                      window=data["gemma3.attention.sliding_window"],
                      mask=data["gemma3.attention.sliding_window_pattern"])
    return dict(**log,**result),tok


def intervals(r):
    """Check the extent and partition of all downloads, including read-ahead."""
    n=0
    require(1<len(r["ranges"])<=MAX_GETS and r["ranges"][0]==[0,23],"first range")
    for start,stop in r["ranges"]:
        require(start==n and 0<stop-start+1<=CHUNK, "range gap or overlap")
        n=stop+1
    require(24<r["bytes"]<=n<=min(LIMIT,r["bytes"]+24*r["tensors"]), "index boundary")
    return n


def validate(receipts):
    runtime=decode((HERE/"results/runtime.json").read_bytes())
    local=decode((HERE/"evidence/collection.json").read_bytes())
    previous=None
    for (key,tag,_,size),r in zip(assets(),receipts,strict=True):
        start,end=(datetime.fromisoformat(r[k]) for k in ("started","ended"))
        require(start<=end and (previous is None or previous<=start) and start.utcoffset().total_seconds()==0
                and end.utcoffset().total_seconds()==0,"prefix acquisition times")
        previous=end
        require(r["profile"]==key and tag==r["tag"]==runtime[key]["model"] and
                re.fullmatch("[a-f0-9]{64}",r["sha256"]) and intervals(r)<size,
                "profile or byte extent")
        require(r["tokenizer_info"]==runtime[key]["tokenizer_info"] and
                0<r["tokenizer_fields"]<r["fields"] and r["tokens"]>0 and r["merges"]>0
                and r["scores"]=="integral float32","tokenizer projection "+key)
        if key=="rnj":
            require(r["first65536"]==local["header_sha256"] and
                    r["window"]==runtime[key]["loader"]["advertised_window"]==32768 and
                    r["mask"]==[False]*32 and all(type(x) is bool for x in r["mask"]),
                    "Rnj original header")
        if key in ("olmo","think"):
            require(r["template_bytes"]==0 and r["embedded_sha256"] is None,"unexpected chat template")
        else:
            require(r["template_bytes"]>0 and re.fullmatch("[a-f0-9]{64}",r["embedded_sha256"])
                    and r["embedded_sha256"]!=runtime[key]["template"],"separate embedded template")
    return sum(map(intervals,receipts))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group()
    g.add_argument("--download",type=Path,help="fresh metadata retrieval to a scratch directory")
    g.add_argument("--scratch",type=Path,help="rederive projections from a local capture")
    p.add_argument("--write",action="store_true",help="write initial receipt from local headers")
    args=p.parse_args()
    require(not args.write or (args.scratch and not BLOBS.exists()),"initial offline write only")
    if args.download:
        download(args.download)
        args.scratch=args.download
    if args.scratch:
        rows=[header(args.scratch,name)[0] for name in NAMES]
        validate(rows)
        if args.write:
            with BLOBS.open("xb") as f:
                f.write(pretty(rows))
        if BLOBS.exists():
            def core(data):
                return [{k:v for k,v in row.items() if k not in ("started","ended")} for row in data]
            require(core(rows)==core(decode(BLOBS.read_bytes())), "changed header facts")
    else:
        rows=decode(BLOBS.read_bytes())
    for row in rows:
        print(row["profile"],row["tokens"],"tokens,",row["merges"],"merges,",row["template_bytes"],
              "embedded template bytes")
    print("Verified four tokenizer projections,",validate(rows),"bytes in recorded bounded ranges.")
    print("No tensor hash or rendered token sequence follows from these comparisons.")


if __name__=="__main__":
    main()
