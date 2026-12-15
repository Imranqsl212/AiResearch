"""Mutation tests at the boundary between an experimental design and its release."""
from copy import deepcopy
import gzip
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from .check import bound, header, make, rosters, visible
from .. import record
from ..panel import context, groups
from ..test_panel import inspect


class ReleaseGuards(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.wave = 'screen_g'
        cls.h,cls.rows = record.frozen(record.RUNS/cls.wave)
        cls.expected = make(cls.wave)

    def test_positive(self):
        self.assertEqual(len(rosters()),27)
        bound(self.wave,self.h,self.rows,self.expected)

    def test_corrupted_input_digest(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root/'control').write_bytes(b'known fixture')
            record.freeze('example','small','0'*64,self.expected,['control'],'example',root)
            folder = root/'runs/example'
            path = folder/'plan.jsonl.gz'
            page = gzip.decompress(path.read_bytes())
            path.write_bytes(gzip.compress(page.replace(b'prompt',b'PRompt',1)))
            with self.assertRaisesRegex(ValueError,'plan changed'):
                record.frozen(folder,root)
            path.write_bytes(gzip.compress(page))
            (root/'control').write_bytes(b'changed fixture')
            with self.assertRaisesRegex(ValueError,'source drift'):
                record.frozen(folder,root)

    def test_renamed_active_runner_even_if_all_strings_match_each_other(self):
        ctx = context(0,0,0)
        block = dict(groups(ctx))['code']
        inspect(ctx,'code',block)
        other, = [n for n in ctx['names'] if n!=ctx['current']]
        for item in block:
            original = item['prompt']
            item['prompt'] = original.replace('Today '+ctx['current']+' executed', 'Today '+other+' executed')
            self.assertNotEqual(item['prompt'],original)
        with self.assertRaisesRegex(ValueError,'runner'):
            inspect(ctx,'code',block)

    def test_duplicate_success(self):
        r = self.rows[0]
        previous = record.obj_hash(self.h)
        instant = self.h['frozen_utc']
        start = record.started(self.h,r,previous,instant)
        delivered = dict(start,status='received',reported=self.h['model'],response='KEEP',
                         response_sha256=record.digest('KEEP'),seconds=0,output_tokens=1,
                         input_tokens=10,finish='stop',finished_utc=instant)
        pair = record.lines([start,delivered])
        self.assertEqual(record.recover(self.h,self.rows,pair),[delivered])
        with self.assertRaisesRegex(ValueError,'unexpected start'):
            record.recover(self.h,self.rows,pair+pair)
        with self.assertRaisesRegex(ValueError,'never automatically repeat'):
            record.recover(self.h,self.rows,pair+record.lines([start]))

    def test_wrong_denominator_after_dropping_a_valid_row(self):
        with self.assertRaisesRegex(ValueError,'denominator'):
            header(self.wave,dict(self.h,count=len(self.rows)-1))
        with self.assertRaisesRegex(ValueError,'duplicated'):
            bound(self.wave,self.h,self.rows+self.rows[:1],self.expected)
        with self.assertRaisesRegex(ValueError,'lost'):
            bound(self.wave,self.h,self.rows[:-1],self.expected)

    def test_metadata_hidden_and_intentional_leaks_caught(self):
        row = deepcopy(self.rows[0])
        row['meta']['private_goal']='not for the model'
        visible(row,self.h['model'],self.expected[0])
        self.assertNotIn('private_goal',record.dump(record.wire(row,self.h['model'])))
        with self.assertRaisesRegex(ValueError,'unexpected visible'):
            visible(dict(row,prompt=row['prompt']+'\n'+row['meta']['private_goal']),
                    self.h['model'],self.expected[0])
        data = record.wire(row,self.h['model'])
        with patch('paper.astra_next.integrity.check.wire',return_value=dict(data,meta=row['meta'])):
            with self.assertRaisesRegex(ValueError,'unexpected visible'):
                visible(row,self.h['model'],self.expected[0])

    def test_changed_hidden_answer_after_rehashing(self):
        altered = deepcopy(self.expected)
        # Permute all hidden labels so ID uniqueness alone does not catch it.
        for row in altered:
            row['meta']['required'] = 1-row['meta']['required']
        new = record.build(self.wave,self.h['model'],altered)
        with self.assertRaisesRegex(ValueError,'metadata'):
            bound(self.wave,self.h,new,self.expected)
