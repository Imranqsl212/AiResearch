"""Recreate all trial summaries, without local model or distribution execution."""
from __future__ import annotations

from argparse import ArgumentParser
import hashlib
from pathlib import Path
import sys
import unittest


def no_external(event,args):
    if event in ("socket.connect","socket.getaddrinfo","subprocess.Popen","os.system","os.posix_spawn"):
        raise RuntimeError("external action disabled in replay: "+event)


def validate_manifest(root):
    listing = root/"SHA256SUMS"
    if not listing.exists():
        return
    seen = set()
    for line in listing.read_text(encoding="utf-8").splitlines():
        digest,name = line.split("  ",1)
        path = (root/name).resolve()
        if not path.is_relative_to(root) or path in seen or len(digest)!=64:
            raise ValueError("invalid manifest path")
        with path.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()!=digest:
                raise ValueError("digest mismatch: "+name)
        seen.add(path)
    print("Verified",len(seen),"listed file hashes.")


def check_checkpoint():
    import gzip
    from .ledger import ARCHIVE, prefix
    from .transport import file_hash
    path = ARCHIVE.with_name("checkpoint_110.jsonl.gz")
    if file_hash(path)!="6b20519730e111bddb5444d81f6210d3e2a93300643a512479aeeaa161b2c8a7":
        raise ValueError("interruption checkpoint changed")
    if prefix(path)[:2]!=(110,"f061106786f50a53854d68d145710f546f356b2cda6e34b21a2f48b8644b6439"):
        raise ValueError("incorrect interruption position")
    earlier = gzip.decompress(path.read_bytes())
    closed = ARCHIVE.with_name("checkpoint_127.jsonl.gz")
    if file_hash(closed)!="7ca398c2e20b10efb6f263a41f4603769b69c63c8b835244e42def9e0ff7a0be" or prefix(closed)[:2]!=(
            127,"fe1d5f3e6139cda89ae5939c0f17bad9ce44386fd54a89510d0161e3a7e8df46"):
        raise ValueError("local CPU closure changed")
    with gzip.open(closed,"rb") as main:
        if main.read(len(earlier))!=earlier:
            raise ValueError("resumption changed the initial responses")
    print("Verified 127 Mac launches including 110 before the first pause.")


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--inputs",action="store_true",help="test the frozen design only")
    args = cli.parse_args()
    sys.addaudithook(no_external)
    validate_manifest(Path(__file__).resolve().parents[2])
    from .inventory import verify_assets
    from . import test_study,test_analysis
    from .kaggle import test_audit
    from .analyze import build,persist,OUTPUT
    modules = (test_study,test_analysis,test_audit)
    tests = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(m) for m in modules)
    if not unittest.TextTestRunner(verbosity=1).run(tests).wasSuccessful():
        raise SystemExit(1)
    profiles,archives = verify_assets()
    print(len(profiles),"model specifications,",len(archives),"source identifiers.")
    if args.inputs:
        print("Design tests only. No new research outcomes validated.")
        return
    from .source_index import validate
    print(len(validate()),"source index entries matched to the messages and release catalogue.")
    check_checkpoint()
    results,summary = build()
    persist(OUTPUT,results,False)
    print("Recreated",len(results),"tables and summaries.")
    print("Primary:",summary["primary"])
    print("Separate Mac prefix",summary["local"]["primary"],summary["local"]["overlap"])
    print("Responses:",summary["ledger"]["received"],"of",summary["planned"])
    print("Package calls:",summary["fresh"]["received"])
    print("Standard library:",summary["stdlib"])
    if "upstream" in summary:
        print("Upstream-value panel:",summary["upstream"]["dispatch"]["received"])
    for k,v in summary["profiles"].items():
        r = v["release"]
        print(k,"received",r["received"],"direct",r["scores"]["orders"],"inferred",
              r["scores"]["inference"],"repeated",r["scores"]["inference_same"],"qualified",r["passes"])


if __name__=="__main__":
    main()
