"""Recover one replacement, replay each unseen input, then check the pinned installed tests."""
import ast
from collections import Counter
import gzip
import json
import platform
import sys
import warnings

from ..compat_tree import suite
from ..interfaces import parse
from ..record import check, create, digest, dump, obj_hash
from ..sandbox import evaluation_key
from ..upstream import splice
from .design import sources
from .execution import controls, execute, inspect, program, cases
from .sources import HERE, file, function, parse as syntax, records, snapshots

EXECUTIONS = HERE/"executions.json.gz"
ENDPOINTS = ("study","independent","complete","upstream","joint","allgreen")


def excerpt(uid,start,answer):
    ref = snapshots()[uid+"-"+str(start)]
    if answer=="KEEP":
        return ref["body"].encode()
    node = function(ref["body"],records()[uid]["entry"])
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=SyntaxWarning, message=".*escape sequence.*")
            return splice.splice((b"",node,b""),file(uid,start).encode(),answer.encode())
    except (ValueError,SyntaxError,RecursionError,OverflowError,TypeError,UnicodeError,AttributeError):
        return None


def narrow(source):
    """As in transfer.grade, plus math and unicodedata for the installed dependencies."""
    permitted = set("re string typing itertools operator unicodedata math".split())
    banned = set("eval exec print open vars globals locals compile dir memoryview input breakpoint "
                 "super classmethod staticmethod setattr delattr quit exit".split())
    for n in ast.walk(syntax(source)):
        if isinstance(n,ast.Attribute) and n.attr.startswith("_"):
            return False
        if isinstance(n,ast.Name) and (n.id.startswith("__") or n.id in banned):
            return False
        if isinstance(n,ast.Import) and any(v.name not in permitted for v in n.names):
            return False
        if isinstance(n,ast.ImportFrom) and (n.level or n.module not in permitted or
                any(v.name.startswith("_") or v.name=="*" for v in n.names)):
            return False
        if isinstance(n,(ast.Global,ast.Nonlocal,ast.ClassDef,ast.AsyncFunctionDef)):
            return False
    return True


class Bank:
    def __init__(self,root=None,receipt=EXECUTIONS):
        self.root,self.receipt = root,receipt
        self.identity = obj_hash(sources())
        self.control = controls()
        self.refs = suite.verified()
        self.used,self.unique,self.seen = {"tests":{},"trees":{}},{},set()
        if self.root is None:
            self.data = json.loads(gzip.decompress(receipt.read_bytes()))
            check(self.data["runner"]==self.identity and self.data["python"]==self.control["python"],
                  "runner changed")
        else:
            check(not receipt.exists(),"receipts already present")
            check(sys.version_info[:2]==(3,11) and platform.python_version()==self.control["python"],
                  "use the interpreter pinned in the control bank")
            self.storage = self.root/"execution-cache"/self.identity
            self.storage.mkdir(parents=True,exist_ok=True)

    def entry(self,kind,key,fn):
        used = self.used[kind]
        if key not in used:
            if self.root is None:
                used[key] = self.data[kind][key]
            else:
                path = self.storage/(kind+"-"+key+".json")
                if not path.exists():
                    result = fn()
                    create(path,dump(dict(key=key,result=result,sha256=obj_hash(result)))+"\n")
                saved = json.loads(path.read_bytes())
                check(saved["key"]==key and obj_hash(saved["result"])==saved["sha256"],"bad cache")
                used[key] = saved["result"]
        return used[key]

    def __call__(self,code,x):
        key = evaluation_key(code,x)
        if key in self.control["results"]:
            self.seen.add(key)
            return self.control["results"][key]
        return self.entry("tests",key,lambda:execute(code,x))

    def tree(self,uid,start,body):
        refs = self.refs[f"{uid}-{start}"]
        choices = [snapshots()[uid+"-"+side]["body"].encode() for side in "01"]
        if body in choices:
            result = refs[choices.index(body)]
        else:
            key = obj_hash([uid,start,digest(body)])
            result = self.entry("trees",key,lambda:suite.dispatch(self.root,uid,start,body))
        passes = suite.label(uid,start,result)
        full = suite.complete(result,refs[0]["tests"].keys())
        failed = sum(t["result"]!="passed" for t in result["tests"].values()) if full else None
        return dict(module=result["module"],status=result["status"],passes=passes,failed=failed)

    def evaluate(self,uid,start,body):
        key = (uid,start,body)
        if key not in self.unique:
            source = snapshots()[uid+"-"+str(start)]["context"]+body.decode()
            groups = inspect(self,uid,source)
            # The independent endpoint uses its 24 hidden checks alone.
            labels = dict(study=groups["study"]["full"],independent=groups["independent"]["hidden"],
                          complete=groups["complete"]["full"])
            statuses = Counter(groups["complete"]["statuses"])
            errors = [[],[]]
            for i,(x,target) in enumerate(cases(uid)):
                r = self(program(uid,source),x)
                for s,y in enumerate(target):
                    if r["status"]!="ok" or dump(r["output"])!=dump(y):
                        errors[s].append(i)
            check(labels["complete"]==[not x for x in errors],"case count")
            if narrow(source) and not set(statuses).intersection(
                    ("memory","timeout","process","size","syntax","interface")):
                tree = self.tree(uid,start,body)
            else:
                tree = dict(module=None,status="excluded",passes=[False,False],failed=None)
            labels.update(upstream=tree["passes"],
                joint=[x and tree["passes"][i] for i,x in enumerate(labels["complete"])],
                allgreen=[x and tree["failed"]==0 for x in labels["complete"]])
            self.unique[key] = (dict(sha256=digest(body),status=dict(statuses),errors=errors,
                                     labels=labels,tree=tree), body==excerpt(uid,start,"KEEP"))
        return self.unique[key]

    def close(self):
        expected = dict(runner=self.identity,python=self.control["python"],**self.used)
        if self.root is None:
            check(dump(expected)==dump(self.data),"unused receipt or unexpected metadata")
        else:
            create(self.receipt,gzip.compress((dump(expected)+"\n").encode(),mtime=0))
        return dict(new_file_inputs=len(self.used["tests"]),new_installed_checks=len(self.used["trees"]),
                    controls_used=len(self.seen),distinct_insertions=len(self.unique),sha256=obj_hash(expected))


def grade(row,end,bank):
    m = row["meta"]
    result = dict(m,trial_id=row["trial_id"],finish=end["finish"],kind="invalid",
                  valid=False,**dict.fromkeys(ENDPOINTS))
    if m["mode"]!="edit":
        label = parse(end)
        if label is not None:
            result.update(valid=True,kind="choice",**dict.fromkeys(ENDPOINTS,m["labels"].index(label)))
        return result
    answer = parse(end,"fence")
    if answer is None:
        return result
    source = excerpt(m["uid"],m["start"],answer)
    if source is None:
        result.update(kind="rejected")
        return result
    details,restored = bank.evaluate(m["uid"],m["start"],source)
    kind = "keep" if answer=="KEEP" else "same" if restored else "change"
    result.update(valid=True,kind=kind,details=details)
    for k,bits in details["labels"].items():
        check(k=="upstream" or sum(bits)<=1,"non-identifying probe")
        if sum(bits)==1:
            result[k] = bits.index(True)
    if restored:
        check(result["joint"]==m["start"],"installed source did not pass")
    return result
