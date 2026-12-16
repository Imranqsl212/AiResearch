"""Print regenerated counts with --print, otherwise compare to the record."""
import argparse
import json
from pathlib import Path

from ..record import check
from .audit import run

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--print', action='store_true', dest='emit')
args = parser.parse_args()
result = run()
if args.emit:
    print(json.dumps(result, sort_keys=True, indent=2))
else:
    expected = json.loads(Path(__file__).with_name('results.json').read_bytes())
    check(expected == result, 'paired counts differ')
    print('Verified the opposite-order checks for both profiles offline.')
