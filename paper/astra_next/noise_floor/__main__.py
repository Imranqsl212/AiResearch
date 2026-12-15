"""Run the offline repeat analysis and minimax certificate checks."""
from argparse import ArgumentParser
import json

from ..record import check, create
from .study import HERE, report


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--solve", action="store_true", help="also regenerate every exact game strategy")
    parser.add_argument("--write", action="store_true", help="create new local result files exclusively")
    args = parser.parse_args()
    cp, rp = HERE/"certificates.json", HERE/"results.json"
    if args.write:
        check(not cp.exists() and not rp.exists(), "refusing to replace results")
    data, certificates = report(None if args.write or args.solve else json.loads(cp.read_bytes()))
    if args.write:
        create(cp, json.dumps(certificates, sort_keys=True, separators=(",", ":"))+"\n")
        create(rp, json.dumps(data, sort_keys=True, indent=2)+"\n")
    check(certificates == json.loads(cp.read_bytes()), "strategy drift")
    check(data == json.loads(rp.read_bytes()), "repeat report drift")
    print("Verified", sum(len(d) for d in certificates.values()), "positive minimax games")
    for k, r in data["profiles"].items():
        print(k, r["totals"], "prospective", r["optimal_contexts"], r["minimax"],
              r["minimax_draws_05"])


if __name__ == "__main__":
    main()
