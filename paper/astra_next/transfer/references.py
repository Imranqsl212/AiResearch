"""Reference-only control. No submitted code or model calls."""
import argparse

from ..sandbox import ReceiptBank
from .checks import HERE,verify_references

def audit(live=False):
    bank = ReceiptBank(HERE/'controls.json.gz',live=live)
    results = verify_references(bank)
    return dict(functions=len(results),inputs=sum(n for _,_,n in results),**bank.close())

if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--execute-controls',action='store_true')
    print(audit(parser.parse_args().execute_controls))
