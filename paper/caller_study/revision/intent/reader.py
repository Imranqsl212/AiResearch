"""Read archived output projections with a pinned decoder and no file writes."""
import sys
from pathlib import Path
import runpy
import json
import math

def typed(x):
    if isinstance(x,dict):
        return ['dict',[[typed(k),typed(v)] for k,v in x.items()]]
    if isinstance(x,list):
        return ['list',[typed(v) for v in x]]
    if isinstance(x,bytes):
        return ['bytes',x.hex()]
    if isinstance(x,float) and not math.isfinite(x):
        return ['float',repr(x)]
    return [type(x).__name__,x]

def reject(text):
    raise ValueError('nonfinite')

def result(candidate,decoder):
    if candidate[0]!='ok':
        return ['encoder_error',candidate[1]]
    try:
        v=decoder(candidate[1])
    except (ValueError,TypeError,OverflowError) as exc:
        return ['decoder_error',type(exc).__name__]
    return ['value',typed(v)]

def main(data):
    isolate=runpy.run_path(str(Path(__file__).with_name('isolated.py')))['isolate']
    flag=isolate([(Path.cwd()/'pure.zip').resolve()])
    import msgpack
    from msgpack.fallback import unpackb
    assert msgpack.unpackb is unpackb and msgpack.__version__=='1.1.2'
    methods={'msgpack':{'unpackb':lambda h:unpackb(bytes.fromhex(h)),
                        'raw_bytes':lambda h:unpackb(bytes.fromhex(h),raw=True)},
             'simplejson':{'strict_json':lambda x:json.loads(x,parse_constant=reject),
                           'python_json':json.loads}}
    rows=[]
    for item in data:
        for mode,fn in methods[item['package']].items():
            v,w=item['candidates']
            a,b=result(v,fn),result(w,fn)
            rows.append(dict(group=item['group'],package=item['package'],probe=item['probe'],decoder=mode,
                     before_status=a[0],after_status=b[0],wire_changes=int(v!=w),read_changes=int(a!=b),
                     before=json.dumps(a,ensure_ascii=True,separators=(',',':')),
                     after=json.dumps(b,ensure_ascii=True,separators=(',',':'))))
    return dict(version=msgpack.__version__,isolation=flag,python=sys.version.split()[0],results=rows)

if __name__=='__main__':
    print(json.dumps(main(json.load(sys.stdin)),allow_nan=False))
