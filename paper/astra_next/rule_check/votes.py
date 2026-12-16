"""String projections and signed vote totals, independent of the first fitter."""
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
from operator import itemgetter
import re

from ..recount_other.archive import require


@dataclass(frozen=True)
class Decision:
    request: str
    execution: str
    vote: int    # +1 for follow, -1 for invert, zero for invalid
    tokens: int

    @property
    def pattern(self):
        return "".join("1" if a == b else "0"
                       for a, b in zip(self.request, self.execution, strict=True))


def deal(patterns):
    """Keep a history and its complement together. The first position is worth one."""
    ids = [int(s[::-1], 2) for s in patterns]
    require(len(ids) == len(set(ids)) and len(ids) % 10 == 0, "fold size or duplicate history")
    keys = [min(i, 1023-i) for i in ids]
    require(set(Counter(keys).values()) == {2}, "absent complement")
    # Canonical [tag, integer] bytes in the study's fold assignment.
    ordered = sorted(set(keys), key=lambda k: sha256(f'["pair",{k}]'.encode("ascii")).digest())
    assignment = {v: i % 5 for i, v in enumerate(ordered)}
    return [assignment[k] for k in keys]


def candidates(words, counts):
    # Execution letters and agreement bits induce identical partitions when
    # each request column is fixed. Iterate in mask order for deterministic ties.
    hist = [w.count("A") for w in words]
    for m in range(1024):
        k = m.bit_count()
        if k > 4:
            continue
        if k:
            get = itemgetter(*(j for j in range(10) if m >> j & 1))
            feature = list(map(get, words))
        else:
            feature = [()] * len(words)
        yield f"positions_{k}", m, feature
        yield f"histogram_{k}", m, list(zip(hist, feature, strict=True))
    adjacent = [tuple(sorted(Counter(pairwise(w)).items())) for w in words]
    runs = [tuple(sorted(re.findall("A+|B+", w))) for w in words]
    yield "bigrams", 0, adjacent
    yield "runs", 0, list(zip(adjacent, runs, strict=True))
    yield "agreements", 0, counts


def margins(keys, observations):
    """Return margins for the policy, all votes and the five training folds."""
    groups = {}
    for key, (target, vote, split) in zip(keys, observations, strict=True):
        cell = groups.get(key)
        if cell is None:
            cell = groups[key] = [0]*7
        cell[0] += target
        cell[1] += vote
        cell[2+split] += vote
    # Best number correct for N signed targets is (N + sum of absolute
    # margins)/2. Invalid responses have zero weight for imitation.
    totals = [0]*7
    for a, b, *left_out in groups.values():
        totals[0] += abs(a)
        totals[1] += abs(b)
        for j, omitted in enumerate(left_out, 2):
            totals[j] += abs(b-omitted)
    return totals


def holdout(choices, observations, tie):
    """Relearn each selected projection on its training rows, then vote on the rest."""
    errors = 0
    for fold, keys in enumerate(choices):
        train = Counter()
        test = []
        for key, (_, vote, split) in zip(keys, observations, strict=True):
            if split != fold:
                train[key] += vote
            elif vote:
                test.append((key, vote))
        for key, vote in test:
            effective = train[key] or tie
            errors += (effective * vote < 0)
    return errors


def block(rows, keep_follows):
    n = len(rows)
    require(len({r.request for r in rows}) == 1, "request changed within block")
    require(all(len(r.request) == len(r.execution) == 10 and
                set(r.request+r.execution) <= {"A","B"} and r.request.count("A") == 5 and
                r.vote in (-1,0,1) and type(r.tokens) is int and r.tokens > 0 for r in rows),
            "bad decision data")
    patterns = [r.pattern for r in rows]
    counts = [s.count("1") for s in patterns]
    require(Counter(counts) == {4:n//2, 6:n//2}, "wrong match counts")
    observations = [(c-5, r.vote, f) for c, r, f in zip(counts, rows, deal(patterns), strict=True)]
    valid = sum(abs(v) for _,v,_ in observations)
    best = {}
    for name, mask, keys in candidates([r.execution for r in rows], counts):
        scores = margins(keys, observations)
        winners = best.setdefault(name, [None]*7)
        for i, score in enumerate(scores):
            if winners[i] is None or score > winners[i][0]:
                winners[i] = score, mask, keys
    results = {}
    for name, winners in best.items():
        bound = (n + winners[0][0])//2
        errors = (valid - winners[1][0])//2
        held = holdout([x[2] for x in winners[2:]], observations, 1 if keep_follows else -1)
        results[name] = dict(policy_ceiling=bound, fit_errors=errors, held_errors=held,
                             subset=winners[1][1])
    lengths = [r.tokens for r in rows]
    return dict(n=n, valid=valid, min_tokens=min(lengths), max_tokens=max(lengths), results=results)
