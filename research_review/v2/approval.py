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

KEYS = """design_choice_and_prior_records sampling_and_function_view
paired_schedule_and_estimand oracle_hierarchy_and_missingness authors_and_dissemination prior_access_register
institutional_decision_and_privacy source_rights_and_limits resources_and_feasibility
current_schema_review final_A_attachment_manifest_sha256""".split()


def audit(folder):
    """Check author package in its original layout. Author evidence must stay outside."""
    source=c.read((folder/'manifest.json').read_bytes())
    c.require(source['design']=='issue-contrast-v2' and source['status']=='UNFILED'
              and source['authorized']==dict.fromkeys(('file','acquire','measure'),False),
              'wrong author scope')
    original=c.read((folder/'approval-blank.json').read_bytes())
    c.require(original['evidence']==dict.fromkeys(KEYS),'unexpected checklist')
    gates=c.read((folder/'gate_catalog.json').read_bytes())['required_evidence']
    c.require(gates['before_filing_A']==original['evidence'] and
              all(entry is None for phase in gates.values() for entry in phase.values()),
              'unexpected approval in blank packet')
    index=original['index_sha256']
    c.require(c.digest((folder/'INDEX.json').read_bytes())==index==source['index_sha256'],'different index')
    c.require(source['form_sha256']==original['transcription_sha256'],'wrong transcript')
    b=(folder/'OSF_A_V2.txt').read_bytes()
    c.require(c.digest(b)==original['transcription_sha256'] and
              b.count(index.encode())==1, 'changed form')
    content=c.directory(folder/'UPLOAD_ONLY',index)
    doc=c.read((folder/'field_map.json').read_bytes())
    r=doc['registration_responses']
    c.require(doc['id'] is None and set(r)==set(c.read(content[c.BASE+'schema.json'])['fields']),
              'wrong template')
    c.require(doc['schema_id']==c.read(content[c.BASE+'schema.json'])['schema_id']
              and source['design_sha256']==c.DESIGN and source['files']==len(content),
              'scope mismatch')
    for key,name in c.SLOTS.items():
        h=c.digest((folder/'UPLOAD_ONLY'/name).read_bytes())
        c.require(source['uploads'][key]==dict(file=name,sha256=h) and r[key]==[name] and name+' '+h in r['344-86'], 'transport mismatch')
    c.require(index in r['344-86'],'index reference')
    schema=c.read(content[c.BASE+'schema.json'])
    c.require(source["schema_id"]==schema["schema_id"] and
              source["schema_sha256"]==schema["raw_sha256"],"wrong source schema")
    c.require(set(source['uploads'])==set(c.SLOTS),"unexpected transport")
    prefix, separator, fields = b.decode().partition("\nTitle\n")
    c.require(separator and prefix.endswith(schema["source_url"]+"\n"),"transcript header")
    expected=[doc["title"],"", "Description",doc["description"],"", "Tags",", ".join(doc["tags"])]
    for key,field in schema["fields"].items():
        val=r[key]
        listed=field["type"] in ("file-input","multi-select-input")
        c.require(isinstance(val,list)==listed and (not listed or len(val)==1),"response kind")
        text=val[0] if listed else val
        c.require(isinstance(text,str) and text.strip(),"empty response")
        if "options" in field:
            c.require(c.digest(text.encode()) in field["options"].values(),"option unknown")
        expected.extend(["",key+"  |  "+field["label"].strip(),text.rstrip()])
    c.require(fields=="\n".join(expected)+"\n","transcription mismatch")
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


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--private',type=Path,help='separate directory with evidence.json and receipts')
    args=parser.parse_args()
    original,content=audit(HERE)
    print('PASS  Local author copy and six attachments. Index',original['index_sha256'])
    if not args.private:
        print('UNFILED  11 before-A evidence fields left for external decisions and verification.')
        return 0
    folder=args.private.resolve()
    c.require(not folder.is_relative_to(HERE.resolve()),'use separate private storage')
    missing=match(original,c.read((folder/'evidence.json').read_bytes()),folder)
    if missing:
        print('HOLD  Missing receipts:',', '.join(missing))
        return 2
    c.schema_check((folder/'schema-response.json').read_bytes(),
                   c.read(content[c.BASE+'schema.json']))

    print('Recorded files match. Humans must still verify signatures, rights and validity.')
    print('This is not approval to submit or to start any activity.')
    return 0


if __name__=='__main__':
    sys.exit(main())
