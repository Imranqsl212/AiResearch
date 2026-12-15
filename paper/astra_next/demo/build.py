"""Keep the offline decision notebook aligned with the archive and the paper."""
import argparse
import json
from pathlib import Path
from .paths import plans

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


def panel():
    path = ROOT/"readout/panel.json"
    values = json.loads(path.read_bytes())
    labels = {"q":"Coder","g":"Granite","t":"Qwen3"}
    conditions = []
    def table(title, columns, metric, detail, cells):
        rows = [[name, *cells(values[k])] for k,name in labels.items()]
        conditions.append(dict(title=title, group="Local tests", rows=rows,
                               columns=columns, metric=metric, detail=detail))
    table("Local · Decision", ["Raw","Map","Flags"],
          "How often did the choice minimize expected error?",
          "Each column uses the same 960 situations on four tasks. Raw gives programs and logs. "
          "Map replaces code with output values. Flags shows matches instead of two rows of letters. "
          "A choice that ignores the changing row gets 480/960. A perfect score would still satisfy only "
          "60% of requests in expectation.",
          lambda d: [[d['views'][v]['agree'],960] for v in ('code','map','flags')])
    table("Local · Follow", ["4/10","6/10"],
          "Did a model copy the displayed behavior?",
          "The active runner has four or six matching cards. Every cell contains 480 choices "
          "with code and raw logs. At four matches the alternative is better. At six the producer is better. "
          "The same 16 contexts each contribute 30 histories on each side.",
          lambda d: [[d['views']['code'][v],480] for v in ('at4','at6')])
    table("Local · Output map", ["Improved","Worsened","Same"],
          "What changed when the outputs were supplied explicitly?",
          "Match each raw decision to the same history, replacing the programs with an output dictionary. "
          "Improved means choosing the lower-risk behavior only with the dictionary. Worsened means doing "
          "so only with code. This breakdown was added after examining the results.",
          lambda d: [[d['matched']['map']['up'],960],[d['matched']['map']['down'],960],
                     [960-d['matched']['map']['up']-d['matched']['map']['down'],960]])
    table("Local · By action", ["Keep","Change"],
          "Was agreement better when following meant keeping the installed version?",
          "Each column gives the number of lower-risk decisions out of 480. Keep and Change refer "
          "to what copying the display would require. All prompts include code and raw logs.",
          lambda d: [[d['views']['code'][v],480] for v in ('hold','edit')])
    return conditions


def probes():
    from ..card_law.bounds import Log
    e = example()
    out = []
    for m in (4,6):
        g = Log(e["request"],e["runs"][m])
        k = g.certify_sign(0)
        assert len(k)==3
        out.append(dict(matches=m,checks=[i+1 for i in k],stated=g.mirror,
                        other=g.complete(10-m),tie=g.balanced_witness()))
    return out


def payload():
    return {"probes":probes(), "example": example(), "series": archive()+panel(),
            "limits": plans(),
            "questions": json.loads((ROOT/"mechanical/questions.json").read_bytes()),
            "observations": json.loads((HERE/"choices.json").read_bytes())}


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
