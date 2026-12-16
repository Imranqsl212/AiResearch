"""Evidence behind article displays, with denominators and precise scope."""
from ..record import check
from .replacements import edit_claims
from .downstream import challenge, files, delivery
from .service import offers
from .signal import field
from .portable import portable
from .diagnostics import diagnostics
from .adapters import adapters
from .callers import callers
from .location import location
from .default_history import defaults
from .pairing import fresh, paired
from .extension import extension
from .register import Registry, history, limits, empirical, grading, tools


def catalog():
    r = Registry()
    for section in (history, limits, empirical, grading, tools, edit_claims, challenge, files, delivery, offers, diagnostics, paired, fresh, adapters, field, portable, callers, location, defaults, extension):
        section(r)
    return r.items


def crosswalk(order, items=None):
    items = catalog() if items is None else items
    panels = [*order["figure"],*order["table"]]
    result = {k:[name for name,x in items.items() if k in x["display"]] for k in panels}
    check(len(panels)==len(result) and all(result.values()),"missing or ambiguous display claim")
    check(set(result)=={k for x in items.values() for k in x["display"]},"unpublished display")
    return result
