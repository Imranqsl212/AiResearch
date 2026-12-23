"""Offline verification of OSF transcription, dates and five commitments."""
from datetime import datetime,timezone
import json
from pathlib import Path
import re
from .run_clients import ROOT,LOCK,PANEL,hash_bytes,require,verify

def registration():
    verify()
    a=json.loads((ROOT/'publication.json').read_bytes())
    b=json.loads((ROOT/'osf_answers.json').read_bytes())
    require(a['title']==b['title'] and a['id']==b['id']=='xq6eu','wrong registration')
    require(a['public'] and a['revision_state']=='approved' and
        not any(a[k] for k in ('pending_registration_approval','withdrawn','archiving')),'status')
    require(a['doi']=='10.17605/OSF.IO/XQ6EU','protocol DOI')
    expected={**LOCK,'panel.json':PANEL}
    fixed=b['registration_responses']['344-86']
    found=dict(re.findall(r'\(([a-z]+\.(?:py|json))\) ([a-f0-9]{64})',fixed))
    require(found==expected,'commitments do not match the protocol')
    earliest=datetime.fromisoformat(a['date_registered_osf']).replace(tzinfo=timezone.utc)
    return earliest

def check_response(path):
    a=json.loads(path.read_bytes())['data']
    b=json.loads((ROOT/'osf_answers.json').read_bytes())
    require(a['id']==b['id'] and all(a['attributes'][k]==v for k,v in b.items() if k!='id'),
            'OSF transcription drift')

if __name__=='__main__':
    import sys
    print('OSF record',registration().isoformat())
    if len(sys.argv)>1:
        check_response(Path(sys.argv[1]))
        print('Exact public field values verified.')
