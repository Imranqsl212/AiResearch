"""Read only the closed transfer score table and matching completion headers."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re

from ..planning.pilot import _unique, extract, require
from .region import BASE, CHANCE, MARGINS, Form, assess, vertices

ROOT = Path(__file__).resolve().parents[1]
MATCH = (1,4,5,6,9)
PROFILES = ("t","g")
FIELDS = ("rows","working_mass","faulty_mass","valid","follow","identified",
          "retained","kept_mass","repaired_mass")


def counts(obj, fields):
    require(all(type(obj[k]) is int and obj[k]>=0 for k in fields), "invalid count")


def pair(cell):
    counts(cell, ("rows","follow","neither"))
    left = cell["rows"]-cell["follow"]-cell["neither"]
    require(cell["rows"]==20 and left>=0,"wrong producer stratum")
    return cell["follow"],left


def components(group, n):
    """Recover K and R counts for each orientation of producer and start."""
    counts(group, FIELDS)
    k_same,r_same = pair(group["preserving_follow"])
    r_diff,k_diff = pair(group["switching_follow"])
    k,r = k_same+k_diff,r_same+r_diff
    require(group["rows"]==40 and group["working_mass"]==group["faulty_mass"]==200 and
            group["retained"]==k and group["identified"]==k+r and
            group["follow"]==k_same+r_diff and 0<=40-group["valid"]<=k,
            "inconsistent raw rate tally")
    require(group["kept_mass"]==n*k_same+(10-n)*k_diff and
            group["repaired_mass"]==(10-n)*r_same+n*r_diff,"inconsistent weighted tally")
    return dict(keep_same=k_same,keep_other=k_diff,repair_same=r_same,repair_other=r_diff)


def rates(parts,xy):
    x,y = xy
    q = {1:1-y,4:1-x,5:F(1,2),6:x,9:y}
    k = sum(q[n]*d["keep_same"]+(1-q[n])*d["keep_other"] for n,d in parts.items())
    r = sum((1-q[n])*d["repair_same"]+q[n]*d["repair_other"] for n,d in parts.items())
    return F(k,100), F(r,100)


def line(values):
    """Affine interpolation. The function is independently checked at four points."""
    v00,v10,v01 = values
    return Form(v00,v10-v00,v01-v00)


def profile(edit):
    raw,masked = (edit["guarded"][v] for v in ("raw","masked"))
    counts(raw,FIELDS)
    counts(masked,FIELDS)
    require(masked["rows"]==40 and masked["working_mass"]==masked["faulty_mass"]==200 and
            masked["follow"]<=masked["identified"] and
            masked["kept_mass"]==5*masked["retained"] and
            masked["repaired_mass"]==5*(masked["identified"]-masked["retained"]) and
            0<=40-masked["valid"]<=masked["retained"]<=masked["identified"]<=40,
            "inconsistent masked tally")
    rates_raw = edit["rates"]["raw"]
    require(set(rates_raw)==set(map(str,MATCH)), "missing or added raw rate")
    parts = {n:components(rates_raw[str(n)],n) for n in MATCH}
    require(all(raw[key]==sum(rec[key] for rec in rates_raw.values()) for key in FIELDS),
            "raw rate totals disagree")
    nominal = rates(parts,BASE)
    control = F(masked["kept_mass"],200),F(masked["repaired_mass"],200)
    require(nominal==(F(raw["kept_mass"],1000),F(raw["repaired_mass"],1000)),
            "raw endpoint reconstruction")
    # Algebraic evaluation off the triangle identifies the intercept and slopes.
    levels = [rates(parts,z) for z in ((0,0),(1,0),(0,1))]
    raw_forms = tuple(line(v) for v in zip(*levels))
    p,r = tuple(f.minus(c) for f,c in zip(raw_forms,control,strict=True))

    def point(z):
        outcomes = rates(parts,z)
        require(outcomes==tuple(f.at(z) for f in raw_forms),"wrong affine form")
        return dict(q6_q9=z,raw=outcomes,raw_minus_masked=(p.at(z),r.at(z)))

    corners = vertices([])
    return dict(raw_calls=200,masked_calls=40,raw_mass_per_endpoint=100,masked_mass_per_endpoint=20,
                raw_invalid=200-raw["valid"],masked_invalid=40-masked["valid"],
                by_matches={str(n):d for n,d in parts.items()},masked=control,
                raw_minus_masked=dict(preservation=p._asdict(),repair=r._asdict()),
                nominal=point(BASE),corners=[point(z) for z in corners],
                chance_path_slope=(p.at(CHANCE)-p.at(BASE),r.at(CHANCE)-r.at(BASE)),
                criteria={str(m):assess(p,r,m) for m in MARGINS})


def summary(data):
    # Validate nominal masses and project strata twice, once for each profile.
    extract(data)
    by = data["by_profile"]
    extract(dict(data,by_profile={"t":by["g"],"g":by["t"]}))
    return {k:profile(by[k]["interfaces"]["edit"]) for k in PROFILES}


def loads(raw):
    return json.loads(raw, object_pairs_hook=_unique)


def read(root=ROOT):
    seals = {}
    for k in PROFILES:
        folder = root/"runs"/("transfer_"+k)
        sealed = (folder/"seal.json").read_bytes()
        seal = loads(sealed)
        header = loads((folder/"freeze.json").read_bytes())
        canonical = json.dumps(header,separators=(",",":"),sort_keys=True,
                               ensure_ascii=False,allow_nan=False).encode()
        require(header["wave"]=="transfer_"+k and header["count"]==2160 and
                seal["count"]==2160 and seal["freeze"]==sha256(canonical).hexdigest() and
                re.fullmatch("[a-f0-9]{64}",seal["events"]),"wrong completion header")
        seals[k] = sha256(sealed).hexdigest()
    raw = (root/"transfer"/"results.json").read_bytes()
    return dict(transfer_score_sha256=sha256(raw).hexdigest(),seal_sha256=seals,
                profiles=summary(loads(raw)))
