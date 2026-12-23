"""Mock a fresh equipment launch without opening a network or a model."""
import contextlib
from hashlib import sha256
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from . import package, rnj_loader as a


class Loading(unittest.TestCase):
    def test_limits(self):
        plain=package.configuration('equipment',None,600,package.STOP,{'rnj':0})
        self.assertNotIn('loader',plain)
        self.assertNotIn('override-kv',package.runner())
        self.assertIn('override-kv',package.runner(a.RNJ_LOADER))
        self.assertEqual(package.runner(a.RNJ_LOADER).count('prepare_rnj('),2)
        with self.assertRaises(ValueError):
            package.configuration('equipment',None,600,package.STOP,{'olmo':0},a.RNJ_LOADER)
        with self.assertRaises(ValueError):
            a.inspect_attention(bytes(65536))

    def test_cli(self):
        job=package.configuration('equipment',None,600,package.STOP,{'rnj':0},a.RNJ_LOADER)
        self.assertEqual(job['inputs'],[])
        with TemporaryDirectory() as d:
            root=Path(d)
            binary=root/'install/bin/ollama'
            binary.parent.mkdir(parents=True)
            server=root/'install/lib/ollama/llama-server'
            server.parent.mkdir(parents=True)
            old=b'not a binary'
            server.write_bytes(old)
            server.chmod(0o700)
            models=root/'models'
            model=models/'blobs'/('sha256-'+a.RNJ_BLOB)
            model.parent.mkdir(parents=True)
            model.write_bytes(b'not a model')
            with patch.object(a,'inspect_attention',return_value={}),contextlib.redirect_stdout(StringIO()):
                payload,mark=a.prepare_rnj(binary,models,job)
            self.assertFalse(mark.exists())
            self.assertEqual(payload['server'],sha256(old).hexdigest())
            self.assertEqual(model.read_bytes(), b'not a model')
            node=SimpleNamespace(rnj_options=(payload,mark))
            profile=dict(manifest=a.RNJ_MANIFEST)
            with self.assertRaises(ValueError):
                a.verify_rnj(node, profile)
            def invoke(args):
                with patch('os.execv') as fake,patch('sys.argv',[str(server),*args]):
                    exec(compile(server.read_text(),str(server),'exec'),dict(__file__=str(server)))
                    return fake.call_args.args[1][1:]
            self.assertEqual(invoke(['--version']),['--version'])
            with self.assertRaises(SystemExit):
                invoke(['--model','foreign'])
            args=['--model',str(model),'--port','12345']
            self.assertEqual(invoke(args),args+['--override-kv',a.RNJ_OPTION])
            with contextlib.redirect_stdout(StringIO()):
                a.verify_rnj(node,profile)
            self.assertEqual(profile['loader'],payload)
