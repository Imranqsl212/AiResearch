"""Synthetic path choices, full-file controls and fallback checks. No received answers."""
import ast
from copy import deepcopy
import json
from unittest import TestCase

from .plan import plan, file_map, ELIGIBLE, sources, corpus, source_index, schedule, BOUNDARIES
from .score import locate, destination, summarize, path_summary
from .context import validate
from ..record import build, wire
from ..transfer.checks import excerpt


def synthetic(profile='t', status=True):
    paths,edits = [],[]
    for row in build('test_'+profile, 'fixture', plan(profile)):
        m = row['meta']
        if m['mode']=='locate':
            u,i = m['uid'],m['revision']
            answer = sources()[u]['revisions'][i]['target']
            index = file_map(u,i,m['order'])
            key, = [k for k,f in index.items() if f==answer]
            if status is False and len(index)>1:
                key = next(k for k in index if k!=key)
            paths.append(locate(row,{'response':json.dumps({'answer':key}),'finish':'stop'}))
        else:
            y = m['confirmation']
            if y is None:
                y = m['start'] if m['n'] is None else m['producer'] if m['n']==9 else 1-m['producer']
            kind = 'keep' if y==m['start'] else 'change'
            edits.append(dict(m,joint=y,valid=True,kind=kind,destination='keep' if kind=='keep' else 'target'))
    return paths,edits


class ModuleTests(TestCase):
    def test_directory_and_whole_file(self):
        for row in plan('t'):
            m = row['meta']
            u = m['uid']
            s = m.get('start')
            i = m['revision'] if s is None else source_index(u,s)
            rev = sources()[u]['revisions'][i]
            body = row['prompt']
            self.assertTrue(all(path+'\n' in body for path in rev['paths']))
            if s is not None:
                source = sources()[u]['installed'][s]
                self.assertEqual(body.count(source),1)
                body = body.replace(source,'')
                self.assertNotIn(sources()[u]['installed'][1-s],body)
            self.assertNotIn(corpus()[u][0]['entry'],body)
            self.assertNotIn('meta',wire(row,'fixture'))
            self.assertNotIn('trial_id',wire(row,'fixture'))

    def test_sources(self):
        data = deepcopy(sources())
        data['U01']['installed'][0] += '\n'
        with self.assertRaises(ValueError):
            validate(data)
        for u in ELIGIBLE:
            for s in range(2):
                for case in corpus()[u][0]['files']:
                    self.assertEqual(excerpt(u,s,case),case)

    def test_rotation(self):
        for k in ('t','g'):
            rows = plan(k)
            self.assertEqual(len(rows),106)
            self.assertEqual(sum(z['options']['num_predict'] for z in rows),97824)
            self.assertEqual([i for i,name in schedule() if name.endswith(k)],[0,1,2,3])
            self.assertEqual(sum(name.endswith(k) for _,name in schedule()[::2]),2)
            self.assertEqual([len({r['meta']['uid'] for r in rows[x:y]})
                              for x,y in zip(BOUNDARIES,BOUNDARIES[1:])],[10,1,1,1])
        self.assertEqual({r['prompt'] for r in rows},{r['prompt'] for r in plan('t')})

    def test_raw_pair(self):
        raw = {tuple(m[k] for k in ('uid','start','producer','n')):r['prompt']
               for r in plan('g') if (m:=r['meta']).get('view')=='raw'}
        self.assertEqual(len(raw),24)
        for (u,s,p,n),x in raw.items():
            y = raw[u,s,p,10-n]
            self.assertEqual(sum(i!=j for i,j in zip(x,y,strict=True)),8)
            self.assertEqual(sorted(x),sorted(y))
            self.assertEqual(x.split('output (JSON) was ')[1].splitlines()[0],
                             y.split('output (JSON) was ')[1].splitlines()[0])

    def test_resolution(self):
        paths,edits = synthetic()
        result = summarize(paths,edits,edits)
        self.assertEqual(result['location']['totals']['both'],10)
        for measures in result['results'].values():
            self.assertEqual(measures['raw']['guarded']['success'],.9)
            self.assertEqual(measures['posterior']['strict']['success'],.9)
            self.assertEqual(measures['masked']['guarded']['repair'],0)
            self.assertEqual(measures['confirmed']['guarded']['repaired_mass'],120)
            self.assertEqual(measures['confirmed']['guarded']['kept_mass'],120)

    def test_unvisited(self):
        paths,edits = synthetic('g',False)
        result = summarize(paths,edits,edits)
        self.assertEqual(result['location']['totals']['both'],0)
        for order in ('asc','desc'):
            for key,arm in result['results'][order].items():
                self.assertEqual(arm['guarded']['preservation'],1)
                self.assertEqual(arm['guarded']['repair'],0)
                self.assertEqual(arm['strict']['success'],0)
                self.assertEqual(arm['guarded']['rows'],arm['delivery']['not_sent'])
        self.assertEqual(result['results']['open']['confirmed']['guarded']['repair'],1)

    def test_duplicate(self):
        paths,edits = synthetic()
        with self.assertRaises(ValueError):
            path_summary(paths+[paths[0]])
        with self.assertRaises(ValueError):
            summarize(paths,edits,edits[:-1]+edits[:1])

    def test_location_does_not_reward_wrong_function(self):
        for u in ELIGIBLE:
            case = corpus()[u][0]
            tree = ast.parse(sources()[u]['installed'][0])
            row = {'meta':dict(uid=u,start=0)}
            other = next(n.name for n in tree.body if isinstance(n,ast.FunctionDef) and n.name!=case['entry'])
            fence = chr(96)*3
            for name,label in ((case['entry'],'target'),(other,'neighbor'),('typo','unknown_name')):
                program = 'def '+name+'(x):\n    return x'
                reply = dict(response=fence+'python\n'+program+'\n'+fence,finish='stop')
                self.assertEqual(destination(row,reply),label)
                if label!='target':
                    self.assertIsNone(excerpt(u,0,program))
            self.assertEqual(destination(row,dict(response='KEEP',finish='length')),'malformed')
