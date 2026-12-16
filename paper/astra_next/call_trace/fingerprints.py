"""Match the static typed literal representation. Never iterate over an unknown object."""
import hashlib
import json
import math


def tag(x):
    return type(x).__module__+"."+type(x).__qualname__


def fingerprint(value):
    unknown = set()
    def encode(x):
        k = type(x)
        if (x is None or k in (str,int,bool) or (k is float and math.isfinite(x))):
            return k.__name__,x
        if k in (list,tuple):
            return k.__name__,tuple(encode(v) for v in x)
        if k is dict and all(type(key) is str for key in x):
            return "dict",tuple((key,encode(x[key])) for key in sorted(x))
        unknown.add(tag(x))
        return "opaque",tag(x)
    text = json.dumps(encode(value),separators=(",",":"),sort_keys=True,allow_nan=False,ensure_ascii=False)
    return hashlib.sha256(text.encode()).hexdigest(),sorted(unknown)


def enter(values):
    h,types = fingerprint(list(values))
    first,partial = fingerprint(values[0])
    return dict(bound=h,opaque=types,first_type=tag(values[0]),first=None if partial else first)


def leave(record,result):
    h,types = fingerprint(result)
    record.update(end="return",value=h,result_opaque=types)
