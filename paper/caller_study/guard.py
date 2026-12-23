"""Read macOS operating conditions. No device or system settings are changed."""
from __future__ import annotations

import ctypes as C
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

MIB = 1 << 20


def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(*args):
    return subprocess.check_output(args, timeout=5, text=True, env={"LC_ALL": "C", "PATH": "/usr/bin:/bin:/usr/sbin:/sbin"})


class Mac:
    def __init__(self):
        self.lib = C.CDLL("/usr/lib/libSystem.B.dylib", use_errno=True)
        self.lib.mach_host_self.restype = C.c_uint
        self.port = self.lib.mach_host_self()
        self.foundation = C.CDLL("/System/Library/Frameworks/Foundation.framework/Foundation")
        self.obj = C.CDLL("/usr/lib/libobjc.A.dylib")
        self.obj.objc_getClass.restype = C.c_void_p
        self.obj.sel_registerName.restype = C.c_void_p
        self.send = C.CFUNCTYPE(C.c_void_p, C.c_void_p, C.c_void_p)(("objc_msgSend", self.obj))
        self.state = C.CFUNCTYPE(C.c_long, C.c_void_p, C.c_void_p)(("objc_msgSend", self.obj))
        self.info = self.send(self.obj.objc_getClass(b"NSProcessInfo"), self.obj.sel_registerName(b"processInfo"))
        check(self.info, "NSProcessInfo unavailable")
        self.thermal = self.obj.sel_registerName(b"thermalState")
        self.last_cpu = self.ticks()
        self.last_out = self.swapped()
        self.last = time.monotonic()

    def ticks(self):
        a = (C.c_uint * 4)()
        n = C.c_uint(4)
        check(self.lib.host_statistics(self.port, 3, a, C.byref(n)) == 0 and n.value == 4, "cpu ticks")
        return list(a)

    def swapped(self):
        data = read("/usr/bin/vm_stat")
        page = int(re.search(r"page size of (\d+) bytes", data)[1])
        free = int(re.search(r"Pages free:\s+(\d+)",data)[1])
        inactive = int(re.search(r"Pages inactive:\s+(\d+)",data)[1])
        self.free_inactive = int((free+inactive)*page/MIB)
        return int(re.search(r"Swapouts:\s+(\d+)", data)[1]) * page / MIB

    def sysctl(self, name, typ):
        dest = typ()
        size = C.c_size_t(C.sizeof(dest))
        if self.lib.sysctlbyname(name.encode(), C.byref(dest), C.byref(size), None, 0):
            raise OSError(C.get_errno(), "missing sysctl " + name)
        check(0 < size.value <= C.sizeof(dest), "sysctl size")
        return dest

    def sample(self, pgid=None):
        pressure = self.sysctl("kern.memorystatus_vm_pressure_level", C.c_int).value
        swap = self.sysctl("vm.swapusage", C.c_uint64 * 4)[2] / MIB
        thermal = self.state(self.info, self.thermal)
        check(0 <= thermal <= 3, "thermal state")
        free = int(re.search(r"free percentage:\s+(\d+)%", read("/usr/bin/memory_pressure", "-Q"))[1])
        power = read("/usr/bin/pmset", "-g", "batt")
        battery = int(re.search(r"(\d+)%", power)[1])
        ac = "'AC Power'" in power
        disk = shutil.disk_usage(Path.cwd()).free // MIB
        proc = read("/bin/ps", "-A", "-o", "pgid=,pcpu=,rss=")
        owned = largest = mine = count = 0
        for line in proc.splitlines():
            group, pcpu, rss = line.split()
            count += 1
            if pgid and int(group) == pgid:
                owned += int(rss)
                mine += float(pcpu)
            else:
                largest = max(largest, float(pcpu))
        now, out, cpu = time.monotonic(), self.swapped(), self.ticks()
        elapsed = now - self.last
        diffs = [(x - y) % (1 << 32) for x, y in zip(cpu, self.last_cpu)]
        total = sum(diffs)
        check(total and elapsed > 0, "measurement duration")
        busy = 100 * (1 - diffs[2] / total)
        rate = max(0, out - self.last_out) / elapsed
        self.last, self.last_out, self.last_cpu = now, out, cpu
        return dict(utc=stamp(), thermal=thermal, pressure=pressure, available_pct=free,
                    swap_mib=round(swap, 1), out_mib_s=round(rate, 2), busy_pct=round(busy, 1),
                    free_inactive_mib=self.free_inactive,
                    other_max_core_pct=round(largest, 1), own_cpu_pct=round(mine, 1),
                    own_rss_mib=round(owned / 1024), disk_free_mib=disk, ac=ac,
                    battery=battery, processes=count, interval=round(elapsed, 2))


def hold(s):
    flags = []
    if not s["ac"] or s["battery"] < 30:
        flags.append("power")
    if s["thermal"] != 0:
        flags.append("thermal")
    if s["pressure"] != 1 or s["available_pct"] < 33 or s["out_mib_s"] > 0.5:
        flags.append("memory")
    if s["busy_pct"] >= 45 or s["other_max_core_pct"] >= 150:
        flags.append("cpu")
    if s["disk_free_mib"] < 10 * 1024:
        flags.append("disk")
    if s["own_rss_mib"] >= 1850:
        flags.append("rss")
    return flags


def critical(s):
    return (s["thermal"] >= 2 or s["pressure"] not in (1, 2) or s["available_pct"] < 18
            or s["out_mib_s"] > 20 or s["own_rss_mib"] >= 2100 or s["disk_free_mib"] < 8192)


def short_hold(s):
    """Owner's revised operating envelope. Allow fair heat only for short, rested series."""
    flags = hold(s)
    if s["thermal"]==1:
        flags.remove("thermal")
    if (s["available_pct"]<40 or s["free_inactive_mib"]<1400 or s["out_mib_s"]>0) and "memory" not in flags:
        flags.append("memory")
    if s["disk_free_mib"]<14*1024 and "disk" not in flags:
        flags.append("disk")
    if s["own_rss_mib"]>=1750 and "rss" not in flags:
        flags.append("rss")
    return flags


def short_critical(s):
    return (critical(s) or s["available_pct"]<25 or s["free_inactive_mib"]<850 or
            s["out_mib_s"]>8 or s["own_rss_mib"]>=1900 or s["disk_free_mib"]<12*1024)


def single_capacity(s,flags):
    """Additional capacity check for one non-model Python worker during a CPU pause."""
    return (set(flags)<= {"cpu"} and not short_critical(s) and
            s["pressure"]==1 and s["available_pct"]>=48 and s["free_inactive_mib"]>=1700 and
            s["out_mib_s"]==0 and s["disk_free_mib"]>=18*1024 and s["own_rss_mib"]==0 and
            s["busy_pct"]<65 and s["other_max_core_pct"]<150 and s["ac"] and s["battery"]>=30)


if __name__ == "__main__":
    sampler = Mac()
    for _ in range(3):
        time.sleep(1.5)
        info = sampler.sample()
        print(json.dumps(dict(info, hold=hold(info)), sort_keys=True), flush=True)
