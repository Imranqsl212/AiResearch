"""Finite measurements of the information reaching a downstream decision."""
from fractions import Fraction as F

from ..article.pilot import MODEL
from ..record import check
from .schema import Sheet, read


def lengths():
    p = Sheet("reply-sizes","engineering","Does the text separate more orders than its size?",
              "An independent reader reconstructs the weights and the messages from original Python requests.",
              ["response_count/README.md","response_count/recount.py","response_count/result.json",
               "mailbox_control/results.json"])
    records = read("response_count/result.json")
    primary = read("mailbox_control/results.json")
    p.p("Within each context and view, give a decoder the exact Edit reply or just the number of generated tokens. Group identical observations and select the behavior with greater total requirement mass in each group. The same rows are used to fit and score this lookup.")
    rows = []
    for k,model in MODEL.items():
        for v in ("raw","count","posterior","masked","confirmed"):
            d = records["transfer_"+k]["views"][v]
            tab = d["partition_contexts"]
            equal = tab["text_vs_output"]
            b = d["best_tenths"]
            base = primary[k]["views"][v]
            check(d["total_tenths"]==2*base["per_endpoint"] and
                  b["text"]==base["replies"]["edit"]["ceiling"]==b["both"] and
                  b["counts"]==b["output"],"message score")
            check(tab["text_vs_both"]["equal"]==tab["counts_vs_output"]["equal"]==40
                  and equal["equal"]+equal["left_strictly_finer"]==40,"partition")
            rows.append([model,"Told" if v=="confirmed" else v.title(),d["rows"],d["full_evidence_tenths"],
                         b["text"],b["output"],equal["equal"]])
    p.table("Expected successes in tenths per 10N. Equal counts identical groupings per 40",
            ["Model","View","N","Evidence","Text","Length","Equal"],rows,2,[6])
    p.p("Evidence gives full access to the original selection record or order. A fixed action per context gets half. Text and Length always let the receiver distinguish exactly the same pairs in Raw, Posterior and Told. Masked has only one row per context, so agreement there is automatic.")
    p.p("On Count, text distinguishes extra rows in three Qwen3 contexts and one Granite context. Adding the number of prompt tokens and termination flag to output length never refines the groups. Adding all three fields to the exact response never refines them either.")
    p.call("Matching group membership implies matching lookup scores for any weighting of these same rows. It does not imply that the server chose a message by its length. Another prompt or a fresh response could give different groups.")
    return p

def echo():
    p = Sheet("client-bit","engineering","How much can one extra field change?",
              "A sensitivity analysis for the 40 explicit pairs. No extra field was sent in the pilot.",
              ["client_bit/README.md","client_bit/loss.py","client_bit/results.json",
               "client_bit/test_loss.py","mailbox_control/prices.json"])
    p.p("Choose one of n contexts uniformly, then either order with equal chance. Hold the recorded replies fixed. The receiver can change the installation in u contexts. Of those, j have identical text. The other switchable pairs can satisfy both orders by lookup. Unsupported pairs always keep.")
    p.eq("Starting limit = n + u − j. An exact order on a fraction q of ties adds jq.")
    p.p("Transmit each letter with probability q independently of its value. Leave the field blank otherwise. Use the letter when available. A suitable mixture on blanks can also match the separate preservation and repair targets.")
    rows,info = [],[]
    for k,name in MODEL.items():
        d = read("client_bit/results.json")[k]
        for policy in ("full","tool"):
            r = d[policy]
            n,u,j = (r[x] for x in ("contexts","switchable","identical_switchable"))
            a,b = d["kept"],d["repaired"]
            check(n==40 and n+u-j==r["unassisted"] and
                  a+b==n+u-j+j*F(r["echo"]), "extra field")
            rows.append([name,policy.title(),u,j,r["unassisted"],a,b,r["echo"]])
            info.append([name,policy.title(),*[f'{float(r[t]["bits"]):.5f}'
                         for t in ("by_total","by_endpoint")],f'{r["extra"]/n:.3f}'])
    p.table("Minimum q to match One and tool. P and R each out of 40",
            ["Model","Actions","u","j","Limit","P","R","q"],rows,2)
    p.p("Full can implement either choice. Tool has the same options as the automatic editor. All distinct Qwen3 pairs are switchable. A noisier field can reach the same targets with even less information about the order.")
    p.table("Minimum conditional information per call in bits, given reply and context",
            ["Model","Actions","Total only","Both targets","Deterministic"],info,2)
    p.p("For a random field, data processing makes sending the action itself optimal. Pool tied contexts because the order is uniform within each. Total alone permits symmetric errors. Matching both targets constrains their split. A deterministic field must distinguish one tied pair per extra success.")
    p.call("These quantities measure dependence on the order in an idealized channel. They do not measure how many bits a practical message would contain. The derivation, sources and a finite optimization check accompany this page.")
    return p


def information():
    return [lengths(),echo()]
