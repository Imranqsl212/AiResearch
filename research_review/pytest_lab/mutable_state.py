"""SYNTHETIC DATA. Finite observations of list and dict sharing. No project inputs."""
from math import isfinite

from evidence import need, tagged, wire


def capture(*values):
    """Preorder local numbers, no addresses. Keep live objects only in the worker.

    Conventions are for small acyclic built-in inputs. Dict insertion order counts.
    A tuple can contain a reference but its own identity is not observed.
    """
    nodes, objects = [], []
    active = set()
    count = 0

    def visit(x, depth=0):
        nonlocal count
        count += 1
        need(depth < 16 and count <= 128, "graph limit")
        kind = type(x)
        if kind is tuple:
            return ["tuple", [visit(a,depth+1) for a in x]]
        if kind is list or kind is dict:
            # Only traverse a small graph. Do not compare user objects by value.
            need(id(x) not in active, "cycle")
            for i, value in enumerate(objects):
                if value is x:
                    return ["ref", i]
            idx = len(nodes)
            need(idx < 32, "object limit")
            objects.append(x)
            nodes.append(None)
            active.add(id(x))
            if kind is list:
                nodes[idx] = ["list", [visit(a,depth+1) for a in x]]
            else:
                nodes[idx] = ["dict", [[visit(k,depth+1),visit(v,depth+1)] for k,v in x.items()]]
            active.remove(id(x))
            return ["ref", idx]
        need(x is None or any(kind is t for t in (str,bytes,bool,int,float)), "unsupported leaf")
        if kind is int:
            need(x.bit_length()<=512, "integer limit")
        elif kind is str or kind is bytes:
            need(len(x)<=256, "leaf length")
        return tagged(x)

    snapshot = dict(roots=[visit(x) for x in values], nodes=nodes)
    need(len(wire(snapshot))<=4096, "snapshot size")
    return snapshot, tuple(objects)


def restore(snapshot):
    """Reconstruct the deliberately small synthetic graphs in the parent.

    One empty container per recorded number, then fill its outgoing edges.
    Only the canonical order is admissible. No class loading or deserialization
    of executable Python objects. Not an interface for outside records.
    """
    need(type(snapshot) is dict and set(snapshot)=={"roots","nodes"}
         and type(snapshot["roots"]) is type(snapshot["nodes"]) is list
         and len(snapshot["nodes"])<=32 and len(wire(snapshot))<=4096,"snapshot")
    nodes = snapshot["nodes"]
    targets = []
    for node in nodes:
        need(type(node) is list and len(node)==2 and node[0] in ("list","dict")
             and type(node[1]) is list, "node")
        targets.append([] if node[0]=="list" else {})

    def literal(t):
        if t==["none"]:
            return None
        need(type(t) is list and len(t)==2, "token")
        name,x=t
        if name=="ref":
            need(type(x) is int and 0<=x<len(targets), "reference")
            return targets[x]
        if name=="tuple":
            need(type(x) is list, "tuple")
            return tuple(map(literal,x))
        if name=="bool" and type(x) is bool:
            return x
        need(type(x) is str, "leaf")
        if name=="int":
            return int(x)
        if name=="float":
            y=float.fromhex(x)
            need(isfinite(y), "nonfinite")
            return y
        if name=="str":
            return x
        need(name=="bytes", "tag")
        return bytes.fromhex(x)

    for (kind,edges),obj in zip(nodes,targets,strict=True):
        if kind=="list":
            obj.extend(map(literal,edges))
        else:
            for k,v in edges:
                obj[literal(k)]=literal(v)
    roots=tuple(map(literal,snapshot["roots"]))
    check,_=capture(*roots)
    need(wire(check)==wire(snapshot), "noncanonical snapshot")
    return roots


def post_state(originals, argument, result):
    """First roots refer to the entry objects in their original enumeration order."""
    at_exit,_ = capture(argument,result)
    retained,_ = capture(*originals,argument,result)
    return dict(after=at_exit, retained=retained)


def replay(record):
    """Check the exit-only projection and recover handles that predate the call."""
    need(set(record)=={"before","after","retained"}, "views")
    before,=restore(record["before"])
    roots=restore(record["retained"])
    old,x,y=roots[:-2],roots[-2],roots[-1]
    _,initial=capture(before)
    need(len(old)==len(initial)==len({id(q) for q in old})
         and all(type(a) is type(b) for a,b in zip(initial,old,strict=True)), "entry roots")
    need(wire(post_state(old,x,y))==wire({k:record[k] for k in ("after","retained")}),
         "exit projection")
    return old,x,y


def readout(probe, retained, x, y):
    """Fixed extra caller in the synthetic lab only, after final pytest teardown."""
    roots={"prior":retained, "arg":x, "out":y}

    def follow(path):
        root,*steps=path
        z=roots[root]
        for step in steps:
            z=z[step]
        return z
    write,read=probe
    if write is not None:
        dst=follow(write)
        if type(dst) is list:
            dst.append(37)
        else:
            need(type(dst) is dict, "not a writable path")
            dst["probe"]=37
    return tagged(follow(read))
