"""Compare journal lengths with independent counts. No generation or template evaluation.

The offline path replays all comparisons from per-message counts. With a local
capture directory it can also rebuild counts using the bounded GGUF prefixes
and pinned public source text. Only the registered, single-user cases are in
scope. This deliberately does not implement a general chat service.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import gc
import json
from pathlib import Path
import re
import sys

if __name__=="__main__":
    sys.path.insert(0,str(Path(__file__).resolve().parent))

from design import clients, schedule
from gguf_read import BLOBS, NAMES, header
from model_metadata import SOURCE, read_sources
from records import HERE, Source, decode, file_hash, pretty, render, require, sha, tabulate, wire
from streams import MODES, read_all

COUNTS=HERE/"evidence/token_counts.json"
OUTPUT=HERE/"results/token_lengths.csv"
# The messages contain only ASCII and four additional letters. Python's
# [^\W\d_] is enough for this restricted alphabet, without a Unicode package.
LLAMA=re.compile(
    r"(?i:'(?:s|d|m|t|ll|ve|re))|(?:[^\w\r\n]|_)?[^\W\d_]+"
    r"|[0-9]{1,3}| ?(?:[^\s\w]|_)+[\r\n]*|\s*[\r\n]+|\s+(?!\S)|\s+"
)
GEMMA=re.compile(r"[^\n]+|\n+")


def byte_map():
    # GPT-style byte alphabet. Keep printable bytes and assign consecutive
    # code points to all remaining values in ascending byte order.
    special = iter(range(256,512))
    return tuple(chr(i if 33<=i<=126 or 161<=i<=172 or 174<=i<=255 else next(special))
                 for i in range(256))


BYTE=byte_map()


def clean_phrase(name,code):
    # Only simple literal string constants of the pinned Go sources are read.
    match,=re.findall(r'^\s*'+name+r'\s*=\s*("[^"\n]*")\s*$',code,re.M)
    return json.loads(match)


def framing(name,files):
    """Return the prefix and suffix for this particular client message."""
    if name in ("olmo","think"):
        if name=="olmo":
            code=files["olmo3.go"]
            system=(clean_phrase("olmo3DefaultSystemMessage",code)+clean_phrase("olmo3NoFunctionsMessage",code)
                    +"<functions></functions>")
        else:
            system=clean_phrase("olmo31ThinkSystemMessage",files["olmo3_think.go"])
        return ("<|im_start|>system\n"+system+"<|im_end|>\n<|im_start|>user\n",
                "<|im_end|>\n<|im_start|>assistant\n"+("<think>" if name=="think" else ""))
    if name=="rnj":
        # No tools or system supplied by the client. The Go template puts
        # an unconditional system introduction before the user header.
        intro,tail=files["rnj.template"].split("{{- if .System }}")
        user="<|start_header_id|>user<|end_header_id|>\n"
        gen="<|start_header_id|>assistant<|end_header_id|>\n"
        require(user+"{{ .Content }}<|eot_id|>" in tail and gen in tail,"Rnj template structure")
        return intro.rstrip()+"<|eot_id|>"+user,"<|eot_id|>"+gen
    require(name=="gemma","unsupported wrapper")
    return "<bos><|turn>user\n","<turn|>\n<|turn>model\n"


class CounterBPE:
    """Only the two BPE conventions found in the four header projections."""
    def __init__(self,tok):
        get=lambda x:tok["tokenizer.ggml."+x]
        self.gemma=get("model")=="gemma4"
        require(self.gemma or (get("model")=="gpt2" and get("pre")=="llama-bpe"),"unsupported BPE")
        self.auto=int(get("add_bos_token"))
        require(self.auto==int(self.gemma) and not tok.get("tokenizer.ggml.add_eos_token"),"boundary flags")
        tokens=get("tokens")
        self.vocab=set(tokens)
        specials={s for s,t in zip(tokens,get("token_type"),strict=True) if t in (2,3,4)}
        require("" not in specials,"empty special token")
        self.special=re.compile("("+"|".join(map(re.escape,sorted(specials,key=lambda s:(-len(s),s))))+")")
        self.rank={}
        for i,rule in enumerate(get("merges")):
            self.rank.setdefault(rule,i)
        self.memo={}

    def count_piece(self,word):
        if word in self.memo:
            return self.memo[word]
        source=word
        if not self.gemma:
            word="".join(BYTE[i] for i in word.encode())
        if (not self.gemma or not word.strip("\n")) and word in self.vocab:
            result=1
        else:
            # Repeatedly fuse the leftmost adjacent pair of minimum rank.
            # Rebuild the candidate list for clarity. The longest pieces are
            # individual lines and cached strings are shared within a profile.
            pieces=list(word)
            while len(pieces)>1:
                best,pos=None,-1
                for i in range(len(pieces)-1):
                    v=self.rank.get(pieces[i]+" "+pieces[i+1])
                    if v is not None and (best is None or v<best):
                        best,pos=v,i
                if pos<0:
                    break
                pieces[pos:pos+2]=[pieces[pos]+pieces[pos+1]]
            require(all(s in self.vocab for s in pieces),"unsupported vocabulary fallback")
            result=len(pieces)
        self.memo[source]=result
        return result

    def count(self,text):
        require(all(ord(c)<128 or c in "ßאב中" for c in text),"outside checked alphabet")
        total=self.auto
        for i,s in enumerate(self.special.split(text)):
            if i%2:
                total+=1
            elif s:
                if self.gemma:
                    s=s.replace(" ","▁")
                parts=(GEMMA if self.gemma else LLAMA).findall(s)
                require("".join(parts)==s,"pretokenizer gap")
                total+=sum(map(self.count_piece,parts))
        return total


def completion_prefix(name,prefix,adds_bos):
    """Ollama completionPrompt, restricted to these four renderer outputs."""
    if name=="gemma":
        require(adds_bos and prefix.startswith("<bos>"),"Gemma beginning-of-sequence marker")
        return prefix.removeprefix("<bos>")
    require(not adds_bos and not prefix.startswith("<bos>"),"unexpected beginning marker")
    return prefix


def identity(rows):
    return sha(wire([[d.index,d.task.uid(),d.prompt,d.request] for d in rows]))


def measure(folder,panel,bank):
    files=read_sources(folder/"source_text")
    observed=decode(BLOBS.read_bytes())
    captured=dict(utc=datetime.now(timezone.utc).isoformat(),headers=file_hash(BLOBS),
                  sources=file_hash(SOURCE),lanes={})
    for name,receipt in zip(NAMES,observed,strict=True):
        same,tok=header(folder/"headers",name)
        for label in ("started","ended"):
            same[label]=receipt[label]
        require(same==receipt,"changed prefix "+name)
        counter=CounterBPE(tok)
        before,after=framing(name,files)
        # After comparing the original predictions, verify the release's
        # actual one-marker path by re-counting the stripped renderer text.
        trimmed=completion_prefix(name,before,counter.auto)
        require("strings.TrimPrefix(prompt, leadingBOS)" in files["llama_server.go"],
                "completion marker source")
        for mode,profiles in MODES.items():
            if name not in profiles:
                continue
            rows=list(bank[mode,name].values())
            observed_counts=[]
            for d,(case,text) in zip(rows,schedule(panel,mode),strict=True):
                require(d.task==case and d.prompt==sha(text.encode()) and text.strip()==text,"message identity")
                # Gemma's renderer includes an explicit <bos>. With automatic
                # special tokens enabled there is one additional marker.
                both=counter.count(before+text+after)
                if name=="gemma":
                    require(counter.count(trimmed+text+after)==both-1,"alternative count")
                observed_counts.append([counter.count(text),both])
            captured["lanes"][mode+"/"+name]=dict(identity=identity(rows),counts=observed_counts,
                                                   framing=sha(wire([before,after])))
            print("Rebuilt",name,mode,len(rows),flush=True)
        del counter,tok
        gc.collect()
    return captured


def histogram(diffs):
    return " ".join(f"{n}:{count}" for n,count in sorted(Counter(diffs).items()))


def compare(data,bank):
    require(data["headers"]==file_hash(BLOBS) and data["sources"]==file_hash(SOURCE),"model sources")
    require(set(data["lanes"])=={a+"/"+b for a,b in bank},"profile roster")
    wrappers={}
    for mode,name in sorted(bank):
        lane=data["lanes"][mode+"/"+name]
        rows=list(bank[mode,name].values())
        require(lane["identity"]==identity(rows),"lane identity")
        require(re.fullmatch("[0-9a-f]{64}",lane["framing"]) and
                wrappers.setdefault(name,lane["framing"])==lane["framing"],"framing")
        bare,framed,explicit=[],[],[]
        pair=wire_equal=count_equal=answer_equal=0
        for d,(a,b) in zip(rows,lane["counts"],strict=True):
            require(type(a)==type(b)==int and 0<a<b<4096 and d.ended and d.prompt_tokens>0,
                    "count or state")
            bare.append(d.prompt_tokens-a)
            framed.append(d.prompt_tokens-b)
            if name=="gemma":
                explicit.append(d.prompt_tokens-(b-1))
            if mode=="repeat":
                base=bank["main",name][d.task]
                pair+=1
                wire_equal+=int(d.request==base.request)
                count_equal+=int(d.prompt_tokens==base.prompt_tokens)
                answer_equal+=int(d.raw==base.raw)
        yield dict(mode=mode,profile=name,n=len(rows),invalid=sum(d.state=="invalid" for d in rows),
                   min_recorded=min(d.prompt_tokens for d in rows),max_recorded=max(d.prompt_tokens for d in rows),
                   bare_matches=bare.count(0),bare_residuals=histogram(bare),
                   framed_matches=framed.count(0),framed_residuals=histogram(framed),
                   gemma_explicit_only_matches=explicit.count(0) if explicit else "",
                   gemma_explicit_only_residuals=histogram(explicit),
                   runner_matches=(explicit if name=="gemma" else framed).count(0),
                   runner_residuals=histogram(explicit if name=="gemma" else framed),
                   repeats=pair,wire_equal=wire_equal if pair else "",count_equal=count_equal if pair else "",
                   raw_equal=answer_equal if pair else "")


def overview(rows):
    def total(field,selection=rows):
        return sum(r[field] for r in selection)
    gemma=[r for r in rows if r["profile"]=="gemma"]
    repeated=[r for r in rows if r["mode"]=="repeat"]
    receipts=decode(BLOBS.read_bytes())
    return dict(total=total("n"),bare=total("bare_matches"),both=total("framed_matches"),
                runner=total("runner_matches"),gemma=total("n",gemma),
                gemma_one=total("gemma_explicit_only_matches",gemma),gemma_two=total("framed_matches",gemma),
                repeat=total("repeats",repeated),wire_equal=total("wire_equal",repeated),
                length_equal=total("count_equal",repeated),raw_equal=total("raw_equal",repeated),
                tokenizer_profiles=len(receipts),ranges=sum(len(x["ranges"]) for x in receipts),
                max_main=max(r["max_recorded"] for r in rows if r["mode"]=="main"))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scratch",type=Path,help="verify predictions from headers and source_text in this directory")
    p.add_argument("--capture",type=Path,help="save initial count predictions in an unused file")
    p.add_argument("--write",action="store_true",help="write the derived public comparison table")
    args=p.parse_args()
    require(not args.capture or (args.scratch and not args.capture.exists()),"initial capture only")
    with Source() as src:
        panel=clients(src)
        bank,_,_=read_all(src,panel)
    if args.scratch:
        fresh=measure(args.scratch,panel,bank)
        if args.capture:
            with args.capture.open("xb") as f:
                f.write(wire(fresh)+b"\n")
            return
        saved=decode(COUNTS.read_bytes())
        fresh["utc"]=saved["utc"]
        require(fresh==saved,"changed predictions")
    data=decode(COUNTS.read_bytes())
    rows=list(compare(data,bank))
    render(OUTPUT,tabulate(rows),args.write)
    render(HERE/"results/length_summary.json",pretty(overview(rows)),args.write)
    print(sum(r["n"] for r in rows),"journal lengths,",sum(r["framed_matches"] for r in rows),
          "framed matches with automatic markers,",sum(r["bare_matches"] for r in rows),"bare matches.")
    print(sum(r["runner_matches"] for r in rows),"matches with completion-time marker handling.")
    print("A length match cannot establish the identity of the served tokens.")


if __name__=="__main__":
    main()
