"""Read-only, offline integrity check for the unfiled Rnj protocol. No runner."""
import csv
import gzip
import hashlib
import io
import itertools
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
S8 = "paper/caller_study/output/Intent/S8_File.zip"
ARCHIVE = HERE.parents[1] / S8
S8_SHA = "dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023"
SRC = "paper/caller_study/revision/intent/"
PANEL = "Inputs/Runs/c22m2/result/panel/"
LEDGER = "Statistics/Prospective/main_ledger.csv"
REPEAT = "Statistics/Prospective/repeat_ledger.csv"
ORDER = ["U1", "A1", "A2", "U2"]
PROJECTS = [f"P{i:02d}" for i in range(1, 31)]
SHARED = ["P05", "P10", "P25"]
LAYOUT = {
    2: "Research questions", 4: "Existing data", 14: "Prior access",
    17: "Study type", 27: "Causal scope", 32: "Blinding", 38: "Other blinding",
    40: "Study design", 42: None, 44: "Ordering and randomization",
    47: "Data collection", 49: None, 51: "Sample size", 53: "Sample size rationale",
    55: "Stopping rule", 58: "Manipulated variables", 60: None,
    62: "Measured variables", 64: None, 66: "Indices", 68: None,
    71: "Statistical models", 73: None, 75: "Transformations",
    77: "Inference criteria", 79: "Data exclusion", 81: "Missing data",
    83: "Secondary analyses", 86: "Other information"
}
BEFORE_FILING = [
    "author_metadata_and_approvals", "live_form_crosswalk", "operator_manifest",
    "permitted_free_host", "device_driver_and_environment", "quota_accounting_and_safety_limits",
    "launcher_U_sha256", "launcher_A_sha256", "scheduler_sha256", "collector_sha256",
    "analysis_sha256", "event_and_launcher_schemas_sha256", "input_bundle_sha256",
    "final_freeze_sha256"
]
BEFORE_WINDOW = [
    "distinct_osf_id", "registered_utc", "verified_approved_public_record_utc",
    "record_and_frozen_attachment_match", "platform_permission",
    "explicit_author_compute_authorization", "confirmed_host_identity", "verified_free_balance"
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique(pairs):
    result = {}
    for k, v in pairs:
        require(k not in result, f"duplicate JSON key {k}")
        result[k] = v
    return result


def load(data):
    return json.loads(data, object_pairs_hook=unique)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(data):
    return json.dumps(data, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":"), sort_keys=True).encode("utf-8")


def design_bytes(spec):
    """Keep historical bindings and the design independent of future receipts."""
    return canonical({k: spec[k] for k in ("bindings", "proposal")})


def uid_order():
    """Independent enumeration of all scoring keys, without executable prompts."""
    ids = []
    for pid, flip, menu in itertools.product(PROJECTS, (0, 1), (0, 1)):
        def key(arm, obs=-1, rate=-1, first=-1, target=-1):
            return f"{pid}.{arm}.{flip}.{menu}.{obs}.{rate}.{first}.{target}"
        for target in (0, 1):
            ids.extend([key("copy", target=target), key("named", target=target)])
        for obs in ((2,) if pid in SHARED else (0, 1)):
            ids.append(key("hidden", obs))
            for rate in (1, 9):
                ids.extend([key("stated", obs, rate), key("posterior", obs, rate, 0),
                            key("posterior", obs, rate, 1)])
    def rank(name):
        return sha(("20261222|" + name).encode())
    return sorted(ids, key=lambda uid: (rank(uid[:3]), rank(uid)))


def projection(rows, lines, previous):
    """Use archived request hashes. Read no historical decision into a new lane."""
    result = []
    keys = ("pid", "arm", "flip", "menu", "obs", "rate", "first", "target")
    expected = uid_order()
    require(len(rows) == len(expected) == 2076 and len(lines) == 4152, "ledger size")
    for i, (row, uid) in enumerate(zip(rows, expected, strict=True), 1):
        require(uid == ".".join(row[k] for k in keys) and row["sequence"] == str(i),
                f"schedule mismatch at {i}")
        launch, end = lines[2*i-2:2*i]
        start = load(launch)
        require(start["i"] == i and start["previous"] == previous and
                start["request"] == row["request"] and load(end)["start"] == sha(launch),
                f"request journal mismatch at {i}")
        previous = sha(end)
        result.append([i, uid, row["prompt_sha256"], row["request"]])
    for k in (2, 3):
        hashes = {entry[k] for entry in result}
        require(len(hashes) == 2076 and all(re.fullmatch("[0-9a-f]{64}", h) for h in hashes),
                "bad or repeated digest")
    return result


def sources(archive=ARCHIVE):
    require(sha(archive.read_bytes()) == S8_SHA, "unexpected S8 SHA-256")
    with ZipFile(archive) as z:
        old = load(z.read(SRC + "osf_answers.json"))
        info = load(z.read(SRC + "publication.json"))
        require(old["id"] == info["id"] == "xq6eu", "source identity")
        pins = dict(re.findall(r"\(([a-z]+\.(?:py|json))\) ([a-f0-9]{64})",
                               old["registration_responses"]["344-86"]))
        require(set(pins) == {"panel.json", "panel.py", "schedule.py", "models.json",
                              "packages.json"}, "five source commitments")
        for name, value in pins.items():
            path = ("Statistics/Panel/" if name == "panel.json" else SRC) + name
            require(sha(z.read(path)) == value, "wrong " + name)
        project_list = load(z.read("Statistics/Panel/panel.json"))
        packages = load(z.read(SRC + "packages.json"))
        traces, versions, shared = {}, {}, []
        require(list(project_list) == PROJECTS, "project roster")
        for pid, package in zip(PROJECTS, packages[:30], strict=True):
            require(project_list[pid]["package"] == package["package"], "project identity")
            versions[pid] = package["package"] + "==" + package["version"]
            for order in (0, 1):
                name = f"Inputs/Executions/{pid}-{order}.json"
                data = z.read(name)
                traces[name] = sha(data)
                calls = sorted(load(data)["calls"], key=lambda x: x["index"])
                require([c["index"] for c in calls] == list(range(10)) and
                        all(canonical(c["selected"]) == canonical(c["explicit"]) for c in calls),
                        f"reference coverage {pid}")
                if order == 0:
                    first = canonical(calls)
                    cal = calls[0]["explicit"]
                    if canonical(cal[0]) == canonical(cal[1]):
                        shared.append(pid)
                else:
                    require(first == canonical(calls), f"trace order mismatch {pid}")
        require(shared == SHARED, "calibration collisions")
        meta = z.read(PANEL + "rnj.json")
        profile = load(meta)["profile"]
        [model] = [x for x in load(z.read(SRC + "models.json")) if x["tag"] == "rnj-1:8b"]
        require(profile["model"] == model["tag"] and profile["manifest"] == model["manifest"]
                and profile["layers"] == [p["digest"] for p in model["parts"]], "Rnj identity")
        rows = [r for r in csv.DictReader(io.StringIO(z.read(LEDGER).decode())) if r["profile"] == "rnj"]
        repeats = [r for r in csv.DictReader(io.StringIO(z.read(REPEAT).decode())) if r["profile"] == "rnj"]
        original = {r["request"]: r for r in rows}
        require(len({r["request"] for r in repeats}) == len(repeats) == 404 and
                len({r["pid"] for r in repeats}) == 6 and
                sum(r["arm"] in ("copy", "named") for r in repeats) == 96 and
                all(r["request"] in original and r["state"] == "valid" and
                    r["physical"] in ("0", "1") and
                    all(original[r["request"]][k] == r[k] for k in
                        ("state", "physical", "prompt_sha256", "pid", "arm", "flip", "menu",
                         "obs", "rate", "first", "target")) for r in repeats),
                "historical repeat disclosure")
        lines = gzip.decompress(z.read(PANEL + "rnj.jsonl.gz")).splitlines()
        index = projection(rows, lines, sha(meta.rstrip()))
        proposal = [[lane + "." + uid, i, prompt, request]
                    for lane in ORDER for i, uid, prompt, request in index]
        require(len(set(x[0] for x in proposal)) == 8304, "repeated proposed identifier")
        bindings = {
            "archive": S8, "archive_sha256": S8_SHA,
            "predecessor": {"id": old["id"], "doi": info["doi"], "url": info["url"],
                            "registered_utc": info["date_registered_osf"] + "Z",
                            "commitments_sha256": pins},
            "project_versions": versions, "shared_calibration": shared,
            "execution_file_map_sha256": sha(canonical(traces)),
            "historical_model": model, "historical_adapted_profile": profile,
            "historical_worker": load(z.read(PANEL + "machine.json")),
            "historical_archive_member_sha256": {path: sha(z.read(path)) for path in
                (SRC + "osf_answers.json", SRC + "package.py", SRC + "accelerator.py",
                 SRC + "rnj_loader.py", PANEL + "rnj.json", PANEL + "rnj.jsonl.gz", LEDGER, REPEAT)},
            "historical_schedule_sha256": sha(canonical(index)),
            "proposed_schedule_sha256": sha(canonical(proposal)),
        }
    return old, bindings


def manifest(bindings):
    spec = {
        "status": "UNFILED_DRAFT", "collection_authorized": False, "new_osf_id": None,
        "bindings": bindings,
        "proposal": {
            "window_utc": ["2027-02-01T00:00:00Z", "2027-02-01T06:00:00Z"],
            "reserve_accelerator_hours": 1, "max_attempts_per_id": 1,
            "probe_order": ["U", "A"], "probe_text": "Return the letter A.",
            "lanes": ORDER, "cross_pairs": [["U1", "A1"], ["A2", "U2"]],
            "within_pairs": [["U1", "U2"], ["A1", "A2"]],
            "max_probes": 2, "max_study_requests": 8304,
            "per_lane": {"hidden": 228, "stated": 456, "posterior": 912, "copy": 240, "named": 240},
            "extra_arguments": {"U": [], "A": ["--override-kv", "gemma3.attention.sliding_window=int:0"]},
            "ollama_linux_amd64_tar_zst_sha256": "1c114a6b220c5efca2ef2b1e5f01d1e535e26f6cd6d1678c8489325d2835e525",
            "interface": {"model": "rnj-1:8b", "version": "0.35.0", "messages": "one user turn",
                          "stream": False, "keep_alive": "1m", "think_field": "absent",
                          "format": {"type": "string", "enum": ["A", "B"]},
                          "options": {"num_ctx": 4096, "num_predict": 24, "num_gpu": 99,
                                      "num_thread": 1, "num_batch": 128, "temperature": 0, "seed": 20261222}}
        },
        "required_before_filing": dict.fromkeys(BEFORE_FILING),
        "required_before_window": dict.fromkeys(BEFORE_WINDOW)
    }
    spec["draft_design_sha256"] = sha(design_bytes(spec))
    return spec


def render(doc):
    lines = ["UNFILED DRAFT FOR AUTHOR REVIEW", "No OSF ID assigned. Collection is blocked.",
             "", doc["title"], "", doc["description"], "", "Tags", ", ".join(doc["tags"])]
    for number, label in LAYOUT.items():
        key = f"344-{number}"
        value = doc["registration_responses"][key]
        lines.extend(["", key + "   " + (label or "Empty array in local form")])
        lines.append(("\n".join(value).rstrip() if value else "[]") if isinstance(value, list) else value)
    return "\n".join(lines) + "\n"


def validate(doc, old, bindings, actual):
    require(set(doc) == set(old) and doc["id"] is None and doc["title"] != old["title"],
            "use a separate unfiled record")
    require(canonical(actual) == canonical(manifest(bindings)), "binding, gate or plan changed")
    answers, original = doc["registration_responses"], old["registration_responses"]
    require(list(answers) == list(original) == [f"344-{n}" for n in LAYOUT], "29 form keys")
    for number in LAYOUT:
        key = f"344-{number}"
        value = answers[key]
        if isinstance(original[key], list) or number == 4:
            require(value == original[key], "form choice mismatch " + key)
        else:
            require(type(value) is str and value.strip() and value != original[key], "draft text " + key)
    for pin in [*bindings["predecessor"]["commitments_sha256"].values(),
                bindings["proposed_schedule_sha256"], bindings["historical_model"]["manifest"]]:
        require(pin in answers["344-86"], "missing source or schedule commitment")
    for key, marker in [(14, "0/404"), (40, "U1, A1, A2, U2"), (55, "1 February 2027"), (55, "06:00 UTC"),
                        (55, "one accelerator hour"), (51, "8,304"), (77, "90/120")]:
        require(marker in answers[f"344-{key}"], "missing design detail " + marker)


def check():
    old, bindings = sources()
    doc = load((HERE / "osf_answers.json").read_bytes())
    validate(doc, old, bindings, load((HERE / "manifest.json").read_bytes()))
    require(render(doc).encode() == (HERE / "REGISTRATION.txt").read_bytes(), "text drift")
    print("PASS  29 form fields, five predecessor pins, 60 execution files, 2,076 ordered historical keys.")
    print("PLAN  4 x 2,076 = 8,304 unique study IDs maximum plus at most two equipment probes.")
    print("BLOCKED  Unfiled. No operator freeze, authorized host, new public registration or permission.")


if __name__ == "__main__":
    if sys.argv[1:] == ["--text"]:
        print(render(load((HERE / "osf_answers.json").read_bytes())), end="")
    elif sys.argv[1:]:
        raise SystemExit("Only --text or no argument is supported.")
    else:
        check()
