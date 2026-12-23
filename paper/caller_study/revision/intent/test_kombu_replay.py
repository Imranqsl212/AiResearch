"""Sanity checks for the optional historical client illustration."""
import tempfile
from pathlib import Path
from unittest import TestCase
from . import kombu_replay as r


class ReceiverTests(TestCase):
    def test_checks_value_types_even_in_a_container(self):
        self.assertNotEqual(r.signed({'k':b'xyz'}),r.signed({'k':'xyz'}))
        self.assertNotEqual(r.signed(1),r.signed(1.0))
        self.assertEqual(r.signed({'a':1,'b':2}),r.signed({'b':2,'a':1}))

    def test_refuses_a_different_source_before_parsing(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'example.txt'
            p.write_text("!! not a Python file")
            with self.assertRaisesRegex(ValueError,'wrong upstream'):
                r.upstream(p)

    def test_rejects_unknown_evidence_and_bad_coverage(self):
        with tempfile.TemporaryDirectory() as temp:
            p=Path(temp)/'dummy.json'
            doc=dict(test='wrong',commit=r.REVISION,codec=r.MSGPACK_HASH,
                     wheels=r.digest((r.HERE/'kombu_wheels.json').read_bytes()),
                     direction=-1,start='10',end='11',
                     data=dict(versions=r.VERSIONS,isolation='read-only-v1',records=[]))
            p.write_bytes(r.binary(doc))
            with self.assertRaisesRegex(ValueError,'identities'):
                r.verify_run(p,-1)
            p.write_bytes(r.binary(dict(doc,test=r.TEST_HASH)))
            with self.assertRaisesRegex(ValueError,'order or time'):
                r.verify_run(p,1)
            with self.assertRaisesRegex(ValueError,'case coverage'):
                r.verify_run(p,-1)
