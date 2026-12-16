"""Counterfactual delivery, source fingerprints and caller witnesses."""
from .register import RUN
from ..record import check
from ..article.bindings import profiles


def extension(r):
    stop='binding/closure.json#/release'
    partial='binding/closure.json#/release_c/bounds_min_max_total/both_labels'
    a=r.get(stop)
    low,high,n=r.get(partial)
    r.add('binding_stop',f"Collection stopped after {a['received']}/{a['planned']} release replies. "
          f"Coder can have between {low} and {high} complete successes out of {n}.",
          'Administrative stop with one unresolved start',a['planned'],'release assignments',
          RUN+'binding.closure',[stop,partial],
          'No extrapolation from the first 27 installations. Granite has no release estimate.')
    key='runtime_pairs/results.json#/counts'
    a=r.get(key)
    r.add('binding_caller',f"On {a['different']} inputs with distinct released returns, a default swap "
          f"reproduced the other return in {a['different_matches']}/{2*a['different']} directions. "
          f"On {a['same']} inputs with matching returns it broke agreement in "
          f"{2*a['same']-a['same_matches']}/{2*a['same']} directions.",
          'Twelve selected source packages and two calls each',24,'inputs',RUN+'runtime_pairs.score',
          [key,'runtime_pairs/results.json#/outcomes'],
          'Ten inputs missed a direct target call and one raised a reference exception. Two directions share one input.')
    for name,profile in (('t','Qwen3'),('g','Granite')):
        a='paired_audit/results.json#/'+name+'/transfer/'
        b='paired_audit/results.json#/'+name+'/js_transfer/edit'
        z=r.get(b)
        r.add('paired_caller_'+name,
              f"{profile} served both observed orders in {z['both']}/{z['starts']} JavaScript installations. "
              f"In Python it served both orders under both displays on "
              f"{r.get(a+'one')['four_guarded']}/20 with One and {r.get(a+'edit')['four_guarded']}/20 with Edit.",
              'Post hoc comparison of paired installations',z['starts'],'JavaScript installations',
              RUN+'paired_audit',[b,a+'one',a+'edit'],
              'Opposite JavaScript orders change the displayed output too. Python explicitly crosses both.')
    for wave,model,interface,x,d,code in profiles():
        c=x['counts']
        u=x['uncertainty']['accuracy_gain']
        r.add('binding_'+wave,
              f"{model} {interface} satisfied all four direct orders in {c['both_labels']}/60 installations. "
              f"Keep {c['keep']}/120 and change {c['change']}/120. Both implicit reversals succeeded in "
              f"{c['reversal']}/60. The average expected accuracy change was {u['estimate']:+.1f} points.",
              'One installed declaration per distribution, both labelings',60,'distributions',RUN+'binding.check',
              ['binding/results.json#/'+wave,'binding/diagnostics.json#/waves/'+wave,
               'binding_sensitivity/results.json#/subsets/all/profiles/'+code],
              'Typed default only. Two literals are supplied. Inference scores include malformed answers. '
              'The comparison changes the output grammar and instructions.',['bindings'])
