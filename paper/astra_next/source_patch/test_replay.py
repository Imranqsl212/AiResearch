"""Offline fixtures for archive extraction and destination lookup."""
from io import BytesIO
from pathlib import Path
import tarfile
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from .edit import digest
from .replay import index, receipt, rebuild, source, validate


def archive(cache, raw, version, copies=1):
    name = f'fixture-{version}/pkg/lib.py'
    stream = BytesIO()
    with tarfile.open(fileobj=stream, mode='w:gz') as tar:
        for _ in range(copies):
            item = tarfile.TarInfo(name)
            item.size = len(raw)
            tar.addfile(item, BytesIO(raw))
    blob = stream.getvalue()
    pin = digest(blob)
    (cache / (pin + '.tar.gz')).write_bytes(blob)
    return dict(sha256=pin, member=name, source_sha256=digest(raw), version=version,
                line=1, def_line=1, kind='pos', decorated=False, async_def=False)


class TestReplay(TestCase):
    def test_source_controls(self):
        with TemporaryDirectory() as folder:
            cache = Path(folder)
            old = archive(cache, b'def run(mode=0): pass\n', '1')
            new = archive(cache, b'def run(mode=1): return mode\n', '2')
            case = dict(id='F01', project='fixture', function='run', parameter='mode',
                        old=dict(old, default='0', signature='(mode=0)'),
                        new=dict(new, default='1', signature='(mode=1)'))
            table = rebuild([case], [cache])
            stats = validate([case], table)
            self.assertEqual((stats['keeps'], stats['switches'], stats['wrong_literal_rejected']),
                             (2, 2, 4))
            with patch(__package__ + '.replay.saved_index', return_value=index([case], table)):
                for start in (0, 1):
                    self.assertEqual(receipt('fixture', start, str(start))['action'], 'keep')
                    alternate = receipt('fixture', start, str(1 - start))
                    self.assertEqual(alternate['action'], 'switch')
                    self.assertNotEqual(alternate['patched_sha256'], (old, new)[1 - start]['source_sha256'])
                    for wrong in ('2', 'False', '0.0', 'call()', '"0"'):
                        self.assertIsNone(receipt('fixture', start, wrong))
            table['fixture']['new']['keep_sha256'] = '0' * 64
            with self.assertRaises(ValueError):
                validate([case], table)

    def test_duplicate_and_tampered_archives(self):
        with TemporaryDirectory() as folder:
            cache = Path(folder)
            item = archive(cache, b'print(1)', '1', copies=2)
            with self.assertRaisesRegex(ValueError, 'ambiguous'):
                source([cache], item)
            (cache / (item['sha256'] + '.tar.gz')).write_bytes(b'altered')
            with self.assertRaisesRegex(ValueError, 'checksum'):
                source([cache], item)

    def test_ticket_to_verified_destination(self):
        """Read orders from the rendered prompts, compare with the withheld answer key."""
        import json
        import re
        from ..binding import plan, switch
        from .replay import frame
        cases = frame()
        plans = [plan.make(cases), switch.make('release')]
        assignments = set()
        for direct, structured in zip(*plans, strict=True):
            meta = direct['meta']
            self.assertEqual(meta, structured['meta'])
            lines = direct['prompt'].splitlines()
            self.assertEqual(lines[1], structured['prompt'].splitlines()[1])
            self.assertEqual(lines[-1], structured['prompt'].splitlines()[-1])
            if lines[-1] == 'Ticket: ?':
                continue
            label = lines[-1].removeprefix('Ticket: ')
            self.assertIn(label, ('A', 'B'))
            options = re.fullmatch(r'Mode A binds (.+) when omitted\. Mode B binds (.+) when omitted\.',
                                   lines[1]).groups()
            literal = options['AB'.index(label)]
            self.assertEqual(literal, switch.apply(meta, json.dumps(label)))
            good = receipt(meta['project'], meta['start'], literal)
            bad = receipt(meta['project'], meta['start'], options[1 - 'AB'.index(label)])
            goal = meta['start'] ^ int(meta['arm'] == 'change')
            self.assertEqual(good['target'], goal)
            self.assertEqual(bad['target'], 1 - goal)
            self.assertNotEqual(good['patched_sha256'], bad['patched_sha256'])
            assignments.add((meta['project'], meta['flip'], goal))
        self.assertEqual(len(assignments), 4 * len(cases))
