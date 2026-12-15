"""Separate design conditions from achievements of a pilot or a population guarantee."""
from fractions import Fraction as F
from math import ceil

from ..planning_audit.verify import CENTRAL, WIDE, RARE
from .schema import Sheet, read


def power():
    b = read("power_limits/bounds.json")
    p = Sheet("independent-owners","audit","When is a replication large enough?",
              "Changing the mix of projects can change the answer even at identical mean effects. Reissuing a prompt supplies no new project.",
              ["registration/README.md","planning/README.md","planning_audit/tables.md",
               "power_limits/controls.py","power_limits/bounds.json"])
    p.h("A proposed confirmation on new owners")
    p.p("Let X and Y be one owner’s changes in preservation and repair, respectively, for Raw minus Masked. Both are in [−1,1]. Give J independent owner groups equal weight. Test the joint claim that mean X exceeds zero and mean Y exceeds −.05. The planning point has means .05 and zero. Each owner supplies 24 edit requests and eight confirmation controls.")
    p.p("The draft combines a lower t limit above each boundary with a product greater than 40 and requires positive variances. For each contrast Z with null c, multiply 1+(Z−c)/2 over owners. Under the corresponding null, independence and the arithmetic–geometric mean inequality bound the expected product by one. Thus a false joint pass has probability at most 1/40.")
    p.p(f"The five rates imply X+Y ≤ 1.40. Even for perfect choices, each context can earn at most 9+6+5+6+9 tenths. The geometric mean of the two factors per owner is at most 109/80. Both products can exceed 40 only from {b['first_possible']['first_owner_count']} owners on. Six pairs alternating (.70,.70) and (.75,.65) pass. This is an extreme constructed example.")
    rows = []
    for law in [CENTRAL,WIDE,RARE]:
        for n in (288,480):
            values = [law.power(n,**kw) for kw in [{"guard":False},{},{"point":True},{"margin":5}]]
            rows.append([law.name,n,*[f"{float(x):.4f}" for x in values]])
    p.table("Exact rejection probabilities under synthetic laws, rounded",
            ["Scenario","J","t only","Draft","Also ≥.05","Tighter"],rows,groups=[3,5])

    p.p("The fifth column also requires an observed preservation gain of at least five points. The last uses the draft with a tighter repair margin of 2.5 points. Rounding to 1.0000 does not mean certainty. The exact sums are available in the planning audit.")
    p.call(f"At 288 independent groups and zero true changes, the rare-loss law gives a false positive probability of {float(RARE.power(288,p=0,guard=False)):.5f} with the t tests alone, above .025. The product checks reduce that probability to {float(RARE.power(288,p=0)):.6f}.")
    yield p

    p = Sheet("uniform-power","audit","What if the planning assumptions fail?",
              "A schedule with 480 independent groups can clear a simulation screen yet permit less than 5% power at another distribution with the same means.",
              ["power_limits/README.md","power_limits/bounds.json","floor_check/README.md",
               "worst_check/README.md","worst_check/certificate.json"])
    p.p("Allow any independent laws on complete owner grade vectors. Retain the two means, giving each group equal weight. Control the probability of passing at .025 whenever at least one null holds. Here we consider any test using the grades, including randomized tests. The results concern detection alone.")
    p.h("Even at the most favorable alternative")
    p.p("Independently replace each owner’s entire record by a feasible (−1,0) vector with probability 1/21. This makes mean X zero. With probability (20/21) raised to J, nothing changed. Conditional on that event, the rejection probability equals the original power. The product cannot exceed .025.")
    p.eq("Power at (.05,0) ≤ min(1, (21/20)^J / 40)")
    p.table("Upper bounds, conditional on independent owners, rounded up",
            ["Groups","9","30","48","71","72"],
            [["Power",*[f"{ceil(F(b['point_ceiling'][str(j)])*10000)/10000:.4f}"
                        for j in (9,30,48,71,72)]]])

    p.p("In a different example draw (1,−1) with probability one half. Otherwise draw (−1,1) or (−.75,1) with probabilities .6 and .4. At mixing probabilities 9/19 and 10/19 the two nulls respectively hold. The geometric mean of their likelihoods relative to the planning law is (360/361) raised to J/2, independent of the outcomes. At J=480, the arithmetic mean bound gives power below .04865.")
    p.h("A uniform guarantee")
    p.p("Under three possible fixed records (1,−1), (−1,1) and (.70,.70), an exact comparison against two nearby null laws rules out 80% power through 4,122 owners. The cited certificates give all grades, probabilities and bounds. The upper bound on power at 4,122 is below .799790.")
    p.p("Conversely, round each contrast independently to +1 or −1 while preserving its expectation. At 4,200 owners a randomized binomial test for each component gives joint power above .80018 by Hoeffding’s binary trial comparison and the union bound. This is an existence proof. The draft itself has zero power at constant effects.")
    low,high = b["even_minimum_range"]
    p.call(f"The least even size guaranteeing 80% power across these laws with some valid test lies between {low:,} and {high:,}. This bracket is not a proposed run. Real planning needs a defensible distribution of project effects and an eligible sampling frame.")
    yield p
