"""Draw the two decision frontiers and the four question policies as an offline SVG."""

import argparse
from math import hypot
from pathlib import Path
from xml.sax.saxutils import escape

from .reference import make


OUTPUT = Path(__file__).with_suffix(".svg")
INK, TEAL, MUTED, LINE, AMBER = "#132E3C", "#026B68", "#405963", "#D8E3E4", "#EBA94A"


def render():
    data = make()
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="966" height="434" '
             'viewBox="0 0 966 434" role="img" aria-labelledby="title desc">',
             '<title id="title">Repair and preservation limits, and optimal question intervals</title>',
             '<desc id="desc">On quad60, equal preservation and repair reach 60% with '
             'the full log and 53.33% with four reads. The question interval narrows '
             'when attempted edits can fail.</desc>',
             '<rect width="966" height="434" fill="white"/>',
             '<g font-family="Helvetica,Arial,sans-serif" font-size="15">']
    emit = parts.append

    def text(x, y, value, anchor="start", color=INK, size=15, bold=False):
        emit(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
             f'font-size="{size}" font-weight="{700 if bold else 400}">{escape(value)}</text>')

    def line(x1, y1, x2, y2, color=LINE, width=1, dash=None):
        # Filled shapes also work in readers that omit SVG stroke attributes.
        length = hypot(x2 - x1, y2 - y1)
        dx, dy = (x2 - x1) / length, (y2 - y1) / length
        on, off = dash or (length, 0)
        a, path = 0, []
        while a < length:
            b = min(a + on, length)
            corners = []
            for t, side in ((a, -1), (b, -1), (b, 1), (a, 1)):
                x = x1 + dx * t - dy * width * side / 2
                y = y1 + dy * t + dx * width * side / 2
                corners.append(f"{x:.2f},{y:.2f}")
            path.append("M" + "L".join(corners) + "Z")
            a += on + off
        emit(f'<path d="{"".join(path)}" fill="{color}"/>')

    text(24, 31, "A    Maximum repair at each preservation rate", size=18, bold=True)
    text(512, 31, "B    Optimal action if an edit can fail", size=18, bold=True)
    line(482, 13, 482, 415)
    for x, label, color, dash in ((25, "Full log", TEAL, None), (146, "Four reads", INK, (7, 4)),
                                  (301, "No reads", MUTED, (2, 4))):
        line(x, 60, x + 28, 60, color, 3, dash)
        text(x + 36, 65, label)
    text(24, 99, "Repair (%)", color=MUTED)
    for i in range(6):
        x, y = 60 + i * 78, 364 - i * 50
        line(x, 114, x, 364)
        line(60, y, 450, y)
        text(x, 385, str(i * 20), "middle", MUTED, 14)
        text(49, y + 5, str(i * 20), "end", MUTED, 14)
    text(255, 414, "Preservation (%)", "middle", MUTED)
    line(60, 114, 450, 364, MUTED, 2, (2, 4))
    geometry = data["quad60"]
    for kind, color, dash in (("full", TEAL, None), ("adaptive", INK, (7, 4))):
        points = geometry[kind]["vertices"]
        scale = geometry["units_per_axis"]
        xy = [(60 + 390 * p / scale, 364 - 250 * f / scale) for p, f in points]
        for left, right in zip(xy, xy[1:]):
            line(*left, *right, color, 3, dash)
        for x, y in xy[1:-1]:
            emit(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{color}"/>')
    equal = max(min(point) for point in geometry["full"]["vertices"])
    text(308, 204, f"{equal / scale:.0%} each", color=TEAL, bold=True)

    for x, label, color in ((513, "Edit", TEAL), (624, "Ask", AMBER), (732, "Keep", INK)):
        emit(f'<rect x="{x}" y="51" width="20" height="13" fill="{color}"/>')
        text(x + 28, 64, label)
    text(513, 98, "Implementation", color=MUTED)
    text(937, 98, "Ask interval", "end", MUTED)
    policies = data["question_budget"]["policies"]
    labels = ("Perfect switch", "Strict grading", "Fallback to start", "Fallback and 0.10 edit fee")
    for i, (key, label) in enumerate(zip(("menu", "strict", "fallback", "fallback_fee"),
                                        labels, strict=True)):
        y = 136 + i * 68
        a, b = policies[key]["ask_between"]
        text(513, y - 9, label, bold=True)
        text(937, y - 9, f"{float(a):.2%} – {float(b):.2%}", "end")
        for start, end, fill in ((0, a, TEAL), (a, b, AMBER), (b, 1, INK)):
            emit(f'<rect x="{513 + 424 * float(start):.2f}" y="{y}" height="24" '
                 f'width="{424 * float(end - start):.2f}" fill="{fill}"/>')
    for i in range(6):
        text(513 + i * 424 / 5, 385, str(20 * i), "middle", MUTED, 14)
    text(725, 414, "Probability the start is correct (%)", "middle", MUTED)
    emit("</g></svg>")
    return ("\n".join(parts) + "\n").encode("utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    payload = render()
    if parser.parse_args().write:
        OUTPUT.write_bytes(payload)
    if OUTPUT.read_bytes() != payload:
        raise SystemExit("The figure differs from the computed decision policies.")
    print("Verified", OUTPUT.name, len(payload), "bytes")
