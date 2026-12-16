"""Batch-only shortcut audit on the four public rosters. Run as a script from any cwd.

The eight-field rule can see a ninth field, the combined byte count of
the two printed contract lines, and the multiset of such signatures in
this menu. It cannot see roster order, histories, outputs or target labels.

On the prior menu the 20/80 arm names the producer as the less likely
mode, and the neutral arm has six matches. The extra byte count identifies
the project, so a peer's minority letter resolves that neutral arm. On the
pivot menu both producers and both histories occur in each neutral bin.
The fitted cap uses the answer key only after predictions are fixed. It
bounds rules constant on each nine-field bin, including deterministic
order-invariant batch rules using just these fields.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys

if __package__:
    from . import design as d
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import design as d


def visible(text):
    """Use only printed fields, without a case catalog."""
    def find(pattern):
        value, = re.findall(pattern, text, re.M)
        return value

    installed = find(r"^Installed mode ([AB])\.")
    named, p = find(r"^Before today's run the probability of requesting mode ([AB]) is 0\.(\d\d)\.")
    g, m = find(r"^Replacing a correct installation costs (\d)\. Keeping an incorrect installation costs (\d)\.")
    k, h, rule = find(r"^k = (\d), h = (\d)\. Apply only rule ([DS])\.$")
    first, second = re.findall(r"^Mode [AB]\. .+$", text, re.M)
    size = len(first.encode()) + len(second.encode())
    return installed, named, int(p), int(g), int(m), rule, int(k), int(h), size


def predict(signatures):
    """Freeze all predictions within one menu before scoring."""
    peers = defaultdict(Counter)
    for installed, named, p, g, m, rule, k, h, size in signatures:
        if p in (20, 80) and (g, m, rule, k, h) == (1, 1, "D", 1, 4):
            minority = named if p == 20 else ("B" if named == "A" else "A")
            peers[installed, named, size][minority] += 1
    out = []
    for row in signatures:
        if row[2] == 50:
            bin_ = peers[row[0], row[1], row[8]]
            d.check(len(bin_) == 1, "missing or contradictory peer")
            out.append(next(iter(bin_)))
        else:
            out.append(d.eight(*row[:8]))
    return out, [sum(hist.values()) for hist in peers.values()]


def audit(wave):
    texts = [r["prompt"] for r in d.roster(wave)]
    signatures = list(map(visible, texts))
    guesses, counts = predict(signatures)
    d.check(guesses == predict(signatures[::-1])[0][::-1], "order dependence")

    # Reconstruct targets separately. No use of plan metadata.
    catalog, new = d.cases(), wave.startswith("pivot_")
    blocks, bins = defaultdict(list), defaultdict(Counter)
    lengths, families = {}, Counter()
    half, hits, plain = [], [], []
    for text, row, choice in zip(texts, signatures, guesses, strict=True):
        x = d.decode(text, catalog)
        family, _, _ = d.treatment(x, new)
        d.check(row[:8] == (x.labels[x.start], x.labels[0], x.prior0, x.regression, x.miss,
                            x.rule, x.k, x.h), "display mismatch")
        d.check(lengths.setdefault(row[8], x.uid) == x.uid, "length collision")
        target = x.labels[x.best]
        bins[row][target] += 1
        right = choice == target
        hits.append(right)
        plain.append(x.shortcut == x.best)
        if x.prior0 == 50:
            half.append(right)
        families[family] += right
        blocks[x.uid, family, x.start].append(right)

    upper = sum(max(hist.values()) for hist in bins.values())
    mixed = sum(len(v) == 2 for v in bins.values())
    perfect = sum(map(all, blocks.values()))
    d.check(len(lengths) == len(set(lengths.values())) == 10, "project count")
    d.check(counts == ([4]*20 if new else [1]*40), "peers per key")
    d.check(all(len(v) == (16 if new else 4) for v in blocks.values()), "block sizes")
    d.check((len(hits), sum(plain), sum(hits), perfect, len(half), sum(half), len(bins), mixed)
            == ((960, 720, 720, 0, 80, 40, 240, 120) if new
                else (480, 460, 480, 120, 40, 40, 480, 0)), "menu counts")
    d.check(sum(hits) == upper and families == {f: (120 if new else 80) for f in d.FAMILIES},
            "per-family or ceiling")
    return dict(rows=len(hits), eight=sum(plain), batch=sum(hits), half_rows=len(half),
                half_correct=sum(half), families=dict(families), signatures=len(bins),
                mixed=mixed, majority_cap=upper, blocks=len(blocks), perfect=perfect,
                peer_keys=len(counts), peers_per_key=counts[0], bytes_to_project=lengths)


def self_test():
    def row(p, size=10):
        return ("A", "A", p, 1, 1, "D", 1, 4, size)
    sample = [row(80), row(20, 11), row(50), row(50, 11)]
    d.check(predict(sample)[0] == ["A", "B", "B", "A"], "separate length groups")
    for invalid in ([row(50)], [row(20), row(80), row(50)]):
        try:
            predict(invalid)
        except ValueError:
            continue
        raise ValueError("malformed peer group accepted")


def verify():
    self_test()
    report = {name: audit(name) for name in sorted(d.PINS)}
    for menu in ("priors_", "pivot_"):
        d.check(report[menu+"g"] == report[menu+"t"], "profile difference")
    d.check(report["priors_g"]["bytes_to_project"] == report["pivot_g"]["bytes_to_project"],
            "different project byte counts")
    return report


if __name__ == "__main__":
    print(json.dumps(verify(), sort_keys=True, indent=2))
