"""Rebuild or audit the local talk. No network, inference or run directories."""
from __future__ import annotations

import argparse
from hashlib import sha256
from io import BytesIO
from itertools import combinations
import json
from math import comb
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
DECK = HERE / "astra-next.pptx"
PRIVATE = STUDY.parents[1] / ".research-state" / "followup" / "talk"
SLIDE_COUNT = 6
SECONDS = 180
# Keep the underlying transcription reviewable even if the article is regenerated.
FIGURE_1 = "e05f9c25c132b00a5adb75b2a893a5d45e718e28e3b456e1c75daf471b8bfc3c"
CHART_SOURCE = ("Choosing Code from Execution Logs, Tables 4 and 5. "
                "Raw decisions per profile, 16 contexts of 60 histories each. "
                "References use 16 times 30 and 16 times 40 agreements.")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def markdown_rows(text):
    return [[s.strip() for s in line[1:-1].split("|")]
            for line in text.splitlines() if line.startswith("| ") and line.endswith("|")]


def script():
    raw = (HERE / "script.md").read_text(encoding="utf-8")
    slides = []
    previous = 0
    for segment in raw.split("\n## ")[1:]:
        heading, body = segment.strip().split("\n\n", 1)
        interval, title = heading.split(" ", 1)
        start, stop = [int(a) * 60 + int(b) for a, b in
                       (time.split(":") for time in interval.split("–"))]
        check(previous == start < stop, f"Timing gap at {title}")
        previous = stop
        cues = [" ".join(p.split()) for p in body.strip().split("\n\n")]
        slides.append({"title": title, "cues": cues})
    check(previous == SECONDS and len(slides) == SLIDE_COUNT, "Check slide count and total duration")
    return slides


def sorter():
    """Figure 1. Recount the matches independently of the labels in the graphic."""
    figure = (STUDY / "article/figures/decision.png").read_bytes()
    check(sha256(figure).hexdigest() == FIGURE_1, "Recheck the transcription of Figure 1")
    request, first, second = "ABAABABBAB", "AAABABABBB", "AAABABBBAB"
    changed = [i + 1 for i in range(10) if first[i] != second[i]]
    check(changed == [7, 9] and sorted(first) == sorted(second), "Unexpected swap")
    rows = [["Card", *map(str, range(1, 11)), "Matches", "Chance the\ncaller wants B", "Decision"],
            ["Request", *request, "", "", ""]]
    for label, record in [("First log", first), ("After swap", second)]:
        n = sum(a == b for a, b in zip(request, record, strict=True))
        rows.append([label, *record, f"{n} of 10", f"{n * 10}%", "Keep A" if n < 5 else "Switch to B"])
    check([r[-2] for r in rows[2:]] == ["40%", "60%"], "Figure 1 disagrees")
    return rows


def history(article, claims):
    """Table 1. Retrospective same-display pairing only. Read intervals as reported."""
    rows = [["Setting", "Active runner", "", "Unrelated runner", "", "Net change\n(pts)", "95% interval\n(pts)"],
            ["", "1 match", "9 matches", "1 match", "9 matches", "", ""]]
    for row in markdown_rows(article):
        if row[1] != "Same display":
            continue
        label, _, count, c1, c9, o1, o9, estimate = row
        check(count == "76", f"Wrong denominator for {label}")
        delta = int(c9) - int(c1) - int(o9) + int(o1)
        pp = f"{100 * delta / int(count):+.1f}"
        check(f"{label} {delta:+d}/{count}" in claims and estimate.startswith(pp + " ["),
              f"V2 count or contrast changed for {label}")
        interval = estimate.split("[")[1].strip("]").replace(", ", " to ").replace("-", "−")
        rows.append([label, c1, c9, o1, o9, pp.replace("-", "−"), interval])
    check([r[5] for r in rows[2:]] == ["−1.3", "+100.0", "+98.7", "+100.0"], "Revisit V2 text")
    return rows


def shortcuts():
    rows = [["Matches in 10", "In any 3", "Majority rule"]]
    for counts, result in [([1], "Choose the other program"),
                           ([9], "Choose the program that ran"),
                           ([4, 6], "Either choice is possible")]:
        observed = {sum(i < n for i in triple)
                    for n in counts for triple in combinations(range(10), 3)}
        lo, hi = min(observed), max(observed)
        check(observed == set(range(lo, hi + 1)), "Unexpected gap in triple counts")
        rows.append([" or ".join(map(str, counts)), f"{lo} to {hi}", result])
    check(comb(10, 3) == 120 and rows[1][1] == "0 to 1" and rows[2][1] == "2 to 3",
          "Wrong triple construction")
    return rows


def near_ties(article, panel, claims):
    # Raw rows count matches with a policy. Expected success integrates over the
    # unobserved request. The panel stores its numerator in tenths of a decision.
    n_contexts, cases = 16, 60
    denominator = n_contexts * cases
    check("Each of the 16 contexts has 30 histories with four matches and 30 with six" in panel,
          "Check the near-tie design")
    limit = next(int(r[5]) for r in markdown_rows(article) if r[:2] == ["No count", "adaptive"])
    scores, rates = {}, []
    for r in markdown_rows(panel.split("## Does following")[0]):
        if r[1] == "Raw":
            name, _, agree, at_four, at_six, _, _, expected, *_ = r
            check(denominator // 2 - int(at_four) + int(at_six) == int(agree),
                  f"{name} follow counts disagree")
            check(int(expected) == 4 * denominator + 2 * int(agree), f"{name} expected success")
            check(any(row[:2] == [name, agree] for row in markdown_rows(article))
                  and f"{name} {agree}" in claims, f"Missing cross-check for {name}")
            scores[name] = int(agree)
            rates.append(f"{int(expected) * 10 / denominator:.2f}%")
    values = [denominator // 2, *scores.values(), limit * n_contexts]
    check(list(scores) == ["Coder", "Granite", "Qwen3"] and values == [480, 480, 487, 482, 640],
          "Revisit near-tie results and narration")
    check(rates == ["50.00%", "50.15%", "50.04%"], "Revisit expected rates")
    return dict(categories=["Constant choice", *scores, "Four-read limit"], values=values,
                series=f"Agreements out of {denominator}", source=CHART_SOURCE)


def content():
    def read(path):
        return (STUDY / path).read_text(encoding="utf-8")

    article = read("article/study.md")
    panel = read("readout/panel.md")
    claims = read("claims/README.md")
    mechanical = read("mechanical/README.md")
    census = read("option_census/README.md")
    slides = script()
    title, subtitle, authors = article.strip().split("\n\n")[:3]
    check(title == "# " + slides[0]["title"] and
          authors == "Imran Zakirov, Nuriya Iosifova, Anna Kramich", "Review title and author order")
    for phrase in ["3,072", "110 of 128", "For 58 of the 76 sets", "All 120 triples yield exactly +100",
                   "76 sets from 38 histories", "4/10 to 6/10"]:
        check(phrase in article or phrase in claims, f"Check source for {phrase}")
    for phrase in ["15 of 16 directions", "all 16 directions", "stale claims or examples in eight",
                   "same string", "eight projects"]:
        check(phrase in mechanical, f"Recheck control for {phrase}")
    totals = next(r for r in markdown_rows(census) if r[0] == "**All**")
    total, zero, one, several = [int(s.strip("*")) for s in totals[1:5]]
    check(zero + one + several == total and (one + several, total) == (79, 861) and
          "79 of 861" in claims and "15 directions" in claims, "Recheck the engineering caveat")

    slides[0].update(
        subtitle=subtitle.removeprefix("## "), authors=authors,
        sources=["Choosing Code from Execution Logs, title page and §1 (article/study.md)."])
    slides[1].update(
        subtitle="The installed program A keeps both 8s in [8, -2, 8]. The log shows [-2, 8], the result from program B",
        table=sorter(),
        explanation="Dark cells mark matches. Swapping the logged letters at 7 and 9 flips the decision.",
        footer="Sorter illustration, Figure 1. Both requests have equal prior odds. Both errors cost the same. The runner draws a fresh card uniformly.",
        sources=["Article, Figure 1 and §2.1 (article/study.md). The two histories illustrate a constructed example.",
                 "Figure 1 (article/figures/decision.png) and the sorter entry in claims/README.md."])
    slides[2].update(
        subtitle="We held the output and starting code fixed in 76 sets per setting. Each count shows how often the model chose the program that produced the output",
        table=history(article, claims),
        explanation="Net change subtracts the unrelated runner’s change from the active runner’s change. The hidden request changed in 58 of the 76 sets.",
        footer="Historical V2 study, Table 1. Each set contains four choices. The 95% intervals reflect resampling of the 38 retained histories.",
        sources=["Article, Table 1, same-display rows, Eq. 4 and §5 (article/study.md). V2 recorded 3,072 choices across four Python interfaces in separate time blocks per setting.",
                 "Claims register, display and producer_rematch (claims/README.md). Each endpoint counts selections out of 76."])
    slides[3].update(
        subtitle="A lookup table identifies the program that ran. Pick it if at least two of three positions match",
        table=shortcuts(), highlight=f"{comb(10, 3)} of {comb(10, 3)}",
        explanation="triples give this result at the extremes, even if the rule ignores the code.",
        footer="Historical V2 study, §6. The shortcut shows what a rule can do. The experiment leaves the models’ actual strategies open.",
        sources=["Article, §6 and §6.1 (article/study.md). A fixed triple can ignore the programs when it has the display dictionary.",
                 "Claims register, three_columns (claims/README.md). The realized scores range from 414 to 566 correct assignments out of 768."])
    slides[4].update(
        subtitle="At four or six matches, we counted choices of the lower-risk program. Each local profile saw code and raw logs for 16 contexts with 60 histories each",
        chart=near_ties(article, panel, claims),
        explanation="Expected success ranged from 50.00% to 50.15% across profiles. Even 960 agreements would meet the hidden request only 60% of the time on average.",
        footer="Near-tie study, Tables 4 and 5. The limit covers deterministic rules with up to four adaptive match checks per case and no other varying inputs.",
        sources=["Article, Tables 4 and 5, §§4.4 and 6.2. Each Raw profile has 960 decisions (readout/panel.md, first table).",
                 "Coder is Qwen2.5-Coder 1.5B, Granite is Granite 4.0 Micro and Qwen3 is 4B Instruct 2507. These profiles differ from V2.",
                 "Expected success equals 40% plus 20% times the fraction of agreements. The four-read limit applies only to restricted rules."])
    slides[5].update(
        subtitle="In a separate control, a tool changed a named default in eight Python projects. We tested each change in both directions",
        points=[
            ["Behavioral tests", "15 of 16", "single-token changes passed. One made camelize call itself indefinitely. Passing the old argument in that call fixed the last case."],
            ["Scope of the tool", f"{one + several} of {total}", "other top-level functions in ten packages had a possible edit. We don’t know how many needed a change."],
        ],
        explanation="Ask the caller, “Should the sorter keep both copies of 8?”",
        footer="Default changes, §7.2. The count of other functions excludes private names and paths, overload declarations and the ten selected functions.",
        sources=["Article, §§7.2 and 8. Constructed controls on eight projects with a supplied parameter name (mechanical/README.md).",
                 "Claims register, automatic and stale (claims/README.md). Eight directions retained an incorrect example or default claim.",
                 "Option census, primary frame (option_census/README.md). Counts cover top-level definitions and measure possible edits only."])
    return slides


def strings(obj):
    return ["".join(v.text or "" for v in p.findall(".//{*}t"))
            for p in obj.findall(".//{*}p")]


def check_chart(pptx, spec):
    chart_files = [f for f in pptx.namelist() if re.search(r"/charts/chart\d+\.xml$", f)]
    workbooks = [f for f in pptx.namelist() if f.endswith(".xlsx")]
    check(len(chart_files) == len(workbooks) == 1, "Expected a chart with one workbook")
    chart = ET.fromstring(pptx.read(chart_files[0]))
    series = chart.find(".//{*}ser")
    check(chart.find(".//{*}showVal").get("val") == "1", "Missing value labels")
    check(chart.find(".//{*}valAx/{*}scaling/{*}min").get("val") == "0", "Nonzero chart baseline")
    for key, tag, column in [("categories", "cat", "A"), ("values", "val", "B")]:
        data = series.find("{*}" + tag)
        formula = f"'Chart Data'!${column}$2:${column}${len(spec[key]) + 1}"
        check(data.findtext(".//{*}f") == formula, f"Wrong range for {key}")
        values = data.findall(".//{*}pt/{*}v")
        check([str(v) for v in spec[key]] == [v.text for v in values], f"Chart {key} mismatch")
    with ZipFile(BytesIO(pptx.read(workbooks[0]))) as xlsx:
        shared = []
        if "xl/sharedStrings.xml" in xlsx.namelist():
            shared = ["".join(t.itertext()) for t in ET.fromstring(xlsx.read("xl/sharedStrings.xml"))]
        cells = {}
        for cell in ET.fromstring(xlsx.read("xl/worksheets/sheet1.xml")).findall(".//{*}c"):
            value = "".join(cell.itertext())
            cells[cell.get("r")] = shared[int(value)] if cell.get("t") == "s" else value
        for i, (name, count) in enumerate(zip(spec["categories"], spec["values"], strict=True), 2):
            check(cells[f"A{i}"] == name and float(cells[f"B{i}"]) == count, f"Embedded row {i}")
        check(cells["B1"] == spec["series"], "Missing unit in chart data")
        check(any(spec["source"] in v for v in cells.values()), "Missing embedded source note")


def check_colors(table, sorter=False):
    """Check printed contrast and the match encoding in the two log rows."""
    def luminance(rgb):
        channels = [value / 255 for value in bytes.fromhex(rgb)]
        linear = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in channels]
        return sum(k * v for k, v in zip([0.2126, 0.7152, 0.0722], linear, strict=True))

    rows = [row.findall("{*}tc") for row in table.findall("{*}tr")]
    for i, row in enumerate(rows):
        for j, cell in enumerate(row):
            if not any(strings(cell)):
                continue
            bg = luminance(cell.find("{*}tcPr/{*}solidFill/{*}srgbClr").get("val"))
            fg = luminance(cell.find(".//{*}rPr/{*}solidFill/{*}srgbClr").get("val"))
            check((max(bg, fg) + 0.05) / (min(bg, fg) + 0.05) >= 4.5, f"Low contrast in {i}, {j}")
            if sorter and i >= 2 and 1 <= j <= 10:
                matches = strings(cell) == strings(rows[1][j])
                check((fg > bg) == matches, f"Wrong match color in log {i-1}, column {j}")


def verify(path, slides):
    with ZipFile(path) as pptx:
        check(pptx.testzip() is None, "Corrupt PPTX member")
        slide_count = len(ET.fromstring(pptx.read("ppt/presentation.xml")).findall(".//{*}sldId"))
        check(len(slides) == slide_count, "Slide count")
        core = ET.fromstring(pptx.read("docProps/core.xml"))
        app = ET.fromstring(pptx.read("docProps/app.xml"))
        check(core.findtext("{*}title") == slides[0]["title"] and
              core.findtext("{*}creator") == slides[0]["authors"], "Document title or authors")
        check(app.findtext("{*}Slides") == app.findtext("{*}Notes") == str(slide_count), "Page metadata")
        for member in pptx.namelist():
            if member.endswith(".rels"):
                check(all(r.get("TargetMode") != "External" for r in ET.fromstring(pptx.read(member))),
                      f"External reference in {member}")
        for number, spec in enumerate(slides, 1):
            page = ET.fromstring(pptx.read(f"ppt/slides/slide{number}.xml"))
            notes = ET.fromstring(pptx.read(f"ppt/notesSlides/notesSlide{number}.xml"))
            body = next(s for s in notes.findall(".//{*}sp") if
                        any(ph.get("type") == "body" for ph in s.findall(".//{*}ph")))
            expected = ["Notes", *spec["cues"], "", "", "Sources", *spec["sources"]]
            check(strings(body) == expected, f"Notes on slide {number}")
            for p, line in zip(body.findall(".//{*}p"), expected, strict=True):
                if line in ("Notes", "Sources"):
                    check(p.find(".//{*}rPr").get("b") in ("1", "true"), "Notes heading")
                elif line:
                    check(p.find(".//{*}buChar") is not None, "Missing notes bullet")
            text = " ".join(strings(page))
            visible = [spec["title"], spec["subtitle"]]
            visible.extend(spec[k] for k in ("authors", "footer", "explanation", "highlight") if k in spec)
            for heading, value, explanation in spec.get("points", []):
                visible.extend([heading.upper(), value, explanation])
            for phrase in visible:
                check(phrase in text, f"Slide {number} lacks {phrase}")
            if "table" in spec:
                table = page.find(".//{*}tbl")
                rows = [["\n".join(strings(c)) for c in row.findall("{*}tc")]
                        for row in table.findall("{*}tr")]
                check(rows == spec["table"], f"Table on slide {number} differs from source")
                check_colors(table, sorter=number == 2)
            if "chart" in spec:
                check(page.find(".//{*}chart") is not None, f"Missing chart on slide {number}")
                check_chart(pptx, spec["chart"])
    words = sum(len(cue.split()) for s in slides for cue in s["cues"])
    print(f"Verified {path}\n{slide_count} slides, {words} spoken words, {SECONDS} seconds.")


def build(slides):
    home = Path.home()
    cache = home / ".codex/plugins/cache/openai-primary-runtime/presentations"
    runtime = home / ".cache/codex-runtimes/codex-primary-runtime/dependencies"
    defaults = {
        "SKILL_DIR": cache / "26.1130.10127/skills/presentations",
        "RUNTIME_NODE": runtime / "node/bin/node",
        "RUNTIME_NODE_MODULES": runtime / "node/node_modules",
        "RUNTIME_PYTHON": runtime / "python/bin/python3",
        "RUNTIME_BIN_DIR": runtime / "bin/override",
    }
    env = os.environ.copy()
    for name, default in defaults.items():
        env.setdefault(name, str(default))
        check(Path(env[name]).is_absolute() and Path(env[name]).exists(), f"Set {name} to a local path")
    PRIVATE.mkdir(exist_ok=True, parents=True)
    work = Path(tempfile.mkdtemp(prefix="review-", dir=PRIVATE))
    print(f"Review directory {work}", flush=True)
    env.update(PYTHONDONTWRITEBYTECODE="1", TMPDIR=str(work), XDG_CACHE_HOME=str(work / "cache"))
    (work / "inputs.json").write_text(json.dumps(slides, ensure_ascii=False, indent=2), encoding="utf-8")
    subprocess.run([env["RUNTIME_NODE"], HERE / "slides.mjs"], env=env, cwd=work, check=True)
    result = work / "output" / DECK.name
    verify(result, slides)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["verify", "build"], nargs="?", default="verify")
    parser.add_argument("--save", action="store_true", help="Replace only this talk's checked-in PPTX")
    args = parser.parse_args()
    inputs = content()
    if args.action == "verify":
        check(not args.save, "Use build --save to replace this talk")
        verify(DECK, inputs)
    else:
        result = build(inputs)
        if args.save:
            shutil.copyfile(result, DECK)
            verify(DECK, inputs)


if __name__ == "__main__":
    main()
