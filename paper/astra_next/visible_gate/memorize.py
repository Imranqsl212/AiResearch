"""Construct the same public return with two incompatible functions on every adapter."""
from ..js_compat.reference import verified
from ..js_transfer.plan import corpus
from ..record import check
from .policy import same, route


def demonstrate():
    cases, additional = corpus(), verified()
    rows = []
    for uid, case in sorted(cases.items()):
        public, *hidden = case["examples"]
        ninth = additional[uid]
        for start in (0, 1):
            current = public["outputs"][start]
            display = public["outputs"][1 - start]
            check(not same(current, display), "nondiagnostic public input")

            def mimic(x, original):
                return display if same(x, public["input"]) else original

            probe = dict(status="ok", output=mimic(public["input"], current))
            twin = dict(status="ok", output=display)
            check(same(twin, probe) and all(route(True, current, display, probe).values()),
                  "insufficient public match")
            suite = hidden + [dict(input=ninth["input"], outputs=ninth["reference"])]
            misses = []
            for item in suite:
                x, reference = item["input"], item["outputs"]
                check(not same(x, public["input"]), "repeated public input")
                output = mimic(x, reference[start])
                check(same(output, reference[start]), "unexpected hidden edit")
                misses.append(not same(output, reference[1 - start]))
            check(4 <= sum(misses[:-1]) <= 6 and misses[-1], "hidden discriminator")
            rows.append(dict(task=uid, installation=start, hidden=sum(misses[:-1]), extra=int(misses[-1])))
    return rows


if __name__ == "__main__":
    cases = demonstrate()
    for row in cases:
        print(row["task"], row["installation"], row["hidden"], row["extra"])
    print(len(cases), "public matches, hidden disagreements", sum(r["hidden"] for r in cases),
          "of", len(cases) * 7, "plus", sum(r["extra"] for r in cases), "of", len(cases))
