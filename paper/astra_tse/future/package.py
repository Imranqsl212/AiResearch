"""Build the optional offline pilot kit separately from both evidence archives."""
from argparse import ArgumentParser
from pathlib import Path

from .schedule import digest, require
from ..distribution.packing import package, unpack

HERE = Path(__file__).resolve().parent
NAMES = ("__init__.py","grade.py","inspect_design.py","lab.py","ledger.py","power.py",
         "reader.py","schedule.py","test_pilot.py","frame.json","outcomes.json","design.json",
         "profiles.example.json","README.md","PROTOCOL.md","SCHEMA.md")


def make():
    entries = {"__main__.py":b"from pilot.lab import main\nmain()\n"}
    for name in NAMES:
        entries["pilot/"+name] = (HERE/name).read_bytes()
    # Store the small kit verbatim. Different versions of a host compressor
    # must not change an otherwise identical instrument.
    raw = package(entries)
    require(unpack(raw)==entries,"entry mismatch")
    return raw


def main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    raw = make()
    out = HERE/"caller-pilot.zip"
    if args.write:
        tmp = out.with_suffix(".tmp")
        tmp.write_bytes(raw)
        tmp.replace(out)
    require(out.read_bytes()==raw,"rebuild the instrument")
    print("Checked",out.name,len(raw),digest(raw))


if __name__ == "__main__":
    main()
