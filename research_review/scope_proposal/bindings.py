"""Proposed static binding count for the unfiled A-KG selector. No execution."""
import ast
from collections import Counter


def _bindings(statements):
    """Count syntactic sites in the outer block, including explicit global writes.

    In a test body this is only a preliminary check for parameter rebinding.
    The assertion grammar independently forbids nested definitions there.
    """
    counts = Counter()
    pending = [(True, list(statements))]
    while pending:
        outer, nodes = pending.pop()
        local, declared = Counter(), set()
        while nodes:
            node = nodes.pop()
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
                if not isinstance(node, ast.Lambda):
                    local[node.name] += 1
                # Defaults, decorators, bases and annotations belong to the
                # enclosing block. Only the definition body starts a new one.
                for field, value in ast.iter_fields(node):
                    if field == "body":
                        pending.append((False, list(value) if isinstance(value, list) else [value]))
                    elif isinstance(value, ast.AST):
                        nodes.append(value)
                    elif isinstance(value, list):
                        nodes.extend(x for x in value if isinstance(x, ast.AST))
                continue
            if isinstance(node, ast.comprehension):
                # The iteration variable is private. Named expressions in
                # filters or result expressions still bind outside the loop.
                nodes.append(node.iter)
                nodes.extend(node.ifs)
                continue
            if isinstance(node, ast.Global):
                declared.update(node.names)
            elif isinstance(node, ast.alias):
                local[node.asname or node.name.split(".")[0]] += 1
            elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
                local[node.id] += 1
            elif isinstance(node, (ast.ExceptHandler, ast.MatchAs, ast.MatchStar)):
                if node.name is not None:
                    local[node.name] += 1
            elif isinstance(node, ast.MatchMapping) and node.rest is not None:
                local[node.rest] += 1
            nodes.extend(ast.iter_child_nodes(node))
        if outer:
            counts.update(local)
        else:
            counts.update({name: local[name] for name in declared if local[name]})
    return counts
