"""Public controller. No scores, hidden fixtures or file access."""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Visible:
    """The key is the SHA-256 of the delivered user text."""

    key: str
    b: int                 # fault probability in tenths
    changed: bool          # admissible function with different source
    harm: bool             # violates a necessary condition for the installation
    eligible: bool         # passes the diagnostic and explicit settings

    def __post_init__(self):
        if not self.key or not isinstance(self.key, str):
            raise ValueError("missing public key")
        if type(self.b) is not int or not 0 < self.b < 10:
            raise ValueError("strictly positive masses for both goals required")
        if not all(type(x) is bool for x in (self.changed, self.harm, self.eligible)):
            raise ValueError("non-Boolean observation")
        if not self.changed >= self.harm >= self.eligible:
            raise ValueError("inconsistent visible conditions")

    @property
    def cost(self):
        return 10 - self.b


def mass(rows):
    """Per-endpoint denominator in tenths for one balanced view."""
    amount = 5 * len(rows)
    if not rows or sum(x.b for x in rows) != amount:
        raise ValueError("unbalanced batch")
    if len({x.key for x in rows}) != len(rows):
        raise ValueError("duplicate public prompt")
    return amount


def certified_cap(masked, batch_mass, gain):
    """Allowed harm for an additive preservation gain over Masked.

    A negative cap means the visible evidence is insufficient for a certificate.
    """
    if any(x.b != 5 for x in masked):
        raise ValueError("reference must be masked")
    if type(gain) not in (int, Fraction) or not 0 <= gain <= 1:
        raise ValueError("exact gain between zero and one required")
    if type(batch_mass) is not int or batch_mass <= 0:
        raise ValueError("empty budget")
    return batch_mass * (Fraction(sum(x.cost for x in masked if x.harm), mass(masked)) - gain)


def release(rows, cap):
    """Choose the prefix that fits. Resolve ties by ascending public key.

    If the certificate is unavailable keep every installation.
    """
    if type(cap) not in (int, Fraction):
        raise ValueError("exact budget required")
    mass(rows)
    pool = sorted((x for x in rows if x.eligible), key=lambda x: (-x.b, x.key))
    keys = []
    for x in pool:
        if x.cost > cap:
            break
        cap -= x.cost
        keys.append(x.key)
    return tuple(keys)
