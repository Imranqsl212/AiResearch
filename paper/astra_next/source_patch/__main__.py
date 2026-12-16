"""Validate the receipt table. Supply one or more source caches to rebuild it."""
import argparse
import json
from pathlib import Path

from .edit import require
from .replay import PRODUCT, frame, index, rebuild, validate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', action='append', type=Path, default=[],
                        help='directory of <sha256>.tar.gz files, repeatable')
    parser.add_argument('--write', action='store_true', help='create the initial record exclusively')
    args = parser.parse_args()
    if args.write and not args.cache:
        parser.error('--write requires --cache')
    cases = frame()
    if args.cache:
        product = rebuild(cases, args.cache)
        if args.write:
            index(cases, product)
            with PRODUCT.open('x', encoding='utf-8') as out:
                json.dump(product, out, sort_keys=True, indent=2)
                out.write('\n')
        require(product == json.loads(PRODUCT.read_bytes()), 'source replay differs from receipts')
        print('Rebuilt the controls from verified source members.')
    else:
        product = json.loads(PRODUCT.read_bytes())
        print('Checking saved receipts only. Provide --cache to verify the full source edits.')
    require(len(index(cases, product)) == 4 * len(cases), 'destination coverage')
    print(json.dumps(validate(cases, product), sort_keys=True))


if __name__ == '__main__':
    main()
