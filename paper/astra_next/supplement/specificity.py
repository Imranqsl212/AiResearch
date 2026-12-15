"""Real third implementations and a counterfactual control for position only."""
from .schema import Sheet,read
from ..order_audit.audit import evaluate,pooled,load_plan


def specificity():
    a = read("usage_evidence/releases.json")
    b = read("usage_evidence/matrix.json")
    p = Sheet("extra-version","engineering","Which version printed the example?",
              "For the actual Pydantic input, three released functions agree on the display. One has a different digit rule from the other two.",
              ["usage_evidence/README.md","usage_evidence/main.md","usage_evidence/migration.md",
               "usage_evidence/matrix.json","alias_check/README.md"])
    versions = list(b["summary"]["counts"])
    p.table("Returned string by released function",
            ["Argument",*versions], [[x,*a["answers"][x]] for x in
                                     ("XMLParser","SomethingV2","V2-a")])
    p.p("A user asked to restore something_v2 after upgrading to 2.8.0. That version combines the earlier separator before a digit with the later split at the end of an acronym. The next patch release retained the acronym change and removed the extra separator.")
    p.table("Passed direct parameter cases from each version of the test file",
            ["File","Cases",*versions],[[v,len(b["raw"]["suites"][v]),*row]
                     for v,row in b["summary"]["counts"].items()])
    p.p(f"Across all eight tags and {a['domain']:,} inputs per tag, four sets of outputs appeared. We also installed the four distinct implementations in both study revisions. The 2.8.0 function passed every selected project test but agreed with only 23 and 26 of 37 client calls for the two targets.")
    p.h("When two alternatives are too few")
    p.p("On ASCII letters, digits and underscores only three behaviors remain. To separate them in one call, test two capitals followed by a lowercase letter and a capital followed by a digit. The patterns cannot overlap. AAaA1 is shortest. Only 2.6.4 and 2.8.1 coincide. Hyphens separate that pair if allowed. V2- then distinguishes all four.")

    p.call("With uniform requests over K behaviors, honor rate q and a uniform alternative on error, observing a return favors any compatible request over any incompatible one exactly when q exceeds 1/K. At q = 0.4 the choice reverses between two and three behaviors. These priors are hypothetical.")
    yield p

    p = Sheet("slot-order","engineering","Could presentation order mimic a gain?",
              "Imagine a service whose output changes just once per block of 18 file requests. It can meet both point targets on the actual assignment orders.",
              ["order_audit/README.md","order_audit/certificate.tsv","order_audit/lottery.json",
               "registration/ORDER.md","order_check/verify_slots.py"])
    rows = []
    for k,name,slot,action in [("t","Qwen3",13,"D"),("g","Granite",17,"D"),
                               ("t","Qwen3",15,"N"),("g","Granite",15,"N")]:
        x,y,u,v,m,n = evaluate(pooled(load_plan(k)),"S"*slot+action*(18-slot))
        rows.append([name,slot,action,*[f"{r/10:.1f}" for r in (m,n,u,v)],
                     *[f"{r/10:+.1f}".replace("-","−") for r in (x,y)]])
    p.p("The rule delivers the installation through the listed slot, then the alternative D or neither behavior N. Slots restart in every Edit context. A rule that never changes inside a context has exactly zero gain in both endpoints, even if it differs across contexts.")
    p.table("Point changes on 40 blocks per order. P and R are preservation and repair in percent.",
            ["Order","Last S","Then","Mask P","Mask R","Raw P","Raw R","P gain","R gain"],rows,groups=[3])
    p.p("These rules were found after inspecting the assignments. The slot number never appears in the message. A service without order information cannot directly apply this rule. The two bottom rows show why absolute repair also matters.")

    p.h("Choosing a rule before shuffling")
    prob = read("order_audit/lottery.json")
    best = prob["k"][str(prob["best"]["standard"])]["p_standard"]
    p.p(f"Fix k slots for S and deliver D elsewhere. Under independent uniform permutations in each block, the chance of meeting both targets peaks at {best:.4%} with k = 7. Convolve the possible pairs of changes over all 40 blocks, weighting each assignment to six scored slots by the number of compatible assignments to the other twelve. This distribution describes a comparator under reshuffling.")
    p.h("A remedy with six primary positions")
    p.p("In a future schedule put the five Raw histories and one Masked control in their own block. Across n such blocks the smallest possible maximum absolute change on either endpoint by a slot rule is r(6−r)/(5n), where r is n modulo six. Choose distinct rotations of a cycle with working weights Masked, 1, 4, 5, 6, 9, using a new cycle when a group of six is full.")
    p.call("Each complete cycle cancels the gain in every position. A randomized version can do so for several groupings at once. Blocking cannot protect against arbitrary effects of project and time together.")
    yield p

    from fractions import Fraction as F
    from ..usage_evidence.value import analytic, tickets
    from ..record import check
    p = Sheet("same-producer","engineering","When would another example help?",
              "A diagnostic call can identify the executing release without improving the deployment decision. Asking the client can still be valuable.",
              ["usage_evidence/VALUE.md","demo/versions.html","usage_evidence/value.py",
               "demo/check_versions.cjs"])
    p.h("The second run keeps the same process")
    p.p("Let K releases be equally likely requests. The runner honors a request with probability q. Otherwise it draws uniformly among the other K−1 versions. Let b = (1−q)/(K−1). Each running version is equally likely. After the first observation, let c of them remain possible. A new input splits these c into L nonempty return classes. Deploy any one of the K versions.")
    p.p("A class of size s occurs with probability s/c. Given that class, a request has probability b+(q−b)/s inside it and b outside it. If q is at least b, choose any member of the class. The expected chance of a correct deployment after the second call is then")
    p.eq("A(L) = b + (q − b)L/c.    Deploying immediately gives A(1).")
    p.p("If q is smaller, choose outside the class and achieve b. The only exception is c = K and L = 1. Then every release has probability 1/K.")
    p.h("A wrong deployment costs 100 points")
    p.p("Take XMLParser returning xml_parser. Use the first K entries from 2.5.3, 2.6.4, 2.8.0 and 2.8.1. The second call costs two points. Asking the client costs 63 and always resolves the requirement. Each entry below includes the cost of any remaining mistakes.")
    rows = []
    for k,x,pct in [(2,"V2-a",40),(3,"V2-a",40),(4,"SomethingV2",40),(4,"V2-a",40),(3,"V2-a",20)]:
        ids = [i for i,y in enumerate(a["answers"]["XMLParser"][:k]) if y=="xml_parser"]
        runs = a["answers"][x]
        n = len({runs[i] for i in ids})
        direct,again = [analytic(k,len(ids),l,F(pct,100)) for l in (1,n)]
        check(direct==tickets(k,ids,pct,[0]*k) and again==tickets(k,ids,pct,runs),"release choices")
        losses = (100*(1-direct),2+100*(1-again),63)
        best = ("Deploy","Run","Ask")[losses.index(min(losses))]
        rows.append([k,str(pct)+"%",x,len(ids),n,*[f"{float(v):.2f}" for v in losses],best])
    p.table("Expected loss for each action under five hypothetical settings",
            ["K","q","Input","c","L","Deploy","Run","Ask","Least"],rows,left=3,groups=[5])
    p.call("In the last row the first result already rules out one running version. Choosing that version achieves 40% accuracy. A second example tells us exactly what ran. The best accuracy is still 40%.")
    yield p
