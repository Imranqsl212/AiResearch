"""Regression tests for identifier length support and frozen screening."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from . import compatible, select_projects as frozen
from . import resume, retry_once


class IdentifierTest(unittest.TestCase):
    def test_single_recovery_response(self):
        # Inject curl responses only. No source request is made by the tests.
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"archive"
            for status,code,delay,expected in [
                    (429,22,"900","service_limit"),
                    (403,22,"","service_limit"),
                    (404,22,"","http_404"),
                    (0,28,"","curl_28"),
                    (200,63,"","compressed_limit"),
                    (200,0,"","downloaded")]:
                with patch.object(retry_once.subprocess,"run") as curl:
                    curl.return_value.returncode=code
                    curl.return_value.stdout=f"{status:03d}|{delay}".encode()
                    state,event=retry_once.final_attempt("sample/unit","HEAD",path)
                    self.assertEqual((state,event["http"],event["retry_after"]),
                                     (expected,status,delay))
                    curl.assert_called_once()
                    args=curl.call_args.args[0]
                    self.assertEqual(args[-1],"https://codeload.github.com/sample/unit/tar.gz/HEAD")
                    self.assertEqual(args[args.index("--max-filesize")+1],"33554432")
            with self.assertRaises(ValueError):
                retry_once.final_attempt("sample/unit","wrong-ref",path)

    def test_capped_transfer(self):
        for state,code,http,size,expected in [
            ("transient",56,200,33554432,"compressed_limit"),
            ("transient",56,200,33554431,"transient"),
            ("transient",56,503,33554432,"transient"),
            ("transient",28,200,33554432,"transient"),
            ("downloaded",0,200,33554432,"downloaded"),
        ]:
            event=dict(http=http,code=code,bytes=size)
            with patch.object(resume,"transfer",return_value=(state,event)):
                self.assertEqual(resume.get()[0],expected)

    def test_opaque_ids(self):
        old=frozen.SHA
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for key,term,query,n in frozen.queries():
                items=[]
                if key=="E01":
                    for blob in ("a"*40,"a"*64,"a"*64):
                        items.append(dict(id=7,repo="sample/unit",test=True,strong=True,weak=True,
                                          literal=False,excerpt=True,blob=blob))
                doc=dict(key=key,query=query,page=1,rows=items,failed=False,last=True)
                (root/(key+"-1.json")).write_text(json.dumps(doc))
            with self.assertRaises(ValueError):
                frozen.roster(root)
            result,counts=compatible.roster(root)
            self.assertEqual(len(result),1)
            self.assertEqual(result[0]["priority1"],2)
            self.assertEqual(result[0]["priority2"],2)
            self.assertEqual(result[0]["priority3"],2)
            self.assertIs(frozen.SHA,old)
            for invalid in ("Z"*40,"0"*39,"1"*41,"2"*63,"3"*65):
                self.assertIsNone(compatible.SHA.fullmatch(invalid))


if __name__=="__main__":
    unittest.main()
