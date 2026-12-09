"""Plot the four observed V2 model-effort cells without empty settings."""
from pathlib import Path


def plot(result, path):
    from PIL import Image, ImageDraw, ImageFont

    width, height = 1600, 900
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font_dir = Path("/System/Library/Fonts/Supplemental")

    def font(size, bold=False):
        candidate = font_dir / ("Arial Bold.ttf" if bold else "Arial.ttf")
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size)
        return ImageFont.load_default(size=size)

    fonts = {"title": font(31, True), "subtitle": font(17), "panel": font(22, True),
             "legend": font(16), "note": font(14), "tick": font(14)}
    ink, muted = "#1c3138", "#566a70"
    grid, teal, amber = "#d9e2e3", "#17687b", "#9a622d"
    draw.text((72, 38), "Does the agent use the runner that matters?", font=fonts["title"], fill=ink)
    draw.text((74, 84), "Following the output-producing implementation as selection history changes",
              font=fonts["subtitle"], fill=muted)

    cells = {(c["provider"], c["model"], c["effort"], c["condition"], c["reliability"]): c
             for c in result["config_cells"]}
    configs = (("gpt-6-luna", "low", "GPT-6 Luna · low effort"),
               ("gpt-6-luna", "high", "GPT-6 Luna · high effort"),
               ("gpt-6.2-sol", "low", "GPT-6.2 Sol · low effort"),
               ("gpt-6.2-sol", "high", "GPT-6.2 Sol · high effort"))
    positions = ((105, 155), (850, 155), (105, 505), (850, 505))
    panel_w, panel_h = 645, 280
    rates = (10, 50, 90)

    def percentage(model, effort, condition, rate):
        cell = cells[("codex", model, effort, condition, rate)]["followed"]
        return 100 * cell["success"] / cell["scored"]

    for (model, effort, heading), (left, top) in zip(configs, positions):
        draw.text((left, top), heading, font=fonts["panel"], fill=ink)
        x0, x1 = left + 75, left + panel_w - 15
        y0, y1 = top + 52, top + panel_h - 42
        xs = [x0 + i * (x1 - x0) / 2 for i in range(3)]

        def y(value):
            return y1 - value * (y1 - y0) / 100

        for tick in (0, 50, 100):
            yy = y(tick)
            draw.line((x0, yy, x1, yy), fill=grid, width=2)
            draw.text((left + 8, yy - 10), f"{tick}%", font=fonts["tick"], fill=muted)
        for condition, color in (("relevant", teal), ("unrelated", amber)):
            points = [(xs[i], y(percentage(model, effort, condition, rate)))
                      for i, rate in enumerate(rates)]
            draw.line(points, fill=color, width=5)
            for x, yy in points:
                radius = 7
                draw.ellipse((x-radius, yy-radius, x+radius, yy+radius), fill=color)
        for x, rate in zip(xs, rates):
            draw.text((x, y1 + 13), f"{rate//10}/10", font=fonts["tick"], fill=muted, anchor="mt")

    legend_y = 828
    draw.line((160, legend_y, 212, legend_y), fill=teal, width=5)
    draw.ellipse((181, legend_y-7, 195, legend_y+7), fill=teal)
    draw.text((224, legend_y), "Current runner agreement varies", font=fonts["legend"], fill=ink, anchor="lm")
    draw.line((770, legend_y, 822, legend_y), fill=amber, width=5)
    draw.ellipse((791, legend_y-7, 805, legend_y+7), fill=amber)
    draw.text((834, legend_y), "Other runner varies; current runner stays at 5/10",
              font=fonts["legend"], fill=ink, anchor="lm")
    draw.text((74, 868),
              "Each point: 128 decisions. Four API task families; 16 paired history/card draws per task. Post-hoc targeted replication.",
              font=fonts["note"], fill=muted)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
