"""SYNTHETIC DATA. Structural audit of the *unfiled* Rnj proposal.

No loaders, prompts, saved responses, external data, transport or task launches.
Only the sealed local proposal, its historical layout function and invented
patterns enter this calculation. The command accepts no trial records.
"""
from collections import Counter
from dataclasses import asdict, dataclass
from fractions import Fraction as Q
from hashlib import sha256
from itertools import accumulate, product
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DRAFT = ROOT / "author_review/rnj"
PINS = {"REGISTRATION.txt": "920cf04c9b5da7b0a225c9aa117b2c1a0306d70659ce19a52b58d6d0ff0346dc",
        "manifest.json": "55a06977419cb86635d78aaddfb0b27a739ccfff36a7b240e871bd13c09bc8b6",
        "verify.py": "6df334e3ecd18a3f6f0f67545d6a10b5f0061e6a65964d1328b7c5e18b0fa1f0"}
PROJECTS = tuple(f"P{i:02d}" for i in range(1,31))
SHARED = ("P05", "P10", "P25")
ARMS = ("hidden", "stated", "posterior")
LANES = ("U1","A1","A2","U2")
STATES = ("file0", "file1", "invalid", "unknown")
N = 2076
TOTAL = 4*N
SCALE = 30*3*32*2
CUTOFF = 6*60*60
TARGETS = (1,10,25,50,75,90,95,99,100)


def require(ok, why):
    if not ok:
        raise ValueError(why)


def design():
    for name, pin in PINS.items():
        require(sha256((DRAFT/name).read_bytes()).hexdigest() == pin, "draft changed: "+name)
    d = json.loads((DRAFT/"manifest.json").read_bytes())
    require(d["status"] == "UNFILED_DRAFT" and d["collection_authorized"] is False
            and d["new_osf_id"] is None, "not the unfiled proposal")
    p = d["proposal"]
    require(tuple(p["lanes"]) == LANES and p["cross_pairs"] == [["U1","A1"],["A2","U2"]]
            and p["within_pairs"] == [["U1","U2"],["A1","A2"]] and
            tuple(d["bindings"]["shared_calibration"]) == SHARED, "design mismatch")
    require(p["max_study_requests"] == TOTAL and p["max_attempts_per_id"] == 1 and
            p["max_probes"] == 2 and p["reserve_accelerator_hours"] == 1 and
            p["window_utc"] == ["2027-02-01T00:00:00Z", "2027-02-01T06:00:00Z"],
            "limits mismatch")
    sys.path.insert(0, str(ROOT))
    try:
        from author_review.rnj.verify import uid_order
        keys = tuple(uid_order())
    finally:
        sys.path.pop(0)
    require(len(set(keys)) == len(keys) == N, "schedule size")
    grid = tuple(tuple(key.split(".")[:2]) for key in keys)
    require(Counter(a for _,a in grid) == p["per_lane"], "arm sizes")
    return grid


@dataclass(frozen=True)
class Prefix:
    known_terminals: int
    known_inference_pairs: int
    cross_coverage: Q
    identification_width: Q
    within_u_coverage: Q
    within_a_coverage: Q


class Progress:
    """Ceiling on coverage after k positions if both hypothetical probes succeed."""
    def __init__(self, grid):
        counts = Counter(grid)
        expected = {(pid,a): (4 << i) * (1 if pid in SHARED else 2)
                    for pid in PROJECTS for i,a in enumerate(ARMS)}
        for pid,control in product(PROJECTS, ("copy","named")):
            expected[pid,control] = 8
        require(counts == expected, "project grid")
        self.ticks = tuple(32//counts[p,a] if a in ARMS else 0 for p,a in grid)
        self.mass = tuple(accumulate(self.ticks, initial=0))
        self.pairs = tuple(accumulate((int(t > 0) for t in self.ticks), initial=0))
        require(2*self.mass[-1] == SCALE and self.pairs[-1] == 1596, "weights")

    def at(self, k):
        require(type(k) is int and 0 <= k <= TOTAL, "length outside the four lanes")
        # U1 must finish before A1, which must finish before A2, then U2.
        a1, a2, u2 = (min(N, max(k-i*N, 0)) for i in (1,2,3))
        coverage = Q(self.mass[a1]+self.mass[u2], SCALE)
        return Prefix(k, self.pairs[a1]+self.pairs[u2], coverage, 1-coverage,
                      Q(2*self.mass[u2],SCALE), Q(2*self.mass[a2],SCALE))

    def first(self, target):
        require(type(target) is int and 1 <= target <= 100, "coverage target")
        lo, hi = 0, TOTAL
        while lo < hi:
            mid = (lo+hi)//2
            if self.at(mid).cross_coverage*100 >= target:
                hi = mid
            else:
                lo = mid+1
        return self.at(lo)


def indicator(x,y):
    if "unknown" in (x,y):
        return 0,1
    v = int(x != y)
    return v,v


def uid(cats):
    require(len(cats) == 4 and all(k in STATES for k in cats), "four synthetic categories")
    a,b,c,d = cats
    cross = tuple(Q(x+y,2) for x,y in zip(indicator(a,b),indicator(c,d),strict=True))
    return cross, indicator(a,d), indicator(b,c)


def classification():
    """Exact support for complete four-category histories, excluding unknowns."""
    counts = Counter()
    for seq in product(STATES[:3], repeat=4):
        x,u,a = (pair[0] for pair in uid(seq))
        changes = sum(s!=t for s,t in zip(seq,seq[1:]))
        require(changes == 2*x+a and 2*x >= abs(u-a), "triangle inequality")
        require((2*x == u-a) == (changes <= 1), "single period boundary")
        counts[int(2*x), u, a, changes] += 1
    return [dict(cross_count=x, within_u=u, within_a=a, adjacent_changes=n, patterns=k)
            for (x,u,a,n), k in sorted(counts.items())]


def budget(n, overhead):
    """Hypothetical maximum average seconds per terminal, not a launch rule."""
    require(type(n) is int and type(overhead) is int and 0 < n <= TOTAL and
            0 <= overhead < CUTOFF, "invalid time budget")
    return Q(CUTOFF-overhead,n)


def summary():
    grid = design()
    audit = Progress(grid)
    examples = {}
    for name in (*ARMS,"shared"):
        selected = [t for (p,a),t in zip(grid,audit.ticks,strict=True)
                    if t and (p in SHARED if name=="shared" else a==name)]
        examples[name] = dict(pooled=Q(len(selected),1596),weighted=Q(2*sum(selected),SCALE))
    return dict(domain="SYNTHETIC DATA", status="UNFILED, NO AUTHORIZATION",
                lane_boundaries=[asdict(audit.at(i*N)) for i in range(5)],
                first_inference_pair=asdict(audit.at(next(i+N for i,t in enumerate(audit.ticks,1) if t))),
                first_coverage_percent={str(t):asdict(audit.first(t)) for t in TARGETS},
                full_schedule_mean_seconds={str(t):budget(TOTAL,t) for t in (0,900,1800,3600)},
                invented_disagreement_only_on=examples,complete_sequences=classification())


if __name__ == "__main__":
    print(json.dumps(summary(), default=str, indent=2))
