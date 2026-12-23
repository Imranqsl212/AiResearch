"""Run the deterministic post-collection audit with the same short local resource checks.

Only the selected public archives are downloaded. They are scanned as data.
This scheduling wrapper neither changes selection nor edits acquisition files.
"""
from pathlib import Path
from argparse import ArgumentParser
import json
from . import resources
from ..github_sample import acquire,audit_snapshots

def run(folder,out,staging,plan=False):
    meta=json.loads((out/"timeline.json").read_bytes())
    if not (meta["attempted"]==700 or (folder/"cutoff.json").exists()):
        raise ValueError("Collection must be closed before the audit.")
    if staging.exists() and staging.is_symlink():
        raise ValueError("Unexpected working path")
    chosen=audit_snapshots.selected(folder,out)
    if not 0<len(chosen)<=12:
        raise ValueError("Audit selection size")
    if plan:
        print("Public snapshots in the fixed check",len(chosen))
        return
    original=acquire.ready
    parse=acquire.ex.extract
    def guarded_parse(*args,**kw):
        with resources.slot(staging.parent):
            resources.ready(staging,"audit-parse")
            return parse(*args,**kw)
    acquire.ready=resources.ready
    acquire.ex.extract=guarded_parse
    try:
        audit_snapshots.check(folder,out,staging)
    finally:
        acquire.ready=original
        acquire.ex.extract=parse

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("folder",type=Path)
    ap.add_argument("report",type=Path)
    ap.add_argument("scratch",type=Path)
    ap.add_argument("--plan",action="store_true")
    a=ap.parse_args()
    run(a.folder,a.report,a.scratch,a.plan)
