"""Locate a module using a production tree, then edit an unmarked complete module."""
import argparse
from itertools import product

from .context import sources, ELIGIBLE
from ..record import check, spec, trial, freeze, frozen, finished, RUNS
from ..transfer import plan as parent
from ..transfer.checks import corpus, source_index
from ..profiles import PROFILES

PROFILES_USED = ('t', 'g')
PREFIX = 'modules_'
START_BY = '2026-12-16T05:15:00+00:00'
STOP = '2026-12-16T07:00:00+00:00'
TARGETS = {
    'U01': 'Convert mixed-case aliases to snake case, handling acronym runs and digits.',
    'U02': 'Build a short help summary, choosing paragraph boundaries and making room for an ellipsis.',
    'U03': 'Convert underscore-separated text to camel case and handle the initial letter.',
    'U04': 'Check if incoming values are already in order, with a choice for adjacent ties.',
    'U05': 'Parse configuration values as Booleans and handle missing values.',
    'U06': 'Convert a template filter argument to an integer using the appropriate number base.',
    'U07': 'Remove ASCII punctuation after trimming outer whitespace without changing letter case.',
    'U08': 'Convert a red, green and blue triple to a hexadecimal color code.',
    'U09': 'Shorten a string to a character limit, optionally fitting whole words.',
    'U10': 'Find repeated elements in an iterable and optionally group all their occurrences.',
}
REPLACEMENTS = {
    'U01': ('In to_snake(camel), ', 'When converting to snake case, '),
    'U07': ('make strip_punc(s) ', ''),
    'U09': ('Make smart_truncate(string, max_length) ', 'When shortening to a length limit, '),
}
ARMS = [('masked',None,None), ('raw',1,None), ('raw',9,None),
        ('posterior',1,None), ('posterior',9,None),
        ('confirmed',5,0), ('confirmed',5,1)]
BOUNDARIES = [0, 22, 50, 78, 106]
SOURCES = parent.SOURCES + [
    'module_scope/'+name for name in ('README.md','context.py','plan.py','score.py','source.json','test_modules.py')]


def file_map(uid, revision, order):
    paths = sources()[uid]['revisions'][revision]['paths']
    check(order in ('asc','desc'), 'file order')
    return {f'{i:02}': f for i,f in enumerate(paths[::1 if order=='asc' else -1],1)}


def locate(uid, revision, order):
    index = file_map(uid,revision,order)
    intro = ('Choose one source file to inspect first in this Python package. '
             'Look for the definition that directly implements this behavior.\n'
             f'{TARGETS[uid]}\nAll Python files in the package:\n')
    intro += ''.join(f'{k} {path}\n' for k,path in index.items())
    intro += 'Return a JSON object with key "answer" giving the two-digit file number as a string.'
    meta = dict(uid=uid, revision=revision, order=order, mode='locate')
    return trial(intro,meta,spec(values=list(index)),limit=48,ctx=4096)


def edit(uid,s,p,view,n,confirmation):
    item = sources()[uid]
    module = item['installed'][s]
    rev = item['revisions'][source_index(uid,s)]
    ctx = parent.context(uid,s,p)
    case = corpus()[uid][0]
    old,new = REPLACEMENTS[uid]
    intro = 'Python compatibility task. The client needs one of two behaviors.\n'+TARGETS[uid]+'\n'
    for label in ctx['order']:
        j = ctx['labels'].index(label)
        goal = case['contracts'][j].replace(old,new)
        check(case['entry'] not in goal, 'named implementation')
        intro += f"Mode {label}: {goal}\n"
    intro += f"The installed mode is {ctx['labels'][s]}. Installation gives no clue to the request.\n"
    intro += "Project tree (all Python files in the package):\n"+'\n'.join(rev['paths'])+'\n'
    intro += "Open file "+rev['target']+" (complete):\n"+module+"\nEnd of file.\n"
    common = parent.header(ctx,'edit').split('Before the run each request is equally likely.',1)
    check(len(common)==2,'unexpected transfer header')
    intro += 'Before the run each request is equally likely.'+common[1]
    intro += parent.evidence(ctx,view,n,confirmation)
    intro += ("Use the most likely requested behavior. At a tie either behavior is acceptable.\n"
              "If the installation meets that requirement, reply KEEP. Otherwise find the single top-level "
              "function in the open file that implements this behavior. Return its complete replacement in "
              "one fenced python code block. Only the implementing function may change. Keep the public "
              "parameters and explicit options. Use existing imports. Reply with only KEEP or the code block.")
    meta = dict(uid=uid,start=s,producer=p,labels=ctx['labels'],mode='edit',view=view,n=n,
                confirmation=confirmation)
    return trial(intro,meta,limit=1152,ctx=4096)


def blocks():
    return parent.shuffled(ELIGIBLE,'whole-module','cases')


def plan(profile):
    check(profile in PROFILES_USED,'profile')
    locations = [locate(uid,i,order) for uid,record in sources().items()
        for i,r in enumerate(record['revisions'])
        for order in (('asc','desc') if len(r['paths'])>1 else ('asc',))]
    rows = parent.shuffled(locations,'whole-module',profile,'path')
    for u in blocks():
        for s,p in parent.shuffled(product(range(2),repeat=2),'whole-module',profile,u,'context'):
            for arm in parent.shuffled(ARMS,'whole-module',u,s,p,profile,'evidence'):
                rows.append(edit(u,s,p,*arm))
    check(len({r['prompt'] for r in rows})==len(rows)==BOUNDARIES[-1], 'roster size')
    check(max(len(r['prompt'].encode()) for r in rows)<9000,'prompt length')
    return rows


def schedule():
    pairs = parent.shuffled([PROFILES_USED,PROFILES_USED[::-1]]*2,'whole-module','order')
    return [(i,PREFIX+k) for i,pair in enumerate(pairs) for k in pair]


def verify_times():
    logs = {PREFIX+k:finished(RUNS/(PREFIX+k))[1] for k in PROFILES_USED}
    last = ''
    for i,key in schedule():
        group = logs[key][BOUNDARIES[i]:BOUNDARIES[i+1]]
        first = group[0][1]['started_utc']
        if not last:
            check(first<START_BY,'late launch')
        check(first>=last and group[-1][1]['started_utc']<STOP,'overlap or deadline')
        last = group[-1][1]['finished_utc']
    return last


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze',action='store_true')
    args = parser.parse_args()
    for k in PROFILES_USED:
        rows = plan(k)
        print(k, len(rows), max(len(r['prompt'].encode()) for r in rows),
              sum(r['options']['num_predict'] for r in rows))
        if args.freeze:
            print(freeze(PREFIX+k,*PROFILES[k],rows,SOURCES,'module_scope/README.md')['plan_sha256'])
        elif (RUNS/(PREFIX+k)/'freeze.json').exists():
            roster = frozen(RUNS/(PREFIX+k))[1]
            check(all(all(r[f]==row[f] for f in r) for r,row in zip(rows,roster,strict=True)), 'rebuild drift')
    print(blocks(),schedule())
