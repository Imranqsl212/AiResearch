"""Verify the saved study in one Python process with no site packages or network."""
from argparse import ArgumentParser
from contextlib import contextmanager
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import sys
from time import monotonic
import unittest

ROOT = Path(__file__).resolve().parent
HERE = "paper.astra_tse"
OLD = "paper.astra_next"
GROUPS = ("records", "tables", "estimates", "independent", "article", "tests")


def no_network(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.bind", "socket.sendto"}:
        raise RuntimeError("Unexpected network operation in the offline verifier")


def check_package(root):
    """A delivered ZIP adds the root manifest. A development checkout does not need it."""
    from .distribution.packing import safe
    index = root/"SHA256SUMS"
    metadata = "paper/astra_tse/text/metadata.json"
    meta = json.loads((root/metadata).read_bytes()) if (root/metadata).is_file() else {}
    distributed = "distributed_edition" in meta
    if not index.exists():
        if distributed:
            raise ValueError("Distributed copy missing SHA256SUMS")
        return
    names = set()
    members = []
    for line in index.read_text(encoding="utf-8").splitlines():
        value,name = line.split("  ",1)
        path = root/safe(name)
        if (not path.resolve().is_relative_to(root.resolve()) or path.is_symlink() or
                name.casefold() in names or sha256(path.read_bytes()).hexdigest()!=value):
            raise ValueError("Manifest mismatch for "+name)
        names.add(name.casefold())
        members.append(name)
    if "paper/astra_tse/verify.py" not in names:
        raise ValueError("Missing verifier from package manifest")
    if distributed:
        roster = "".join(name+"\n" for name in sorted(members)).encode("utf-8")
        if metadata not in members or sha256(roster).hexdigest()!=meta.get("member_list_sha256"):
            raise ValueError("Distributed member list differs from the declared edition")
    print(len(names),"distributed files match the root manifest.")


@contextmanager
def command(name,arguments):
    original = sys.argv
    try:
        sys.argv = [name,*arguments]
        yield
    finally:
        sys.argv = original


def cli(module, write=False, *, base=HERE):
    name = base+"."+module
    with command(name,["--write"] if write else []):
        import_module(name).main()


def records(write):
    from paper.astra_next.release_expansion.verify import replay
    print("Historical selection and argument check",replay())
    cli("cohort.recount",base=OLD)
    cli("binding.closure",base=OLD)
    cli("binding.diagnostics",base=OLD)
    cli("runtime_pairs.score",base=OLD)
    cli("checks.history")
    cli("distribution.sources",write)
    cli("distribution.quick",write)
    cli("replay.plan")
    cli("replay.audit")
    cli("holdout.plan")
    cli("holdout.audit",write)
    cli("witness.plan")
    cli("witness.score",write)


def tables(write):
    from .analysis import produce
    produce.run(write)
    cli("test_usage.summarize",write)
    cli("test_usage.shard",write)
    for task in ("agreement","stakes","formatting","fallback","menus","combined","selection","behavior_value","projection","cues","reliability","display","replacements"):
        cli("analysis."+task,write)
    cli("witness.link",write)


def estimates(write):
    from .checks import finite
    cli("analysis.finite",write)
    print("Independent check of", finite.run(),"exact distributions.")
    cli("checks.bootstrap",write)


def independent(write):
    from .checks import agreement, behavior, combined, cues, display, fresh, holdout, projection, reliability, replacements, selection, stakes
    cli("checks.reconcile",write)
    print("Independent check of",agreement.run(),"agreement decisions.")
    print("Checked",stakes.run(),"configurations with different error costs.")
    for task in ("formatting","fallback","menus"):
        cli("checks."+task)
    combined.verify()
    cues.verify()
    display.verify()
    replacements.verify()
    selection.verify()
    holdout.verify()
    reliability.verify()
    projection.verify()
    behavior.verify()
    print("Independent check of the fresh interpreters",dict(fresh.verify(*fresh.data())))


def article(write):
    from .artwork.values import data
    from .supplement import compose as supplement
    from .text import compose
    compose.build(write)
    cli("checks.provenance",write)
    supplement.verify(supplement.contents(),write)
    cli("demo.build",write)
    cli("demo.decisions",write)
    saved = ROOT/"artwork"/"values.json"
    raw = (json.dumps(data(),indent=2,sort_keys=True,ensure_ascii=False)+"\n").encode()
    if write:
        saved.write_bytes(raw)
    if raw != saved.read_bytes():
        raise ValueError("Numerical figure sources differ")
    print("All three figure data sets agree.")


def tests(write):
    modules = sorted((ROOT/"checks").glob("test_*.py"))
    names = [HERE+".checks."+p.stem for p in modules]
    names.append(HERE+".witness.test_protocol")
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    result = unittest.TextTestRunner(verbosity=1,stream=sys.stdout,failfast=True).run(suite)
    if result.testsRun < len(modules) or result.skipped or not result.wasSuccessful():
        raise ValueError("A test failed or was skipped")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--only",choices=GROUPS,nargs="+",help="check a subset of the six steps")
    parser.add_argument("--write",action="store_true",help="rebuild derived records in the checkout")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use a standard interpreter without -O. Some independent checks use assertions.")
    if sys.version_info < (3,11):
        parser.error("Use Python 3.11 or later")
    sys.dont_write_bytecode = True
    sys.addaudithook(no_network)
    check_package(ROOT.parents[1])
    started = monotonic()
    for key,func in zip(GROUPS,(records,tables,estimates,independent,article,tests),strict=True):
        if not args.only or key in args.only:
            print("\nChecking",key,flush=True)
            func(args.write)
    print(f"\nOffline verification complete in {monotonic()-started:.1f} seconds.",flush=True)


if __name__ == "__main__":
    main()
