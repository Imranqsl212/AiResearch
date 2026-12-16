"""Disjoint classification of the admitted insertion. Only parse text, never import it."""
import ast
from functools import lru_cache
import io
import tokenize

from ..interfaces import parse
from ..record import check, digest
from ..transfer.checks import corpus, excerpt
from ..upstream.splice import function

SHAPES = ("invalid", "rejected", "keep", "identical", "same_ast", "docstring",
          "option_only", "other_header", "body")
SIGNS = ("body_changed", "doc_changed", "declaration_changed", "defaults_changed",
         "option_flipped", "one_token_option", "opposite_without_doc", "opposite_exact")


def structure(value):
    return ast.dump(value, include_attributes=False)


def elements(source, name):
    """Split off all top-level defaults, the initial docstring and the remaining body."""
    node = function(ast.parse(source.encode()), name)
    defaults = node.args.defaults
    names = [arg.arg for arg in node.args.args]
    specified = {k: structure(v) for k,v in zip(names[len(names)-len(defaults):], defaults, strict=True)}
    doc = ast.get_docstring(node, clean=False)
    body = tuple(map(structure, node.body[int(doc is not None):]))
    node.args.defaults = []
    node.body = []
    return structure(node), specified, body, doc


@lru_cache(maxsize=20)
def reference(uid, side):
    case = corpus()[uid][0]
    return elements(case["files"][side],case["entry"])


def lexical(source):
    """Skip trivia, retaining new statements and normalized indentation boundaries."""
    tokens = tokenize.generate_tokens(io.StringIO(source).readline)
    skip = {tokenize.NL, tokenize.COMMENT, tokenize.ENDMARKER}
    blank = {tokenize.INDENT, tokenize.DEDENT, tokenize.NEWLINE}
    return [(t.type, "" if t.type in blank else t.string) for t in tokens if t.type not in skip]


def one_substitution(left, right):
    a,b = lexical(left),lexical(right)
    return len(a)==len(b) and sum(x!=y for x,y in zip(a,b))==1


@lru_cache(maxsize=512)
def replacement(uid, start, inserted):
    """Compare the spliced excerpt with both references. No answer strings are returned."""
    case, info = corpus()[uid]
    old, other = (case["files"][i] for i in (start, 1-start))
    before = reference(uid,start)
    target = reference(uid,1-start)
    after = elements(inserted,case["entry"])
    decl, defs, body, doc = (x!=y for x,y in zip(before,after,strict=True))
    option = info.get("option",{}).get("name")
    flipped = bool(option and after[1][option]==target[1][option]!=before[1][option])
    only = flipped and all(after[1][k]==v for k,v in before[1].items() if k!=option)
    # Compare the executable fields after the splice. Keep the docstring flag separately.
    if old==inserted:
        kind = "identical"
    elif before==after:
        kind = "same_ast"
    elif before[:3]==after[:3]:
        kind = "docstring"
    elif body:
        kind = "body"
    elif only and not decl:
        kind = "option_only"
    else:
        kind = "other_header"
    single = kind=="option_only" and not doc and one_substitution(old,inserted)
    signs = (body,doc,decl,defs,flipped,single,after[:3]==target[:3],other==inserted)
    return kind, tuple(name for name,x in zip(SIGNS,signs,strict=True) if x)


def inspect(uid, start, end):
    """Return (shape, overlapping signs, inserted file hash, grade kind)."""
    text = parse(end,"fence")
    if text is None:
        return "invalid",(),None,"invalid"
    inserted = excerpt(uid,start,text)
    if inserted is None:
        return "rejected",(),None,"rejected"
    h = digest(inserted)
    if text=="KEEP":
        return "keep",(),h,"keep"
    if inserted == corpus()[uid][0]["files"][start]:
        return "identical",(),h,"same"
    shape, signs = replacement(uid,start,inserted)
    return shape,signs,h,"change"
