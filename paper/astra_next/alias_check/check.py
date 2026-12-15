"""Offline verification of Pydantic to_snake. Run with python3 -I -B check.py [source_dir]."""

import ast
import hashlib
import re
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
DEFAULT = HERE.parents[2] / ".research-state/followup/alias-releases"
# SHA-256 of pydantic/alias_generators.py and tests/test_utils.py at each release.
HASHES = {
    "2.5.3": ("f7917dc7d3f56f3ccbed9df2e45d81bc417d48c504893fabebd4969496a8ff71",
              "eb4e10584a60ba11587f420c331d5ceacb1344562fd8012706f63c2dd6c7dc76"),
    "2.6.4": ("43e2fa3c4fbaeea237e59abe171dec8061489f896e0effdaad823b6f2df95d90",
              "87c24de29582ba141a43de57a748e5cb4ba446fc99311fffd68a01f57519a707"),
    "2.8.0": ("0437c395ae59c32b827c42c9e69bff4da60275ac84edd3930179f372957ef8f1",
              "92ad0c7308b0e3c713cc9fa7079925e524624039dc26ead21191958aa3d0427e"),
    "2.8.1": ("28cd67deee097cb48197552e620de1a181f35c90fecaf82b9eaf2ed5c73087f0",
              "ffbe5a3a25785f86bd16807c62c1786649d9732d1cc7e1caefe75f80b7a3f160"),
}


def read_function(path, digest, names):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"SHA-256 mismatch for {path}")
    func, = (node for node in ast.parse(data).body
             if isinstance(node, ast.FunctionDef) and node.name in names)
    return func


def replay(func, word):
    """Interpret only the substitution forms in the four pinned functions."""
    for stmt in func.body[1:-1]:  # Exclude the docstring and final lower().
        call = stmt.value
        if call.func.attr == "replace":
            word = word.replace("-", "_")
        elif call.func.attr == "sub":
            pattern, replacement, _ = call.args
            repl = r"\1_\2" if isinstance(replacement, ast.Lambda) else "_"
            word = re.sub(pattern.value, repl, word)
        else:
            raise ValueError("Unexpected substitution")
    return word.lower()


def scan(word, version):
    """Separate derivation based on local character classes, without regexes."""
    if not word.isascii():
        raise ValueError("ASCII inputs only")
    classes = "".join("U" if c.isupper() else "L" if c.islower()
                      else "D" if c.isdigit() else c for c in word)
    chars = []
    for i, c in enumerate(word):
        pair = classes[i - 1:i + 1] if i else ""
        split = pair in {"LU", "DU", "LD"}
        split |= pair == "UD" and version in {"2.5.3", "2.8.0"}
        split |= i > 0 and classes.startswith("UUL", i - 1) and version != "2.5.3"
        if split:
            chars.append("_")
        chars.append("_" if c == "-" and version in {"2.8.0", "2.8.1"} else c.lower())
    return "".join(chars)


def xml_posterior(rows):
    n = len(rows)
    hits = {i for i in rows if scan("XMLParser", i) == "xml_parser"}
    q = Fraction(2, 5)
    # Uniform requested prior and symmetric channel give marginal P(hit) = |hits| / n.
    requested = [sum(q if i == j else (1 - q) / (n - 1) for j in hits) / len(hits)
                 for i in rows]
    executed = [Fraction(int(i in hits), len(hits)) for i in rows]
    return tuple(map(str, requested)), tuple(map(str, executed))


def main(folder):
    sources, suites = {}, {}
    for v, (source_hash, test_hash) in HASHES.items():
        sources[v] = read_function(folder / f"{v}.py", source_hash, {"to_snake"})
        test = read_function(folder / f"tests-{v}.py", test_hash, {"test_camel2snake", "test_to_snake"})
        decorator, = test.decorator_list
        suites[v] = ast.literal_eval(decorator.args[1])

    def checked(word, version):
        result = scan(word, version)
        if result != replay(sources[version], word):
            raise AssertionError((version, word))
        return result

    print("Implementation rows and suite columns", *sources)
    print("Suite sizes", *(len(s) for s in suites.values()))
    matrix = [[sum(checked(x, v) == y for x, y in s) for s in suites.values()] for v in sources]
    for v, row in zip(sources, matrix):
        print(v, *row)
    if matrix != [[17, 17, 19, 19], [17, 18, 20, 21], [17, 18, 23, 23], [17, 18, 23, 24]]:
        raise AssertionError(matrix)
    print("XMLParser", *(checked("XMLParser", v) for v in sources))

    for alphabet, n in [("Aa0_", 3), ("Aa0_-", 4)]:
        rows = tuple(sources)[:n]
        print("Representatives", alphabet, "in release order", *rows)
        print("Requested and executed posteriors", *xml_posterior(rows))
        first = interior = None
        for size in range(6):
            witnesses = []
            for letters in product(alphabet, repeat=size):
                word = "".join(letters)
                outputs = tuple(checked(word, v) for v in sources)
                if n == 3 and outputs[1] != outputs[3]:
                    raise AssertionError(("unexpected fourth behavior", word))
                if len(set(outputs[:n])) == n:
                    witnesses.append((word, outputs[:n]))
                    if n == 4 and interior is None and word[0] != "-" and word[-1] != "-":
                        interior = size
                        print("Minimum length without edge hyphens", interior, word, outputs)
            if witnesses and first is None:
                first = size
                print("Minimum length", first, "and all shortest class strings", witnesses)
        if first != (5 if n == 3 else 3):
            raise AssertionError((alphabet, first))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT)
