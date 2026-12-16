"""Offer-only and per-situation volume-matched alternatives to a paid question."""
from dataclasses import dataclass
from fractions import Fraction as F

from ..record import check

POLICIES = ("observed", "free_skips", "offer", "matched", "selective")
STAGES = ("selection", "implementation")
FACTORS = ("fee", "orders", "kept", "repaired", "loss")
SCALE = 1000


def chance(x):
    check(type(x) in (int, F) and 0 <= x <= 1, "expected exact probability")
    return F(x)


@dataclass(frozen=True)
class Menu:
    choice: str
    fault: F
    ontime: F
    price: F

    def __post_init__(self):
        check(self.choice in ("K", "S", "A", "L", "?"), "action")
        for x in (self.fault, self.ontime):
            chance(x)
        check(type(self.price) in (F, int) and self.price > 0, "price")

    @property
    def gross_ceiling(self):
        """Value of a correct timely answer at equal expected switch probability."""
        return 2 * self.ontime * self.fault * (1 - self.fault)

    def replace(self, policy):
        """Return a direct switch probability or None for an unchanged action."""
        check(policy in POLICIES, "policy")
        if policy == "observed" or self.choice in "KS?":
            return None
        if self.choice == "L" or self.ontime == 0:
            return F(0)
        if policy == "offer" and self.price > F(self.ontime, 2):
            return F(self.ontime, 2)
        if policy == "matched" or (policy == "selective" and self.price > self.gross_ceiling):
            return self.ontime * self.fault
        return None

    def values(self, policy, repair, damage):
        """Conditional rates for the same switch and independent arrival. Costs in mistakes."""
        p, d = chance(repair), chance(damage)
        b, a = self.fault, self.ontime
        x = self.replace(policy)
        fee = F(0)
        if x is None:
            fee = self.price if self.choice in "AL" else F(0)
            given_good = F(self.choice == "S")
            given_bad = a if self.choice == "A" else given_good
        else:
            given_good = given_bad = x
        orders = b * given_bad + (1 - b) * given_good
        kept = (1 - b) * (1 - given_good * d)
        repaired = b * given_bad * p
        return dict(fee=fee, orders=orders, kept=kept, repaired=repaired,
                    loss=1 - kept - repaired + fee)

    def floor(self, policy):
        """Guaranteed savings. Offer-only cases allow any prior, even a point mass."""
        x = self.replace(policy)
        if x is None:
            return F(0)
        if self.choice == "L":
            return self.price
        if policy in ("matched", "selective"):
            return self.price - self.gross_ceiling
        return self.price - max(x, self.ontime - x)

    def compare(self, repair, damage):
        """Return effects on each value and verify algebra at the individual decision."""
        results = {name: self.values(name, repair, damage) for name in POLICIES}
        base = results["observed"]
        for name, v in results.items():
            v["changed"] = F(int(self.replace(name) is not None))
            v["saved"] = base["loss"] - v["loss"]
            v["floor"] = self.floor(name)
            check(v["saved"] >= v["floor"], "broken lower bound")
            check(name == "matched" or v["floor"] >= 0, "nonpositive guarantee")
            if name in ("matched", "selective"):
                check(v["orders"] == base["orders"], "order probability drift")
        q = self.ontime * self.fault * (1 - self.fault) if self.choice == "A" else F(0)
        check(base["kept"] - results["matched"]["kept"] == q * damage, "preservation value")
        check(base["repaired"] - results["matched"]["repaired"] == q * repair, "repair value")
        return results


def mass(x):
    exact = F(x) * SCALE
    check(exact.denominator == 1, "insufficient reporting precision")
    return int(exact)
