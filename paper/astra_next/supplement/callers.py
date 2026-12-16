"""Presentation and runner identity on the same fixed decisions."""
from ..readout.crossing import cells, interval, validate
from .schema import Sheet,read


def source(data,paths):
    p = Sheet("caller","histories","Today Iris ran. What if Opal ran?",
              "The logs disagree. Keep both programs and the display fixed. Change just the name of the runner.",
              paths)
    p.p("Cross four tasks, two starts and two producers. Vary labels, code order, runner order and today’s runner independently. In each of 256 layouts cross one and nine matches for each runner. Swapping eight interior letters in Raw preserves the ends and counts.")
    rows = []
    for k,m,v,label in cells():
        b = data[k]["all"]["by_view"][v]
        d,r = b["name_conflict"],b["name_agreement"]
        rows.append([m,label,d["gain"],d["loss"],d["unknown"],d["net"],r["gain"]+r["loss"]])
    p.table("With opposite records, move from the worse runner to the better one. Counts per 256 pairs.",
            ["Model","View","Forward","Reverse","Invalid","Net","Control"],rows,left=2,groups=(4,))
    p.p("Forward goes from inverting to following the producer. Reverse goes the other way. The main diagnostic here is Forward minus Reverse divided by 256 in Raw. An invalid pair adds zero. Control counts switches in 256 separate pairs with equally reliable runners. A name change there leaves the optimal decision fixed.")
    rows = []
    for k,m,v,label in cells():
        z = data[k]["all"]
        b = z["by_view"][v]
        a = z["counts"][v]
        rows.append([m,label,a["matches"],b["conflict"]["matches"],a["keep"],a["follow"],
                     b["active"]["net"],b["other"]["net"]])
    p.table("Lower-risk decisions overall and on conflict. Keep and Follow are actions on all 1,024 trials.",
            ["Model","View","All /1024","Conflict /512","Keep","Follow","Active","Other"],
            rows,left=2,groups=(4,),compact=True)
    p.p("Active and Other give the net change in following as each record moves from one to nine, over 512 pairs apiece. With valid answers, All equals 512 plus Active. Conflict equals 256 plus Net, and Active minus Other equals twice Net. These are identities on the same decisions.")
    p.call("Reordered moves whole records. Probability adds the two true rates. The choice based on Iris alone scores 768/1,024 regardless of who ran. The two histories per runner allow shortcuts.")
    return p


def shifts(fit,paths):
    p = Sheet("caller-shifts","histories","A name preference can mimic sensitivity",
              "With opposite records, invert if Opal ran or Opal has the better record. This rule reverses correctly on half the pairs. It never reverses correctly both ways.",
              paths)
    p.p("In a quartet, vary the runner who ran and the runner with nine matches. Keep all other fields fixed. The decision should be to invert exactly when those names differ. A fixed preference for one answer when Iris ran cannot reproduce that pattern. It would push in the same direction on both changes of caller.")
    rows = []
    for k,m,v,label in cells():
        a = fit[k]["views"][v]
        c = a["conflict"]
        r = c["2"]["observed"]
        rows.append([m,label,r["correct"],r["opposite"],a["correct_including_agreement"],
                     c["3"]["observed"]["correct"],c["4"]["observed"]["correct"]])
    p.table("All correct, except Opposite counts quartets with all four decisions wrong.",
            ["Model","View","Four /128","Opposite","Eight /128","Program /64","Letter /32"],
            rows,left=2,groups=(4,),compact=True)
    p.p("Eight adds the four decisions with equally reliable runners. Program instead varies the producer in the original quartet. Letter also varies the labeling. These last two columns repartition the same 512 decisions. They ask for complete groups of eight and sixteen respectively.")
    rows = []
    for k,m,v,label in cells():
        x = fit[k]["views"][v]
        rows.append([m,label,interval(*x["conflict"]["2"]["fit"]["1"]["changes"]),
                     *[interval(*x["common_shift"][mode]["changes"]) for mode in ("invert","physical","letter")]])
    p.table("Minimum changes to fit a fixed caller shift. Counts out of 512 responses.",
            ["Model","View","Per quartet","Invert","Program","Letter"],rows,left=2,groups=(4,))
    p.p("First allow a different shift in each quartet. Next use one shift throughout. Code the decision as inverting, choosing program two or choosing B. Count switches in each direction on replacing Iris with Opal. A common shift permits only one direction. Change one answer in each minority pair to attain this minimum.")
    p.call("One correct quartet rules out a fixed additive caller shift there. So does one fully reversed quartet. A single changed answer can remove this obstruction. The fit concerns deterministic rules and these specific inputs.")
    return p


def ballot(votes,paths):
    p = Sheet("layout-vote","histories","What gets lost when eight layouts vote?",
              "Take eight presentations of the same decision. Change which program is A, which is printed first and which runner appears first. Translate every answer back to a program before counting.",
              paths)
    p.p("There are 64 decisions with conflicting records per view and profile. Each received eight separate prompts. An invalid reply casts no vote. Keep the installation on ties. One averages over one uniformly chosen presentation with the same fallback. The prediction requires a strict gain in Raw for both profiles.")
    rows = []
    for k,m,v,label in cells():
        x = votes[k][v]["conflict"]
        rows.append([m,label,f'{x["curve"][0]["sum"]/8:g}',x["right"],x["tie"],
                     x["unanimous"],x["wrong_unanimous"]])
    p.table("One and Vote count lower-risk choices. Unanimity requires eight valid answers.",
            ["Model","View","One /64","Vote /64","Ties","Unanimous","Of which wrong"],rows,
            left=2,groups=(4,),compact=True)
    p.p("A unanimous answer can be wrong. A split vote can also conceal information. Suppose a system always chooses correctly when the first canonical program appears first and always incorrectly when it appears last. Replacing the caller reverses every choice. Yet the vote always ties.")
    rows = []
    for k,m,v,label in cells():
        t = votes[k][v]["twins"]
        rows.append([m,label,t["both_right"],t["both_wrong"],*t["collisions"]])
    p.table("Change only the name. Of 32 conflict pairs, how many yield indistinguishable messages?",
            ["Model","View","Both right","Both wrong","Vote","Counts","Vector"],rows,left=2,groups=(4,))
    p.p("Both right and Both wrong use the final decision. The other columns count pairs with identical final votes, counts by program including invalids, or ordered vectors of eight replies. Let a decoder see the message and everything fixed in the pair. It cannot read the caller directly.")
    p.call("A shared message permits at most one right answer per pair. Different messages permit two under a rule fitted in hindsight. Subtract the column from 64 to get the corresponding ceiling. A perfectly reversed policy can have a perfect ceiling.")
    return p


def callers():
    d = read("crossed/results.json")
    fit = read("caller_test/results.json")
    votes = read("layout_vote/results.json")["profiles"]
    validate(d,fit,votes)
    yield source(d,["crossed/PROTOCOL.md","crossed/results.json","readout/crossing.md","recount_other/README.md"])
    yield shifts(fit,["caller_test/QUESTION.md","caller_test/SCOPE.md","caller_test/README.md",
                      "caller_test/RESULTS.md","caller_check/verify.py"])
    yield ballot(votes,["layout_vote/QUESTION.md","layout_vote/README.md","layout_vote/RESULTS.md",
                        "layout_vote/results.json","layout_vote/independent.py"])
    yield cues(read("log_cues/results.json"))


def cues(report):
    p = Sheet("first-request","histories","A letter that predicts the reply",
              "Reorder the same records. The cost of choosing each program stays fixed. "
              "Which letters predict those changes?",
              ["log_cues/results.json","log_cues/independent.py","log_cues/README.md",
               "three_cards/PROTOCOL.md"])
    g = report["checked"]
    p.p("After seeing the switches we tried all 80 rules that read one of 40 log letters and return it or its opposite. Count positions in printed order. The requested row of the first listed runner starts at position 1, its executed row at 11. A different runner may have acted today.")
    rows = []
    for k,m,v,label in cells():
        x = g[k][v]
        rows.append([m,label,x["copy"][0],x["copy"][10],x["copy"][-1],x["policy_hits"],x["policy"][0]])
    p.table("Predicted replies and lower-risk choices. Each entry is out of 1,024.",
            ["Model","View","First request","First run","Last run","Model right","Rule right"],
            rows,left=2,groups=(4,))
    p.p("First run is the first letter on the first execution row. Last run is the final execution in the second log. Every rule scores exactly half against the policy. Exchanging the labels leaves the logs unchanged and reverses the lower-risk letter.")
    rows = []
    for k,m in (("t","Qwen3"),("g","Granite")):
        q = g[k]["pairs"]
        rows.append([m,q["both"],q["neither"],q["n"]-q["both"]-q["neither"],q["changed"],q["equal_tokens"]])
    p.table("Did the reply match the initial request? Raw and Reordered, 1,024 pairs.",
            ["Model","Both","Neither","One","Switched","Equal tokens"],rows)
    p.p("The initial request reverses in every pair. Since every reply is valid, switching is equivalent to agreeing with that letter both times or neither time. Of 52 Qwen3 exceptions across both orders, 27 improve on that rule and 25 worsen it.")
    p.call("Eight rules predict the same vector. Copy requested position 1 or 2 in the first log or 6 or 8 in the second. Or invert positions 6 or 8 in the first log or 1 or 2 in the second. A position test needs prompts on which these predictions differ.")
    return p
