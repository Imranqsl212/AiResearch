"""Evidence behind article displays, with denominators and precise scope."""
from ..record import check
from .register import Registry, history, limits, empirical, grading, tools


def catalog():
    r = Registry()
    for section in (history, limits, empirical, grading, tools):
        section(r)
    return r.items


def crosswalk(order, items=None):
    items = catalog() if items is None else items
    panels = [*order["figure"],*order["table"]]
    result = {k:[name for name,x in items.items() if k in x["display"]] for k in panels}
    check(len(panels)==len(result) and all(result.values()),"missing or ambiguous display claim")
    check(set(result)=={k for x in items.values() for k in x["display"]},"unpublished display")
    return result
