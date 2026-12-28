"""Offline receipt reconciliation for the authors. No OSF session, scheduler or execution."""
import argparse
from datetime import datetime, timezone
from hashlib import file_digest
from pathlib import Path
import re
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import check_public as c
sys.path.pop(0)

# Must also agree with the signed-off accelerated design checklist.
KEYS = """earlier_filing_reconciliation staff_capacity contributor_approval prior_access_confirmation
current_schema_review institutional_ethics_decision consent_privacy_retention_and_release_plan
platform_permissions permitted_free_host_and_driver resource_limits clock_and_quota_receipts
licensed_model_and_artifact_verification acquisition_and_deduplication_code source_access_and_role_rules
masked_forms_and_custodian exposure_index offline_token_counter static_context_and_mask_checker
final_A_attachment_manifest_sha256""".split()


def audit(folder):
    """Check author package in its original layout. Author evidence must stay outside."""
    original=c.read((folder/'approval-blank.json').read_bytes())
    c.require(original['evidence']==dict.fromkeys(KEYS),'unexpected checklist')
    gates=c.read((folder/'gate_catalog.json').read_bytes())['required_evidence']
    c.require(gates['before_filing_A']==original['evidence'] and
              all(entry is None for phase in gates.values() for entry in phase.values()),
              'unexpected approval in blank packet')
    index=original['index_sha256']
    c.require(c.digest((folder/'INDEX.json').read_bytes())==index,'different index')
    b=(folder/'OSF_A.txt').read_bytes()
    c.require(c.digest(b)==original['transcription_sha256'] and
              b.count(index.encode())==1, 'changed form')
    content=c.directory(folder/'UPLOAD_ONLY',index)
    doc=c.read((folder/'field_map.json').read_bytes())
    r=doc['registration_responses']
    c.require(doc['id'] is None and set(r)==set(c.read(content[c.BASE+'registration/schema.json'])['fields']),
              'wrong template')
    for key,name in c.SLOTS.items():
        h=c.digest((folder/'UPLOAD_ONLY'/name).read_bytes())
        c.require(r[key]==[name] and name+' '+h in r['344-86'], 'transport mismatch')
    c.require(index in r['344-86'],'index reference')
    for val in r.values():
        text=val if isinstance(val,str) else val[0]
        c.require(text.rstrip().encode() in b,'transcription mismatch')
    entries=(folder/'SHA256SUMS').read_text().splitlines()
    names=set()
    for line in entries:
        h, name=line.split('  ',1)
        c.require(name not in names and '..' not in name and
                  re.fullmatch('(?:UPLOAD_ONLY/)?[A-Za-z0-9_.-]+',name) and
                  not (folder/name).is_symlink() and c.digest((folder/name).read_bytes())==h,
                  'author checksum mismatch')
        names.add(name)
    c.require(names=={str(f.relative_to(folder)) for f in folder.rglob('*')
                      if f.is_file() and f!=folder/'SHA256SUMS'},'unexpected author file')
    return original,content


def match(original, dossier, folder):
    c.require(set(dossier)==set(original) and set(dossier['evidence'])==set(KEYS)
              and all(dossier[k]==original[k] for k in ('index_sha256','transcription_sha256')),
              'different approval scope')
    missing=[]
    for k,record in dossier['evidence'].items():
        if record is None:
            missing.append(k)
            continue
        c.require(type(record) is dict and set(record)=={'file','sha256','confirmed_utc'}
                  and re.fullmatch(r'[A-Za-z0-9_-]+\.[a-zA-Z0-9]+',record['file']), 'receipt structure')
        doc=folder/record['file']
        c.require(doc.is_file() and not doc.is_symlink() and doc.stat().st_size>0,'missing original')
        with doc.open('rb') as f:
            c.require(file_digest(f,'sha256').hexdigest()==record['sha256'],'receipt digest mismatch')
        stamp=datetime.fromisoformat(record['confirmed_utc'])
        c.require(stamp.tzinfo is not None and stamp.utcoffset()==timezone.utc.utcoffset(None)
                  and stamp<=datetime.now(timezone.utc) and stamp<datetime(2027,1,18,tzinfo=timezone.utc),
                  'unverified time or missed gate')
    return sorted(missing)


def host_check(report, contents):
    """Require the installation check on the actual staged archive, not the prefix demo."""
    spec=c.read(contents[c.BASE+'accelerated/manifest.json'])['profile_target']
    profile=spec['profile']
    trace=c.read(contents[c.BASE+'filing_a/synthetic.json'])
    expected={'manifest.json':profile['manifest'],'ollama':profile['engine'],
              'ollama-linux-amd64.tar.zst':spec['linux_amd64_archive_sha256'],
              'show-template.txt':profile['template'],'olmo3.go':trace['renderer']}
    for item in spec['model_parts']:
        expected[item['digest'].replace(':','-')]=item['digest'][7:]
    c.require(report==dict(scope='static artifacts only, no machine or rights attestation',
                           files=expected),'incomplete physical artifact check')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private',type=Path,help='separate directory with evidence.json and receipts')
    args=parser.parse_args()
    original,content=audit(HERE)
    print('PASS  Local author copy and six attachments. Index',original['index_sha256'])
    if not args.private:
        print('UNFILED  19 before-A evidence fields left for external decisions and verification.')
        return 0
    folder=args.private.resolve()
    c.require(not folder.is_relative_to(HERE.resolve()),'use separate private storage')
    missing=match(original,c.read((folder/'evidence.json').read_bytes()),folder)
    if missing:
        print('HOLD  Missing receipts:',', '.join(missing))
        return 2
    c.schema_check((folder/'schema-response.json').read_bytes(),
                   c.read(content[c.BASE+'registration/schema.json']))
    host_check(c.read((folder/'installation-report.json').read_bytes()),content)
    print('Recorded files match. Humans must still verify signatures, rights and validity.')
    print('This is not approval to submit or to start any activity.')
    return 0


if __name__=='__main__':
    sys.exit(main())
