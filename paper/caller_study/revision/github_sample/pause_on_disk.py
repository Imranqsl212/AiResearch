"""Operational adapter to avoid repeating transfers during brief space alerts.

Keep the original check before every network or analysis step. If free space
dips below the collection threshold during a transfer, wait at the same
threshold and resume in place. Release the temporary file on a sustained
resource hold or an immediate drop below 6 GiB at this check.
"""
import argparse
from pathlib import Path
import shutil
import json

from . import acquire,maccontrol,resume


def pause_check(folder):
    if not maccontrol.disk_ok(folder) and shutil.disk_usage(folder).free >= 6*1024**3:
        maccontrol.ready(folder,"space-dip")
    maccontrol.check_space(folder)


def main(folder):
    log=folder/"operational.json"
    h=acquire.ex.file_hash(Path(__file__))
    if not log.exists():
        note=dict(utc=maccontrol.utc(),sha256=h,recorded=len(list((folder/"facts").glob("*.json.gz"))),
             change="Keep the same 6800000 KiB threshold. Pause in place on a short disk dip "
                    "above 6 GiB instead of discarding and downloading the archive again.",
             interruptions="Two space-related stops before checkpoints for ranks 126 and 127. "
                           "Each restarted at the first unfinished project.")
        acquire.atomic(log,json.dumps(note,indent=2).encode()+b"\n")
    elif json.loads(log.read_bytes())["sha256"]!=h:
        raise ValueError("resource adapter changed")
    original=acquire.check_space
    acquire.check_space=pause_check
    try:
        resume.main(folder)
    finally:
        acquire.check_space=original


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    main(p.parse_args().folder)
