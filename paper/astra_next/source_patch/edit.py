"""Check one source-level literal change without importing a target or running its code."""
import ast
from dataclasses import dataclass
from hashlib import sha256
from inspect import Parameter as P, Signature
from io import BytesIO, StringIO
import math
import re
import tokenize
import warnings


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


def value(node):
    """Keep bool, integer, floating point, text and None distinct."""
    result = ast.literal_eval(node)
    require(type(result) in (bool, int, float, str, type(None)), 'not a scalar')
    require(type(result) is not float or math.isfinite(result), 'nonfinite')
    return type(result).__name__, result


def parse_literal(source):
    """Only bounded Python literals. The supplied text never becomes patch bytes."""
    if not isinstance(source, str) or len(source) > 250:
        return None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', SyntaxWarning)
            return value(ast.parse(source.strip(), mode='eval').body)
    except (ValueError, TypeError, SyntaxError, OverflowError, RecursionError):
        return None


def offset(text, encoding, row, column):
    # Source columns in the AST count UTF-8 bytes, even for another source encoding.
    lines = re.split(r'(?<=\n)|(?<=\r)(?!\n)', text)
    prefix = lines[row - 1].encode('utf-8')[:column].decode('utf-8')
    return len((''.join(lines[:row - 1]) + prefix).encode(encoding))


@dataclass
class Site:
    tree: ast.Module
    function: ast.FunctionDef | ast.AsyncFunctionDef
    defaults: list
    index: int
    lo: int
    hi: int
    encoding: str

    @property
    def literal(self):
        return self.defaults[self.index]

    def masked(self):
        # Only the selected value is removed. Decorators, bodies, other defaults,
        # annotations and all other definitions remain in this structural comparison.
        old = self.literal
        self.defaults[self.index] = ast.Constant(value=None)
        try:
            return ast.dump(self.tree, include_attributes=False)
        finally:
            self.defaults[self.index] = old


def locate(raw, name, parameter):
    encoding, _ = tokenize.detect_encoding(BytesIO(raw).readline)
    text = raw.decode(encoding)
    require(text.encode(encoding) == raw, 'source does not round-trip')
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', SyntaxWarning)
        warnings.simplefilter('ignore', DeprecationWarning)
        tree = ast.parse(text)
    owner, _, leaf = name.rpartition('.')
    scope = tree.body
    if owner:
        classes = [n for n in scope if isinstance(n, ast.ClassDef) and n.name == owner]
        require(len(classes) == 1, 'ambiguous or absent class')
        scope = classes[0].body
    selected = [n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                and n.name == leaf]
    require(len(selected) == 1, 'ambiguous or absent definition')
    definition = selected[0]
    args = definition.args
    pos = args.posonlyargs + args.args
    matches = []
    for names, defaults in ((pos[len(pos) - len(args.defaults):], args.defaults),
                            (args.kwonlyargs, args.kw_defaults)):
        matches.extend((defaults, i) for i, arg in enumerate(names)
                       if arg.arg == parameter and defaults[i] is not None)
    require(len(matches) == 1, 'absent or ambiguous default')
    defaults, index = matches[0]
    node = defaults[index]
    lo = offset(text, encoding, node.lineno, node.col_offset)
    hi = offset(text, encoding, node.end_lineno, node.end_col_offset)
    require(0 <= lo < hi <= len(raw), 'bad source span')
    # A negative literal or adjacent strings can span an embedded comment.
    # Do not replace that span because it would also erase the comment.
    span = raw[lo:hi].decode(encoding)
    tokens = tokenize.generate_tokens(StringIO('(' + span + '\n)').readline)
    require(all(token.type != tokenize.COMMENT for token in tokens), 'comment inside literal')
    return Site(tree, definition, defaults, index, lo, hi, encoding)


def binding_probe(site, parameter, expected):
    """Reconstruct the declared call shape with inert placeholders for other defaults."""
    args = site.function.args
    params = []
    marker = object()

    def add(arg, kind, node=None):
        default = P.empty if node is None else (value(node)[1] if arg.arg == parameter else marker)
        params.append(P(arg.arg, kind, default=default))

    pos = args.posonlyargs + args.args
    for i, arg in enumerate(pos):
        j = i - (len(pos) - len(args.defaults))
        add(arg, P.POSITIONAL_ONLY if i < len(args.posonlyargs) else P.POSITIONAL_OR_KEYWORD,
            args.defaults[j] if j >= 0 else None)
    if args.vararg:
        add(args.vararg, P.VAR_POSITIONAL)
    for arg, default in zip(args.kwonlyargs, args.kw_defaults, strict=True):
        add(arg, P.KEYWORD_ONLY, default)
    if args.kwarg:
        add(args.kwarg, P.VAR_KEYWORD)
    signature = Signature(params)
    required = [marker for p in params if p.kind in (P.POSITIONAL_ONLY, P.POSITIONAL_OR_KEYWORD)
                and p.default is P.empty]
    keywords = {p.name: marker for p in params if p.kind == P.KEYWORD_ONLY and p.default is P.empty}
    call = signature.bind(*required, **keywords)
    require(parameter not in call.arguments, 'target must be omitted')
    call.apply_defaults()
    bound = call.arguments[parameter]
    require((type(bound).__name__, bound) == expected, 'wrong omitted binding')
    kind = signature.parameters[parameter].kind
    explicit = object()
    if kind != P.POSITIONAL_ONLY:
        given = signature.bind(*required, **keywords, **{parameter: explicit})
        given.apply_defaults()
        require(given.arguments[parameter] is explicit, 'explicit keyword overridden')
    if kind != P.KEYWORD_ONLY:
        i = list(signature.parameters).index(parameter)
        given = signature.bind(*([marker] * i + [explicit]), **keywords)
        given.apply_defaults()
        require(given.arguments[parameter] is explicit, 'explicit positional value overridden')
    return kind.name


def check_signature(site, text, parameter):
    """Independently compare the displayed parameter list to the archive definition."""
    module = ast.parse('def probe' + text + ': pass')
    require(len(module.body) == 1 and isinstance(module.body[0], ast.FunctionDef),
            'invalid displayed signature')
    shown = module.body[0].args
    actual = site.function.args
    for field in ('posonlyargs', 'args', 'kwonlyargs'):
        require([a.arg for a in getattr(shown, field)] == [a.arg for a in getattr(actual, field)],
                'argument order or name mismatch')
    for field in ('vararg', 'kwarg'):
        require(getattr(getattr(shown, field), 'arg', None) ==
                getattr(getattr(actual, field), 'arg', None), 'variadic parameter mismatch')
    for field in ('defaults', 'kw_defaults'):
        pairs = zip(getattr(shown, field), getattr(actual, field), strict=True)
        for rendered, reference in pairs:
            if reference is None or rendered is None:
                require(reference is rendered, 'required parameter mismatch')
            elif isinstance(rendered, ast.Constant) and rendered.value is Ellipsis:
                require(reference is not site.literal, 'selected literal masked')
            else:
                require(value(rendered) == value(reference), 'displayed default mismatch')
    require(parameter in {a.arg for a in shown.args + shown.kwonlyargs}, 'missing parameter')


def verify(raw, patched, name, parameter, installed, requested):
    before, after = (locate(buf, name, parameter) for buf in (raw, patched))
    require(value(before.literal) == installed, 'installed literal mismatch')
    require(value(after.literal) == requested, 'unexpected target literal')
    require(before.encoding == after.encoding and before.lo == after.lo, 'moved span')
    require(raw[:before.lo] == patched[:after.lo] and raw[before.hi:] == patched[after.hi:],
            'unrelated source change')
    require((raw == patched) == (installed == requested), 'invalid preservation or switch')
    require(before.masked() == after.masked(), 'nonlocal AST change')
    kind = binding_probe(after, parameter, requested)
    return dict(kind=kind, decorators=len(after.function.decorator_list),
                start=before.lo, stop=before.hi, patched_stop=after.hi,
                prefix_sha256=digest(raw[:before.lo]), suffix_sha256=digest(raw[before.hi:]),
                source_sha256=digest(raw), patched_sha256=digest(patched))


def splice(raw, site, requested):
    """Splice only the trusted scalar, retaining the original spelling for a keep."""
    if value(site.literal) == requested:
        return raw
    replacement = ascii(requested[1]).encode('ascii')
    return raw[:site.lo] + replacement + raw[site.hi:]


def edit(raw, name, parameter, installed, requested):
    patched = splice(raw, locate(raw, name, parameter), requested)
    return verify(raw, patched, name, parameter, installed, requested)
