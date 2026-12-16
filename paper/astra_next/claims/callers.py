"""Preserve the unit changes between pairs, quartets and pooled decisions."""
from .register import RUN,check


def callers(r):
    for k,m in (("t","Qwen3"),("g","Granite")):
        main = f"crossed/results.json#/{k}/all/by_view/"
        lookup = f"caller_test/results.json#/{k}/views/"
        vote = f"layout_vote/results.json#/profiles/{k}/raw/"
        pair = r.get(main+"raw/name_conflict")
        opposite = r.get(main+"raw/conflict")
        same = r.get(main+"raw/name_agreement")
        cross = r.get(lookup+"raw/caller")
        g,h = pair["gain"],pair["loss"]
        check(pair["pairs"]==same["pairs"]==cross["pairs"]==256 and
              pair["net"]==cross["net"]==g-h and pair["unknown"]==cross["invalid"] and
              opposite["n"]==512 and (pair["unknown"] or opposite["matches"]==256+pair["net"]),
              "caller net")
        r.add("caller_net_"+k,
              f"With opposite records, {m} reversed correctly on {g} pairs and incorrectly on {h}. "
              f"The net is {g-h} per 256. With agreeing records it switched on "
              f"{same['gain']+same['loss']} pairs.",
              "Raw, four familiar tasks, equal prior odds. Each intervention changes one runner name.",
              256,"caller pairs per stratum",RUN+"crossed.score",
              [main+"raw/name_conflict",main+"raw/name_agreement",main+"raw/conflict",lookup+"raw/caller"],
              f"Exploratory. Invalid pairs contribute zero to the net ({pair['unknown']} pairs). "
              "Two histories per runner. A correct change need not come from reading the full record.")
        q = lookup+"raw/conflict/2/observed"
        u = r.get(q)
        v = r.get(lookup+"probability/conflict/2/observed")
        step = f"caller_test/results.json#/{k}/paired/probability"
        d = r.get(step)
        check(u["groups"]==v["groups"]==128 and u["correct"]+u["opposite"]<=128 and
              v["correct"]-u["correct"]==d["gain"]-d["loss"]==d["net"] and
              u["target"]==opposite["matches"],"quartet count")
        r.add("caller_quartets_"+k,
              f"{m} solved {u['correct']} Raw conflict quartets and reversed all four decisions "
              f"incorrectly on {u['opposite']}. Stating the probabilities gained {d['gain']} "
              f"complete quartets and lost {d['loss']}.",
              "Both callers under both assignments of the better record in matched layouts",
              128,"quartets per view",RUN+"caller_test.reconcile --sealed",
              [q,lookup+"probability/conflict/2/observed",step,lookup+"raw/common_shift"],
              "Secondary test set during collection. A successful quartet refutes a deterministic "
              "fixed shift on this layout. It does not identify an internal rule.")
        a,b = r.get(vote+"conflict"),r.get(vote+"twins")
        x = a["curve"][0]
        check(a["n"]==2*b["pairs"]==64 and x["subsets"]==8 and
              a["right"]==2*b["both_right"]+b["split"] and
              b["collisions"][0]==b["split"]>=b["collisions"][1]>=b["collisions"][2],"vote")
        r.add("layout_vote_"+k,
              f"{m} made {x['sum']/8:g} lower-risk choices in expectation with one uniform "
              f"presentation and {a['right']} with eight votes. Of {a['unanimous']} unanimous "
              f"decisions, {a['wrong_unanimous']} were wrong.",
              "Raw conflict, eight label and order presentations per decision",64,
              "decisions using 512 responses",RUN+"layout_vote.compare --sealed",
              [vote+"conflict",vote+"twins",main+"raw/conflict"],
              "Vote on physical programs. Ties keep the installation, as does an invalid single "
              "reply. Exploratory, with eight times as many prompts for a full vote.")
        r.add("layout_limit_"+k,
              f"On {b['collisions'][2]} {m} pairs the entire ordered answer vector is identical "
              f"across callers. On {b['collisions'][0]} pairs the final voted program is identical.",
              "Raw conflict, change only the source name within each pair of eight presentations",
              32,"paired decisions",RUN+"layout_vote.compare --sealed",[vote+"twins"],
              "A decoder sees the message and everything fixed within a pair. Each identical pair "
              "costs at least one of 64 available lower-risk decisions. The bound allows fitting in "
              "hindsight and does not apply to a reader given the caller name.",kind="bound")
        root = "log_cues/results.json#/"
        path = root+"checked/"+k+"/"
        one,two,paired = (r.get(path+v) for v in ("raw","reordered","pairs"))
        ranking = root+"details/"+k+"/rank/pooled"
        pool = r.get(ranking)
        n = one["n"]+two["n"]
        hit = one["copy"][0]+two["copy"][0]
        check(paired["equal_first"]==0 and paired["equal_tokens"]==paired["n"]==1024 and
              n==2*paired["n"] and one["valid"]+two["valid"]==n and
              paired["both"]+paired["neither"]==paired["changed"] and
              all(set(o["policy"])=={512} for o in (one,two)),"cue population")
        r.add("permuted_cards_"+k,
              f"{m} changed the selected program in {paired['changed']} pairs. On "
              f"{paired['both']} pairs both letters matched the initial request and on "
              f"{paired['neither']} both opposed it.",
              "One fixed reordering per prompt. The two logs preserve all ten cards each.",
              1024,"pairs matching reported input length",RUN+"log_cues.study",
              [path+"pairs",path+"raw",path+"reordered"],
              "Descriptive. The initial request changed in every pair. The two counts add to "
              "the number of program changes, so they are dependent.")
        aliases = r.get(path+"aliases")
        check(len(aliases)==8 and set(aliases)=={1,2,-6,-8,-21,-22,26,28} and
              (k!="t" or pool["hits"]==hit and set(pool["best_rules"])==set(aliases)),
              "single-letter candidates")
        r.add("first_request_"+k,
              f"The first requested letter predicted {hit} {m} replies and {n//2} lower-risk choices. "
              f"The best of 80 signed positions predicted {pool['hits']} replies.",
              "Four tasks in Raw and Reordered",n,"choices",RUN+"log_cues.study",
              [path+"raw",path+"reordered",path+"aliases",ranking],
              "Post hoc. Eight signed positions give identical predictions to the first. "
              "The placement of cards, their letters and their surroundings change together.")
