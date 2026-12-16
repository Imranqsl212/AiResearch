"""A fixed observation can be compatible with a zero mean advantage."""
from fractions import Fraction as F

from .schema import Sheet, read
from ..article.pilot import MODEL
from ..record import check


def replies():
    d = read("reply_law/results.json")["profiles"]
    p = Sheet("reply-law","engineering","Would the advantage survive a fresh run?",
              "A tool acting on separate choices beat every decoder of the observed Edit strings. Could a service with no mean advantage produce exactly those answers?",
              ["reply_law/README.md","reply_law/results.json","reply_law/law.py",
               "reply_law/test_law.py"])
    p.p("Keep the same orders and assume independent contexts. In a context, the two One decisions and two Edit answers may depend on one another. Find the cases where One plus the tool gets both orders right while Edit replies with identical text. Reproduce the archived responses everywhere else.")
    p.h("Flip one coin per selected context")
    p.p("Ordinarily replay all four replies. With probability r, make both choices wrong and issue two fresh Edit strings identifying opposite orders. A single fixed decoder maps the old string to keeping and the new strings to their respective orders. Elsewhere it uses the best lookup for the archived replies.")
    p.eq("Each change costs the tool two hits and gives the decoder one.")
    a,b = [],[]
    for k,name in MODEL.items():
        z = d[k]
        w = z["context_witness"]
        n = len(w["contexts"])
        m = z["summary"]
        t = F(w["alternative"])
        check(m["gap"]==3*t*n and F(w["mass"])==(1-t)**n,"null law")
        q = F(w["each_mean"])
        check(q==m["hit"]-2*t*n==m["decoder"]+t*n,"equal means")
        a.append([name,m["hit"],m["decoder"],n,str(t),f"{float(q):.2f}",
                  f'{100*float(F(w["mass"])):.2f}%'])
        x = z["independent_actions"]
        b.append([name,x["trials"],x["success"],x["target"],f'{100*float(F(x["tail"])):.2f}%'])
    p.table("Hits per 80. Mean for either method. Repeat covers all 160 replies",
            ["Profile","Tool","Decoder","Contexts","r","Mean","Repeat"],a)
    p.p("A deterministic test rejecting every time this exact response vector appears would exceed a 5% false positive rate for that law. Even the most favorable analysis of these strings alone needs stronger assumptions to conclude superiority on fresh service draws.")
    p.h("A different example with independent calls")
    p.p("Fix the Edit replies. The tool keeps in ten contexts, winning ten of twenty orders. Let each of the remaining 60 choices succeed independently with probability p. Set p to tie the Edit decoder in expectation. The tail is the probability of reaching the observed gap or higher.")
    p.table("Binomial tails for the gap statistic under this particular law",
            ["Profile","Eligible orders","p","Hits needed","Tail"],b)
    p.call("These post hoc examples limit what can be inferred. The probabilities describe hypothetical services. The experiment used fixed seeds and did not measure probabilities of response variation.")
    yield p
