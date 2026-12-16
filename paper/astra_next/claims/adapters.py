"""JavaScript comparisons on two authored modules per dependency."""
from ..article.pilot import MODEL
from ..record import check
from .register import RUN


def adapters(r):
    design = "14 authored JavaScript adapters using seven released libraries"
    controller = "js_handoff/dispatch.json#/choices"
    singles = "js_handoff/dispatch.json#/single"
    dispatch = r.get(controller)
    positions = r.get(singles)
    check(dispatch==positions[1] and [d["optimal"] for d in positions]==[56]+[112]*8+[56],
          "JavaScript position control")
    r.add("js_read",f'The second column and the visible installed output identified the lower-risk '
          f'action on {dispatch["optimal"]} of {dispatch["calls"]} Raw prompts. A Boolean edit then '
          f'preserved {dispatch["preserved"]}/560 working and repaired {dispatch["repaired"]}/560 '
          'faulty tenths.',design,dispatch["calls"],"Raw situations",RUN+"js_handoff.dispatch",
          [controller,singles,"js_handoff/dispatch.json#/triples"],
          "Deterministic rule designed on these prompts. The regularity of the schedules makes it possible.",
          kind="construction")
    for k,model in MODEL.items():
        base = f"js_transfer/results_{k}.json#/interfaces/"
        sources = [base + mode + "/guarded/" + view for mode in ("one","edit")
                   for view in ("raw","posterior","confirmed")]
        def total(d):
            return d["kept_mass"]+d["repaired_mass"]
        oa,ob,oc,ea,eb,ec = [r.get(a) for a in sources]
        check(all(d["rows"]==112 for d in (oa,ob,ea,eb)) and
              oc["rows"]==ec["rows"]==56,"JavaScript denominators")
        r.add("js_transfer_"+k,
              f'{model} Edit expected success in tenths moved from {total(ea)} to {total(eb)} '
              f'of 1,120 with posterior probabilities. One moved from {total(oa)} to {total(ob)}. '
              f'On 56 explicit orders Edit satisfied {total(ec)//10} and One {total(oc)//10}.',
              design,112,"paired situations per uncertain view",RUN+"js_transfer.score --profile "+k,
              sources,"Guarded results. The 56 single orders do not identify both responses in a confirmation pair.")
        paths = [f"js_handoff/results.json#/profiles/{k}/{v}" for v in ("raw","posterior")]
        a,b = [r.get(s)["all"] for s in paths]
        for cell in (a,b):
            cap = cell["bound"]
            check(cap["text_cap"]==1008-8*cap["same"] and cap["pairs"]==56 and
                  sum(cell["tool"])-cap["text_cap"]==cap["gap"],"JavaScript response cap")
        r.add("js_reply_"+k,
              f'{model} gave identical Edit text in {a["bound"]["same"]} Raw and '
              f'{b["bound"]["same"]} Posterior pairs out of 56. With Posterior the mode choice '
              f'and the tool scored {sum(b["tool"])} tenths versus an Edit reply limit of '
              f'{b["bound"]["text_cap"]} out of 1,120. The Raw gap was {a["bound"]["gap"]:+d} tenths.',
              design,56,"paired contexts per view",RUN+"js_bound_check --sealed",paths,
              "Fixed sample. Only shared context and reply available to the decoder. The prediction was specified after Python and during adapter collection.")
        path = f"js_compat/secondary.json.gz#/data/summary/by_profile/{k}/overall"
        row = r.get(path)
        check(row["rows"]==280 and row["passed_8"]==row["passed_9"]+row["losses"],
              "additional example denominator")
        r.add("js_ninth_"+k,
              f'{model} submitted {row["files"]} parsed files on 280 Edit calls. '
              f'{row["passed_8"]} matched a reference mode on eight inputs. '
              f'The ninth input removed {row["losses"]} passes.',
              design,280,"Edit opportunities",RUN+"js_compat.score",[path],
              "One prespecified probe per task. The primary results still use the original eight examples.")
        details = f"js_transfer/results_{k}.json#/sensitivity"
        subsets = r.get(details)
        gains = {m:sum(x["project"]["posterior_minus_raw"][m]["success"]>0
                       for x in subsets.values()) for m in ("one","edit")}
        check(len(subsets)==7,"dependency count")
        r.add("js_package_"+k,
              f'For {model}, adding match counts and probabilities raised expected success in '
              f'{gains["one"]} of seven packages with One and {gains["edit"]} with Edit.',
              design,7,"packages",RUN+"js_transfer.score --profile "+k,[details],
              "Each package contributes two authored tasks. Both interfaces change evidence. Scores integrate over the two possible requests.")
    path = "js_import/results.json#/profiles/t"
    by = r.get(path)
    a = by["all"]
    keep,fix = [i-j for i,j in zip(a["restored"],a["fallback"],strict=True)]
    delta = {u:sum(x["restored"])-sum(x["fallback"]) for u,x in by["tasks"].items()}
    check(sum(delta.values())==keep+fix==-100 and delta["C23"]==-100 and
          sum(v!=0 for v in delta.values())==1 and (keep,fix)==(-170,70),"import changes")
    r.add("js_import",
          f'Restoring the installed import in {a["wrapped"]} incomplete Qwen3 submissions yielded '
          f'{a["equals_reference"]} reference modules. Compared with keeping the installation on those '
          f'same calls it produced {fix//10} more expected repairs and preserved {-keep//10} fewer working starts.',
          design,a["n"],"Qwen3 Edit opportunities",RUN+"js_import.study",
          [path+"/all",path+"/views",path+"/tasks/C23","js_import/results.json#/executions"],
          "Post hoc syntax rule. All 20 C23 restorations used a third array format. Five unique restored modules were evaluated.")
    for k,name in MODEL.items():
        path = "joint_pairs/counts.json#/javascript/"+k+"/posterior_1_9"
        row = r.get(path)
        q = "coupled_modes/results.json#/js_"+k+"/posterior_1/"
        a,b = r.get(q+"counts"),r.get(q+"tasks")
        lo,observed,hi = b["repeat"]
        check(row["one_same"]==observed==a["repeat"] and row["pairs"]==a["all"]==56 and
              row["one_good"]==a["one"] and b["both"]==[0,0,0],"reversal alignment")
        r.add("js_reversals_"+k,
              f'{name} chose both lower-risk modes on {row["one_good"]} of 56 Posterior pairs. '
              f'Of these, {observed} gave identical Edit replies. Task counts alone require '
              f'between {lo} and {hi} such repetitions.',
              design,56,"paired contexts",RUN+"coupled_modes.study",
              [path,q+"tasks",q+"counts"],
              "Post hoc pairing of four separate requests per context. No information passed from One to Edit. Bounds are for binary tables with these marginal counts.")
