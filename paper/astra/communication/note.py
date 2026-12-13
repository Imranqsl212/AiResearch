"""Build the developer handout from the independent recount with ReportLab."""
import json
from pathlib import Path
from reportlab.lib.colors import HexColor
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit

ROOT = Path(__file__).resolve().parent
INK = "#142E3A"
TEAL = "#026B68"
TINT = "#EDF5F3"
GRAY = "#425A64"


def build():
    data = json.loads((ROOT.parent / "stat.json").read_text())
    name = "Sol_low"
    main = data["producer_rematch"]["contrasts"][name]
    assert main["followed"] == [0, 76, 37, 38]
    outcomes = data["outcomes"]["overall"]
    page = Canvas(str(ROOT / "developer.pdf"), pagesize=(612, 792), invariant=1)
    page.setTitle("What does an execution log tell you?")
    page.setAuthor("")

    def line(x, top, text, size=12, font="Helvetica", color=INK, edge=564):
        assert x + page.stringWidth(text, font, size) <= edge, text
        page.setFont(font, size)
        page.setFillColor(HexColor(color))
        page.drawString(x, 792 - top, text)

    def paragraph(top, text, max_rows, size=12, color=INK):
        rows = simpleSplit(text, "Helvetica", size, 514)
        assert len(rows) <= max_rows, rows
        for i, row in enumerate(rows):
            line(48, top + 16 * i, row, size, color=color)

    def rule(top):
        page.setStrokeColor(HexColor("#ADC4C3"))
        page.setLineWidth(0.7)
        page.line(48, 792 - top, 564, 792 - top)

    def label(top, text):
        line(48, top, text, 11, "Helvetica-Bold", TEAL)

    label(45, "DEVELOPER NOTE    /    CODE REVIEW")
    line(456, 45, "13 DECEMBER 2026", 10, "Helvetica-Bold", GRAY)
    rule(57)
    line(48, 96, "What does an execution log tell you?", 28, "Helvetica-Bold")
    paragraph(123, "A colleague ran a sorter on [8, -2, 8] and got [-2, 8]. The installed sorter keeps duplicates. Should you change it? A customer building a list needs both eights. An index of unique keys needs one.", 3)
    label(196, "01    CHECK WHO CAN SET THE REQUIREMENT")
    paragraph(219, "Ask whether the output is an acceptance criterion or a record of what ran. If the caller specifies unique keys, switch. If a runner picked an implementation, find out how it chose.", 3)
    page.setFillColor(HexColor(TINT))
    page.rect(48, 792 - 370, 516, 105, fill=1, stroke=0)
    for i, (agreements, action, detail) in enumerate([
        (1, "KEEP", "The runner usually executes the other program."),
        (5, "ASK", "The log leaves both goals equally likely."),
        (9, "SWITCH", "The runner usually executes the requested code."),
    ]):
        top = 290 + i * 31
        line(62, top, f"{agreements}/10 matches", 11, "Helvetica-Bold")
        line(168, top, action, 11, "Helvetica-Bold", TEAL)
        line(252, top, detail, 11)
    paragraph(389, "Illustration only. The log enumerates all ten equally likely cards for today's runner. Each match runs the requested program. Assume equal prior odds, unit error costs, an uninformative start and a certain answer costing 0.15. Another independent runner's log is irrelevant.", 3, 10.5, GRAY)
    label(456, "02    TRACK THE ACTUAL DECISION")
    paragraph(479, "Two runs can produce different values even when the model picks the same program. In a retrospective comparison with the display and start held fixed, Sol low followed the producing program in 0/76 versus 76/76 cases as the current runner went from one to nine matches. Changing the other runner gave 37/76 versus 38/76. The hidden request could change.", 4, 11.5)
    label(570, "03    CHECK BOTH KINDS OF START")
    for i, (key, text) in enumerate([(None, "Choice policy"), ("KEEP", "Always keep"), (name, "Sol low")]):
        top = 598 + i * 23
        values = ["Working starts preserved", "Faulty starts repaired"]
        if key:
            r = outcomes[key]["all"]
            values = [f"{r[k][0]} / {r[k][1]}" for k in ("preservation", "repair")]
        for x, v in zip((48, 222, 414), (text, *values)):
            line(x, top, v, 11.5, "Helvetica-Bold" if not i else "Helvetica")
        rule(top + 6)
    paragraph(677, "Score behavior on undisplayed inputs before and after an edit. Record invalid replies and the cost of asking. The figures above describe choices between programs on four Python APIs. Whether execution history prevents regressions in independent edits remains open.", 3, 11.5)
    rule(741)
    line(48, 759, "When Should a Model Put the Bug Back?    /    Tables 2 and 4    /    Local demo in demo/index.html", 10, "Helvetica", GRAY)
    page.showPage()
    page.save()


if __name__ == "__main__":
    build()
