"""Compare sealed grades and integer outcome counts with an offline reconstruction."""
from fractions import Fraction
import gzip

from .controls import MIGRATIONS, canonical, load, require
from .evidence import ENDPOINTS, Reader
from .roster import MATCHES, MODES, PROFILES, PROJECTS, digest, recordings


FIELDS = ("rows", "valid", "identified", "follow", "working_mass",
          "faulty_mass", "kept_mass", "repaired_mass")


def ten_requests(grade):
    if grade["view"] == "confirmed":
        return [grade["confirmation"]] * 10
    n = 5 if grade["view"] == "masked" else grade["n"]
    p = grade["producer"]
    return [p] * n + [1 - p] * (10 - n)


def outcome(grade, guarded, endpoint):
    choice = grade[endpoint]
    if guarded and not grade["valid"]:
        choice = grade["start"]
    row = dict(rows=1, valid=int(grade["valid"]), identified=int(choice is not None),
               follow=int(choice == grade["producer"]), working_mass=0, faulty_mass=0,
               kept_mass=0, repaired_mass=0)
    for request in ten_requests(grade):
        works = request == grade["start"]
        row["working_mass" if works else "faulty_mass"] += 1
        if request == choice:
            row["kept_mass" if works else "repaired_mass"] += 1
    return row


def counts(grades, guarded, endpoint="joint"):
    sizes = {"raw": 5, "masked": 1, "confirmed": 2, **{f"raw_{n}": 1 for n in MATCHES}}
    bins = {name: dict.fromkeys(FIELDS, 0) for name in sizes}
    for grade in grades:
        row = outcome(grade, guarded, endpoint)
        targets = [grade["view"]]
        if grade["view"] == "raw":
            targets.append(f"raw_{grade['n']}")
        for name in targets:
            for field in FIELDS:
                bins[name][field] += row[field]
    for key, cell in bins.items():
        require(cell["rows"] * 8 == len(grades) * sizes[key] and cell["rows"] > 0, "arm imbalance")
        require(cell["working_mass"] == cell["faulty_mass"] == cell["rows"] * 5, "unbalanced mass")
    return bins


def effects(bins):
    def rate(name, field, scale=1):
        return Fraction(bins[name][field], scale * bins[name]["rows"])

    preserve, repair = [rate("raw", field, 5) - rate("masked", field, 5)
                        for field in ("kept_mass", "repaired_mass")]
    return dict(preservation=str(preserve), repair=str(repair), success=str((preserve + repair) / 2),
                target=20 * preserve >= 1 and 20 * repair > -1,
                tighter=20 * preserve >= 1 and 40 * repair > -1,
                one_nine=str(rate("raw_9", "follow") - rate("raw_1", "follow")),
                four_six=str(rate("raw_6", "follow") - rate("raw_4", "follow")))


def compare_bins(expected, actual, key):
    require(expected.keys() == actual.keys(), f"{key} condition names")
    for name, row in expected.items():
        for field, value in row.items():
            observed = actual[name][field]
            require(type(observed) is int and observed == value, f"{key} {name} {field}")
    return len(expected) * len(FIELDS)


def compare_profile(grades, profile):
    main, extra = 0, 0
    for mode in MODES:
        group = [g for g in grades if g["mode"] == mode]
        for delivery in ("strict", "guarded"):
            guarded = delivery == "guarded"
            for uid in ["all", *PROJECTS]:
                subset = [g for g in group if uid == "all" or g["uid"] == uid]
                key = f"{mode} {delivery} {uid}"
                bins = counts(subset, guarded)
                main += compare_bins(bins, profile["counts"][mode][delivery][uid], key)
                require(canonical(effects(bins)) == canonical(profile["effects"][mode][delivery][uid]),
                        f"{key} contrasts")
            if mode == "edit":
                for endpoint in ENDPOINTS:
                    actual = profile["criteria"][endpoint][delivery]
                    extra += compare_bins(counts(group, guarded, endpoint), actual, endpoint)
                for s, name in enumerate(("forward", "reverse")):
                    subset = [g for g in group if g["start"] == s]
                    actual = profile["by_start"][delivery][name]
                    extra += compare_bins(counts(subset, guarded), actual, name)
    return main, extra


def check_outputs(grades, summary, raw, results):
    saved = load(raw)
    require(saved.keys() == grades.keys() == results["profiles"].keys(), "grade profiles")
    for key in grades:
        for new, old in zip(grades[key], saved[key], strict=True):
            require(canonical(new) == canonical(old), f"grade mismatch {key} {new['trial_id']}")
    require(raw == canonical(grades) + b"\n" and results["grades_sha256"] == digest(grades),
            "noncanonical or changed grade ledger")
    require(canonical(summary) == canonical(results["executions"]), "execution summary mismatch")
    return {k: compare_profile(rows, results["profiles"][k]) for k, rows in grades.items()}


def verify():
    waves, identity = recordings()
    ledger = load(gzip.decompress((MIGRATIONS / "executions.json.gz").read_bytes()))
    reader = Reader(ledger, identity)
    grades = {k: [reader.decode(row, reply) for row, reply in waves[k]] for k in PROFILES}
    summary = reader.summary()
    raw = gzip.decompress((MIGRATIONS / "grades.json.gz").read_bytes())
    results = load((MIGRATIONS / "results.json").read_bytes())
    return check_outputs(grades, summary, raw, results)


if __name__ == "__main__":
    for k, (main, extra) in verify().items():
        print(f"{k} 384 grades, {main} primary fields, {extra} sensitivity fields agree")
