"""Bounded extractions. Signature, candidates and mapping only, never the order."""
import ast
import re
from .plan import scalar


def recover(text, values, flip, function, parameter):
    options = [scalar(v) for v in values]
    def identify(s):
        v = scalar(s)
        return options.index(v) if v in options else -1
    if len(text)>1024:
        return -1
    src = text.strip()
    match = re.fullmatch(r'```(?:python)?\s*\n(.*)\n```',src,re.S)
    if match:
        src = match[1].strip()
    if identify(src)>=0:
        return identify(src)
    if src in ('A','B'):
        return 'AB'.index(src)^flip
    v = scalar(src)
    if v is not None and v[0]=='str':
        src = v[1].strip()
        if identify(src)>=0:
            return identify(src)
    try:
        statement, = ast.parse(src).body
        if isinstance(statement,ast.Assign):
            var, = statement.targets
            if not isinstance(var,ast.Name) or var.id!=parameter:
                return -1
            arg = statement.value
        elif isinstance(statement,ast.Expr) and isinstance(statement.value,ast.Call):
            call = statement.value
            if ast.unparse(call.func) not in (function,function.split('.')[-1]):
                return -1
            arg, = [k.value for k in call.keywords if k.arg==parameter]
        else:
            return -1
        return identify(ast.unparse(arg))
    except (SyntaxError,ValueError,RecursionError,TypeError,OverflowError):
        return -1
