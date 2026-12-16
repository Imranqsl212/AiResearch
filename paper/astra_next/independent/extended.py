"""Additional finite checks. Preserve the original domain-limited label calculator."""
from decimal import Decimal
import math
import re

from .properties import CHECKS,flags,require

D = r"[0-9](?:_?[0-9])*"
FALLBACK = re.compile(rf"[+-]?(?:{D}(?:\.(?:{D})?)?|\.{D})(?:e[+-]?{D})?")


def integer(x,kw):
    if type(x) is not str:
        return CHECKS["U06"](x,kw)
    require(x.isascii() and len(x)<=96,"numeric text outside audit")
    require(set(kw)<={"base","default"} and type(kw.get("default",0)) is int,"options")
    if "base" in kw:
        flags({"base":kw["base"]},base=(2,8,10,16))
    token = x.strip(" \t\n\r\f\v").lower()
    require(token.lstrip("+-") not in ("nan","inf","infinity"),"non-finite")

    def parse(radix):
        digits = token[1:] if token.startswith(("+","-")) else token
        prefix = {2:"0b",8:"0o",16:"0x"}.get(radix)
        if prefix and digits.startswith(prefix):
            digits = digits[2:].removeprefix("_")
        accepted = "0123456789abcdef"[:radix]
        if re.fullmatch(f"[{accepted}](?:_?[{accepted}])*",digits):
            magnitude = 0
            for char in digits.replace("_",""):
                magnitude = magnitude*radix+accepted.index(char)
            return -magnitude if token.startswith("-") else magnitude
        if not FALLBACK.fullmatch(token):
            return kw.get("default",0)
        clean = token.replace("_","")
        exponent = clean.partition("e")[2]
        require(not exponent or len(exponent.lstrip("+-"))<=3,"outside exponent range")
        val = Decimal(clean)
        nearest = float(val)
        require(math.isfinite(nearest) and int(val)==math.trunc(nearest),"unsafe truncation")
        return int(val)
    return [parse(kw.get("base",radix)) for radix in (10,16)]


def duplicates(xs,kw):
    CHECKS["U10"](xs,kw)  # keep the same scope and exclude cross-type collisions
    groups = {}
    for i,x in enumerate(xs):
        groups.setdefault(x,[]).append(i)
    rows = sorted((ix for ix in groups.values() if len(ix)>1),key=lambda idx:idx[1])
    return [[[xs[i] for i in ix] for ix in rows] if kw.get("groups",flag)
            else [xs[ix[1]] for ix in rows] for flag in (False,True)]


def predict(uid,request,extended=True):
    args,kw = request
    value = args if uid=="U09" else args[0]
    if extended:
        if uid=="U01" and value=="" and not kw:
            return ["",""]
        if uid=="U06":
            return integer(value,kw)
        if uid=="U10":
            return duplicates(value,kw)
    return CHECKS[uid](value,kw)
