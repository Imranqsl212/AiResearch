"""Bridge both scorers and render the fixed four-profile comparison."""
import json
from ..record import ROOT, check

WAVES = [('release_t','Qwen3','Literal'),('pickrelease_t','Qwen3','Switch'),
         ('release_m','Ministral','Literal'),('pickrelease_m','Ministral','Switch')]


def profiles():
    primary = json.loads((ROOT/'binding/results.json').read_bytes())
    sens = json.loads((ROOT/'binding_sensitivity/results.json').read_bytes())
    diagnostics = json.loads((ROOT/'binding/diagnostics.json').read_bytes())
    check(len(primary)==10 and sum(x['usage']['responses'] for x in primary.values())==2640,
          'release and development coverage')
    for wave,model,interface in WAVES:
        x = primary[wave]
        n,c = x['projects'],x['counts']
        code = ('strict_' if interface=='Literal' else 'structured_')+wave[-1]
        y = sens['subsets']['all']['profiles'][code]
        check(x['explicit_gate']==y['passes_75'] and n==y['n']==60, 'gate or denominator')
        names = dict(both_labels='all_four',decoder_ceiling='ceiling',unmatched='invalid',
                     direct_unmatched='direct_invalid')
        for k in ('keep','change','both','both_labels','reversal','collision','unmatched',
                  'direct_unmatched','raw_preserve','masked_preserve','raw_repair','masked_repair',
                  'decoder_ceiling','optimal'):
            check(c[k]==y['counts'][names.get(k,k)], 'independent recount '+wave+' '+k)
        check(y['gain_pp']==x['uncertainty']['accuracy_gain']['estimate'],'gain drift')
        d = diagnostics['waves'][wave]
        check(d['lower_from_margins']<=c['both_labels']<=d['upper_from_margins'],'overlap range')
        yield wave,model,interface,x,d,code


def rows():
    lines = [['Profile','Reply','Keep','Change','All four','Identical','Reversal','Gain (pp)','95% interval']]
    for _,model,interface,x,_,_ in profiles():
        c = x['counts']
        u = x['uncertainty']['accuracy_gain']
        low,high = u['percentiles']
        lines.append([model,interface,*(str(c[k]) for k in
                     ('keep','change','both_labels','collision','reversal')),
                     f"{u['estimate']:+.1f}", f"[{low:+.1f}, {high:+.1f}]"])
    return lines
