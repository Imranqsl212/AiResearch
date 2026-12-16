"""Single source tree, one isolated process. No recorded outcomes in this process."""
from datetime import datetime
from functools import cache
import importlib
import json
from pathlib import Path
import platform
import sys
import sysconfig
from zoneinfo import ZoneInfo

sys.path.insert(0,str(Path(__file__).resolve().parents[3]))
from paper.astra_next.trees.child import isolate
sys.path.pop(0)


def resolve(name):
    package, member = name.rsplit(".",1)
    return getattr(importlib.import_module(package), member)


def invoke(row):
    func, args, kw, date = row
    if date:
        args[0] = datetime.fromisoformat(args[0])
    opts = {k:resolve(v["symbol"]) if isinstance(v,dict) else v for k,v in kw.items()}
    ref = resolve(func)
    try:
        val = ref(*args,**opts)
    except Exception as exc:
        return {"raises":type(exc).__name__}
    return {"return":val}


def main():
    calls = json.loads(sys.stdin.buffer.read())
    root = Path.cwd()
    # Import-time constants of the utility package. Resolve only these system zones
    # before restricting access. All third-party module loads happen after isolation.
    zones = tuple(map(ZoneInfo,("Asia/Hong_Kong", "Asia/Tokyo", "UTC")))
    # pkg_resources needs the standard Python build tag for its resource reader.
    sysconfig.get_platform = cache(sysconfig.get_platform)
    sysconfig.get_platform()
    platform.mac_ver = cache(platform.mac_ver)
    platform.mac_ver()
    isolate({"core":None})
    sys.path[:0] = [str(root), str(root/"setuptools"/"_vendor")]
    outputs = [invoke(row) for row in calls]
    print(json.dumps(outputs,sort_keys=True,ensure_ascii=True,allow_nan=False))


if __name__=="__main__":
    main()
