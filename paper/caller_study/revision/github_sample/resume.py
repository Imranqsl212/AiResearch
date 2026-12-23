"""Continue the frozen acquisition on systems reporting curl 56 at the byte cap.

Only the treatment of the transport status changes. Selection, archive limits,
source extraction, scoring and recorded attempts stay fixed.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
import json

from . import acquire
from .maccontrol import utc

transfer=acquire.get


def get(*args):
    state,event=transfer(*args)
    if (state=="transient" and event["code"]==56 and event["http"]==200 and
            event["bytes"]==acquire.LIMIT):
        event["incomplete_at_cap"]=True
        return "compressed_limit",event
    return state,event


def main(folder):
    if sys.version_info[:2]!=(3,11):
        raise RuntimeError("Use CPython 3.11")
    note=folder/"transport.json"
    tag=acquire.ex.file_hash(Path(__file__))
    if not note.exists():
        history=dict(utc=utc(),sha256=tag,recorded=len(list((folder/"facts").glob("*.json.gz"))),
            change="Classify curl 56 with HTTP 200 at exactly 33554432 bytes as an incomplete capped transfer. "
                   "Keep earlier statuses and attempts intact. No measurement rule change.",
            interruption="The original collector stopped after three consecutive transient outcomes. "
                         "The third project did not commit a record and was retried on restart.")
        acquire.atomic(note,json.dumps(history,indent=2).encode()+b"\n")
    elif json.loads(note.read_bytes())["sha256"]!=tag:
        raise ValueError("transport adapter changed")
    acquire.get=get
    try:
        acquire.collect(folder)
    finally:
        acquire.get=transfer


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    main(p.parse_args().folder)
