import unittest

from .archive import choices, frame, status, verify_url, version
from .paths import included


def file(v, year=2019, **updates):
    name = "ABC_def-"+v+".tar.gz"
    return dict(filename=name, hashes={"sha256":"0"*64}, size=50,
                url="https://files.pythonhosted.org/packages/abc/"+name,
                **{"upload-time":str(year)+"-01-01T00:00:00Z"}, **updates)


class Index(unittest.TestCase):
    def test_selection(self):
        self.assertEqual(len(frame()),96)
        rows = [file("0.8.0"),file("0.10.0",2021),file("1.1",2023),
                file("2.0",yanked="withdrawn"),file("3.0.dev1"),file("3.4",2026)]
        picks = choices("abc-def", {"name":"abc.def", "files":rows})
        self.assertEqual([version("abc-def",x["name"]) for x in picks], [(0,8,0),(0,10,0),(1,1)])
        self.assertIsNone(version("abc","abc-def-1.0.tar.gz"))
        self.assertEqual(status(None),"absent")
        self.assertEqual(status(dict(size=4194305)),"too_large")
        with self.assertRaises(ValueError):
            verify_url("https://example.org/packages/abc/foo.tar.gz","foo.tar.gz")

    def test_paths(self):
        for bad in ("docs/do.py","test/unit/foo.py","src/tests/a.py",".x/test.py",
                    "demo.pyx","src/x/_vendor/x.py","../x.py","setup.py","test_x.py"):
            self.assertIsNone(included("a/"+bad))
        self.assertEqual(included("a/src/sub/thing.py"),"sub/thing.py")
        self.assertEqual(included("b/lib/lib/main.py"),"lib/main.py")
