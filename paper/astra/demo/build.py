"""Refresh the self-contained demo's measured V2 counts from the independent audit."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
INDEX = HERE / "index.html"
NAMES = {"gpt-6-luna low":"Luna low", "gpt-6-luna high":"Luna high",
         "gpt-6.2-sol low":"Sol low", "gpt-6.2-sol high":"Sol high"}


def observed():
    data = json.loads((HERE.parent / "audit.json").read_bytes())["v2"]
    configs = data["configs"]
    if set(configs) != set(NAMES) or data["planned"] != 3072 or data["statuses"] != {"ok":3072}:
        raise ValueError("Unexpected V2 coverage")
    result = {}
    for key, label in NAMES.items():
        cells = configs[key]["cells"]
        result[label] = {}
        for source in ("relevant", "unrelated"):
            rows = [cells[source+str(rate)] for rate in (10,50,90)]
            if not all(r["n"] == 128 and 0 <= r["follow"] <= r["n"] for r in rows):
                raise ValueError("Unexpected observation count")
            result[label][source] = [[r["follow"],r["n"]] for r in rows]
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    page = INDEX.read_text()
    marker = '<script id="observations" type="application/json">'
    before, content = page.split(marker)
    _, end = content.split("</script>", 1)
    new = before + marker + json.dumps(observed(), separators=(",",":")) + "</script>" + end
    if args.check:
        if page != new:
            raise ValueError("V2 counts in index.html differ from audit.json")
    else:
        INDEX.write_text(new)
    print("Verified 24 cells covering 3,072 recorded V2 choices")
