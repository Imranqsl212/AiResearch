"""Bind a per-client default without modifying a library or overriding explicit values."""
from inspect import Parameter, signature


def prepare(fn, name, values, policy):
    if policy not in ("keep","global","optin","compat"):
        raise ValueError("Unknown deployment")
    installed = int(policy in ("global","compat"))
    sig = signature(fn)
    parameter = sig.parameters[name]
    expected = values[installed]
    if (parameter.kind!=Parameter.POSITIONAL_OR_KEYWORD
        or type(parameter.default) is not type(expected) or parameter.default!=expected):
        raise ValueError("Unexpected installed signature")

    def route(client, args, kwargs):
        if type(client) is not int or client not in (0,1):
            raise ValueError("Missing client contract")
        supplied = sig.bind(*args,**kwargs).arguments
        add = policy in ("optin","compat") and client!=installed and name not in supplied
        bound = {**kwargs,name:values[client]} if add else kwargs
        return fn(*args,**bound),add
    return route
