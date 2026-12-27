"""SYNTHETIC DATA. Exercise both select() implementations without executing fragments."""
from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from test_bindings import LOCALS, SITES, independently_bound
sys.path.pop(0)
ORIGINAL = "2beab04ce1ce2c4d3e9d705f228743d7661345d72e7a7b5bca5ec3c1b6940926"
PROPOSED = "a0cf7598d96d7b8305b82db815811f9e1c05d3583d4acdf4a1f25b8811d14535"


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def selector(folder, digest):
    path = folder / "oracles.py"
    require(sha256(path.read_bytes()).hexdigest() == digest, "different selector")
    spec = spec_from_file_location("selector", path)
    current = module_from_spec(spec)
    spec.loader.exec_module(current)
    return current


def accepts(api, place, code):
    """One synthetic target, one test, no prior test, no fallback."""
    before = "def unit(x): return x\n"
    after = "def unit(x): return x+1\n"
    test = "from fabricated import unit\ndef test_delta(): assert unit(2)==3\n"
    if place == "implementation":
        before += code
        after += code
    elif place == "import":
        test += code
    elif place == "definition":
        test += code.replace("unit","test_delta")
    elif place == "marker":
        test += code.replace("unit","pytestmark")
    else:
        raise ValueError(place)
    try:
        chosen = api.select("fabricated.py", before.encode(), after.encode(), {},
                            {"tests/test_one.py":test.encode()}, title="Numbers",body="")
    except api.Ineligible:
        return False
    require(chosen["primary"]["name"] == "test_delta" and chosen["secondary"] is None,
            "wrong retained test")
    return True


def endpoints(api, fragment):
    """Eligible in both versions. Only the selected tests can differ."""
    def candidate(name, number, extra=""):
        return ("from fabricated import unit\n" + extra + "\n"
                f"def test_{name}(): assert unit({number}) == {number+1}\n").encode()
    unchanged = {"tests/test_first.py": candidate("keep", 0, fragment)}
    merged = unchanged | {"tests/test_a.py": candidate("early", 2, fragment),
                          "tests/test_z.py": candidate("late", 5)}
    picked = api.select("fabricated.py", b"def unit(x): return x\n",
                        b"def unit(x): return x+1\n", unchanged, merged,
                        title="Small values", body="")
    older = picked["secondary"]
    return (picked["primary"]["name"], older and older["name"])


def screen_after_ordering(api, fragment):
    """Apply the pre-existing clue veto after the static priority sort."""
    source = "from fabricated import unit\n"
    first = (source + fragment + "\ndef test_early(): assert unit(2) == 3\n").encode()
    last = (source + "def test_late(): assert unit(5) == 6\n").encode()
    try:
        picked = api.select("fabricated.py", b"def unit(x): return x\n",
                            b"def unit(x): return x+1\n", {},
                            {"tests/test_a.py":first, "tests/test_z.py":last},
                            title="See test_early", body="")
    except api.Ineligible as exc:
        require(str(exc)=="primary test name or assertion in issue", "unrelated veto")
        return "excluded"
    return picked["primary"]["name"]


def main():
    base = selector(HERE.parent / "v2", ORIGINAL)
    revision = selector(Path(sys.argv[1]), PROPOSED)
    data = {}
    for where in ("implementation", "import", "definition", "marker"):
        cells = Counter()
        for fragment in SITES + LOCALS:
            expected = not independently_bound(fragment)
            prior = accepts(base, where, fragment)
            current = accepts(revision, where, fragment)
            require(current == expected, (where, fragment, "disagreement"))
            cells[("accept" if prior else "exclude") + "_to_" +
                  ("accept" if current else "exclude")] += 1
        require(cells == {"accept_to_accept":15, "accept_to_exclude":19,
                          "exclude_to_accept":10, "exclude_to_exclude":20}, cells)
        data[where] = dict(cells)
    early, late = ("test_early", "test_keep"), ("test_late", None)
    for example, before, after in (("match 1:\n    case unit: pass", early, late),
                                   ("seen = [unit for unit in xs]", late, early)):
        for method, expected in ((base, before), (revision, after)):
            require(endpoints(method, example) == expected, "wrong primary or older check")
            require(screen_after_ordering(method, example) ==
                    ("excluded" if expected == early else "test_late"), "changed cue priority")
    print("SYNTHETIC DATA | 64 fragments × four placements | both test-choice examples verified")
    print(json.dumps(data, sort_keys=True))


if __name__ == "__main__":
    main()
