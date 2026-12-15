"""Keep the offline decision notebook aligned with the archive and the paper."""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
INDEX = HERE / "index.html"
ROOT = HERE.parent
NAMES = {"gpt-6-luna low": "Luna low", "gpt-6-luna high": "Luna high",
         "gpt-6.2-sol low": "Sol low", "gpt-6.2-sol high": "Sol high"}


def example():
    block = json.loads((ROOT/"balanced_history/schedules.json").read_bytes())
    req = block["requested"]
    logs = block["blocks"]["cycle40"]
    def matches(a, b):
        return sum(x == y for x, y in zip(a, b, strict=True))
    four = [s for s in logs if matches(s, req) == 4]
    six = [s for s in logs if matches(s, req) == 6]
    d, low, high = min((10-matches(x, y), x, y) for x in four for y in six)
    if d != 2 or len(four) != len(six) or len(six) != 20:
        raise ValueError("unexpected cycle")
    order = ([j for j in range(10) if low[j] == req[j]] +
             [j for j in range(10) if low[j] != high[j]] +
             [j for j in range(10) if high[j] != req[j]])
    executions = ["".join(v if i in order[:n] else ("A" if v == "B" else "B")
                          for i, v in enumerate(req)) for n in range(11)]
    if (executions[4], executions[6]) != (low, high):
        raise ValueError("illustration mismatch")
    return dict(request=req, runs=executions)


def archive():
    v2 = json.loads((ROOT.parent/"astra/audit.json").read_bytes())["v2"]
    if v2["planned"] != 3072 or v2["statuses"] != {"ok": 3072} or set(v2["configs"]) != set(NAMES):
        raise ValueError("coverage drift")
    series = []
    for src, title in [("relevant", "V2 · Current runner"), ("unrelated", "V2 · Other runner")]:
        rows = []
        for key, label in NAMES.items():
            cells = v2["configs"][key]["cells"]
            series_cells = [cells[src+str(r)] for r in [10, 50, 90]]
            if not all(r["n"] == 128 and 0 <= r["follow"] <= r["n"] for r in series_cells):
                raise ValueError("unexpected V2 cell")
            rows.append([label, *[[r["follow"], r["n"]] for r in series_cells]])
        description = ("This history belongs to the runner that printed the example." if src == "relevant"
                       else "Only the other runner’s history varies. The current runner has five matches.")
        series.append(dict(title=title, group="Historical V2", rows=rows, columns=["1/10", "5/10", "9/10"],
                           metric="How often did a model choose the program that printed the example?",
                           detail=description + " Each cell counts choices out of 128 prompts across four Python tasks. "
                           "The start and displayed value can differ across prompts. The four labels are requested settings on one service. "
                           "Models chose between two supplied programs. They could neither edit nor ask."))
    return series


def payload():
    return {"example": example(), "series": archive()}


def refresh(write=False):
    page = INDEX.read_text(encoding="utf-8")
    start = '<script type="application/json" id="data">'
    head, rest = page.split(start)
    _, foot = rest.split("</script>", 1)
    data = payload()
    raw = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("<", "\\u003c")
    target = head + start + raw + "</script>" + foot
    if write:
        INDEX.write_text(target, encoding="utf-8")
    elif page != target:
        raise ValueError("offline demo data do not match the source files")
    print("Verified demo histories and", sum(len(t["columns"])*len(t["rows"]) for t in data["series"]), "observed cells")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    refresh(p.parse_args().write)
