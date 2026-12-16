"""Counts and theorem for equal label histograms, independent of any measured choices."""
from .schema import Sheet, read


def width():
    p = Sheet("width", "theory", "How many histories are enough?",
              "For groups of five, a 20-row design keeps the best four-position reader at 70%. To retain that limit and defeat every mixed five-position rule requires at least 40 rows, even with unequal weights.",
              ["paired_design/README.md","paired_design/sizes.json","paired_design/proof.py",
               "paired_design/test_proof.py"])
    p.p("Let each letter occur m = 2h + 1 times in both rows. Group positions by the requested letter. Each group has h matches in a low history and h + 1 in a high one. The reader must distinguish low from high with at most k individual reads on every path.")
    p.h("A sharp ceiling")
    p.p("For odd k = 2r + 1, read a uniform subset of k positions in A and take majority. Couple low and high by correcting a single mismatch in A. The vote changes only if the subset contains that bit, r of the other matches and r of the other mismatches. It never changes the wrong way.")
    p.eq("Smallest attainable ceiling = ½ [1 + choose(h,r)² / choose(m,k)].")
    p.p("Some fixed subset does at least as well. Conversely, choose classes equally, draw the A bits uniformly given the class and copy them into B in any fixed order. Even adaptive reads yield only sampling without replacement. An even budget with fair ties has the value of the previous odd budget.")
    p.table("Ceilings and minimum numbers of distinct rows at the m−1 ceiling",
            ["Group m","Three reads","m−1 reads","Minimum","No perfect mixed m","Sets checked"],
            [[x["m"],x["accuracy"][3],x["last_read"],x["minimum"],x["mixed_minimum"],
              f'{x["sets_checked"]:,}'] for x in read("paired_design/sizes.json")])
    p.h("Why double the minimum?")
    p.p("A mixed set reads m positions spread over both groups. At the best m−1 ceiling every possible A minority set must occur equally often in each class by balance in tied cells. Allowing the final query to depend on one B bit forces additive conditional means. If just one A set has a unique B partner in its class, replacing those A positions by their B partners preserves the total on every row. A perfect mixed reader would result.")
    p.call("Two copies related by a full cycle meet the stronger minimum. The proof covers all odd m from three upward. A finite check supplies opposite rows with identical visible bits for each of the 52,316 mixed sets in the table.")
    return p
