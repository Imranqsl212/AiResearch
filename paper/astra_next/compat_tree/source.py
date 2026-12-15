"""Read-only source verification, upstream selectors and one-function insertion."""
import ast
from functools import lru_cache
from types import MappingProxyType

from ..migrations.sources import UIDS, function, parse, records, snapshots
from ..record import check, digest
from ..trees.acquire import read
from ..upstream.splice import signature, span


def key(uid, index):
    check(uid in UIDS and type(index) is int and index in (0, 1), "unknown installation")
    return f"{uid}-{index}"


def selectors(uid, index):
    """Only upstream pytest nodes present in the installed revision."""
    key(uid, index)
    if uid == "M01":
        filters = "tests/template_tests/filter_tests/test_slugify.py::"
        return ["tests/utils_tests/test_text.py::TestUtilsText::test_slugify"] + [
            filters + name for name in (
                "FunctionTests::test_slugify", "FunctionTests::test_unicode",
                "FunctionTests::test_non_string_input", "FunctionTests::test_slugify_lazy_string",
                "SlugifyTests::test_slugify01", "SlugifyTests::test_slugify02",
            )
        ]
    if uid == "M02":
        names = ["TestGenericTags::test_generic_platforms"]
        if index:
            names.extend(["test_platform_tags_space", "TestGenericTags::test_generic_platforms_space"])
        return ["tests/test_tags.py::" + name for name in names]
    if uid == "M03":
        # The two parser and renderer controls have no call into escape.
        return ["tests/test_markup.py::test_" + name for name in ("escape", "parse", "render")]
    names = ["ansi_color_for_decimal_numbers", "alignment_of_decimal_numbers_with_ansi_color",
             ("string_with_comma_between_digits_without_floatfmt_grouping_option" if index
              else "alignment_of_decimal_numbers_with_commas")]
    return ["test/test_regression.py::test_" + name for name in names]


def original(uid, index):
    return snapshots()[key(uid, index)]["body"].encode()


def selected(uid, index, files):
    """Keep the Python package, original tests, package markers and test helpers."""
    prefix = {"M01": "django/", "M02": "src/packaging/", "M03": "rich/", "M04": None}[uid]
    names = {records()[uid]["path"]}
    if prefix is not None:
        names.update(p for p in files if p.startswith(prefix) and p.endswith(".py"))
    for selector in selectors(uid, index):
        test = selector.split("::")[0]
        names.add(test)
        parents = test.split("/")[:-1]
        while parents:
            init = "/".join([*parents, "__init__.py"])
            if init in files:
                names.add(init)
            parents.pop()
    if uid == "M01":
        names.add("tests/template_tests/utils.py")
    if uid == "M04":
        names.add("test/common.py")
    return MappingProxyType({p: files[p] for p in sorted(names)})


def verified_parts(uid, index, module):
    """The decorator belongs to the installation, outside the replacement."""
    snapshot = snapshots()[key(uid, index)]
    task = records()[uid]
    check(digest(module) == task["versions"][index]["module_sha256"], "module hash")
    target = function(module, task["entry"])
    check([target.lineno, target.end_lineno] == snapshot["lines"], "function locator")
    check([ast.unparse(n) for n in target.decorator_list] == snapshot["decorators"] ==
          (["keep_lazy_text"] if uid == "M01" else []), "decorator context")
    prefix, body, suffix = span(module, target)
    check(body == original(uid, index), "incorrect original body")
    return prefix, target, suffix


@lru_cache(maxsize=8)
def tree(root, uid, index):
    snapshot = snapshots()[key(uid, index)]
    task = records()[uid]
    info = dict(task["versions"][index], path=task["path"], license_path=task["license"])
    hashes, files = read(root, task["repo"], info)
    full = digest("".join(f"{hashes[p]}  {p}\n" for p in sorted(hashes)))
    check(full == snapshot["tree_sha256"] and len(hashes) == snapshot["all_files"], "tree hash")
    parts = verified_parts(uid, index, files[task["path"]])
    return selected(uid, index, files), parts


def insert(parts, source):
    """One undecorated def with the original call shape, preserved byte for byte."""
    before, target, after = parts
    check(type(source) is bytes and 0 < len(source) <= 8192 and source.endswith(b"\n"),
          "expected newline-terminated function bytes")
    parsed = parse(source.decode("utf-8"))
    check(len(parsed.body) == 1, "unexpected top-level code")
    node = parsed.body[0]
    check(isinstance(node, ast.FunctionDef) and node.name == target.name and
          not node.decorator_list and signature(node) == signature(target), "unexpected function")
    check(span(source, node) == (b"", source, b""), "unexpected source outside def")
    module = before + source + after
    final = function(module, target.name)
    check(span(module, final) == (before, source, after), "surrounding source changed")
    check([ast.dump(d) for d in final.decorator_list] == [ast.dump(d) for d in target.decorator_list],
          "decorator changed")
    final.decorator_list = []
    check(ast.dump(final) == ast.dump(node), "inserted AST does not match")
    return module
