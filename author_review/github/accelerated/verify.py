"""Read-only OSF draft checks. This command can never activate the study."""
import csv
from datetime import datetime, timezone
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import protocol as p
import timeline

S8 = ROOT/"paper/caller_study/output/Intent/S8_File.zip"
ARCHIVE = "dd0b01e3c5d9f841803cf5bab230dd3d0186c1adb1d336a80b6a376565fdd023"
IDENTITY = "c1417d95263d434f739861c789cec020a254b90f4fa2d82f2d09a5a3445fdeb4"
SCHEMA = "42d4dda7e1f302bceda38ad64c699764844e8e9e239f3609a188881c969a7dc6"
DESIGN = "d2826a5ab1ddaae0dd61a42d3b2dfeb102a59d40833b26d4474aa46080a7145f"
SRC = "paper/caller_study/revision/intent/"
ANSWERS = HERE/"osf_answers.json"
PINS = [
    "../registration/identity.json", "../registration/schema.json", "osf_answers.json", "RULES.md", "protocol.py",
    "chronology.py", "../registration/revision.py", "ledger.py", "estimands.py", "../registration/paired.py", "../registration/verdicts.py",
    "coverage_flow.py", "../registration/duplicates.py",
    "../design.py", "../test_design.py", "REVIEWERS.md", "timeline.py", "CAPTURE.md", "COMMITMENT_B.md",
    "../../experts/contract.csv", "../../experts/oracle.csv",
    "../../experts/impact.csv", "../../experts/adjudication.csv"
]
GATES = {
    "before_filing_A": [
        "earlier_filing_reconciliation", "staff_capacity", "contributor_approval", "prior_access_confirmation", "current_schema_review",
        "institutional_ethics_decision", "consent_privacy_retention_and_release_plan",
        "platform_permissions", "permitted_free_host_and_driver", "resource_limits",
        "clock_and_quota_receipts", "licensed_model_and_artifact_verification",
        "acquisition_and_deduplication_code", "source_access_and_role_rules",
        "masked_forms_and_custodian", "exposure_index", "offline_token_counter",
        "static_context_and_mask_checker", "final_A_attachment_manifest_sha256"
    ],
    "before_acquisition": [
        "staff_consent_and_hour_limits", "A_four_timestamps", "distinct_A_id", "public_approved_A_utc", "verified_A_match",
        "explicit_author_acquisition_permission", "confirmed_access_and_budget"
    ],
    "before_recruitment": [
        "explicit_author_recruitment_permission", "approved_invitation_and_contacts",
        "voluntary_consent_process", "qualified_independent_pool"
    ],
    "before_measurement": [
        "selected_and_unavailable_tasks", "masked_eligibility_reviews",
        "independently_verified_oracles", "unavailability_ledger",
        "commitments_and_private_keys_in_separate_store", "dependency_locks",
        "guest_image_and_network_isolation", "runner_and_verifier_code",
        "response_and_verdict_schemas", "ordered_input_and_test_commitments",
        "final_B_attachment_manifest_sha256", "B_four_timestamps", "linked_B_id", "public_approved_B_utc",
        "verified_A_B_match", "confirmed_host_and_budget",
        "explicit_author_measurement_permission"
    ]
}


def digest(payload):
    return sha256(payload).hexdigest()


def design_bytes(spec):
    """Public design fields only. Exclude mutable receipts, form and index digests."""
    fields = ("historical_S8_sha256", "roster", "profile_target", "request",
              "dates_utc_exclusive_ends", "ceilings")
    return json.dumps({k: spec[k] for k in fields}, sort_keys=True, ensure_ascii=False,
                      allow_nan=False, separators=(",", ":")).encode("utf8")


def exact(a, b):
    def dump(value):
        return json.dumps(value, sort_keys=True, allow_nan=False)
    return dump(a) == dump(b)


def unique(pairs):
    result = {}
    for k, v in pairs:
        p.require(k not in result, "duplicate key " + k)
        result[k] = v
    return result


def load(raw):
    return json.loads(raw, object_pairs_hook=unique)


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf8"))))


def form(doc, fields, prior=False):
    p.require(doc["id"] == ("xq6eu" if prior else None), "registration state")
    result = doc["registration_responses"]
    p.require(set(result) == set(fields) and len(fields) == 29, "form positions")
    choices = {}
    for k, expected in fields.items():
        val = result[k]
        kind = expected["type"]
        if kind == "file-input":
            p.require(val == [], "unfiled attachment position")
        elif kind == "long-text-input":
            p.require(type(val) is str and val.strip(), "empty text " + k)
        else:
            values = [val] if kind == "single-select-input" else val
            p.require(type(values) is list and len(values) == 1 and
                      type(values[0]) is str, "selection type " + k)
            key = digest(values[0].encode())
            ids = [int(i) for i, h in expected["options"].items() if h == key]
            p.require(len(ids) == 1, "unrecognized OSF option " + k)
            choices[k] = ids[0]
    return choices


def text_form(doc, fields):
    parts = ["UNFILED DRAFT FOR AUTHOR REVIEW\nNo new registration, recruitment or measurement authorized.",
             doc["title"], doc["description"], "Tags\n" + ", ".join(doc["tags"])]
    for key, item in fields.items():
        val = doc["registration_responses"][key]
        if type(val) is list:
            val = "\n".join(val) or "[]"
        parts.append(key + "   " + item["label"].rstrip() + "\n" + val.rstrip())
    return ("\n\n".join(parts)+"\n").encode()


def identities(library, metadata):
    p.require(len(library) == len(metadata) == 30, "frame size")
    seen, names = set(), set()
    answer = []
    for n, (old, current) in enumerate(zip(library, metadata, strict=True), 1):
        code = f"P{n:02}"
        repo, rid, full = current["repo"], current["id"], current["full_name"]
        p.require(type(rid) is int and rid > 0 and rid not in seen, "repository ID")
        p.require(current["project"] == code == old["project"] and repo == old["repo"],
                  "repository origin")
        p.require(type(full) is str and full.casefold() not in names and
                  current["status"] == "public" and current["response_sha256"] is None
                  and current["url"] == "https://github.com/" + repo, "metadata receipt")
        stamp = datetime.fromisoformat(current["checked_utc"])
        p.require(stamp.tzinfo == timezone.utc and str(stamp.date()) == "2026-12-27",
                  "identity lookup date")
        if code == "P04":
            p.require((repo, rid, full) == ("sdispater/tomlkit", 140365570,
                                           "python-poetry/tomlkit"), "namespace resolution")
        else:
            p.require(full.casefold() == repo.casefold(), "unexpected transfer")
        answer.append(dict(project=code, package=old["package"], historical_version=old["release"],
                           repo_id=rid, github=full))
        seen.add(rid)
        names.add(full.casefold())
    return answer


def historical():
    p.require(digest(S8.read_bytes()) == ARCHIVE, "S8 source integrity")
    with ZipFile(S8) as z:
        eligibility = rows(z.read("Statistics/Panel/eligibility.csv"))
        profile = load(z.read("Inputs/Runs/c22m1/result/panel/olmo.json"))["profile"]
        source = load(z.read(SRC+"osf_answers.json"))
        pins = dict(re.findall(r"\(([a-z]+\.(?:py|json))\) ([a-f0-9]{64})",
                               source["registration_responses"]["344-86"]))
        p.require(len(pins) == 5, "predecessor commitments")
        for name, value in pins.items():
            prefix = "Statistics/Panel/" if name == "panel.json" else SRC
            p.require(digest(z.read(prefix+name)) == value, "predecessor pin " + name)
        packages = load(z.read(SRC+"packages.json"))
        panel = load(z.read("Statistics/Panel/panel.json"))
        for a,b in zip(eligibility, packages[:30], strict=True):
            p.require(a["package"] == b["package"] == panel[a["project"]]["package"]
                      and a["release"] == b["version"], "archived release")
        model = load(z.read(SRC+"models.json"))[0]
        p.require(profile["model"] == p.PROFILE == model["tag"]
                  and profile["manifest"] == model["manifest"]
                  and profile["layers"] == [x["digest"] for x in model["parts"]]
                  and profile["version"] == "0.35.0" and "loader" not in profile
                  and profile["thinking"] is False, "historical model")
        engine = z.read(SRC+"package.py").decode()
        package, = re.findall('sha256="([a-f0-9]{64})"', engine[:600])
        p.require(profile["engine"] in engine, "Ollama executable")
        controls = [r for r in rows(z.read("Statistics/Prospective/controls.csv"))
                    if r["profile"] == "olmo"]
        p.require(len(controls) == 6 and all(int(r["correct"]) >= 90 and
                  int(r["scheduled"]) == 120 and r["complete"] == "True" for r in controls),
                  "historical controls")
    return source, eligibility, dict(profile=profile, model_parts=model["parts"],
                                     linux_amd64_archive_sha256=package)


def expected():
    source, roster, engine = historical()
    receipts = (HERE/"../registration/identity.json").read_bytes()
    schema = (HERE/"../registration/schema.json").read_bytes()
    p.require(digest(receipts) == IDENTITY and digest(schema) == SCHEMA, "metadata integrity")
    fields = load(schema)["fields"]
    form(source, fields, prior=True)
    draft = load(ANSWERS.read_bytes())
    p.require(form(draft, fields) == {"344-4": 11, "344-17": 23, "344-27": 28, "344-32": 36},
              "GitHub study classifications")
    for f in PINS:
        if f.endswith(".csv"):
            header, = list(csv.reader((HERE/f).read_text(encoding="utf8").splitlines()))
            p.require("case_code" in header and len(header) == len(set(header)), "blank form")
    spec = dict(status="UNFILED_DRAFT", public_id=None, collection_authorized=False,
                recruitment_authorized=False, submission_authorized=False,
                historical_S8_sha256=ARCHIVE, roster=identities(roster, load(receipts)),
                profile_target=engine, request=dict(model=p.PROFILE, stream=False,
                keep_alive="1m", format={"type":"string", "enum":["A","B"]},
                options=p.OPTIONS, user_messages=1, additional_messages=0),
                dates_utc_exclusive_ends=timeline.WINDOWS,
                ceilings=dict(frame=30, candidates_for_review=60, selected=30, requests=120,
                              test_invocations=480, http_requests=20000, accelerator_hours=4,
                              seconds_per_request=120, seconds_per_test=60, reserve_hours=1,
                              retained_source_gib=10, retained_test_gib=10,
                              phase_hours=dict(contract=60,oracles=120,impact=30,reserve=30),
                              test_hours=8, participant_hours=240, individual_hours=12),
                required_evidence={key: dict.fromkeys(items) for key, items in GATES.items()},
                draft_material_sha256={f:digest((HERE/f).read_bytes()) for f in PINS})
    spec["draft_design_sha256"] = digest(design_bytes(spec))
    return spec, text_form(draft, fields)


def verify_packet(spec):
    """Verify an extracted draft without reading historical answers or S8."""
    p.require(spec["status"] == "UNFILED_DRAFT" and spec["public_id"] is None and
              all(spec[k + "_authorized"] is False for k in ("submission","collection","recruitment"))
              and exact(spec["required_evidence"], {k:dict.fromkeys(v) for k,v in GATES.items()}),
              "permissions or activation evidence changed")
    p.require(spec["draft_design_sha256"] == digest(design_bytes(spec)) == DESIGN,
              "draft design changed")
    p.require(digest((HERE/"../registration/identity.json").read_bytes()) == IDENTITY and
              digest((HERE/"../registration/schema.json").read_bytes()) == SCHEMA, "reference metadata")
    p.require(exact(spec["draft_material_sha256"],{f:digest((HERE/f).read_bytes()) for f in PINS}),
              "incomplete material or changed content")
    fields = load((HERE/"../registration/schema.json").read_bytes())["fields"]
    draft = load(ANSWERS.read_bytes())
    p.require(form(draft,fields) == {"344-4":11, "344-17":23, "344-27":28, "344-32":36},
              "draft classifications")
    p.require(exact(spec["dates_utc_exclusive_ends"], timeline.WINDOWS), "calendar")
    answers = draft["registration_responses"]
    dates = answers["344-55"]
    for start, end in timeline.WINDOWS.values():
        p.require(f"[{start}, {end})" in dates, "missing UTC window")
    p.require("2028" not in dates and "gh-archive-2027-v1|" in answers["344-44"]
              and "60 cases" in answers["344-51"], "wrong design variant")
    p.require((HERE/"REGISTRATION.txt").read_bytes() == text_form(draft,fields),
              "transcription changed")


def verify():
    spec, shown = expected()
    stored = load((HERE/"manifest.json").read_bytes())
    p.require(exact(stored, spec), "draft or permissions changed")
    verify_packet(stored)
    return shown


if __name__ == "__main__":
    if sys.argv[1:] == ["--packet"]:
        verify_packet(load((HERE/"manifest.json").read_bytes()))
        print("PASS  Draft integrity only. No historical archive or loader verification.")
        print("BLOCKED  Unfiled. No search, recruitment, program execution or inference authorized.")
        sys.exit(0)
    p.require(sys.argv[1:] in ([], ["--text"]), "read-only check, --packet or --text")
    text = verify()
    if sys.argv[1:]:
        sys.stdout.buffer.write(text)
    else:
        print("PASS  29 OSF fields and allowed options in the accelerated GitHub draft and historical XQ6EU form.")
        print("PASS  30 public repository IDs linked to S8, five historical pins and OLMo profile.")
        print("BLOCKED  Unfiled. No search, recruitment, program execution or inference authorized.")
