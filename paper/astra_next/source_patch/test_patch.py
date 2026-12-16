"""Synthetic fixtures exercise the splice and reject unrelated source changes."""
from unittest import TestCase

from .edit import digest, edit, locate, parse_literal, verify


class TestPatch(TestCase):
    def test_multibyte_and_comment_locality(self):
        src = ('# coding: utf-8\r\n@wrap(guard)\r\n'
               'def f(值, *, test: "π" = -1, keep=None):  # untouched\r\n'
               '    """Return -1 before any wrapper."""\r\n'
               '    return f(值, test=-1)\r\n').encode()
        old, new = parse_literal('-1'), parse_literal("'x'")
        check = edit(src, 'f', 'test', old, new)
        altered = src.replace(b'= -1,', b"= 'x',")
        self.assertEqual(check['source_sha256'], digest(src))
        self.assertEqual(check['patched_sha256'], digest(altered))
        self.assertEqual((check['kind'], check['decorators']), ('KEYWORD_ONLY', 1))
        for damaged in [altered.replace(b'untouched', b'other'),
                        altered.replace(b'wrap', b'rewrap'),
                        altered.replace(b'keep=None', b'keep=False'),
                        altered.replace(b'test=-1', b'test=-2')]:
            with self.assertRaises(ValueError):
                verify(src, damaged, 'f', 'test', old, new)

    def test_encoding_and_explicit_binding(self):
        for codec, head in [('utf-8-sig', ''), ('latin-1', '# coding: latin-1\n')]:
            raw = (head + 'def fn(x="é", flag=False, /, *args, y, **kw): pass\n').encode(codec)
            result = edit(raw, 'fn', 'flag', parse_literal('False'), parse_literal('0'))
            self.assertEqual(result['patched_sha256'], digest(raw.replace(b'False', b'0')))
            self.assertEqual(result['kind'], 'POSITIONAL_ONLY')

    def test_unchanged_uses_original_bytes(self):
        raw = b'@wrapper\nasync def f(x, y=0xF_F, z=never_called()): pass\n'
        dtype = parse_literal('255')
        row = edit(raw, 'f', 'y', dtype, dtype)
        self.assertEqual(row['patched_sha256'], digest(raw))
        self.assertEqual(row['kind'], 'POSITIONAL_OR_KEYWORD')
        with self.assertRaises(ValueError):
            verify(raw, raw.replace(b'0xF_F', b'255'), 'f', 'y', dtype, dtype)

    def test_no_guessing(self):
        for raw in (b'def f(y): pass', b'def f(y=2): pass\ndef f(y=3): pass',
                    b'def f(y=("a" # retain\n "b")): pass',
                    b'class A:\n    def f(self, y=0): pass'):
            with self.assertRaises(ValueError):
                locate(raw, 'f', 'y')

    def test_wrong_literal(self):
        src = b'def f(y=True): pass'
        old, new = parse_literal('True'), parse_literal('1')
        self.assertNotEqual(old, new)
        with self.assertRaises(ValueError):
            verify(src, src, 'f', 'y', old, new)
        with self.assertRaises(ValueError):
            verify(src, src.replace(b'True', b'1.0'), 'f', 'y', old, new)
        self.assertEqual(parse_literal('None'), ('NoneType', None))
        for text in ['2**3', 'foo()', '[]', '1e999', '0' * 251, '', 'f"{5}"', b'True']:
            self.assertIsNone(parse_literal(text))

    def test_class_member(self):
        raw = (b'def method(y=1): pass\nclass X:\n'
               b'    @decorate\n    def method(self, *, y=None): pass\n')
        result = edit(raw, 'X.method', 'y', parse_literal('None'), parse_literal('False'))
        self.assertEqual(result['patched_sha256'], digest(raw.replace(b'None', b'False')))
        with self.assertRaises(ValueError):
            locate(raw + b'class X: pass\n', 'X.method', 'y')

    def test_signature_agrees_except_for_opaque_defaults(self):
        from .edit import check_signature
        raw = b'def f(x: str, y=fn(), *, a: int = 4, **extras): pass'
        site = locate(raw, 'f', 'a')
        check_signature(site, '(x, y=..., *, a=4, **extras)', 'a')
        for rendered in ['(x, y=..., *, a=..., **extras)', '(x, y=..., *, a=5, **extras)',
                         '(x, y=..., a=4, **extras)', '(x, y=..., *, a=4, **other)']:
            with self.assertRaises(ValueError):
                check_signature(site, rendered, 'a')
