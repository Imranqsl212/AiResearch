"""Deterministic code and data supplement. Include only enumerated research artifacts."""
from __future__ import annotations
from argparse import ArgumentParser
from io import BytesIO
import gzip
from pathlib import Path
from zipfile import ZIP_STORED,ZIP_DEFLATED,ZipFile,ZipInfo

from paper.astra_tse.replay.plan import ORIGINAL
from paper.astra_tse.holdout.plan import DEPENDENCIES
from paper.astra_tse.replay.plan import SOURCES as REPLAY
from .design import HERE,ROOT,OLD
from .guard import check
from .lock import SOURCES
from .transport import sha

TARGET = HERE/"output/S1_File.zip"
PREVIOUS = OLD.parent/"astra_next"
TRACKED = ("__init__.py","PROTOCOL.md","OPERATIONS.md","lock.py","lock.json","design.py","guard.py","transport.py",
           "operations.py","one_call.py","endpoints.py","execute.py","ledger.py","collect.py",
           "preflight.py","telemetry.py","analyze.py","extension.py","replication.py","decomposition.py",
           "impact.py","attainable.py","paired_check.py","test_study.py","test_analysis.py","verify.py","inventory.py","artifacts.json",
           "audit/packet.py","audit/check.py","audit/README.ru.md","audit/check-calculation.zip",
           "upstream/__init__.py","upstream/PROTOCOL.md","upstream/arguments.json","upstream/driver.py",
           "upstream/plan.json","upstream/select.py","upstream/run.py","NOTICE.md",
           "source_index.py","records/source_index.json","records/checkpoint_110.jsonl.gz",
           "records/checkpoint_127.jsonl.gz","records/mac_health.json","records/new_calls.jsonl.gz","records/stdlib.json",
           "kaggle/PROTOCOL.md","kaggle/__init__.py","kaggle/worker.py","kaggle/pack.py","kaggle/audit.py",
           "kaggle/test_audit.py","transitions.py")
LINUX = ("machine.json","outcome.json","s.json","s.jsonl.gz","g.json","g.jsonl.gz","q.json","q.jsonl.gz")
TABLES = ("coverage.csv","bridge.csv","attainable.csv","caller_consistency.csv","caller_directions.csv",
          "caller_individual.csv","caller_sensitivity.csv","decisions.csv.gz","deployment.csv",
          "fresh_calls.csv","modules.csv","release.csv","paired_checks.csv","platform_overlap.csv","transitions.csv","summary.json")
COMMON = ("__init__.py","future/__init__.py","future/PROTOCOL.md","future/SCHEMA.md",
          "analysis/__init__.py","analysis/archive.py","analysis/callers.py","analysis/pairs.py",
          "analysis/decoders.py","analysis/diagnostics.py","analysis/frame.py","analysis/matched.py",
          "analysis/sampling.py","analysis/produce.py","holdout/__init__.py","replay/__init__.py",
          "replay/design.json","distribution/archives.csv")
HISTORY = ("__init__.py","binding/__init__.py","binding/plan.py","binding/recover_value.py",
           "binding/switch.py","source_patch/__init__.py","runtime_pairs/__init__.py","runtime_pairs/calls.json",
           "release_expansion/owner_groups.json","release_expansion/screen.json.gz")


def paths(preview=False):
    result = set()
    for parent,names in ((HERE,TRACKED),(HERE,SOURCES),(PREVIOUS,ORIGINAL),(PREVIOUS,HISTORY),
                         (OLD,COMMON),(OLD/"holdout",DEPENDENCIES),(OLD/"replay",REPLAY)):
        for name in names:
            path = (parent/name).resolve()
            if preview and path.parent==HERE/"records":
                continue
            result.add(path)
    for wave in ("pickrelease_t","pickrelease_m"):
        for part in ("plan.jsonl.gz","freeze.json","events.jsonl.gz","seal.json"):
            result.add(PREVIOUS/"binding/runs"/wave/part)
    if not preview:
        result.update(HERE/"records/kaggle"/name for name in LINUX)
        result.update(HERE/"results"/file for file in TABLES)
        if (HERE/"records/source_calls.jsonl.gz").exists():
            result.update([HERE/"records/source_calls.jsonl.gz",HERE/"results/source_calls.csv",
                           HERE/"results/source_values.csv"])
    return sorted(result)


def allowed(name,content):
    p = Path(name)
    check(not p.is_absolute() and ".." not in p.parts and not any(a.startswith(".") for a in p.parts),
          "unsafe member name "+name)
    check(p.suffix in (".py",".md",".json",".csv",".gz",".zip"),"file type "+name)
    unpacked = gzip.decompress(content) if name.endswith(".gz") else content
    for forbidden in (b"/Users/",b"-----BEGIN PRIVATE KEY",b"-----BEGIN OPENSSH",b"/private/var/folders/"):
        check(forbidden not in unpacked,"local details in "+name)


def material(preview=False):
    files = {}
    for path in paths(preview):
        key = path.relative_to(ROOT).as_posix()
        raw = path.read_bytes()
        allowed(key,raw)
        files[key] = raw
    if not preview:
        files["README.md"] = (HERE/"REPRODUCE.md").read_bytes()
        allowed("README.md",files["README.md"])
    return files


def build():
    inputs = material()
    inputs["SHA256SUMS"] = "".join(f"{sha(v)}  {k}\n" for k,v in sorted(inputs.items())).encode()
    buf = BytesIO()
    with ZipFile(buf,"w") as archive:
        for key,b in sorted(inputs.items()):
            compressed = key.endswith((".gz",".zip"))
            archive.writestr(ZipInfo(key),b,compress_type=ZIP_STORED if compressed else ZIP_DEFLATED,
                             compresslevel=None if compressed else 6)
    with ZipFile(buf) as archive:
        check(archive.namelist()==sorted(inputs) and archive.testzip() is None,"bad zip inventory")
        for key,value in inputs.items():
            check(archive.read(key)==value,"zip content "+key)
    return buf.getvalue()


if __name__=="__main__":
    p = ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--write",action="store_true")
    mode.add_argument("--inputs",action="store_true")
    args = p.parse_args()
    if args.inputs:
        contents = material(True)
        print(len(contents),sum(map(len,contents.values())),"bytes before results")
    else:
        raw = build()
        if args.write:
            TARGET.parent.mkdir(parents=True,exist_ok=True)
            TARGET.write_bytes(raw)
        check(TARGET.read_bytes()==raw,"supplement differs")
        print(TARGET.name,len(raw),sha(raw))
