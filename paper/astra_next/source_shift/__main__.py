"""Report sharp source-share intervals after both transfer waves close."""
import argparse
import json
import zlib

from .bounds import Span
from .study import NAMES, replay


def exact(obj):
    if isinstance(obj, Span):
        return obj._asdict()
    if isinstance(obj, dict):
        return {key: exact(value) for key, value in obj.items()}
    if isinstance(obj, list):
        return list(map(exact, obj))
    return obj


def markdown(data):
    lines = ["# How much of the display evidence could be unrelated?", "",
             "Each interval gives the **overall share** of unrelated displays. Some and all "
             "refer to allocations at that exact share. Square brackets include equality.",
             "Both practical targets require a preservation gain of at least 5 pp. "
             "The stated repair loss must be strictly smaller than the margin."]
    targets = {"five": "5 pp margin", "tight": "2.5 pp margin", "positive": "Both gains > 0"}
    scopes = {"common": "Common", "count_pair": "By count pair",
              "project_start_pair": "By project, start and count pair"}
    for k, name in NAMES.items():
        row = data["profiles"][k]
        lines += ["", "## " + name, "", "| Guarded Edit | Preservation | Repair |",
                  "|---|---:|---:|"]
        for field, title in [("masked", "Masked"), ("raw_linked", "Raw, linked"),
                             ("raw_unrelated", "Raw, unrelated")]:
            p, r = row[field]
            lines.append(f"| {title} | {float(p):.1%} | {float(r):.1%} |")
        lines += ["", "| Source share | Target | Some | All |", "|---|---|---|---|"]
        for scope, label in scopes.items():
            results = row["scenarios"][scope]["targets"]
            for key, title in targets.items():
                item = results[key]
                some = item["possible"] or "None"
                every = " ∪ ".join(map(str, item["guaranteed"])) or "None"
                lines.append(f"| {label} | {title} | {some} | {every} |")
        best = row["scenarios"]["project_start_pair"]["targets"]["positive"]
        verdict = "possible" if best["max_min_slack"] > 0 else "impossible"
        lines += ["", f"Strict gains on both endpoints are **{verdict}** under the most flexible "
                  f"allocation. At best, the smaller of the two gains is {100*best['max_min_slack']} pp "
                  f"(supporting weight on preservation {best['preservation_weight']})."]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sealed", required=True, action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        data = replay()
    except (OSError, EOFError, KeyError, TypeError, ValueError, zlib.error) as exc:
        parser.error(f"Two sealed waves and complete joint grades required ({exc})")
    print(json.dumps(exact(data), default=str, indent=2, sort_keys=True)
          if args.json else markdown(data))


if __name__ == "__main__":
    main()
