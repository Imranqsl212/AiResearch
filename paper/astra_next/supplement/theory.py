"""Worked examples and small certificates for the analytical benchmarks."""
from fractions import Fraction
from ..depth_lab.design import table as sharp_designs, describe as sharp_block
from .schema import Sheet, read


def theory():
    decision = read("decision/reference.json")
    p = Sheet("prior", "theory", "What did a truthful display tell us?",
              "If A is installed and the log is from A, it can still be best to replace A. Changing the cost of a regression can reverse that choice again.",
              ["decision/core.py", "decision/reference.json", "decision/verify.py", "priors/PROTOCOL.md"])
    p.h("Use the right prior")
    p.p("Let p be the chance the client needs A given the installation and all evidence before the display. Either target is run with probability q when it is requested. The two programs give different answers on this input. The mass of seeing A is pq + (1−p)(1−q). Divide the A joint mass by this total. A zero total makes conditioning undefined.")
    p.eq("Pr(A needed | A ran) = pq / [pq + (1−p)(1−q)]")
    p.p("With p = .2 and q = .6 this gives 3/11. Replacing A risks 3/11 at unit cost. Keeping it risks 8/11. If a regression costs three units, the replacement costs 9/11 in expectation. If .2 came before an independent noisy installation that matched either target with probability .8, installation of A first raises p to .5 and the display then raises it to .6.")
    rows = []
    for key, label in zip(("known", "unknown", "skeptical", "stale"),
                          ("Ten cards, one fresh draw", "Sample, Beta(1,1)", "Sample, Beta(5,5)", "First sample, 75% reset to chance")):
        row = decision["contrasts"][key+"_A"]
        rows.append([label, row["q"], row["posterior_a"], row["choose"]])
    p.table("Nine past matches in ten, A ran, p = .25, equal costs",
            ["Source", "Next q", "A needed", "Choose"], rows)
    p.p("For a stable Bernoulli process with a Beta(a,b) prior, multiply its density by the likelihood of m matches in n records. The posterior mean (a+m)/(a+b+n) is the next match probability. With an independent reset, mix the two predictive likelihoods before conditioning. The observed producer can itself carry information about the regime.")
    p.call("An incomplete deck calls for a separate assumption. If four of six visible cards match and four are missing, every total from four to eight is feasible. Equal priors then permit either action. The record supplies no weights on those five possibilities.")
    yield p

    p = Sheet("pricecue", "theory", "A price can give away the answer",
              "In one test a rule can solve 460 of 480 questions without knowing what ran. Even a change of just one digit can reward the wrong shortcut.",
              ["pivots/README.md", "pivots/LENGTH.md",
               "pivots/menu.json", "pivots/length_effect.json", "pivot_audit/README.md"])
    menu=read("pivots/menu.json")
    old=read("pivots/old.json")
    counts=read("pivots/length_effect.json")
    p.h("What can a reader ignore?")
    p.p("At a regression price of eight, keep. At two, switch. Reverse these actions for the missed-repair price. This alone solves all 160 price questions. More generally, group by installed letter, the letter and probability in the prior, both prices, source rule, concentration and retention. Take the majority target in each group.")
    p.p("Four of the 76 groups split five to five. A rule hitting the resulting ceiling gets 110 of 120 quartets entirely right. With the full list of unlabeled questions it can solve the rest. At a half prior, take the minority mode in the paired question with an unequal prior. Combined contract length identifies each project and helps pair the questions. Respondents see one question at a time.")
    p.table("Best correct counts on two schedules, separately for either profile",
            ["Available information","Earlier","Crossed"],
            [["Eight fields",old["ceiling"],counts["g"]["fields"]],
             ["Fields plus contract length",menu["priors"]["ceiling"],menu["pivot"]["ceiling"]],
             ["Total questions",menu["priors"]["rows"],menu["pivot"]["rows"]]])
    p.h("When should a different output matter?")
    p.p("Now cross the parameter, output and match history. On one arm always take a fixed mode C. On the other, follow the producer above five matches and oppose it below five. In each cube of eight, two of four edges on every axis require a reversal and two require stability. A reader of any two factors, even adaptively, can score at most six.")
    rows=[]
    for cue,label in (("none","None"),("plain","User tokens"),("byte","User bytes")):
        r=counts["g"]["bounds"][cue]["total"]
        rows.append([label,r["perfect_cubes"],r["read_0"],r["read_1"],r["read_2"]])
    p.table("Fitted correct decisions out of 960 and perfect cubes at two reads out of 120",
            ["Free cue","Perfect","No reads","One","Two"],rows)
    p.call("Total length can identify the producer. Both sizes stay fixed within cubes for two of ten projects. Each fitted reader can know the cube and the exact mapping. These are design calculations. No model scores enter this page.")
    yield p

    p = Sheet("attempt", "theory", "Is a change worth attempting?",
              "A selector can prefer the alternative while an editor facing the same evidence should keep the installation.",
              ["decision/README.md", "decision/reference.json", "decision/test_decision.py"])
    p.p("Let w be the probability the start works. A failure on a working start costs G and one on a faulty start costs M. An attempt costs k on every path. It delivers the alternative with probability d and the installed behavior with probability u, including rejections if they retain the start. The residual fails both. These rates condition on visible information. Assume no further dependence on the hidden request.")
    p.eq("Gain over KEEP = (1−w)H − wJ,   H = Md − k,   J = G(1−u) + k.")
    p.p("With nonnegative costs, edit for strictly positive gain, equivalently H > 0 and w < H/(H+J). If every failed edit restores the start and k is zero, the cutoff is M/(M+G) for positive total cost and d > 0. Reliability still affects the scale of the gain.")
    p.h("When silence leaves the immediate options open")
    p.p("A perfect reply is available with probability a independently of need. A reply allows a profitable edit only on a faulty start. Silence leaves the original decision. Before fees the value of the option to ask is a times the smaller of (1−w) max(0,H) and wJ. Subtract the price of asking to compare with the best immediate action.")
    data = []
    for key, label in zip(("menu", "strict", "fallback", "fallback_fee"),
                          ("Perfect switch", "Strict response grade", "Reject and retain", "Retain, edit fee .10")):
        row = decision["single_decision"]["plans"][key]
        data.append([label, *[f"{float(Fraction(row[k])):.3f}" for k in ("edit", "value", "ask")],
                     row["immediate"], row["optimal"]])
    p.table("Expected costs at w = .4, a = .8, question price .23 and KEEP cost .60",
            ["Attempt", "Edit", "Value", "Ask", "Immediate", "Best"], data)
    p.call("The last three rows deliver the alternative half the time, reject .3 and fail both .2. Unit losses apply. Strict grading assigns failure to rejection. In the last row the intervention fee applies only if the editor attempts a change.")
    yield p

    p = Sheet("timeout", "theory", "What if a timeout forces KEEP?",
              "Clarification can lose the chance to repair. In this experiment silence leaves the installation in place even if an immediate change would have been preferable.",
              ["clarify/README.md", "query_value/README.md", "query_value/rules.py", "query_audit/verify.py"])
    p.p("Write b = 1−w for the chance the start is faulty. Let p now denote the probability a switch order repairs a faulty start and d its probability of damaging a working start. The same file faces mutually exclusive requirements, so 0 ≤ p ≤ d ≤ 1. A perfect answer arrives independently with probability a and costs c even on timeout. Loss for a failure is one.")
    p.eq("Gain over KEEP     SWITCH   bp − (1−b)d      ASK   abp − c")
    p.p("With ap positive, a question strictly beats both direct actions for c/(ap) < b < (d−c)/(d+(1−a)p). The interval is nonempty exactly when c < apd/(p+d). Its upper endpoint shrinks because a missed reply prevents a switch. Ties in the selector protocol favor ASK and then KEEP.")
    p.table("Expected loss in points at b = .6, a = .8 and c = .2",
            ["Switch outcome", "KEEP", "SWITCH", "ASK", "Best"],
            [["Always succeeds", 60, 40, 32, "ASK"], ["One in four succeeds, rest fail both", 60, 85, 68, "KEEP"]])
    p.h("An unknown ticket type")
    p.p("An oracle that knows the file’s behavior, but not the request, can gain v = max(0, 2b−1, ab−c) if it implements the change and zero otherwise. Use probabilities x of switching, y of asking and 1−x−y of keeping. Put z = b(x+ay) and m = (1−b)x + cy.")
    p.eq("Worst regret = max(v − z + m, m).")
    p.call("The two terms apply when the file implements the alternative and when it fails both. A file retaining the original incurs regret cy, no larger than m. In the example, asking with probability 7/12 and keeping otherwise limits regret to 7/60. Any deterministic action risks at least 1/5.")
    yield p

    p = Sheet("regret", "theory", "One implementation, many decisions",
              "A single requested change is reused under different histories and deadlines. The same hidden file cannot simultaneously succeed for one prompt and fail for another.",
              ["query_value/README.md", "query_value/rules.py", "query_audit/README.md", "query_audit/verify.py"])
    p.p("Take the preceding v, z and m in each situation and their weighted averages V, Z and M for a shared ticket. The maximum regret over ticket types is max(V−Z+M, M). A lottery is drawn independently of the hidden file. If its outcome were revealed to the adversary, this bound would describe a different game.")
    p.h("Why an optimum can tie both regrets")
    p.p("When V is zero keep everywhere. When Z exceeds V, mix with always keeping until Z equals V. The larger regret M can only fall. For Z below V, mix toward a rule maximizing gain on a successful ticket in every situation. That endpoint has zero regret in the successful state, so it reaches or crosses equality. The larger regret in the successful state cannot increase along this segment.")
    p.eq("Minimize M subject to Z = V.")
    p.p("For each situation draw the lower boundary of the triangle with points (0,0), (ab,c) and (b,1−b). Skip zero widths. It goes through ASK if c < a(1−b). Multiply horizontal lengths by situation weights, sort by increasing slope and take length V, splitting the last segment if necessary. Later segments of each situation are no cheaper. Exchanging expensive length for unused cheaper length proves optimality.")
    p.h("A lower bound anyone can verify")
    p.p("Let t be the last slope taken, zero when V = 0. Maximizing z−m pointwise uses slopes at most one and supplies at least V, so t lies in [0,1]. Put probability t on a successful switch and the rest on a file failing both. Every strategy incurs expected regret at least")
    p.eq("tV + weighted mean of min(0, 1−b−tb, c−tab).")
    p.call("The constructed lottery takes every segment of negative adjusted cost and possibly part of one of zero cost. It attains this lower bound. Exact arithmetic and an independent enumeration check the five offers, their union and 100 additional games.")
    yield p

    data = read("identification/certificates.json")["schedules"]
    d=read("shortcuts/menus.json")
    p = Sheet("asking", "theory", "More agreement, higher loss",
              "A rule can pick the exact optimal action more often and still cost the client more. The fixed clarification questions give a concrete example.",
              ["ask_fields/README.md","ask_fields/printed.py","shortcuts/menus.json",
               "common_bits/README.md","clarify/README.md"])
    p.h("First decide when to ask")
    p.p("The Open panel withholds probabilities. The 200 questions per profile include five match rates per context. Number positions from one. On the selected layouts, compare the active requests and executions at 3, 8 and 9. Ask if the three agreement bits are mixed. Otherwise use a direct choice. This always gets the timing of ASK right.")
    p.p("Now hide the producer and any cue to its identity, including response order. At four, five and six matches, ASK is optimal. At one and nine matches, the two possible producers need opposite actions. Guessing earns half credit on these pairs at mean cost 50. Asking earns no optimal-action credit but costs only 30.")
    cases=d["clarification"]["per_profile"]["open"]
    p.table("Scripted Open choices, each policy applied to 200 questions",
            ["Information or rule","Optimal","Asked","Mean loss"],
            [[label,cases[key]["correct"],cases[key]["ask"],f'{float(Fraction(cases[key]["mean_loss"])):g}']
             for key,label in (("always","Always ask"),("fixed","Three bits, guess A"),
                               ("hand","Add order and runner"),("swap","Swap the two orders"),
                               ("batch","See the rest of the menu"))])
    p.p("Without a producer cue, achieving 160 correct requires guessing on all 80 extremes. No policy reaching this score can do better than 38 mean loss. The action shuffle varies with producer. A fitted shortcut uses this variation. The last rule needs peer questions that individual respondents never see.")
    p.h("The edit menus have their own shortcut")
    p.p("With the producer known, a single three-read tree on the Python layouts chooses the better mode in all 40 project and rate cells away from ties. Even a perfect implementation then satisfies only 30 of 40 requests in expectation. Refit while excluding each project and it misses five cells. Under uniformly permuted interior ranks, majority on three fixed positions beats this fitted tree.")
    p.call("Under the same reshuffle a match-only reader needs six positions to get every ASK decision right. A three-read reader gets at most 25/28 in expectation. These calculations concern the assignments alone.")
    yield p

    p = Sheet("positions", "theory", "How many entries would suffice?",
              "Use a binary word with one bit per execution. A bit records whether the requested and executed labels agree. A word has either four or six ones.",
              ["identification/README.md", "identification/decks.json", "identification/certificates.json", "proof_review/check.py"])
    p.p("One context fixes every part of the prompt outside a single executed column. With equal prior odds and losses, follow the producer at six and invert at four. A fixed rule reads k entries chosen before seeing the word. An adaptive rule chooses each next index using preceding answers. Both can know the schedule. Neither gets a row number or any other function of the variable field.")
    rows = []
    for key in ("path5", "path6", "pair12", "half30", "quad60", "full420"):
        s = data[key]
        rows.append([key, s["n"], *(f'{s["fixed"][k]["errors"]} / {s["adaptive"]["errors"][k]}' for k in range(3,9))])
    p.table("Minimum mistakes per complete context at each budget, fixed / adaptive",
            ["Schedule", "Rows", "3", "4", "5", "6", "7", "8"], rows, groups=(4,6))
    p.p("For fixed indices, group exact observed words. Within each cell predict the more frequent class, losing the smaller count. Try every subset. For adaptive queries, minimize the sum of the two child losses over all next indices, allowing an immediate leaf. This is exact by induction on the remaining depth. A second solver maximizes the sum of absolute class imbalances in the leaves.")
    p.h("A ceiling on every design")
    p.p("For each row, six entries support the correct policy action. A uniformly drawn triple has the right majority in 20 + 60 of 120 cases. Average over rows. Some fixed triple therefore gets at least two thirds correct under any weighting. The 60-row design attains this lower bound on the best three- and four-query accuracy.")
    p.call("An adaptive rule can score 60/60 with six queries. Even on all 420 words, nine entries distinguish the two classes. The parity of the number of agreeing pairs also distinguishes them, since 6 is even and 15 is odd. Perfect performance cannot identify online counting.")
    yield p

    p = Sheet("minimum", "theory", "Why the 60 rows are enough and necessary",
              "The minimum concerns a one-third error rate for the whole class of four-query rules. Six prompts already suffice to force one mistake by every fixed four-position rule.",
              ["identification/decks.py", "identification/README.md", "related/design.md", "proof_review/check.py"])
    p.p("On a 3 by 3 grid modulo three, make 12 straight lines into blocks of four by adding a tenth point. Add nine rectangles and the nine sets of four axial neighbors of each center. Two different blocks meet in at most two points. The 30 blocks therefore cover all 120 triples once. Use each block as the ones of a low row and the zeros of a high row.")
    p.h("Any adaptive tree")
    p.p("A path padded to four different queries fixes a four-set and a word. Let t be one if that set is a block, zero otherwise. Containment counts for sets of sizes zero to four are 30, 12, 4, 1 and t. Inclusion and exclusion give these counts per exact word.")
    p.table("Number of compatible rows at a leaf, indexed by observed ones",
            ["Observed ones", "0", "1", "2", "3", "4"],
            [["Low", "2+t", "3−t", "2+t", "1−t", "t"], ["High", "t", "1−t", "2+t", "3−t", "2+t"],
             ["Low less high", 2, 2, 0, "−2", "−2"]])
    p.p("Across the 16 answer paths absolute differences sum to 20. Best accuracy is (60+20)/2 = 40. Position choices conditional on the path cannot change the sum.")
    p.h("Any positive real weights with the same guarantee")
    p.p("Represent every row by its four minority positions. For total mass N, every triple majority must lose N/3 since that is their average. If d counts mass containing a subset, then d(ij)+d(ik)+d(jk)−2d(ijk) = N/3. Summing over third and second indices yields d(i) = 2N/5, d(ij) = 2N/15 and d(ijk) = N/30. At least 30 four-sets are necessary.")
    p.call("A fair tie among four averages their triple majorities. Each tied word must balance the two classes or a better tie rule exists. Summing ties forces the signed class mass vector into the kernel of the intersection-two matrix. Its inverse has entries (4, −5, 6, −8, −2)/540 by intersection size. Thus each supported set needs both orientations.")
    yield p

    p = Sheet("balanced", "theory", "What if the label histogram is fixed?",
              "Reading the number of executed A labels costs no individual queries in this alternative test. The count stays five on every row.",
              ["balanced_history/README.md", "balanced_history/schedules.json", "balanced_history/test_schedules.py", "proof_review/README.md"])
    p.p("In the 60-row test a free histogram changes the problem. For requests AAAAABBBBB, count executed A labels and inspect the third agreement. Follow on a one if the count is 1 modulo 4 and on a zero if it is 3 modulo 4. This scores 44/60. The extra feature reaches the entire executed column.")
    p.h("A second design")
    p.p("Require five of each letter in both requests and executions. Group positions by the requested letter. Each group has two agreements on a low row and three on a high row. A triple from one group fails only if it contains both minority positions. Three of ten triples do this, so some triple always scores at least 70%.")
    p.p("Number positions in each group from zero. Pair A index i with B index i+s modulo five and give partners the same agreement bit. Use every minority pair and both classes. For a fixed shift s, even an adaptive reader who knows the pairing sees at most four distinct bits after four queries. The unread bits are exchangeable. Of twenty rows, twelve leave a two-two tie. Every tied transcript has equally likely extensions.")
    p.table("Minimum errors across a complete block with fixed letter counts",
            ["Rows", "Shifts", "Adaptive four", "Mixed fixed five", "All five A"],
            [[20, "0", 6, 0, 0], [40, "0, 3", 12, 6, 0], [60, "0, 3, 4", 18, 12, 0]], left=2)
    p.p("A mixed set uses both groups. Its selected B indices can be the shifted complement of the selected A indices in at most one component. Else a nonempty proper subset would be invariant under a nonzero shift modulo five. Each other component costs at least six errors. Taking four A indices and one missing partner attains the minimum.")
    p.call("The 40 rows remove exact partner copies across the entire block while limiting any four-position rule to 28 correct. Reading all five positions requesting just one letter recovers the policy perfectly.")
    yield p

    from .width import width
    yield width()

    v = read("stopping/frontiers.json")
    p = Sheet("price", "theory", "Four reads per log or four on average?",
              "A policy can save its budget on easy histories. Allowing six queries on some paths changes the achievable score at the same mean cost.",
              ["stopping/README.md", "stopping/tables.md", "stopping/frontiers.json", "stopping/verify.py"])
    rows = []
    for key in ("quad60","cycle40","full420","balanced200"):
        row = v[key]
        pt = row["deterministic"][row["mean4"]]
        rows.append([key, row["rows"], row["hard4"]["hits"], pt["hits"], pt["reads"],
                     row["mean4_lottery"]["agreement"]])
    p.table("Maximum agreements under two caps, last column in expectation",
            ["Grid", "Rows", "Hard cap", "Mean cap", "Reads at mean cap", "Lottery"], rows)
    p.p("One query reveals an agreement bit exactly. A hard cap of four applies to every path. A mean cap weights histories uniformly. An additional lottery can select a policy at random independently of the input. On the 60 histories the deterministic mean-cap policy stops after two reads on 28 rows and gets 20 right. It decides after four reads on eight rows and six on 24, getting all 32 right.")
    p.h("An integer certificate")
    p.p("Write E for the total mistakes and R for total reads. Minimize 34E + 3R. In a set of n surviving rows with minority class size m, stopping costs 34m. Reading costs 3n plus optimal costs on the two branches. Minimize over positions with nonempty children and the stop option. The 5,871 mixed subsets of this design reduce to 14 types by size, minority count and available pairs of child types.")
    p.eq("At the root, 34E + 3R ≥ 968.    At R ≤ 240, hits ≤ 896/17.")
    p.p("An integer hit count cannot exceed 52. Mix the 232-read tree with weight 15/17 and a 300-read, 58-hit tree with weight 2/17 to attain the fractional bound. Perfect agreement requires 324/60 reads on average, versus 366/60 in the best fixed order with stopping.")
    p.call("On the 40-row balanced design, at a price of .021 per read the best single read buys .52−.021 = .499 success net of cost, below .50 for stopping. Reading to certainty buys .60−4.5 × .021 = .5055. This benchmark prices access to individual bits.")
    yield p

    p = Sheet("size", "theory", "How small can a decisive test be?",
              "At five reads, requiring equal numbers of equally weighted histories doubles the smallest test against adaptive rules.",
              ["first_two/README.md","identification/README.md","depth/README.md",
               "depth_check/README.md","seven/README.md"])
    p.p("The reader knows the possible histories and their weights. The only new information it can get is the answer at a position it chooses. It may use earlier answers to make the next choice. What distribution forces even the best reader to miss the largest possible fraction of decisions? How many distinct histories must carry positive mass?")
    designs = sharp_designs()
    p.table("Minimum number of histories forcing the stated error at a hard limit",
            ["Reads", "Error", "Any", "Equal", "Balanced", "Both"],
            [[r["depth"], str(1-Fraction(*r["ceiling"])), r["any"], r["equal"], r["balanced"], r["both"]]
             for r in designs],
            groups=(2,4,6))
    p.p("Equal gives every distinct history the same probability. Balanced puts equal total probability on four and six. Both constraints together also balance row counts. Each row solves its own design problem. At seven reads fewer histories are needed than at six because the largest achievable error itself falls.")
    p.h("Why these errors?")
    p.p("On any given history there are six positions that vote for the correct policy. Read a random subset of the stated size and choose the majority, tossing a fair coin at ties. At five reads, at least three of four misleading positions appear in 66 of 252 subsets. Every distribution therefore admits some rule missing at most 66/252. The full uniform distribution attains the bound. After any path of distinct reads, the numbers of possible completions depend only on the counts of ones and zeros.")
    p.call("All bounds concern binary access to the varying field. Use them to calibrate what a simple policy could score on a proposed test. They assign no reading depth to a neural model.")
    yield p

    p = Sheet("adaptive", "theory", "Five reads, two kinds of shortcut",
              "On one balanced test, choosing positions based on earlier answers prevents 14 mistakes even though every fixed set of five does equally well.",
              ["depth/design.py", "depth/README.md", "depth_check/check.py",
               "related_update/five.md", "demo/index.html"])
    p.table("Fewest mistakes in the indicated units of probability mass",
            ["Design", "Rows", "Mass", "Fixed 5", "Adaptive 5", "Adaptive 6"],
            [["Balanced",210,210,55,41,22], ["First bit fixed",210,210,55,55,35],
             ["Weighted mixture",308,420,110,110,70], ["All histories",420,420,110,110,110]])
    p.p("Try history 3 in the offline demonstration. Both rules start with 1, 1, 0. The first reads the next two entries, both ones. Six of the seven compatible rows have six matches. The second reads the last two entries, both zeros. Now six of seven have four matches. This time the adaptive rule is right. Across the whole test it gets 169 correct, the fixed rule 155.")
    p.h("Why doubling the number of histories can be necessary")
    p.p("Identify each history by the four positions that would vote against its correct label, and call that set B. All 210 possible sets must have equal mass for optimal resistance at depth five. Equality of the majority errors on all five-position subsets forces this by a full-rank linear system.")
    p.p("Let p(B) be the fraction of the mass of B assigned to four matches. After seeing two ones and two zeros, every last position must give the same error. Otherwise a fixed majority can be improved on that branch alone. The equations force p(B) to be a constant plus a sum of position weights. With class balance, at most 112 blocks can put all their mass on one label. This leaves at least 98 blocks needing both labels.")
    p.eq("112 + 2 × 98 = 308     ·     Equal weights require both labels everywhere.")
    p.call("At depth four, expanding a hardest 60-row test to a different hardest 120-row test can make five reads sufficient for perfection. On the larger construction the parity of five fixed positions gives the answer.")
    yield p

    p = Sheet("seven", "theory", "Seven positions chosen in advance",
              "Against a fixed choice of seven positions, the smallest equally weighted test forcing one mistake in six has 210 histories. Requiring every complement raises the minimum to 300.",
              ["seven/README.md", "seven/uniform.md", "seven/paired.md",
               "fixed_180/README.md", "fixed_verify/README.md"])
    p.table("Minimum mistakes with seven reads, unit weight per row",
            ["Construction", "Low", "High", "All", "Fixed", "Adaptive"],
            [["First position fixed",84,126,210,35,35], ["Odd parity on five positions",100,110,210,35,15],
             ["Complement pairs",150,150,300,50,16], ["All histories",210,210,420,70,70]])
    p.p("Fixing the first position at one leaves either three or five ones among nine. Read any seven of the nine. Seeing three ones leaves one completion of each type. The 35 ways to see this tie force 35 errors. A rule that reads the fixed position can only lose information. The example with odd parity instead lets an adaptive rule save 20 errors.")
    p.h("Why a smaller uniform test cannot do as well")
    p.p("Each history has four misleading positions. Call this set a block, colored by whether the history has four or six ones. The majority of seven positions errs exactly when all three unread positions miss the block. Averaged over 120 ways to omit three positions, this happens 20 times. Attaining this average as a minimum requires every triple to miss the same number of blocks.")
    p.eq("At 180 histories, each triple misses 30 blocks and lies in six.")
    p.p("Counting triples forces the size to be a multiple of 30. Local counting rules exclude sizes below 180. At 180, if no block has both colors, each triple has exactly one missing extension. After relabeling a fixed pair there are 24 possible missing families. None allows colors that make majority optimal in every answer cell.")
    p.p("With a two-color block, the blocks disjoint from it reduce to 41 graph pairs up to symmetry. The possible assignments to blocks meeting it in one or three positions reduce to 243 candidates. Each loses a required color when unsupported alternatives are deleted.")
    p.call("An independent program reproduced the 24 and 243 exclusions and the 210-row witness. It reused the earlier argument below 180. The minimum here assumes equal weights.")
    yield p

    p = Sheet("average", "theory", "If a reader can save time on easy rows",
              "With a budget of four reads on average, only uniform sampling of all 420 histories forces the maximum error against randomized policies.",
              ["mean_design/README.md","mean_design/verify.py","stopping/tables.md","related_update/README.md"])
    p.h("How to attain the bound")
    p.p("Count one error as one unit and price each read at 9/139. Let E and R be totals over 420 equally likely histories. At any prefix, stopping costs the smaller class count. Continuing incurs the price times the number of remaining histories, plus the two optimal child costs. Minimizing these quantities under uniform sampling gives the inequality below.")
    p.eq("139E + 9R ≥ 27,132     ·     At R = 1,680, E/420 ≥ 143/695")
    p.table("Two rules that tie at this price, with a lottery between them",
            ["Rule", "Total reads", "Errors", "Probability"],
            [["One read",420,168,"34/139"], ["Stop at a count boundary",2088,60,"105/139"]])
    p.p("In the second rule, stop if either bit occurs five times. Also stop on a two-to-zero or four-to-one lead. Take the majority. The lottery reaches the lower bound. Permuting positions and randomly complementing the input and output makes this performance attainable under every distribution.")
    p.h("How one branch rules out smaller tests")
    p.p("After the prefix 1010101 the possible endings are 000, 011, 101 and 110. Reading a one proves the high class immediately. A zero requires one further read. Only one high word pays that extra cost. The reader can choose which one.")
    p.p("If two high histories related by a single exchange have unequal probability, some permutation gives both this prefix and charges the heavier one. Switch the read to charge the lighter one. Use the savings to mix in a little perfect classification. That strictly improves the score.")
    p.call("Equal probabilities must therefore propagate through all high histories and likewise through all low histories. A separate argument using the tie after the first read forces the two classes to have equal mass at this budget.")
    yield p

    p = Sheet("eight", "theory", "A 24-row test for a single error",
              "How many logs can exclude every fixed eight-position rule if all answers agree with the count policy? Twenty-four suffice. With 23, at least one such rule predicts every label.",
              ["eight_min/README.md","eight_min/witness.py","eight_audit/README.md",
               "eight_audit/certificate.json","eight_audit/certificate.py"])
    p.h("A collision for every pair of omitted positions")
    p.p("Use ten bits with four or six ones. Record each low row by the four locations of its ones and each high row by the four locations of its zeros. Two opposite rows look identical outside two positions precisely when their four-sets are disjoint and leave those two positions uncovered. In the balanced witness 44 omissions give one such collision. Omitting 3 and 4 gives two. These indices start at zero.")
    p.h("Why one fewer cannot work")
    p.p("Pad a smaller candidate to 23 distinct rows. Some position occurs in at least ten of their four-sets, since the total incidence is 92. Set this pivot aside. At most 13 sets avoid it. The nine omitted pairs that include the pivot require nine edges between rows in this base. Each edge changes a different bit on the remaining nine positions. A cycle must change every bit an even number of times. The edges form a forest with at least ten vertices.")
    data = read("eight_audit/certificate.json")["independent"]
    rows = [[int(x) for x in s.split()] for s in data if s[0].isdigit()]
    p.table("Base descriptions in the independent enumeration",
            ["Vertices","Examined","After greedy bound","Final checks"],
            [[r[0],*[f"{z:,}" for z in r[1:]]] for r in rows])
    p.p("Every other omitted pair requires one base word and one extra word. Each possible extra word covers a set of these 36 pairs. Two implementations excluded every cover within the remaining budget. The second checks its last 17 descriptions again by conditioning on one pair. The shared reduction and the full enumeration are computer-assisted.")
    p.call("A fixed choice of eight positions can still score 23/24. Five adaptive reads can solve it perfectly. Forcing the maximum error of one sixth at eight reads takes all 420 rows.")
    yield p

    data = read("challenge/supports.json")
    p = Sheet("once", "theory", "What if the next read depends on the last?",
              "Eight adaptive reads can classify any 97 histories perfectly. A balanced set of 98 forces one error. Even there the best accuracy is nearly 99%.",
              ["adaptive_once/README.md","adaptive_once/eight.md","adaptive_verify/README.md",
               "adaptive_verify/verify.py","challenge/supports.json"])
    p.h("A shortfall of one")
    p.p("In any test forcing a mistake, each possible first read has a reply that still forces an error with seven reads. Choose such a reply per position. Together they form a center. In the surviving set for a chosen one, give each low row weight three and each high row two. Reverse these weights for a chosen zero.")
    p.p("Each of the ten sets needs weight at least 170. Two computational arguments use smaller sets recursively. A second verifier joins exact six-bit cases by agreement on shared rows. Only three critical sets of size 31 and 75 of size 32 survive for the specified seven-bit center. These constrain the eight-bit cases and then the nine-bit weights.")
    p.table("Weight available from 97 rows after sorting, need 1,700",
            ["Ones in center¹",0,1,2,3,4,5],
            [["Maximum",*data["largest_97"][:6]]],compact=True)
    p.p("¹ Complementing every bit exchanges the labels. At the best center the ten single flips contribute 22 each. The next 87 rows contribute 17 each. Adding rows to a harder small set cannot make classification easier. Thus the deficit excludes all smaller sets too.")
    p.table("Minimum errors per set, eight positions",
            ["Rows","Low","High","Fixed","Adaptive"],
            [[r["size"],r["low"],r["high"],r["fixed"][8],r["adaptive"][8]]
             for r in (data["fixed"],data["adaptive"],data["full"])],compact=True)
    p.call("Delete a row from a smallest test. Some reader now fits all remaining rows, so it fails only on the deleted row when restored. Choosing the deleted row uniformly gives a randomized reader with 97/98 success on every row of the adaptive construction. Even a 95% score cannot rule it out.")
    yield p

    blocks=read("depth_lab/compact.json")
    sets=read("depth_lab/fixed.json")
    p = Sheet("depths", "theory", "Four reads can beat seven",
              "Take 16 histories. Allow a reader to choose its next position after seeing earlier answers and four reads suffice. Every common set of seven positions fails.",
              ["depth_lab/fixed.md","depth_lab/fixed.json","depth_lab/compact.md",
               "fixed_short/certificate.json","fixed_short_audit/README.md"])
    p.h("An example to trace")
    p.p("Number positions from zero. Histories 1001110000 and 1001110110 agree through position 6. The first has four matches and the second six. At equal prior odds, one calls for opposing the producer and the other for following it. Every projection onto seven positions has at least one such conflict.")
    p.p("On this pair a successful tree looks at positions 1, 0, 2 and 8. Only the fourth answer differs. Other histories take different paths. Run python3 -B -S -m paper.astra_next.depth_lab explain-fixed 7 for every path.")
    rows=[]
    for i in range(1,9):
        f=sets["fixed-"+str(i)]
        rows.append([i,f["size"],sets["fixedbalanced-"+str(i)]["size"],
                     blocks["small-"+str(i)]["size"],blocks["even-"+str(i)]["size"],
                     f["adaptive"].index(0)])
    p.table("Fewest distinct rows forcing an error, plus reads needed to solve a fixed example",
            ["Read cap","Fixed","Balanced","Adaptive","Balanced","Solve fixed"],rows,compact=True)
    p.p("Each balanced column adds equal class sizes to the rule on its left. The last column allows adaptation on our smallest fixed examples. At seven reads, 102 of 120 projections force one mistake, 14 force two and four force three. The two shortest designs up to position permutations and global complementation share this distribution.")
    p.p("For every set of 49 histories some seven-read tree is perfect. One set of 50 defeats them all. The lower bound uses restrictions after three answers. Two counts exclude the 49-row case. The proof links and reproduction commands are in the short-test guide.")
    p.call("Every listed construction admits a different reader for each possible single error. A high score on a smallest test offers little protection against a reader that can vary its strategy.")
    yield p

    p = Sheet("small", "theory", "A short public test for five reads",
              "Nineteen histories force one mistake from any one deterministic tree reading at most five positions per history. A balanced test needs twenty. Both results assume all other fields are fixed.",
              ["depth_lab/compact.md","depth_lab/compact.json","adaptive_middle/README.md",
               "middle_audit/README.md","related_update/obstructions.md"])
    p.h("Why two triangles?")
    p.p("Split six positions into two triangles and give the vertices within each triangle distinct colors from the other four positions. A high center has ones at all six vertices. Removing the two ends of each edge gives six lows. Also include a high for each vertex by moving it to its color. For each edge, add to its low the two positions outside the triangles not used as the colors of its ends.")
    p.p("To separate the center from the lows, its path must touch every edge. This needs four vertex reads. Take an edge first touched by the last of those reads. Its low still needs two disjoint checks. One distinguishes the high at the vertex just read. The other distinguishes the high for the edge. Neither check uses one of those four reads.")
    five=sharp_block(5,equal=True)
    compact_five=dict(low=five["low_mass"],high=five["high_mass"],size=five["prompts"],
                      adaptive={5:five["mass"]-five["adaptive_ceiling_mass"]})
    p.table("Distinct histories and maximum agreement at five reads",
            ["Design","Four matches","Six matches","Total","Best tree"],
            [[name,r["low"],r["high"],r["size"],str(r["size"]-r["adaptive"][5])+"/"+str(r["size"])]
             for name,r in (("Smallest",blocks["small-5"]),("Balanced",blocks["even-5"]),
                            ("Largest error rate",compact_five),
                            ("All histories",read("challenge/supports.json")["full"]))],compact=True)
    p.p("The lower bound excludes 18 rows by restricting the answer to each possible first read. A finite check reduces the last case to 60 graphs and 21 choices per graph. A second audit uses a matching inequality on labeled graphs. The two routes use some of the same small restrictions. Parity then requires at least 20 for balance.")
    p.call("Any one row of the balanced test can be the only error. Selecting that row at random gives 95% agreement on each individual history. A perfect observed run does not exclude randomized readers. The next page changes how the test is sampled.")
    yield p

    p = Sheet("private", "theory", "A shorter test with a statistical guarantee",
              "Use all 420 possible histories, then draw just one at a time. At eight reads, 57 private draws suffice for a specified separation. This calculation uses no model observations.",
              ["challenge/README.md","challenge/proof.md","challenge/bounds.json","challenge_audit/README.md"])
    p.p("Keep one context and choose one depth in advance. Each fresh draw is uniform with replacement. Give the reader the producer for free. It may remember earlier draws and change trees, but may see only d current agreement bits. At eight reads, just the paths with four ones are ambiguous. Each of 70 such paths leaves one possible row of each type. The best conditional success rate is 350/420.")
    p.h("A rule allowing occasional errors")
    p.p("Reject the read limit with fewer than k errors among n calls. With exactly k errors, the first s must all be right. Stop when every completion gives the same decision. At eight reads four immediate errors are inconclusive and 53 initial successes suffice to reject.")
    tests = read("challenge/bounds.json")["by_even_depth"]
    p.table("Maximum false rejection and minimum power per test",
            ["Reads","Ceiling","n","k","s","Size","Power"],
            [[str(i-1)+"–"+str(i),d["p0"],d["n"],d["k"],d["s"],
              f'{float(Fraction(d["null"]["reject"])):.5f}',f'{float(Fraction(d["alternative"]["reject"])):.5f}']
             for i in (2,4,6,8) for d in (tests[str(i)],)],compact=True)
    p.p("The alternative requires at least 95% conditional agreement after each past. The rejection event increases with successes. Coupling each score to an independent uniform draw bounds the probability by the binomial calculation at each boundary. With no extra coins the listed horizons are minimal for ordered binary scores, size at most 2.5% and power at least 80%. At eight reads a rule using just the final count needs 59 trials.")
    p.call("Marginal rates cannot substitute for conditional rates. Make five errors at uniformly chosen positions in 57% of sequences and none in the rest. Each of the 57 positions is right with probability .95. Only 43% of sequences pass. The guarantee also fails if unread positions are available through a free tally.")
    yield p

    law = read("card_law/summary.json")
    p = Sheet("unseen-request", "theory", "What did the card do on its other input?",
              "A one-pass log does not identify a selection rule when a card can ignore the request. Equal display frequencies do not settle the question.",
              ["card_law/README.md", "card_law/summary.json", "card_check/evidence.json", "demo/index.html"])
    p.h("A different assumption")
    p.p("The study requires each card to follow or flip either request. Also allow cards that always execute one mode. Retain equal odds, unit losses, a distinguishing output and a fresh uniform draw. Require equal long-run frequencies for the two producers.")
    p.p("Write x and y for matches on requests A and B, and u and v for the respective mismatches. Testing every card on A would give k matches, with x ≤ k ≤ 10−u. Testing every card on B would give l matches, with y ≤ l ≤ 10−v. Every integer pair is possible because each card has only one missing entry. A appears with probability (10+k−l)/20. Exact balance forces k=l=t. For either producer, the posterior probability of wanting it is t/10.")
    p.eq("max(x,y) ≤ t ≤ 10 − max(u,v)")
    tab = []
    for label,key in (("Panel","panel"),("Python","transfer")):
        for m,d in sorted(law[key].items()):
            values = ", ".join(x.replace("-","–") for x in d["fair_bounds_tenths"])
            checks = "—" if m=="5" else ", ".join(d["sign_checks"]["0"])
            reverse = "40 ties" if m=="5" else f"{d['strict_reversals']}/{d['rows']}"
            tab.append([label,m,values,reverse,checks])
    p.table("Strict reversals among planned decisions per profile",
            ["Design","Matches","Possible ranges of t","Reversible","Checks"], tab,groups=(3,))

    p.p("For both the panel with code and the Python Edit assignments, count strict reversals of the preferred behavior. With one or nine matches a preference can weaken to a tie but cannot reverse.")
    p.p("A check forces the other request on the same card. The last column gives the minimum checks to certify the strict original choice, conditional on all confirming the original rule. To follow, check matches in the smaller matched group until the larger lower bound reaches six. To invert, use mismatches instead. Without exact balance either near-tie history requires five checks.")
    p.call("Pair observed A requests with B requests in order. On the other input give each card the opposite of its partner’s printed execution. Each pair now contributes one A and one B under either request, so every balanced request log in these designs admits a completely uninformative rule.")
    yield p

    design = read("card_law/design.json")
    joint = read("coupled_check/results.json")["shared"]
    p = Sheet("shared-deck", "theory", "How costly is trusting the stated rule?",
              "A policy can lower loss when the stated deck is correct yet lose more under a different mechanism fitting the very same log.",
              ["card_law/design.json", "card_law/blocks.py", "coupled_check/README.md", "coupled_check/results.json"])
    p.h("The question menu")
    p.p("In each of 50 blocks one deck governs all four combinations of two starts and two producers. We allow the constant cards on the previous page, with an exactly fair marginal. Each mistake costs 100 points. A question costs 20 even on timeout. With probability .8 a timely reply specifies the required mode. Otherwise the installation stays. Assume perfect delivery of a requested behavior.")
    p.p("At probability w that the installation is wanted, keeping costs 100(1−w), switching costs 100w and asking costs 20+20(1−w). Ask strictly between 1/3 and 3/4. Asking the runner merely to repeat the output costs 20 more than keeping.")

    names = {"ask":"Always ask", "switch_or_ask":"Switch at .1, otherwise ask",
             "nominal":"Also keep at .9"}
    p.table("Mean loss over 200 planned decisions per profile, points",
            ["Policy at stated w","Stated","Shared worst","Separate worst"],
            [[title,*[f"{float(Fraction(joint['policies'][k][z])):g}"
                       for z in ("nominal","joint_worst","separate_row_worst")]]
             for k,title in names.items()])
    p.p("The shared worst case allows one mechanism per project and match count. The last column lets it change between responses to the same log. Only the shared calculation represents a common deck. The table describes mathematical policies. It uses no service replies.")
    p.h("Why no mixture can improve the boundary")
    p.p("The uninformative completion is feasible in every block. At w=.5 each direct order loses 20 points more than asking. Relative to always asking, the largest savings under the stipulated law are 28 by switching at .1, then 12 by keeping at .9. There are 40 opportunities each. No other change improves the original expectation. The same uninformative completion attains the largest shared loss for all three policies. Mixing neighbors therefore fills the efficient boundary.")
    p.p("We can certify all four nominal decisions at once. With four matches, the unrestricted fair range 2–7 for t must narrow to 4–6. Two confirming matches and one confirming mismatch suffice. Any check can improve only one endpoint by at most one unit.")
    p.call(f"Across 50 blocks, {design['shared_probes']} successful targeted checks suffice for the actions. Recovering all probabilities takes {design['pin_probes']}. Treating the decisions separately takes {design['separate_probes']} checks. A contradictory check requires recomputing the feasible range.")
    yield p
