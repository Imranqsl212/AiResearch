"""Build per-revision facts without importing, writing or executing repository files.

Use only public GitHub tar.gz snapshots. Each pass streams regular Python files.
The score comparison runs separately and never participates in acquisition.
"""
from __future__ import annotations
import ast
from collections import Counter
import gzip
from hashlib import sha256
import io
import json
from pathlib import PurePosixPath
import re
import sys
import tarfile
import tokenize
import warnings

from . import literal_calls as calls, links
from ..extension import crosscheck, external as old

MIB=1024**2
MAX_PY=MIB//2
PARSE_ERRORS=(SyntaxError,ValueError,RecursionError,OverflowError,UnicodeError,LookupError)
EXCLUDE=(TypeError,ValueError,OverflowError,SyntaxError,RecursionError)
LIMITS={"tests":64*MIB, "other":64*MIB}
INDEX={"tests":True, "other":False}


class Oversize(Exception):
    pass


def serialize(obj):
    return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(",",":"),
                      allow_nan=False).encode("utf8")


def file_hash(path):
    with path.open("rb") as stream:
        return __import__("hashlib").file_digest(stream,"sha256").hexdigest()


def source_data(raw):
    # Tokenizer encoding matches CPython. Normalize line endings but retain the
    # original octets for digests. AST positions count UTF-8 bytes.
    encoding,_=tokenize.detect_encoding(io.BytesIO(raw).readline)
    text=raw.decode(encoding).replace("\r\n","\n").replace("\r","\n")
    offsets=[0]
    for line in text.split("\n"):
        offsets.append(offsets[-1]+len(line.encode("utf8"))+1)
    return text,offsets


def new_facts():
    return dict(files=[],issues=[],A={},B={},C={})


def assertion_features(raw):
    value=old.decode(raw)
    return dict(payload=old.group(value),L=int(old.legacy(value)!=raw),C=int(old.compact(value)!=raw))


def request_features(raw):
    summary=old.score_b("",raw,1)
    return {k:v for k,v in summary.items() if k not in ("repo","fixture","occurrences")}


def extract_file(source, path, digest, subset, data, checksets, counter):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            # Preserve the first protocol's byte-source parser.
            tree=ast.parse(source,filename=path)
            _,offsets=source_data(source)
    except PARSE_ERRORS as exc:
        data["issues"].append([path,digest,type(exc).__name__])
        counter["parse_failures"]+=1
        return
    hits=[]
    matches=[]
    if subset=="tests":
        crosscheck.collect(tree,checksets)
        linked=links.contexts(tree)
        for panel,kind,expr in old.candidates(tree):
            counter[panel+"_candidates"]+=1
            try:
                raw=old.expected(expr) if panel=="A" else old.request(expr)
            except EXCLUDE:
                counter[panel+"_excluded"]+=1
                continue
            key=old.sha(raw)
            if key not in data[panel]:
                data[panel][key]=(assertion_features if panel=="A" else request_features)(raw)
            hits.append([panel,expr.lineno,expr.col_offset,kind,key])
            if panel=="A" and id(expr) in linked:
                matches.append([expr.lineno,expr.col_offset,key,*links.tag(linked[id(expr)])])
            counter[panel+"_occurrences"]+=1
    for panel, node, result in calls.scan(tree,offsets,counter):
        if panel=="C":
            api,key,sensitive=result
            value=dict(api=api,diff=sensitive)
            if data["C"].setdefault(key,value)!=value:
                raise ValueError("Inconsistent literal key")
        else:
            api,key="json.dumps",result
        hits.append([panel,node.lineno,node.col_offset,api,key])
        counter[panel+"_occurrences"]+=1
    if hits:
        data["files"].append(dict(path=path,sha256=digest,subset=subset,sites=sorted(hits),
                                  links=sorted(matches)))


def verify_facts(data):
    c=data["coverage"]
    for panel in ("A","B"):
        if c.get(panel+"_candidates",0) != c.get(panel+"_occurrences",0)+c.get(panel+"_excluded",0):
            raise ValueError("panel attrition")
    if c.get("resolved",0) != (c.get("literal_calls",0)+sum(v for k,v in c.items()
                                                             if k.startswith("exclude_"))):
        raise ValueError("call attrition")
    sizes=Counter(hit[0] for f in data["files"] for hit in f["sites"])
    for panel in "ABCD":
        if sizes[panel]!=c.get(panel+"_occurrences",0):
            raise ValueError("site totals")
    for panel in "ABC":
        values={hit[4] for f in data["files"] for hit in f["sites"] if hit[0]==panel}
        if values!=set(data[panel]):
            raise ValueError("unmatched feature")


def walk(archive, subset, data, hook, skip_source=False):
    """Stream a path class. Test source is processed before the non-test pass."""
    counts=Counter()
    checks={"A":set(),"B":set()}
    files={}
    with gzip.open(archive,"rb") as zipped, tarfile.open(fileobj=zipped,mode="r|") as tar:
        commit=tar.pax_headers.get("comment","")
        if not re.fullmatch("[a-f0-9]{40}|[a-f0-9]{64}",commit):
            raise ValueError("Missing archive commit")
        for i,member in enumerate(tar):
            if i%256==0:
                if hook:
                    hook()
                tar.members.clear()
            if member.offset_data + member.size > 1024*MIB or i>=300000:
                raise Oversize("archive_safety_limit")
            if not member.isfile() or not member.name.endswith(".py"):
                continue
            path=member.name.partition("/")[2]
            if not path or PurePosixPath(path).is_absolute() or ".." in PurePosixPath(path).parts:
                raise ValueError("Unexpected archive path")
            if old.file_ok(path)!=INDEX[subset]:
                continue
            if member.size>MAX_PY:
                counts["files_oversize"]+=1
                continue
            if path in files:
                raise ValueError("Duplicate member")
            counts["files"]+=1
            counts["source_bytes"]+=member.size
            if counts["source_bytes"]>LIMITS[subset]:
                raise Oversize(subset+"_limit")
            with tar.extractfile(member) as f:
                source=f.read()
            if len(source)!=member.size:
                raise ValueError("Incomplete regular file")
            files[path]=digest=old.sha(source)
            if not skip_source:
                extract_file(source,path,digest,subset,data,checks,counts)
            if hook:
                hook()
    if not skip_source and subset=="tests":
        if any(set(data[k])!=checks[k] for k in ("A","B")):
            raise ValueError("Crosscheck disagreement")
    return commit,counts,old.sha(serialize(sorted(files.items())))


def extract(archive,hook=None):
    if sys.version_info[:2]!=(3,11):
        raise RuntimeError("Use CPython 3.11")
    if archive.stat().st_size>32*MIB:
        raise Oversize("compressed_limit")
    parts={}
    result=new_facts()
    for subset in INDEX:
        data=new_facts()
        try:
            commit,counts,digest=walk(archive,subset,data,hook)
        except Oversize as exc:
            if str(exc)!="other_limit":
                raise
            parts[subset]=dict(omitted=True)
            continue
        data["coverage"]=dict(counts)
        verify_facts(data)
        if "commit" in result and result["commit"]!=commit:
            raise ValueError("Snapshot changed")
        result["commit"]=commit
        for key in ("A","B","C"):
            result[key].update(data[key])
        for key in ("files","issues"):
            result[key].extend(data[key])
        parts[subset]=dict(omitted=False,sha256=digest,**counts)
        del data
    result["coverage"]=parts
    result["files"].sort(key=lambda row:row["path"])
    result["issues"].sort()
    return result
