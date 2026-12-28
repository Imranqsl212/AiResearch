"""Compare OSF and frozen bytes. Optionally inspect retained notebooks as data only.

This program never contacts OSF or any inference service. The author-only check
writes a small projection, excluding account metadata, raw paths and logs.
"""
from __future__ import annotations

import argparse
import ast
import base64
from datetime import datetime, timezone
from pathlib import Path
import re
import sys
import zlib
from zipfile import ZipFile

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import (DEADLINE, DOI, HERE, LOCK, OUT, PANEL, PIDS, REGISTERED, ROOT,
                     S9, S9_SHA, SRC, Source, decode, file_hash, instant, members,
                     pin, pretty, render, require, sha, wire)

OSF = "https://api.osf.io/v2/registrations/xq6eu/"
EVIDENCE = HERE / "evidence"
RUN = "Inputs/Runs/"


def lock(src):
    record = src.obj(SRC + "osf_answers.json")
    publication = src.obj(SRC + "publication.json")
    require(record["id"] == publication["id"] == "xq6eu" and publication["doi"] == DOI
            and publication["date_registered_osf"] + "Z" == REGISTERED, "registration")
    form = record["registration_responses"]
    hashes = re.findall(r"\((\w+\.(?:py|json))\) ([0-9a-f]{64})", form["344-86"])
    require(len(hashes) == len(LOCK) and dict(hashes) == LOCK, "OSF commitments")
    for name, checksum in LOCK.items():
        member = PANEL if name == "panel.json" else SRC + name
        pin(src.raw(member), checksum, name)
    require("21:30 UTC on 22 December 2026" in form["344-55"] and
            instant(REGISTERED) < instant(DEADLINE), "stopping time")
    return record


def check_osf(src, response, identifiers):
    """Allow administrative metadata to change. Compare the full research fields."""
    expected = lock(src)
    rec = decode(response)["data"]
    a = rec["attributes"]
    require(rec["id"] == expected["id"] and rec["type"] == "registrations", "wrong OSF ID")
    require(all(a[k] == v for k, v in expected.items() if k != "id"), "OSF content changed")
    require(a["date_registered"] + "Z" == REGISTERED, "OSF timestamp")
    require(a["public"] and a["revision_state"] == "approved" and
            not (a["withdrawn"] or a["archiving"] or a["pending_registration_approval"]), "OSF state")
    matches = [i for i in decode(identifiers)["data"] if
               i["attributes"]["category"] == "doi" and i["attributes"]["value"].upper() == DOI
               and i["relationships"]["referent"]["data"] == {"id": "xq6eu", "type": "registrations"}]
    require(len(matches) == 1, "DOI attribution")
    form = a["registration_responses"]
    return dict(api=OSF, identifier_api=OSF + "identifiers/", doi=DOI, registered=REGISTERED,
                public=a["public"], approval=a["revision_state"], withdrawn=a["withdrawn"],
                responses=len(form), nonempty=sum(bool(x) for x in form.values()),
                response_sha256=sha(response), identifiers_sha256=sha(identifiers),
                research_fields_sha256=sha(wire(expected)), files=LOCK)


def compare_checkout(src, portable=False):
    for n, checksum in LOCK.items():
        path = OUT / PANEL if n == "panel.json" else ROOT / SRC / n
        pin(path.read_bytes(), checksum, path)
    for n in ("PROTOCOL.md", "osf_answers.json", "publication.json", "isolated.py", "compat.py"):
        require((ROOT / SRC / n).read_bytes() == src.raw(SRC + n), "loose file " + n)
    require(file_hash(S9) == S9_SHA, "S9 archive")
    with ZipFile(S9) as s9:
        members(s9, "SHA256SUMS")
        actual = set()
        present = {p for p in (OUT / "Statistics").rglob("*") if p.is_file()}
        for z, prefix, root in ((src.z, "Statistics/", OUT / "Statistics"),
                                (s9, "results/", OUT / "Statistics/Repositories")):
            for n in z.namelist():
                if n.startswith(prefix):
                    path = root / n.removeprefix(prefix)
                    if portable and path not in present:
                        continue
                    require(path not in actual and path.read_bytes() == z.read(n), "loose data " + n)
                    actual.add(path)
        require(actual == present and OUT / PANEL in actual, "incomplete Statistics mirror")
    if portable:
        print("Portable check. Both archives verified, plus",len(actual),"supplied Statistics files.")
    else:
        print("All", len(actual), "loose statistics files match S8/S9.")


def unpack_notebook(raw):
    """Parse the data literal. No eval, imports from notebooks or execution."""
    cells = decode(raw)["cells"]
    require(len(cells) == 3 and all(not c["outputs"] for c in cells), "notebook cells")
    code, envelope, run = ("".join(c["source"]) for c in cells)
    require(run.strip() in ("run(study)", "run_suite(study)"), "run cell")
    tokens = [n.value for n in ast.walk(ast.parse(envelope))
              if isinstance(n, ast.Constant) and type(n.value) is str]
    packed = base64.b64decode(max(tokens, key=len), validate=True)
    binary = zlib.decompress(packed)
    require(sha(binary) in tokens, "notebook payload")
    return sha(code.encode()), decode(binary)


def local_inventory(src, work):
    # Only this optional author-side check imports first-party packaging code.
    # Compare the original worker source, then regenerate notebooks as bytes.
    for name in ("package.py", "series_set.py", "rnj_loader.py", "accelerator.py", "../../kaggle/worker.py"):
        path = (ROOT / SRC / name).resolve()
        require(src.raw(path.relative_to(ROOT).as_posix()) == path.read_bytes(), name)
    sys.path.insert(0, str(ROOT))
    from paper.caller_study.revision.intent import package, series_set, rnj_loader
    proof = rnj_loader.inspect_attention((work / "rnj.header").read_bytes())
    actual = src.obj(RUN + "c22m2/result/panel/rnj.json")["profile"]["loader"]
    require(all(actual[k] == v for k, v in proof.items()), "Rnj header differs")
    snapshots = {}
    for name in (*LOCK, "LOADER.md", "compat.py", "PROTOCOL.md"):
        file = OUT / PANEL if name == "panel.json" else ROOT / SRC / name
        st = file.stat()
        def time(v):
            return datetime.fromtimestamp(v, timezone.utc).isoformat()
        snapshots[name] = dict(created=time(st.st_birthtime), modified=time(st.st_mtime),
                               sha256=file_hash(file))
    require(all(instant(snapshots[n]["modified"]) < instant(REGISTERED) for n in LOCK),
            "different local clock evidence")
    for n in ("models.json", "packages.json"):
        pin((work / "metadata" / n).read_bytes(), LOCK[n], n)
    for m in src.obj(SRC + "models.json"):
        raw = (work / "metadata" / (m["tag"].replace(":", "-") + ".json")).read_bytes()
        pin(raw, m["manifest"], m["tag"])
        desc = decode(raw)
        require([desc["config"], *desc["layers"]] == m["parts"], m["tag"])
    packages = src.obj(SRC + "packages.json")
    for pkg in packages:
        file = work / "metadata" / (pkg["package"] + "-" + pkg["version"] + ".json")
        index = decode(file.read_bytes())
        if pkg["package"] == "humanfriendly":
            require("github.com/xolox/python-humanfriendly" in index["info"]["description"], "P02 source")
        require(index["info"]["version"] == pkg["version"] and
                sum((u["filename"], u["digests"]["sha256"], u["size"], u["url"]) ==
                    (pkg["filename"], pkg["sha256"], pkg["size"], pkg["url"])
                    for u in index["urls"]) == 1, file.name)
    failures = []
    for row in (work / "executions/failures.jsonl").read_bytes().splitlines():
        rec = decode(row)
        failures.append(dict(pid=rec["project"], utc=rec["utc"], order=rec["j"],
                             exception=rec["error"].splitlines()[-1].partition(":")[0]))
    require(failures == src.obj("Inputs/Executions/attempts.json"), "failed attempts")
    for pid in PIDS:
        for order in (0, 1):
            name = f"{pid}-{order}.json"
            require(src.raw("Inputs/Executions/" + name) == (work / "executions" / name).read_bytes(),
                    "original execution " + name)
        clients = src.obj("Inputs/Executions/" + pid + "-0.json")["client_files"]
        for name, h in clients.items():
            pin((work / "clients" / pid / name).read_bytes(), h, pid + name)
    pin((work / "check-7b.zip").read_bytes(), src.digests["Inputs/check-7b.zip"], "check-7b")
    runs = work / "cloud"
    compared = 0
    for key in src.digests:
        if key.startswith(RUN):
            require((runs / key.removeprefix(RUN)).read_bytes() == src.raw(key), key)
            compared += 1
    # c22g1 was an unrelated CPU collector. Suite children are views, not launches.
    submit = sorted(d.parent for d in runs.glob("*/requested.json") if d.parent.name != "c22g1")
    records = []
    tokens = {src.obj(RUN + k + "/local.json")["study"] for k in src.obj("Inputs/jobs.json")}
    for p in submit:
        local = decode((p / "local.json").read_bytes())
        req = decode((p / "requested.json").read_bytes())
        raw = (p / "upload/run.ipynb").read_bytes()
        pin(raw, local["notebook"], p.name)
        require(req["data"] == dict(cap=local["cap"], notebook=local["notebook"]), "request payload")
        runner, obj = unpack_notebook(raw)
        require(sha(wire(obj)) == local["study"], "notebook identity " + p.name)
        reproduce = series_set.generate if "variants" in obj else package.notebook
        require(reproduce(obj) == raw, "changed notebook worker or wrapper " + p.name)
        variants = obj.get("variants", [obj])
        counts = {r["mode"]: len(r["inputs"]) for r in variants}
        require(sum(counts.values()) == local["count"], "prompt coverage")
        if instant(req["utc"]) <= instant(REGISTERED):
            require(counts == {"equipment": 0}, "pre-registration prompts")
        status = "requested only, acceptance unknown"
        if (p / "submitted.json").exists():
            status = "accepted"
            require(all(sha(wire(q)) in tokens for q in variants), "unarchived stage")
        elif (p / "rejected.json").exists():
            rejection = decode((p / "rejected.json").read_bytes())
            require(rejection["requests_launched"] == 0 and not rejection["same_name_in_list"]
                    and "session count" in rejection["rejected"], "rejection record")
            status = "GPU session cap, zero study launches"
        records.append(dict(id=p.name, status=status, utc=req["utc"], stages=counts,
                            notebook=local["notebook"], payload=local["study"], worker=runner))
    require({r["id"] for r in records} ==
            {"c22h1","c22h2","c22h3","c22h4","c22m1","c22m2","c22s1","c22u1","c22u2","c22u3"},
            "unexpected upload attempts")
    return dict(osf_original=sha((work / "osf-response.json").read_bytes()), local_times=snapshots,
                releases=len(packages), recorded_manifests=4, original_client_files=len(PIDS)*4,
                original_process_records=len(PIDS)*2, original_cloud_files=compared, attempts=failures,
                notebooks=records, header_sha256=file_hash(work/"rnj.header"))


def public_projection(src):
    reg = decode((EVIDENCE / "registration.json").read_bytes())
    loc = decode((EVIDENCE / "collection.json").read_bytes())
    require(reg["research_fields_sha256"] == sha(wire(lock(src))) and reg["files"] == LOCK
            and reg["doi"] == DOI and reg["registered"] == REGISTERED
            and reg["response_sha256"] == loc["osf_original"], "OSF snapshot binding")
    for k, h in LOCK.items():
        require(loc["local_times"][k]["sha256"] == h, "local lock " + k)
    require(src.obj("Inputs/Executions/attempts.json") == loc["attempts"], "retry projection")
    index = {r["id"]: r for r in loc["notebooks"]}
    for k in src.obj("Inputs/jobs.json"):
        meta = src.obj(RUN + k + "/local.json")
        n = index[k[:-1] if "bundle" in meta else k]
        require(n["notebook"] == meta["notebook"] and n["status"] == "accepted"
                and n["payload"] == meta.get("bundle", meta["study"])
                and n["stages"][meta["mode"]] == meta["count"], "capture " + k)
    return reg, loc


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--api-dir", type=Path, help="osf.json and identifiers.json from public API")
    ap.add_argument("--author-records", type=Path, help="original private collection root")
    ap.add_argument("--capture", action="store_true", help="first capture only, never overwrite")
    ap.add_argument("--portable", action="store_true",
                    help="verify the public archives and supplied copies without requiring all duplicate tables")
    a = ap.parse_args()
    require(not (a.portable and (a.author_records or a.capture)), "collection verification needs full checkout")
    with Source() as src:
        lock(src)
        compare_checkout(src,a.portable)
        if a.api_dir:
            reg = check_osf(src, (a.api_dir/"osf.json").read_bytes(), (a.api_dir/"identifiers.json").read_bytes())
            print("OSF fields, timestamp, public state, checksums and DOI verified.")
        if a.author_records:
            loc = local_inventory(src, a.author_records)
            print("Original local clients, records, jobs, uploads, metadata verified.")
        if a.capture:
            require(a.api_dir and a.author_records and loc["osf_original"] == reg["response_sha256"],
                    "new and retained API bytes must agree at capture")
            for key, value in (("collection", loc), ("registration", reg)):
                with (EVIDENCE / (key + ".json")).open("xb") as f:
                    f.write(pretty(value))
        frozen, local = public_projection(src)
        if a.api_dir:
            for k in ("registered", "files", "doi", "research_fields_sha256"):
                require(frozen[k] == reg[k], k)
        if a.author_records:
            require(local == loc, "local projection")
        print("Record projections consistent with S8. Local clocks and submission receipts are not attestations.")


if __name__ == "__main__":
    main()
