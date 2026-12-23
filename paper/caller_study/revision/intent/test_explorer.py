"""Checks for matched presentations with short artificial prompt strings."""
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from . import explorer as e
from .schedule import Row, digest, PROFILES
from .stats import save


class MatchedRunsTests(TestCase):
    def test_supplement_points_to_correct_original(self):
        row=Row("P01","posterior",0,1,0,1,0)
        base={row.key().rsplit('.',1)[0]:[111,[0,1]]}
        words={"x":0,"y":1}
        modes={"value":"x\nreply","repeat":"x\ny","reason":"x\ny","table":"y"}
        def simulated(data,mode):
            yield row,modes[mode]
        with tempfile.TemporaryDirectory() as d, patch.object(e,'plan',simulated):
            folder=Path(d)
            for k,text in modes.items():
                examples=[]
                participants=('think',) if k=='reason' else PROFILES
                for j,p in enumerate(participants):
                    item=dict(profile=p,**vars(row),sequence=1,prompt_sha256=digest(text),
                              physical=str(j%2),state='valid',letter='AB'[j%2],finish='stop')
                    if k=='reason':
                        item.update(state='invalid',letter='X',physical='',finish='length')
                    examples.append(item)
                save(folder/(k+'_ledger.csv'),examples[::-1])
            data=e.follow_up(folder,{},base,words)
            self.assertEqual(list(data),[111])
            self.assertEqual(data[111]['reason'],[1,None,['X'],[True]])
            self.assertEqual(data[111]['repeat'][1],None)
            self.assertEqual(data[111]['value'][2],['0','1','0'])
            self.assertEqual(data[111]['value'][1],[0,2])
            self.assertEqual(data[111]['table'][1],[1])
            self.assertEqual(list(words),['x','y','reply'])
            save(folder/'table_ledger.csv',examples[:-1])
            with self.assertRaises(ValueError):
                e.follow_up(folder,{},base,words)
            save(folder/'table_ledger.csv',examples+[examples[0]])
            with self.assertRaises(ValueError):
                e.follow_up(folder,{},base,words)
            save(folder/'table_ledger.csv',[dict(r,prompt_sha256=digest('changed')) for r in examples])
            with self.assertRaises(ValueError):
                e.follow_up(folder,{},base,words)
