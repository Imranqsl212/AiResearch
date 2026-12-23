"""Local macOS resource checks for serial runs. No system settings changed."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def read(*cmd):
    return subprocess.check_output(cmd, text=True, timeout=8, env={"LANG":"C","LC_ALL":"C",
                                     "PATH":"/usr/bin:/bin:/usr/sbin:/sbin"})


def disk_ok(root):
    return shutil.disk_usage(root).free >= 6800000 * 1024


def snapshot(root, slow=True):
    doc = {"time": utc(), "free_mib": shutil.disk_usage(root).free >> 20}
    if sys.platform == "darwin":
        doc["mem_pct"] = int(re.search(r"free percentage:\s*(\d+)%",
                                read("/usr/bin/memory_pressure","-Q"))[1])
        doc["pressure"] = int(read("/usr/sbin/sysctl","-n","kern.memorystatus_vm_pressure_level"))
        if slow:
            line=read("/usr/sbin/iostat","-c","2","-w","1","-n","0").strip().splitlines()[-1]
            doc["cpu"] = 100 - int(line.split()[2])
    return doc


def check_space(path):
    if not disk_ok(path):
        raise RuntimeError("Disk headroom is low. Resume when at least 6,800,000 KiB are free.")


def ready(root, label, pause=0):
    if pause > 0:
        time.sleep(pause)
    for i in range(180):
        doc = snapshot(root)
        okay = (disk_ok(root) and doc.get("mem_pct",100) >= 28 and doc.get("pressure",1)==1
                and doc.get("cpu",0) <= 65)
        with (root/"health.jsonl").open("a") as out:
            print(json.dumps(dict(doc, label=label, ok=okay)),file=out)
        if okay:
            return
        if i % 10 == 0:
            print("HOLD", label, doc, flush=True)
        time.sleep(6)
    raise RuntimeError("Resource hold. All completed work is resumable.")
