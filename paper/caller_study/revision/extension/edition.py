"""Generate the illustrated and two journal review copies with the existing renderer."""
from datetime import datetime, timezone
from pathlib import Path
from .. import publish

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parents[1] / "output/Extended"
WORK = HERE.parents[3] / ".research-state/caller-extension"
prepare_original = publish.prepare


def prepare(text, illustrated=False):
    doc = prepare_original(text, illustrated)
    if len(doc.tables) != 5:
        raise ValueError("Expected five data tables")
    for p in doc.paragraphs:
        if p.text.startswith("Each entry in the last three"):
            p.style = "Caption"
            p.paragraph_format.keep_together = True
        if p.text.startswith(("S4 File.", "S5 File.")):
            p.paragraph_format.keep_together = True
        if p.text.startswith("S4 File."):
            p.paragraph_format.keep_with_next = True
    return doc


def main():
    publish.OUT, publish.TMP = OUTPUT, WORK
    publish.ART = (HERE / "article.md").read_text().strip()
    publish.prepare = prepare
    original = publish.ts.setup

    def setup(illustrated):
        doc = original(illustrated)
        date = datetime(2026, 12, 22, tzinfo=timezone.utc)
        doc.core_properties.created = doc.core_properties.modified = date
        return doc

    publish.ts.setup = setup
    try:
        publish.figures()
        publish.documents()
        publish.graphical()
    finally:
        publish.ts.setup = original
        publish.prepare = prepare_original


if __name__ == "__main__":
    main()
