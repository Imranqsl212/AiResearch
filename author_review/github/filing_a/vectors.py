"""Deterministic tokenizer parity fixtures. Do not send these strings to a model."""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import artifacts
from artifacts import m
sys.path.pop(0)


def cases():
    rows=m.messages(**artifacts.task())
    rows.update(whitespace='\t \r\n  \n foo\t  01234567\r\n',
                escaped=json.dumps({'value':'"\\abc\n\tλ', 'ok':True}, separators=(',',':')),
                unicode='Å é e\u0301 中 אב π ١٢٣ ９ ² Ⅲ → 🌎\u00a0x',
                marker_edges='word<|im_end|>\n<|im_start|>user\nword')
    return rows


def reference(meta):
    # Deliberately slow left-to-right scan, independent of the production heap.
    vocab=meta['tokenizer.ggml.tokens']
    ids={s:i for i,s in enumerate(vocab)}
    specials=[v for v,k in zip(vocab, meta['tokenizer.ggml.token_type'], strict=True)
              if k in (2,3,4)]
    boundary=re.compile('('+'|'.join(map(re.escape,sorted(specials,key=lambda s:(-len(s),s))))+')')
    rank={pair:i for i,pair in reversed(list(enumerate(meta['tokenizer.ggml.merges'])))}

    @lru_cache(maxsize=4096)
    def merge(value):
        word=''.join(m.BYTE[b] for b in value.encode())
        if word in ids:
            return [ids[word]]
        parts=list(word)
        while len(parts)>1:
            edges=[(rank[p],i) for i,(a,b) in enumerate(zip(parts,parts[1:]))
                   if (p:=a+' '+b) in rank]
            if not edges:
                break
            _,i=min(edges)
            parts[i:i+2]=[parts[i]+parts[i+1]]
        return [ids[p] for p in parts]

    def tokenize(body):
        result=[]
        for i,text in enumerate(boundary.split(body)):
            if i%2:
                result.append(ids[text])
                continue
            shadow=''.join(map(m._shadow,text))
            for match in m.SPLIT.finditer(shadow):
                result.extend(merge(text[match.start():match.end()]))
        return result
    return tokenize


def check(meta,frame):
    m.require(m.sha(m.wire(meta))==m.PIN['tokenizer_info'] and m.sha(m.wire(frame))==m.FRAME,
              'wrong fixture inputs')
    reference_ids=reference(meta)
    fast=m._Counter(meta)
    result={}
    inputs=cases()
    prefix,suffix=frame
    fixed=len(reference_ids(prefix+suffix))
    for limit in (8167,8168,8169):
        inputs[str(limit)]=' z'*(limit-fixed)
    for name,msg in inputs.items():
        raw=prefix+msg+suffix
        ids=reference_ids(raw)
        n=fast.count(raw)
        m.require(n==len(ids), 'count divergence')
        if name in ('8167','8168','8169'):
            m.require(n==int(name), 'boundary vector drift')
        result[name]=dict(wrapped_sha256=m.sha(raw.encode()), tokens=n,
                          ids_sha256=m.sha(m.wire(ids)))
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('prefix',type=Path)
    args=p.parse_args()
    meta=artifacts.tokenizer((args.prefix/'header').read_bytes())
    frame=artifacts.framing((args.prefix/'olmo3.go').read_bytes())
    print(json.dumps(check(meta,frame),indent=2,sort_keys=True))
