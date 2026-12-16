"""Five pages linking the counterfactual order test to source and caller evidence."""
from .schema import Sheet, read, check
from ..article.bindings import profiles


def releases():
    pairs = read('paired_audit/results.json')
    sheet = Sheet('pair-orders','engineering','Would the same code serve both clients?',
                  'Two marginal success rates can conceal failure on every installation.',
                  ['paired_audit/README.md','paired_audit/results.json','paired_audit/audit.py'])
    sheet.p('In Python we hold the installation fixed. Cross two explicit orders with two displays. Of the four replies, compare each pair differing only in the order, then each pair differing only in the display. A client who changes a requirement may need a different program even when the same trace remains visible.')
    rows=[]
    for k,name in [('t','Qwen3'),('g','Granite')]:
        for arm in ('edit','one','pair'):
            d=pairs[k]['transfer'][arm]
            rows.append([name,arm.title(),d['order_reply'],d['display_reply'],d['paired_guarded'],d['four_guarded']])
    sheet.table('Python. Changed text and correct deliveries',
                ['Profile','Reply','Order /40','Display /40','Both /40','All four /20'],rows,left=2,groups=(3,))
    sheet.p('Both requires serving opposite orders at a fixed display. All four repeats that criterion at both displays. A selected mode is implemented perfectly by assumption. Edit must deliver working code. Qwen3 changed Edit text more often on a display change. On the twelve installations with equal reported prompt token counts, it changed once in 24 comparisons of each kind.')
    rows=[]
    for k,name in [('t','Qwen3'),('g','Granite')]:
        for arm in ('edit','one'):
            d=pairs[k]['js_transfer'][arm]
            lo,hi=d['both_from_package_margins']
            rows.append([name,arm.title(),d['preserve'],d['repair'],d['both'],f'{lo} to {hi}'])
    sheet.table('JavaScript. Both observed orders out of 28 installations',
                ['Profile','Reply','Preserved','Repaired','Both','Feasible both'],rows,left=2,groups=(2,))
    sheet.p('Within a package of four, P preserved and R repaired imply at least max(0, P + R − 4) successes on both and at most min(P, R). Add these limits over packages. Each editor achieved the lower endpoint. Here the displayed result also changes when the order changes.')
    sheet.call('These post hoc counts measure overlap on the same code. They do not identify why a model changed a reply.')
    yield sheet

    page=Sheet('release-bindings','engineering','One default in two releases',
               'The unit is a distribution with a changed Python declaration.',
               ['release_expansion/README.md','release_expansion/cases.json','source_patch/receipts.json',
                'human_extension/README.md'])
    page.table('From the candidate list to the model task',
               ['Frame','Inspected','Paired','Changes','Eligible'],
               [['Prior','96','79','94','13'],['Added','144','123','203','48'],['Total','240','202','297','61']])
    page.p('The pairs use the earliest and latest distinct available snapshots under fixed size and date rules. We compared a named parameter in a function or direct method at the same normalized path. After viewing source candidates, we excluded three fields from two packages before inference. Changes counts remaining parameters. See the inventory for all selection and ranking rules.')
    page.p('Take the first sixty eligible distributions alphabetically. One installation and displayed value per distribution give fifteen projects per combination of old and new. Four package names recur from earlier studies. The repositories supply 54 namespace labels. They can share contributors across namespaces or have unrelated maintainers within a namespace.')
    page.table('Checks before scoring any proposed value',['Check','Passed','Total'],
               [['Same parameter layout','37','60'],['Same masked function tree','7','60'],
                ['Omitted binding after changing the default','120','120'],
                ['Exact original bytes on preservation','120','120'],
                ['Rejected opposite target','240','240'],['Direct ticket routing','240','240']])
    page.p('The tool selects the named declaration and replaces just its target expression using a trusted scalar. It compares the two surrounding byte slices and the syntax trees with the target masked, then checks omitted and explicit arguments. A decorator or a caller can still change the result. One selected source is an integration fixture and another is internal.')
    page.call('Two separate human review forms cover all sixty tasks. Neither reader has supplied judgments. The client requests are constructed.')
    yield page

    panels=list(profiles())
    sens=read('binding_sensitivity/results.json')
    page=Sheet('release-pairs','engineering','From an order to a literal',
               'Each installation has two possible orders under two assignments of labels.',
               ['binding/protocol.md','binding/results.json','binding/recovery.md',
                'binding_sensitivity/results.json','binding/closure.json'])
    page.p('We allocated one chat per ticket. Reversing the explicit order changes the final letter alone. Exchanging the two labels also moves the two values in the prompt. One answer must preserve, the other must switch. The structured arm changes the instruction and supplies a two-string output grammar. Full model identifiers and digests appear in the manifests.')
    data=[]
    for wave,name,method,r,d,code in panels:
        c=r['counts']
        data.append([name,method,c['switch_from_A'],c['switch_from_B'],c['direct_unmatched'],
                     c['both_labels'],d['reject_length_all_four']])
    page.table('Success by starting letter and complete blocks',
               ['Profile','Reply','A /60','B /60','Invalid /240','All /60','Stop /60'],data,left=2)
    page.p('A and B count successful changes from each installed letter. Invalid includes every explicit reply matching neither option. All requires four correct orders. Stop rejects every length-limited generation before scoring the four. Reaching 75% on both margins need not yield even one complete success. One miss on each installation can split evenly across preserving and switching.')
    data=[]
    for wave,name,method,r,d,code in panels:
        if method=='Literal':
            alt=sens['subsets']['all']['profiles']['recovered_'+wave[-1]]['counts']
            data.append([name,r['counts']['both_labels'],alt['all_four'],alt['keep'],alt['change'],alt['reversal']])
    page.table('Bounded recovery of a proposed value',
               ['Profile','Strict /60','Read /60','Keep /120','Change /120','Reverse /60'],data)
    page.p('Read additionally accepts specified letters, fences, strings, assignments and named calls under a rule fixed from synthetic responses. We extract a typed value without the ticket. Other arguments can be wrong. Reverse requires both optimal implicit decisions under each labeling.')
    stop=read('binding/closure.json')
    partial=stop['release_c']
    check(stop['release']==dict(received=2670,planned=3600,unresolved=1,unstarted=929) and
          partial['bounds_min_max_total']['both_labels']==[3,36,60],'stopped panel')
    page.p('After a workload stop, we restricted paired comparisons to four complete series. In the Coder prefix, 27 installations yielded 37/54 keeps, 22/54 changes, 20/54 identical pairs, 3/27 complete successes and 0/27 reversals. The remaining 33 installations could raise those last counts to 36 and 33. Granite has no release estimate. No missing answer was scored.')
    page.call('The supplied literals and parameter location remove search. Scores describe what the proposed reply communicates.')
    yield page

    page=Sheet('release-utility','engineering','Coverage and evidence',
               'Expected accuracy can improve just because more replies are usable.',
               ['binding/diagnostics.json','binding/diagnostics.py','binding_sensitivity/results.md'])
    page.p('With equal prior odds, conditional on the observed producer, nine matching cards give that mode probability 0.9 and one gives it 0.1. The masked reply appears once per labeling and is scored under both rates. V counts usable Raw proposals out of 240. C counts those selecting the more likely behavior. M counts usable Masked proposals out of 120.')
    page.eq('Raw gain = [0.5 (V − 2M) + 0.4 (2C − V)] / 240')
    data=[]
    for wave,name,method,r,d,code in panels:
        data.append([name,method,d['raw_valid'],d['raw_optimal'],d['masked_valid'],
                     f"{d['coverage_tenths']/24:+.1f}",f"{d['alignment_tenths']/24:+.1f}"])
    page.table('Retrospective decomposition. Contributions in points',
               ['Profile','Reply','V','C','M','Coverage','Alignment'],data,left=2)
    page.p('Coverage gives each available proposal chance credit. Alignment adds credit for choosing the more likely mode and subtracts it for choosing the less likely one. Both use all assignments. A three-card majority is always sufficient because each visible deck has only one minority card. The first card alone gives 107/120 optimal choices before repeating the labelings.')
    data=[]
    for wave,name,method,r,d,code in panels:
        interval=sens['uncertainty'][code]['all_four']['namespace']
        lo,hi=interval['percentiles']
        data.append([name,method,*(sens['subsets'][part]['profiles'][code]['counts']['all_four']
                                    for part in ('no_overlap','same_layout','singletons')),f'{lo:.1f} to {hi:.1f}'])
    page.table('All four direct orders. Counts and full-frame sensitivity',
               ['Profile','Reply','New /56','Layout /37','Solo /51','Interval (%)'],data,left=2)
    page.p('New removes four package names. Layout keeps matching parameter lists. Solo keeps unique repository namespaces. Each filter starts from sixty projects. The intervals use 10,000 resamples of whole namespaces retaining package weights. They describe sensitivity to this mix. Shared maintainers and collection time remain uncontrolled.')
    page.call('The structured arm was added after synthetic development. Both release interfaces were locked before release responses.')
    yield page

    d=read('runtime_pairs/results.json')['counts']
    check(d['calls']==288 and d['traced']==234 and d['incomplete']==10,'caller coverage')
    page=Sheet('release-calls','engineering','Can a caller tell the difference?',
               'A source check succeeded in every direction. Calls exposed failures anyway.',
               ['runtime_pairs/plan.md','runtime_pairs/child.py','runtime_pairs/calls.json',
                'runtime_pairs/results.json','runtime_pairs/README.md'])
    page.p('We chose twelve packages for simple local calls while release collection was running. In four separate interpreters per package, run two inputs under omission and each explicit option. Compare the original modules and edited copies of both releases. Trace the actual typed argument at direct entry. Each input requires all twelve observations. Of 288 calls, 234 reached their targets directly.')
    page.table('Comparison on omitted arguments. Both directions per input',
               ['Released observations','Inputs','Directions','Matched other'],
               [['Different returns',d['different'],10,d['different_matches']],
                ['Equal returns',d['same'],16,d['same_matches']],
                ['Reference exception',d['exception'],2,d['exception_matches']],
                ['Incomplete trace',d['incomplete'],'—','—']])
    page.p('Five discriminating inputs came from Falcon, Marshmallow and msgpack. Both directions worked on Falcon and msgpack. Neither forward change on Marshmallow worked. The newer code consults schema metadata under a null argument. On the assigned model installations, all five discriminating inputs happen to start from the newer version.')
    page.p('In Click, copying the null prefix into the older version printed the word None before the program name. Peewee lost a nullable dependency. PyMySQL produced a null attribute on two inputs. On the fourteen complete inputs, all 56 comparisons with explicit arguments kept their original result. An exception match means only that the exception class agreed.')
    page.h('Missing calls')
    page.p('The modified older attrs package failed before a direct call. The older Bottle and selected PyYAML tree had import failures. The earlier tqdm encountered a permission error. Newer Werkzeug lacked a dependency. These are failures in our source-only setup. We kept all five packages in the accounting.')
    page.call('The probe executes a verified deterministic edit. A successful observation on a chosen input cannot certify compatibility for other clients.')
    yield page
