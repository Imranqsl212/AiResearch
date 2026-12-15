"""Check stability to a change in hidden-goal weights after transfer replay."""
import argparse
import json
from .study import read, PROFILES


def markdown(data):
    def pair(point):
        return ", ".join(map(str,point))

    def span(row):
        if row is None:
            return "empty"
        return (("[" if row["include_lower"] else "(") + str(row["lower"]) +
                ", " + str(row["upper"]) + ("]" if row["include_upper"] else ")"))

    lines = ["# Fixed decisions under shifted goal weights", "",
             "This calculation reweights the guarded joint grades. It makes no new model calls.",
             "Each pair gives preservation then repair as fractions. Raw has 200 assignments and "
             "100 mass units per endpoint. Masked has 40 assignments and 20 units per endpoint.", "",
             "Coordinates are q6 and q9. Path intervals give the share of chance mixed into the nominal "
             "weights. A strict distance is an infimum and excludes equality.",
             "", "Transfer score SHA-256 " + data["transfer_score_sha256"]]
    for k,title in zip(PROFILES, ("Qwen3 4B Instruct 2507 (primary)","Granite 4.0 Micro"),strict=True):
        result = data["profiles"][k]
        lines += ["","## "+title,"","Masked ("+pair(result["masked"])+")",
                  "", "| q6, q9 | Raw | Raw minus Masked |", "|---|---|---|"]
        for z in [result["nominal"],*result["corners"]]:
            lines.append("| "+" | ".join(map(pair,(z["q6_q9"],z["raw"],z["raw_minus_masked"])))+" |")
        lines += ["","| Repair loss below | Pass at nominal | Distance to change | Passing path |",
                  "|---|---|---|---|"]
        for margin,item in result["criteria"].items():
            change = item["nearest_status_change"]
            radius = "impossible" if not change else ("≥ " if change["attained"] else "> ")+str(change["radius"])
            lines.append("| "+" | ".join((margin,"yes" if item["nominal_pass"] else "no",
                                         radius,span(item["chance_path_pass"])))+" |")
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--json",action="store_true",help="include all rational boundary certificates")
    args = p.parse_args()
    try:
        result = read()
    except (OSError,TypeError,KeyError,ArithmeticError,AttributeError,ValueError) as e:
        p.error(f"Expected two sealed profiles and verified transfer scores ({e})")
    print(json.dumps(result,default=str,sort_keys=True,indent=2,allow_nan=False)
          if args.json else markdown(result))


if __name__ == "__main__":
    main()
