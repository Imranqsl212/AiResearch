"""Locations, retained behavior, and deterministic changes on the correct module."""
from ..article.pilot import MODEL
from ..record import check
from .register import RUN


def location(r):
    for k, model in MODEL.items():
        path = f"module_scope/summary.json#/profiles/{k}/"
        x = r.get(path+"location/totals")
        check(x["multicandidate"] == 2*x["revisions"] == 20 and
              x["both"] <= x["stable"] <= x["revisions"], "location units")
        r.add("locate_"+k,
              f'{model} chose the right path on {x["hits"]}/20 multiple-file lists. '
              f'It found the path both ways on {x["both"]} of ten revisions and stayed on '
              f'the same path on {x["stable"]}.',
              "Ten revisions across eight projects",20,"displayed path lists",
              RUN+"module_scope.score",[path+"location/totals",path+"location/units"],
              "Descriptions repeat. Reversal renumbers the paths. The two singleton controls are separate.")
        y = path+"results/open/"
        d = [r.get(y+arm+"/guarded") for arm in ("confirmed","raw","masked","posterior")]
        f = d[0]
        check(sum(g["rows"] for g in d) == sum(g["retained"] for g in d) == 84 and
              f["working_mass"] == f["faulty_mass"] == 120 and f["rows"] == 24,
              "full-file guard")
        r.add("file_open_"+k,
              f'On an explicit order with the full correct module, {model} repaired '
              f'{f["repaired_mass"]//10}/12 and preserved {f["kept_mass"]//10}/12 after fallback. '
              'All 84 open-file trials delivered the installed behavior under the guard.',
              "Pydantic, TextBlob and python-slugify",24,"binding orders",RUN+"module_scope.score",
              [path+"results/open", path+"targeting", path+"transitions"],
              "The designation of the function was removed from the instruction. Prompt size, time and context also changed.")
    x = "open_control/routing.json#/routes/"
    d = r.get(x+"open")
    fit = d["filtered"]["repair"]
    direct = d["unique"]["repair"]
    gates = [x+k+"_"+route for k in ("g","t") for route in ("asc","desc")]
    routed = {r.get(link)["filtered"]["repair"] for link in gates}
    check(len(routed) == 1 and d["named"] == d["filtered"] and d["perfect"]["repair"] == 12,
          "explicit routes")
    r.add("literal_path",f'A literal-change service with a uniqueness requirement repaired {direct}/12 '
          f'with the right module open. One case-preservation check raised that to {fit}/12. '
          f'After either model located files in either order the latter repaired {routed.pop()}/12.',
          "Three short modules",12,"change orders",RUN+"open_control.pipeline",
          [x+"open", *gates, "open_control/case_results.json#/overlaps"],
          "Post hoc. The extra input was devised after observing TextBlob. Two Boolean changes in two directions each are reused.",
          kind="construction")
    path = "open_control/ranks.json#/totals/"
    a,b = [r.get(path+name)["1"] for name in ("paths","source")]
    check(b["both"] == b["certain"] == b["possible"] == 7, "tie rules")
    r.add("search_path",f'Lexical retrieval placed the implementation first on '
          f'{a["asc"]+a["desc"]}/20 path-only lists and {b["asc"]+b["desc"]}/20 '
          'when given the full source in the installed release.',
          "Ten multiple-file revisions",20,"presentations in two orders",RUN+"open_control.search",
          [path+"paths", path+"source", "open_control/ranks.json#/ranks"],
          "Post hoc. The second rule can read every listed source file. Order affects ties.",
          kind="construction")
