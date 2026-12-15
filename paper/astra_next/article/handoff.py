"""A response-only upper bound and three operating points on the same client pairs."""
from ..record import check


def points(d):
    c = d["views"]["confirmed"]
    a = d["confirmed"]["sensitivity"]["all"]
    n = a["pairs"]
    equal = a["counts"]["all_same"]+a["counts"]["same_only_when_told"]
    total = 2*n-equal
    check(n == 40 and sum(a["counts"].values()) == n and c["per_endpoint"] == 10*n, "client pairs")
    check(c["replies"]["edit"] == {"ceiling": 10*total, "constant": equal}
          and total == a["successes_at_most"], "response bound")
    def coord(rec):
        v = rec["kept"], rec["repaired"]
        check(all(0 <= x <= 10*n and x % 10 == 0 for x in v), "client mass")
        return [x//10 for x in v]
    direct = coord(c["guarded_edit"])
    tool = coord(c["policies"]["one"]["unique"])
    answer = coord(c["policies"]["client"]["unique"])
    u = a["one"]["unique"]
    limit = min(n, total-tool[0])
    check([u["preserve"], u["repair"]] == tool and u["max_repair_at_preservation"] == limit,
          "conditional frontier")
    check(sum(direct) <= total and sum(tool)-total == u["success_gap"], "feasibility")
    return dict(pairs=n, equal=equal, maximum=total, edit=direct, one=tool, client=answer,
                boundary=[tool[0], limit])


def draw(f, source):
    from .figures import INK, MUTED, TEXT, RULE, TINT, SEA, WHITE, RED
    from reportlab.lib.colors import HexColor
    def triangle(x, y):
        f.c.setFillColor(HexColor(RED))
        shape = f.c.beginPath()
        shape.moveTo(x, f.h-y+4)
        shape.lineTo(x+4, f.h-y-3)
        shape.lineTo(x-4, f.h-y-3)
        shape.close()
        f.c.drawPath(shape, stroke=0, fill=1)
    f.line(254, 0, 254, 223)
    for bump, key, name in ((0, "t", "Qwen3"), (260, "g", "Granite")):
        d = points(source[key])
        cap = d["maximum"]
        x = lambda n: bump+33+5*n
        y = lambda n: 197-3.65*n
        f.text(bump+1, 10, name, 10.2, INK, True)
        f.text(bump+244, 10, f'{d["equal"]} of 40 pairs identical', 9.1, TEXT, False, "right")
        f.text(bump+1, 31, "Repairs out of 40", 9, INK, True)
        shape = f.c.beginPath()
        shape.moveTo(x(0), f.h-y(0))
        for p, r in ((0, 40), (cap-40, 40), (40, cap-40), (40, 0)):
            shape.lineTo(x(p), f.h-y(r))
        shape.close()
        f.c.setFillColor(HexColor(TINT))
        f.c.drawPath(shape, stroke=0, fill=1)
        for i in range(0, 41, 10):
            f.line(x(i), y(0), x(i), y(40), RULE, .38)
            f.line(x(0), y(i), x(40), y(i), RULE, .38)
            f.text(x(0)-6, y(i)+3, i, 8.5, MUTED, False, "right")
            f.text(x(i), 209, i, 8.5, MUTED, False, "center")
        f.line(x(0), y(0), x(0), y(40), INK, .8)
        f.line(x(0), y(0), x(40), y(0), INK, .8)
        f.line(x(cap-40), y(40), x(40), y(cap-40), INK, 1.15)
        f.text(x(20), 224, "Preservations out of 40", 9, INK, True, "center")
        for kind, label, c, baseline in (
                ("client", "Client + tool", RED, 72),
                ("one", "One + tool", SEA, 98 if key == "t" else 109),
                ("edit", "Edit", INK, 188)):
            p, r = d[kind]
            u, v = x(p), y(r)
            txt = f"{label} ({p}, {r})"
            if kind == "edit":
                left = x(3)
            elif kind == "one":
                left = x(40)-(7 if key == "t" else 2)-f.text_width(txt, 8.8, True)
            else:
                left = u-6-f.text_width(txt, 8.8, True)
            width = f.text_width(txt, 8.8, True)
            f.rect(left-2, baseline-9, width+4, 11, TINT if kind=="edit" else WHITE)
            f.text(left, baseline, txt, 8.8, c, True)
            if kind == "edit":
                f.line(left+width+4, baseline-3, u-5, v-1, c, .65)
                f.rect(u-3, v-3, 6, 6, c)
            else:
                f.line(u-4, baseline+4, u, v-5, c, .65)
                if kind == "client":
                    triangle(u, v)
                else:
                    f.point(u, v, 3.1, c)
        f.text(x(3), y(16), "Edit reply only", 8.7, INK, True)
        f.text(x(3), y(16)+12, f"At most {cap} of 80", 8.6, TEXT)
    f.save()
