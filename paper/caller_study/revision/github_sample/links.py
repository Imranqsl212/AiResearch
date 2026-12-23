"""Conservative same-suite syntax links for the secondary HTTP check."""
import ast
from ..extension import external as original


def method(node):
    if isinstance(node,ast.Await):
        node=node.value
    if (isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute)
            and node.func.attr in original.METHODS):
        return node


def pair(node):
    if isinstance(node,ast.Assert):
        c=node.test
        if isinstance(c,ast.Compare) and len(c.ops)==1 and isinstance(c.ops[0],ast.Eq):
            return c.left,c.comparators[0]
    if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call):
        c=node.value
        if getattr(c.func,"attr",getattr(c.func,"id",None)) in ("assertEqual","assertEquals"):
            return tuple(c.args[:2]) if len(c.args)>=2 else ()


def assignment(node):
    target=None
    if isinstance(node,ast.AnnAssign):
        target=node.target
    if isinstance(node,ast.Assign) and len(node.targets)==1:
        target=node.targets[0]
    if isinstance(target,ast.Name):
        return target.id,method(node.value)
    return None,None


def contexts(tree):
    linked={}
    for parent in ast.walk(tree):
        for _,suite in ast.iter_fields(parent):
            if not (isinstance(suite,list) and suite and isinstance(suite[0],ast.stmt)):
                continue
            name=origin=None
            for stmt in suite:
                sides=pair(stmt)
                if sides:
                    a,b=sides
                    for result,expected in ((a,b),(b,a)):
                        if not original.attribute(result) or not isinstance(expected,ast.Constant):
                            continue
                        receiver=result.func.value if isinstance(result,ast.Call) else result.value
                        if isinstance(receiver,ast.Name) and receiver.id==name:
                            call=origin
                            mode="assigned"
                        else:
                            call=method(receiver)
                            mode="inline"
                        if call is not None:
                            linked[id(expected)]=(mode,call)
                elif sides is None and not isinstance(stmt,ast.Assert):
                    name,origin=assignment(stmt)
    # Inline comparisons inside nested assertEqual calls also have a direct origin.
    for item in ast.walk(tree):
        if not isinstance(item,ast.Call) or len(item.args)<2:
            continue
        if getattr(item.func,"attr",getattr(item.func,"id",None)) not in ("assertEqual","assertEquals"):
            continue
        a,b=item.args[:2]
        for result,expected in ((a,b),(b,a)):
            if original.attribute(result) and isinstance(expected,ast.Constant):
                receiver=result.func.value if isinstance(result,ast.Call) else result.value
                call=method(receiver)
                if call is not None:
                    linked[id(expected)]=("inline",call)
    return linked


def tag(info):
    mode,call=info
    request_key=None
    keys=[kw for kw in call.keywords if kw.arg=="json"]
    if len(keys)==1:
        try:
            request_key=original.sha(original.request(keys[0].value))
        except (ValueError,TypeError,OverflowError,RecursionError,SyntaxError):
            pass
    return [mode,call.func.attr,call.lineno,call.col_offset,request_key]
