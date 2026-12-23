"""Resolve a conservative set of literal calls, never evaluate source expressions.

Import aliases are trusted only for a direct, unconditional module-level import
with no competing binding of the name anywhere in that file. This intentionally
sacrifices recall even for harmless rebinding in unrelated scopes.
"""
from __future__ import annotations
import ast
from collections import Counter
from hashlib import sha256
import math

from ...operations import OPS
from ..extension.external import unique, valid

APIS = ("json.dumps", "html.escape", "base64.b64encode", "shlex.split",
        "urllib.parse.parse_qsl", "io.StringIO", "builtins.sorted",
        "unicodedata.normalize", "itertools.accumulate", "statistics.quantiles")
OPERATIONS = {op.api:op for op in OPS if op.api in APIS}
if set(OPERATIONS) != set(APIS):
    raise ValueError("Unknown operation")
FIRST = {"json.dumps":"obj", "html.escape":"s", "base64.b64encode":"s",
         "shlex.split":"s", "urllib.parse.parse_qsl":"qs", "io.StringIO":"initial_value",
         "statistics.quantiles":"data"}
SECOND = {"html.escape","base64.b64encode","shlex.split","urllib.parse.parse_qsl","io.StringIO"}
JSON_KW = set("skipkeys ensure_ascii check_circular allow_nan cls indent separators default sort_keys".split())
UNSAFE = (TypeError,ValueError,OverflowError,RecursionError,SyntaxError,UnicodeError,
          ArithmeticError,IndexError)


def qualified(expr):
    path=[]
    while isinstance(expr,ast.Attribute):
        path.append(expr.attr)
        expr=expr.value
    return ((expr.id, *reversed(path)) if isinstance(expr,ast.Name) else ())


def resolve(tree):
    """Build static names and a list of direct calls. No imports from study trees."""
    top={id(n) for n in tree.body}
    names=Counter()
    imported={}
    calls=[]
    shadowed=set()
    for n in ast.walk(tree):
        if isinstance(n,ast.Call):
            path=qualified(n.func)
            if path:
                calls.append((n,path))
        elif isinstance(n,(ast.Import,ast.ImportFrom)):
            for alias in n.names:
                if alias.name=="*":
                    return [],"wildcard"
                root=alias.asname or alias.name.split(".")[0]
                names[root]+=1
                if id(n) in top:
                    if isinstance(n,ast.Import):
                        imported[root]=(alias.name if alias.asname else root,n.lineno)
                    elif not n.level:
                        imported[root]=(n.module+"."+alias.name,n.lineno)
        elif isinstance(n,ast.Name) and isinstance(n.ctx,(ast.Store,ast.Del)):
            names[n.id]+=1
        elif isinstance(n,ast.arg):
            names[n.arg]+=1
        elif isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            names[n.name]+=1
        elif isinstance(n,(ast.ExceptHandler,ast.MatchAs,ast.MatchStar)) and n.name:
            names[n.name]+=1
        elif isinstance(n,ast.MatchMapping) and n.rest:
            names[n.rest]+=1
        elif isinstance(n,ast.Attribute) and isinstance(n.ctx,(ast.Store,ast.Del)):
            shadowed.add(qualified(n))
    resolved=[]
    for call, path in calls:
        root = path[0]
        if root=="sorted" and names["sorted"]==0:
            prefix, line="builtins.sorted",0
        elif root in imported and names[root]==1:
            prefix, line=imported[root]
        else:
            continue
        if call.lineno<=line or any(path[:i] in shadowed for i in range(1,len(path)+1)):
            continue
        full=".".join((prefix,*path[1:]))
        if full in OPERATIONS:
            resolved.append((full,call))
    return resolved,None


class Skip(ValueError):
    pass


def need(test, reason):
    if not test:
        raise Skip(reason)


def literal(node):
    """Allow small trees of simple literals. No evaluation of user code."""
    stack=[(node,1)]
    count=0
    allowed=(ast.Constant,ast.UnaryOp,ast.UAdd,ast.USub,ast.Dict,ast.List,ast.Tuple,ast.Load)
    while stack:
        n,level=stack.pop()
        count+=1
        need(level<=12 and count<=256,"expression_budget")
        need(isinstance(n,allowed),"nonliteral")
        if isinstance(n,ast.Constant):
            val=n.value
            need(type(val) in (str,bytes,int,float,bool,type(None)),"value_type")
            if type(val) is int:
                need(abs(val)<2**63,"numeric_budget")
            if type(val) is float:
                need(math.isfinite(val) and abs(val)<1e50,"numeric_budget")
            if type(val) in (str,bytes):
                need(len(val)<=4096,"literal_budget")
        elif isinstance(n,ast.Dict):
            need(all(isinstance(k,ast.Constant) and type(k.value)==str for k in n.keys),
                 "object_keys")
            unique((k.value,None) for k in n.keys)
        stack.extend((child,level+1) for child in ast.iter_child_nodes(n))
    return ast.literal_eval(node)


def parse_args(api, call):
    need(not any(isinstance(x,ast.Starred) for x in call.args),"unpacking")
    keys=unique((k.arg,k.value) for k in call.keywords)
    need(None not in keys,"unpacking")
    args=call.args[:]
    if api=="unicodedata.normalize":
        need(not keys and len(args)==2,"unsupported_arguments")
        keys["form"]=args.pop(0)
    if args:
        arg=args.pop(0)
        need(FIRST.get(api) not in keys,"duplicate_input")
    else:
        need(api in FIRST and FIRST[api] in keys,"missing_input")
        arg=keys.pop(FIRST[api])
    if args:
        option=OPERATIONS[api].option
        need(api in SECOND and len(args)==1 and option not in keys,"unsupported_arguments")
        keys[option]=args[0]
    return arg,keys


def ascii_choice(options):
    """True, False or omitted on calls with an object, no unpacking or custom cls."""
    need(set(options)<=JSON_KW,"unknown_keyword")
    if "cls" in options:
        need(isinstance(options["cls"],ast.Constant) and options["cls"].value is None,
             "custom_encoder")
    if "ensure_ascii" not in options:
        return "omitted"
    node=options["ensure_ascii"]
    need(isinstance(node,ast.Constant) and type(node.value) is bool,"dynamic_setting")
    return str(node.value)


def typed_input(api,x):
    if api=="json.dumps":
        valid(x)
        # Lone surrogates are outside the UTF-8 text domain.
        OPERATIONS[api].run(x,False).encode("utf-8")
    elif api=="base64.b64encode":
        need(type(x) is bytes,"input_type")
    elif api in ("builtins.sorted","itertools.accumulate","statistics.quantiles"):
        need(type(x) in (list,tuple) and len(x)<=64,"sequence")
        need(len(set(map(type,x)))<=1,"mixed_types")
        types=(str,bytes,int,float) if api=="builtins.sorted" else (int,float)
        need(all(type(i) in types for i in x),"element_type")
        need(api!="statistics.quantiles" or len(x)>=2,"too_short")
        x=tuple(x)
    else:
        need(type(x) is str,"input_type")
        x.encode("utf-8")
    return x


def evaluate(api,call,arg,options,source_lines):
    # CPython locations count UTF-8 bytes. Reconstruct the span without reading
    # the entire file once per call, even for long translated strings.
    a,b=call.lineno-1,call.end_lineno-1
    size=(call.end_col_offset-call.col_offset+source_lines[b]-source_lines[a])
    need(0<size<=4096,"expression_size")
    opts=options.copy()
    op=OPERATIONS[api]
    if api=="statistics.quantiles" and "n" in opts:
        n=literal(opts.pop("n"))
        need(type(n)==int and n==4,"quantile_count")
    if op.option in opts:
        v=literal(opts.pop(op.option))
        need(any(type(v) is type(setting) and v==setting for setting in op.values),
             "option_outside_pair")
    need(not opts,"extra_options")
    x=typed_input(api,literal(arg))
    key=repr(x)
    need(key not in {repr(v) for v in (op.sample,*op.tests)},"old_input")
    first=op.result(x,0)
    second=op.result(x,1)
    digest=sha256((api+"\0"+key).encode("utf-8")).hexdigest()
    return digest, int(first!=second)


def scan(tree, source_lines, counts):
    calls,problem=resolve(tree)
    if problem:
        counts["wildcard_files"]+=1
    for api,call in calls:
        counts["resolved"]+=1
        try:
            arg,opts=parse_args(api,call)
            if api=="json.dumps":
                counts["json_resolved"]+=1
                try:
                    value=ascii_choice(opts)
                    yield "D",call,value
                    counts["json_settings"]+=1
                except UNSAFE:
                    counts["json_unusable"]+=1
            result=evaluate(api,call,arg,opts,source_lines)
        except Skip as exc:
            counts["exclude_"+str(exc)] += 1
        except UNSAFE:
            counts["exclude_validation"] += 1
        else:
            counts["literal_calls"]+=1
            yield "C",call,(api,*result)
