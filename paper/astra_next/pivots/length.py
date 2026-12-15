"""Length sensitivity for the two menus. Rebuildable from the two pinned GGUF models."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from functools import lru_cache
from hashlib import file_digest
from itertools import combinations
import re
from pathlib import Path
import struct

from .design import HERE,ROSTERS,coordinates,rule
from .score import tree
from .leakage import visible
from ..record import check,create,dump,digest,frozen,finished

FILES=dict(g="6c02683809a8dc4eb05c78d44bc63bcd707703b078998fa58829c858ab337bb0",
           t="85e4a5b7b8ef0e48af0e8658f5aaab9c2324c76c1641493f4d1e25fce54b18b9")
PRE=dict(g=("dbrx",100000),t=("qwen2",151387))
NAMES=("parameter","output","history")
NUMBERS="lengths.json"
DETAIL="length_effect.json"


def merges(profile,path):
    # Little-endian GGUF v3. Only these two byte-verified files are supported.
    with path.open("rb") as stream:
        check(file_digest(stream,"sha256").hexdigest()==FILES[profile],"model layer digest")
        stream.seek(0)
        magic,version,_,n=struct.unpack("<4sIQQ",stream.read(24))
        check(magic==b"GGUF" and version==3,"GGUF version")
        def number(width):
            return int.from_bytes(stream.read(width),"little")
        def string():
            return stream.read(number(8)).decode()
        fields={}
        for _ in range(n):
            k=string()
            typ=number(4)
            size=1
            if typ==9:
                typ,size=number(4),number(8)
            if typ!=8:
                width=(1,1,2,2,4,4,4,1,0,0,8,8,8)[typ]
                check(width>0,"unhandled numeric field")
                stream.seek(size*width,1)
            elif k in ("tokenizer.ggml.model","tokenizer.ggml.pre"):
                check(size==1,"expected tokenizer string")
                fields[k]=string()
            elif k=="tokenizer.ggml.merges":
                fields[k]=[string() for _ in range(size)]
            else:
                for i in range(size):
                    stream.seek(number(8),1)
        vocab=fields["tokenizer.ggml.merges"]
        check(fields["tokenizer.ggml.model"]=="gpt2" and
              (fields["tokenizer.ggml.pre"],len(vocab))==PRE[profile],"unexpected tokenizer")
        ranks={tuple(pair.split(" ")):i for i,pair in enumerate(vocab)}
        check(len(ranks)==len(vocab) and all(len(k)==2 for k in ranks),"duplicate or malformed merges")
        return ranks


def pieces(profile,plain):
    # All of these user messages have ASCII letters, decimal digits, whitespace
    # and punctuation only. Do not reuse this partition for arbitrary text.
    check(plain.isascii() and "<|" not in plain and "\x7f" not in plain,"unsupported content")
    numbers=r"[0-9]" if profile=="t" else r"[0-9]{1,3}"
    alpha=r"A-Za-z0-9"
    parts=[r"'(?i:re|ve|ll|[stdm])",rf"[^\r\n{alpha}]?[A-Za-z]+",numbers,
           rf" ?[^\s{alpha}]+[\r\n]*",r"\s*[\r\n]+",r"\s+(?!\S)",r"\s+"]
    raw=re.findall("|".join(parts),plain)
    check("".join(raw)==plain,"incomplete token partition")
    return raw


def escaped(piece):
    return "".join(c if ord(c)>32 else chr(256+ord(c)) for c in piece)


def count_tokens(profile,path):
    ranks=merges(profile,path)
    @lru_cache(None)
    def cost(text):
        seq=list(escaped(text))
        while len(seq)>1:
            best,idx=min((ranks.get(pair,len(ranks)),j) for j,pair in enumerate(zip(seq,seq[1:])))
            if best==len(ranks):
                break
            seq[idx:idx+2]=[seq[idx]+seq[idx+1]]
        return len(seq)
    def length(text):
        return sum(cost(piece) for piece in pieces(profile,text))
    return length


def assignments(p):
    return frozen(ROSTERS/("pivot_"+p))[1]


def bucket(items):
    return sum(max(v.values()) for v in items.values())


def upper(cube,lens):
    groups=defaultdict(dict)
    for key,(goal,lengths) in cube.items():
        groups[tuple(lengths[t] for t in lens)][key]=goal
    cap={}
    for k in range(3):
        cap["read_"+str(k)]=8-sum(tree(vals,k) for vals in groups.values())
    for free_axes in combinations(range(3),2):
        choices=defaultdict(Counter)
        for a,items in groups.items():
            for bits,label in items.items():
                choices[(a,tuple(bits[j] for j in free_axes))][label]+=1
        cap["omit_"+NAMES[next(i for i in range(3) if i not in free_axes)]]=bucket(choices)
    cap["distinct_counts"]=len(groups)
    return cap


def summarize(rows,token_lengths,engine=None):
    groups=defaultdict(dict)
    fields=defaultdict(Counter)
    for r,value in zip(rows,token_lengths,strict=True):
        m=r["meta"]
        index=m["uid"],m["family"],m["swap"]
        lens=dict(byte=len(r["prompt"].encode()),plain=value)
        if engine is not None:
            lens["runtime"]=engine[r["trial_id"]]
        check(all(type(t) is int and 0<t<16384 for t in lens.values()),"invalid length")
        k=coordinates(m)
        check(k not in groups[index],"duplicate cell")
        goal=rule(m)[0]
        groups[index][k]=goal,lens
        fields[visible(r["prompt"])][m["labels"][goal]]+=1
    check(len(groups)==120 and all(len(g)==8 for g in groups.values()),"incomplete design")
    axes=("byte","plain") if engine is None else ("byte","plain","runtime")
    records={}
    for n in range(len(axes)+1):
        for lens in combinations(axes,n):
            profiles=defaultdict(Counter)
            total=Counter()
            for (uid,family,swap),cube in groups.items():
                values=upper(cube,lens)
                values["all_equal"]=int(values["distinct_counts"]==1)
                values["perfect_cubes"]=int(values["read_2"]==8)
                values.update(cubes=1,rows=8)
                total.update(values)
                profiles[uid].update(values)
            records["+".join(lens) or "none"]=dict(total=total,projects=profiles)
    check(records["none"]["total"]["read_2"]==bucket(fields)==720,"field baseline")
    check(records["byte"]["total"]["read_2"]==912 and records["byte"]["total"]["all_equal"]==24,
          "byte counts")
    return dict(fields=bucket(fields),bounds=records)


# Retain one integer per prompt, in the pinned order. Replay does not need model files.
VECTOR_SHA="fb2f6c169dc769fa4aa039f6bca59eb054697ce3a11984e6b23316d4a6c9833d"


def compute(blobs=None,write=False,sealed=False):
    import json
    dataset={p:assignments(p) for p in "gt"}
    file=HERE/NUMBERS
    if blobs is not None:
        raw={}
        for p,rows in dataset.items():
            length=count_tokens(p,blobs/("sha256-"+FILES[p]))
            raw[p]=[length(r["prompt"]) for r in rows]
        data=dump(raw)+"\n"
        if write and not file.exists():
            create(file,data)
        check(file.read_bytes()==data.encode(),"tokenization drift")
    data=file.read_bytes()
    check(digest(data)==VECTOR_SHA,"length digest "+digest(data))
    vectors=json.loads(data)
    check(set(vectors)==set(dataset),"profile keys")
    payload={}
    if sealed:
        receipts={p:finished(ROSTERS/("pivot_"+p))[1] for p in "gt"}
    for p,rows in dataset.items():
        if sealed:
            check(rows==[r for r,_ in receipts[p]],"plan order")
            runtime={r["trial_id"]:e["input_tokens"] for r,e in receipts[p]}
        else:
            runtime=None
        payload[p]=summarize(rows,vectors[p],runtime)
        for side,entry in payload[p]["bounds"].items():
            tot=entry["total"]
            print(p,side,*(tot["read_"+str(d)] for d in range(3)),tot["all_equal"])
    result=HERE/("runtime_effect.json" if sealed else DETAIL)
    raw=(dump(payload)+"\n").encode()
    if write:
        create(result,raw)
    check(result.read_bytes()==raw,"length bound drift")
    return payload


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--blobs",type=Path)
    parser.add_argument("--sealed",action="store_true")
    parser.add_argument("--write",action="store_true")
    compute(**vars(parser.parse_args()))
