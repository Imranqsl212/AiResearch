"""Build closed, in-memory ES module graphs from trusted npm package files."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE.parent / "cases" / "js"
PACKAGES = ("papaparse", "prettier", "js-yaml", "markdown-it", "qs", "yargs-parser", "semver")
BY_CASE = {f"C{i:02d}": PACKAGES[(i - 7) // 4] for i in range(7, 35)}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def validate_install(root):
    for name in ("package.json", "package-lock.json"):
        if (root / name).read_bytes() != (CASES / name).read_bytes():
            raise RuntimeError(f"install does not match {name}")
    lock = json.loads((CASES / "package-lock.json").read_bytes())["packages"]
    if set(lock[""]["dependencies"]) != set(PACKAGES):
        raise RuntimeError("unexpected application dependencies")
    for package in PACKAGES:
        installed = json.loads((root / "node_modules" / package / "package.json").read_bytes())
        if (installed["name"] != package or installed["version"] != lock[""]["dependencies"][package]
                or installed["version"] != lock["node_modules/" + package]["version"]):
            raise RuntimeError(f"unexpected {package} version")


# Prettier standalone expects callers to supply even its bundled parsers.
# Babel and ESTree suffice for the documented JS formatting interface.
PRETTIER = """
import standalone, { doc, util, version } from "./standalone.mjs";
import babel from "./babel.mjs";
import estree from "./estree.mjs";
const options = (opts = {}) => ({ ...opts, plugins: [babel, estree, ...(opts.plugins ?? [])] });
export const format = (source, opts) => standalone.format(source, options(opts));
export const formatWithCursor = (source, opts) => standalone.formatWithCursor(source, options(opts));
export const check = (source, opts) => standalone.check(source, options(opts));
export { doc, util, version };
export default { format, formatWithCursor, check, doc, util, version };
"""


def commonjs(source, named="", *, alias=True):
    exports = "\nexport default module.exports;\n"
    if alias:
        exports += "const api = module.exports; export { api as 'module.exports' };\n"
    if named:
        exports += "export const { " + named + " } = module.exports;\n"
    return "const module = {exports: {}}, exports = module.exports;\n" + source + exports


def semver(root):
    # semver's CJS graph has one directory level and only local requires.
    # Lazy evaluation and the shared cache preserve its circular imports.
    files = [root / "index.js"]
    for subdir in ("classes", "functions", "internal", "ranges"):
        files.extend(sorted((root / subdir).glob("*.js")))
    body = ["const factories = Object.create(null), cache = Object.create(null);"]
    for file in files:
        name = json.dumps(file.relative_to(root).with_suffix("").as_posix())
        body.append(f"factories[{name}] = function(module, exports, require) {{")
        body.append(file.read_text(encoding="utf-8"))
        body.append("};")
    body.append("""
function load(id) {
  if (cache[id]) return cache[id].exports;
  const entry = cache[id] = { exports: {} };
  const dir = id.slice(0, id.lastIndexOf("/") + 1);
  factories[id](entry, entry.exports, spec => {
    const name = spec.startsWith("../") ? spec.slice(3) : dir + spec.slice(2);
    return load(name.endsWith(".js") ? name.slice(0, -3) : name);
  });
  return entry.exports;
}
module.exports = load("index");
""")
    # Named exports visible through Node's ESM loader for semver 7.7.2.
    return commonjs("\n".join(body), """
        Comparator, Range, SemVer, clean, cmp, coerce, compare, compareBuild, compareLoose,
        diff, eq, gt, gte, gtr, inc, intersects, lt, lte, ltr, major, maxSatisfying,
        minSatisfying, minVersion, minor, neq, outside, parse, patch, prerelease, rcompare,
        re, rsort, satisfies, simplifyRange, sort, subset, toComparators, valid, validRange
    """)


def bundle(install, name):
    root = install / "node_modules" / name

    def read(path):
        return (root / path).read_text(encoding="utf-8")

    if name == "papaparse":
        modules = {name: commonjs(read("papaparse.js"))}
    elif name == "prettier":
        modules = {name: PRETTIER, "./standalone.mjs": read("standalone.mjs"),
                   "./babel.mjs": read("plugins/babel.mjs"), "./estree.mjs": read("plugins/estree.mjs")}
    elif name == "js-yaml":
        modules = {name: read("dist/js-yaml.mjs")}
    elif name == "markdown-it":
        modules = {name: commonjs(read("dist/markdown-it.js"), alias=False)}
    elif name == "qs":
        modules = {name: commonjs(read("dist/qs.js"), "formats, parse, stringify")}
    elif name == "yargs-parser":
        entry = read("browser.js").replace("'./build/lib/", "'./")
        modules = {name: entry + "\nexport { yargsParser as 'module.exports' };\n"}
        for file in ("string-utils.js", "yargs-parser.js", "tokenize-arg-string.js", "yargs-parser-types.js"):
            modules["./" + file] = read("build/lib/" + file)
    elif name == "semver":
        modules = {name: semver(root)}
    else:
        raise ValueError("unsupported package")
    data = {"name": name, "modules": list(modules.items())}
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()
