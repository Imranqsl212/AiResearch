"""Fail on skipped or missing tests outside the documented profile."""
from pathlib import Path
import argparse
import sys
import unittest

root=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(root))
parser=argparse.ArgumentParser()
parser.add_argument("--cold",action="store_true",help="five optional historical inputs unavailable")
args=parser.parse_args()
modules=Path(__file__).with_name("modules.txt").read_text().split()
suite=unittest.defaultTestLoader.loadTestsFromNames(modules+["tests.test_astra_history"])
result=unittest.TextTestRunner(verbosity=1).run(suite)
if not result.wasSuccessful() or result.testsRun!=84 or len(result.skipped)!=(5 if args.cold else 0):
    raise SystemExit("Unexpected skip or failure profile")
