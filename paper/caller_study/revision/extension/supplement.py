"""Create S5 with numeric projections only, plus an inventory of the review edition."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]
OUT = STUDY / "output/Extended"
STATS = OUT / "Statistics"
PROTOCOL = "f4f5f4a6f1ec6a8f1ceb4b3b26f63e166759467ee2d78352d9f9ec88da39d3a5"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def subset(source, fields):
    return {k: source[k] for k in fields.split()}


def numeric_inputs():
    s1 = (STUDY/"results/summary.json").read_bytes()
    s4 = (STUDY/"output/Combined/Statistics/verified.json").read_bytes()
    first = json.loads(s1)["profiles"]
    all_models = json.loads(s4)["models"]
    inputs = {}
    for key, model in all_models.items():
        primary = subset(model["panels"]["primary"],
                         "n numbers posterior gained lost net delta_pp control_pass complete both_valid")
        controls = model["panels"]["aid"]["controls"]["literal"]["by_target"]
        scores = {i: subset(v, "n valid correct") for i, v in controls.items()}
        selected = {"panels": {"primary": primary, "aid": {"controls": {"literal": {"by_target": scores}}}},
                    "block_detail": subset(model["block_detail"], "hit_transition")}
        obj = first[key] if key in first else model["bridge"]
        bridge = {panel: subset(obj["bridge"][panel],
                  "n usable missing successes packages success_only penalized valid_only")
                  for panel in ("fresh", "archive")}
        if key in first:
            first[key] = {"bridge": bridge}
        else:
            selected["bridge"] = {"bridge": bridge}
        inputs[key] = selected
    return {"inputs/initial.json": json_bytes(dict(profiles=first)),
            "inputs/followup.json": json_bytes(dict(models=inputs)),
            "inputs/origins.json": json_bytes({"S1_summary_sha256": digest(s1),
                                                "S4_verified_sha256": digest(s4)})}


def hashes(data):
    return "".join(f"{digest(raw)}  {name}\n" for name, raw in sorted(data.items())).encode()


def main():
    if digest((HERE/"PROTOCOL.md").read_bytes()) != PROTOCOL:
        raise ValueError("The public protocol changed")
    files = numeric_inputs()
    for name in ("__init__.py", "baselines.py", "external.py", "crosscheck.py", "case.py",
                 "fetch_sources.py", "test_baselines.py", "test_external.py", "PROTOCOL.md",
                 "BASELINES.md", "sources.md", "newrefs.md"):
        files["extension/" + name] = (HERE / name).read_bytes()
    files["README.md"] = (HERE/"REPLAY.md").read_bytes()
    recount = (STATS/"recount/agreement.json").read_bytes()
    expected = dict(profiles=2, sites=60, prompts=2880, responses=5760,
                    rows=120, fields_per_row=14, cells=1680, matches=1680,
                    disagreements=0, status="counts_match", independence_verified=False)
    if json.loads(recount) != expected:
        raise ValueError("Reconcile the returned 7B counts with the manuscript before packaging")
    files["Statistics/recount/agreement.json"] = recount
    for folder in ("earlier", "external", "case"):
        for path in sorted((STATS/folder).iterdir()):
            if path.suffix in {".csv", ".json"}:
                files[path.relative_to(OUT).as_posix()] = path.read_bytes()
    files["SHA256SUMS"] = hashes(files)
    dest = OUT/"S5_File.zip"
    with ZipFile(dest, "w") as archive:
        for name, raw in sorted(files.items()):
            archive.writestr(ZipInfo("S5/" + name), raw, compress_type=ZIP_DEFLATED, compresslevel=6)
    with ZipFile(dest) as archive:
        if archive.testzip() is not None or any(archive.read("S5/"+k) != v for k, v in files.items()):
            raise ValueError("Failed S5 verification")
    inventory = {p.relative_to(OUT).as_posix(): p.read_bytes()
                 for p in OUT.rglob("*") if p.is_file() and not p.name.startswith(".")
                 and p.name != "REVIEW_SHA256SUMS" and "Reviewer" not in p.parts}
    (OUT/"REVIEW_SHA256SUMS").write_bytes(hashes(inventory))
    print(dest, len(files), "files", digest(dest.read_bytes()))


if __name__ == "__main__":
    main()
