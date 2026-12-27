"""Build a local author copy. No login, update, upload or study launcher."""
import argparse
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_STORED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
G = ROOT/'author_review/github'
V1 = G/'no_experts'
R = G/'registration'
F = G/'filing_a'
sys.path[:0] = [str(HERE), str(F)]
import check_public as c
import approval
import filing_guide
import exposure
import provenance

KIT = 'OSF-A-Executable-v2-20261227'
DEFAULT = ROOT/'output/review'/KIT
GROUPS = {
    '344-42': 'STUDY.md LOCKS.md timeline.py design.json schema.json check_public.py',
    '344-49': 'SOURCES.md trees.py frame.py provenance.py exposure.py exposure-summary.json',
    '344-60': 'tokens.py protocol.py',
    '344-64': 'ORACLES.md oracles.py ledger.py',
    '344-68': 'contrast.py diagnostics.py switches.py SWITCHES.md strata.py strata.md',
    '344-73': ('ANALYSIS.md independent.py synthetic.py SYNTHETIC_DATA.json test_public.py '
               'test_design_v2.py test_contrast.py test_diagnostics.py test_switches.py '
               'test_strata.py test_trees.py test_ledger.py')
}
SHARED = {"contrast.py","diagnostics.py","test_contrast.py","test_diagnostics.py"}
PLANNING = ("POWER_ANALYSIS.md POWER_RESULTS.csv power/study.py power/figures.py "
            "power/test_power.py power/enumerate_reference.py power/stress.py power/simulate.cpp power/precision.svg "
            "power/intervals.svg power/missingness.svg power/missingness.csv power/mde.csv "
            "power/dependent_yield.csv power/yield.csv")
AUTHOR = ("README_RU.md","AUTHOR_DECISIONS.md","REGISTRATION_CHECKLIST.md","CHANGELOG.md",
          "STATISTICAL_JUSTIFICATION.md","approval.py","check_public.py")
SELECTIONS = {'344-4':11,'344-17':23,'344-27':28,'344-32':33}


def pretty(obj):
    return (json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()


def archive(files):
    dest=io.BytesIO()
    with ZipFile(dest,'w') as z:
        for path,content in sorted(files.items()):
            item=ZipInfo(path, date_time=(1980,1,1,0,0,0))
            item.create_system=3
            item.external_attr=0o100644<<16
            item.compress_type=ZIP_STORED
            z.writestr(item,content)
    return dest.getvalue()


def members():
    result = {}
    for key, names in GROUPS.items():
        files = result[key] = {}
        for name in names.split():
            if name == 'exposure-summary.json':
                raw = pretty(exposure.summary(ROOT))
            elif name == 'schema.json':
                raw = (R/name).read_bytes()
            elif name == 'exposure.py':
                raw = (F/name).read_bytes()
            elif name in SHARED:
                raw = (V1/name).read_bytes()
            elif name == 'tokens.py':
                raw = (V1/name).read_bytes().replace(b'with_name("manifest.json")',
                                                    b'with_name("design.json")')
            elif name == 'design.json':
                raw = c.canonical(c.read((HERE/name).read_bytes()))
            else:
                raw = (HERE/name).read_bytes()
            files[c.BASE+name] = raw
    for name in PLANNING.split():
        result['344-73']['research_review/'+name]=(HERE.parent/name).read_bytes()
    return result


def form(sha, uploads, *, answers=None, slots=c.SLOTS, edition='v2'):
    spec = c.read((HERE/'design.json').read_bytes())
    c.require(tuple(r['repo_id'] for r in spec['roster']) == provenance.FRAME, 'roster')
    schema = c.read((R/'schema.json').read_bytes())
    doc = c.read((HERE/'answers.json').read_bytes() if answers is None else answers)
    r = doc['registration_responses']
    fields = schema['fields']
    c.require(set(r) == set(fields)-set(slots) and doc['id'] is None, 'form keys')
    r['344-86'] += '\n\nINDEX.json SHA-256 '+sha+'\n'+'\n'.join(
        n+' '+c.digest(uploads[n]) for n in slots.values())
    lines = ['OSF A '+edition+'  |  2026-12-27  |  issue-contrast-v2  |  LOCAL TRANSCRIPTION ONLY',
             'No submission or measurement authorized. Choose the matching options by label.',
             'Use the six files from UPLOAD_ONLY individually. Never upload this outer kit.',
             '', schema['name']+' v4', schema['source_url'], '', 'Title', doc['title'],
             '', 'Description', doc['description'], '', 'Tags', ', '.join(doc['tags'])]
    for key, field in fields.items():
        kind = field['type']
        if kind == 'file-input':
            answer = slots[key]
            r[key] = [answer]
        elif kind == 'long-text-input':
            answer = r[key]
            c.require(type(answer) is str and 0 < len(answer) < 2500, 'text field '+key)
        else:
            multi = kind == 'multi-select-input'
            c.require(multi == isinstance(r[key],list) and (not multi or len(r[key]) == 1),
                      'option count')
            answer = r[key][0] if multi else r[key]
            c.require(c.digest(answer.encode()) == field['options'][str(SELECTIONS[key])],
                      'option mismatch '+key)
        lines.extend(['', key+'  |  '+field['label'].strip(), answer.rstrip()])
    for start,end in spec['dates_utc_exclusive_ends'].values():
        c.require(f'[{start}, {end})' in r['344-55'], 'calendar drift')
    doc['schema_id'] = schema['schema_id']
    return doc, ('\n'.join(lines)+'\n').encode()


def packet():
    groups = members()
    entries = {k:c.digest(b) for files in groups.values() for k,b in files.items()}
    c.require(len(entries) == sum(map(len, groups.values())), 'duplicate file')
    index = c.canonical(entries)
    sha = c.digest(index)
    groups['344-42'][c.INDEX] = index
    uploads = {c.SLOTS[k]:archive(group) for k,group in groups.items()}
    c.inspect(uploads,sha)
    doc, text = form(sha,uploads)
    products = {'UPLOAD_ONLY/'+name:b for name,b in uploads.items()}
    products.update({'OSF_A_V2.txt':text,'field_map.json':pretty(doc),'INDEX.json':index})
    products['START.html']=filing_guide.render(doc,c.read((R/'schema.json').read_bytes()))
    products['manifest.json']=pretty(dict(
        design='issue-contrast-v2',status='UNFILED',authorized=dict.fromkeys(('file','acquire','measure'),False),
        design_sha256=c.DESIGN,index_sha256=sha,form_sha256=c.digest(text),files=len(entries),
        schema_id=doc['schema_id'],schema_sha256=c.read((R/'schema.json').read_bytes())['raw_sha256'],
        uploads={key:dict(file=name,sha256=c.digest(uploads[name])) for key,name in c.SLOTS.items()}))
    for name in AUTHOR:
        products[name]=(HERE/name).read_bytes()
    gates = dict.fromkeys(approval.KEYS)
    products['gate_catalog.json']=pretty(dict(required_evidence=dict(before_filing_A=gates)))
    products['approval-blank.json']=pretty(dict(index_sha256=sha,
        transcription_sha256=c.digest(text), evidence=gates))
    products['SHA256SUMS']=''.join(c.digest(b)+'  '+k+'\n' for k,b in sorted(products.items())).encode()
    return products


def release(files, *, kit=KIT, slots=c.SLOTS):
    return dict(status='UNFILED', schema_url=c.read((R/'schema.json').read_bytes())['source_url'],
                author_archive_sha256=c.digest(archive({kit+'/'+k:b for k,b in files.items()})),
                index_sha256=c.digest(files['INDEX.json']),logical_files=len(c.read(files['INDEX.json'])),
                form_sha256=c.digest(files['OSF_A_V2.txt']),uploads={
                    key:dict(file=name,sha256=c.digest(files['UPLOAD_ONLY/'+name]))
                    for key,name in slots.items()})


def write(folder, files, *, kit=KIT):
    """Never overwrite a working copy or include user-edited material in a bundle."""
    outer=folder.with_suffix('.zip')
    flat=archive({kit+'/'+k:b for k,b in files.items()})
    if folder.exists():
        found={f.relative_to(folder).as_posix() for f in folder.rglob('*') if not f.is_dir()}
        c.require(found==set(files) and not folder.is_symlink() and
                  not any(f.is_symlink() for f in folder.rglob('*')) and
                  all((folder/k).read_bytes()==b for k,b in files.items()),
                  'existing copy changed, choose a fresh --out')
    else:
        folder.mkdir(parents=True,exist_ok=False)
        for name,b in files.items():
            path=folder/name
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open('xb') as f:
                f.write(b)
    if outer.exists():
        c.require(not outer.is_symlink() and outer.read_bytes()==flat,'choose a new archive name')
    else:
        with outer.open('xb') as f:
            f.write(flat)
    print('Author ZIP',outer,c.digest(flat))
    print('Public index',c.digest(files['INDEX.json']))
    print('UNFILED. No permission, host verification or submission implied.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=DEFAULT)
    args=parser.parse_args()
    files=packet()
    c.require(release(files)==c.read((HERE/'release.json').read_bytes()), 'release changed')
    write(args.out,files)
