"""Build a local author copy. No login, update, upload or study launcher."""
import argparse
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile, ZipInfo, ZIP_STORED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
A = HERE.parent/'accelerated'
R = HERE.parent/'registration'
sys.path[:0]=[str(HERE),str(A)]
import check_public as c
import exposure
import verify as prior

SOURCES = {
    '344-42': {
        'accelerated':'RULES.md timeline.py COMMITMENT_B.md',
        'registration':'identity.json schema.json',
        'filing_a':'PUBLIC_GUIDE.md check_public.py'},
    '344-49': {
        'accelerated':'CAPTURE.md coverage_flow.py chronology.py',
        'registration':'duplicates.py revision.py test_revision.py test_duplicates.py',
        'filing_a':('ACQUISITION.md acquisition.py test_acquisition.py custody.py test_custody.py '
                    'ARCHIVE.md archive_check.py test_archive_check.py exposure.py PRIOR_USE.md')},
    '344-60': {
        'accelerated':'protocol.py',
        'filing_a':'MASKING.md masking.py test_masking.py artifacts.py synthetic.json vectors.py vectors.json'},
    '344-64': {
        'accelerated':'REVIEWERS.md ledger.py',
        'registration':'verdicts.py test_verdicts.py test_ledger.py',
        'filing_a':'PEOPLE.md',
        'experts':'contract.csv oracle.csv adjudication.csv impact.csv'},
    '344-68': {
        'accelerated':'estimands.py',
        'registration':'test_estimands.py',
        'filing_a':'ENDPOINTS.md'},
    '344-73': {
        'github':'design.py test_design.py',
        'registration':'paired.py test_paired.py',
        'filing_a':'test_public.py'}
}
DEFAULT = ROOT/'output/review/OSF-A'
AUTHOR = ('README.md','EVIDENCE_RU.md','PRIVATE_FORMS_RU.md','approval.py','check_public.py')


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


def replace(text,before,after):
    c.require(text.count(before)==1,'missing or ambiguous edit '+before[:80])
    return text.replace(before,after)


def edit(name, raw):
    """Wording specific to the filing copy. Preserve the accelerated draft."""
    if not name.endswith('.md'):
        return raw
    text=raw.decode()
    if name=='RULES.md':
        text=replace(text,'**Unfiled. No activity authorized.** This attachment operationalizes the [form](REGISTRATION.txt).',
                     'This attachment operationalizes the OSF A form. Filing alone authorizes no activity.')
        text=replace(text,'with `design_bytes` in [verify.py](verify.py)',
                     'as canonical UTF-8 JSON under [the public verification rules](../filing_a/PUBLIC_GUIDE.md)')
        text=replace(text,'A permitted replacement before access may fill an unissued role.',
                     'Allow at most one conflict substitution per role before any substantive judgment in that role, including recognition immediately after opening. The substitute must have no prior access to the case.')
        text=replace(text,'and appoint one replacement from the predeclared pool in locked order.',
                     'and appoint one eligible replacement in locked order only under the preceding substitution rule.')
        text=replace(text,'This yields the same first eligible rank as a full review in the absence of unknown decisions.',
                   'For a completed selection this gives the same first eligible rank as full review when all higher ranks have definitive dispositions.')
        text=replace(text,'is authorized by this draft','is authorized by filing alone')
        text=replace(text,'independently reviewed [acquisition specification](CAPTURE.md)',
                   '[acquisition specification](CAPTURE.md) subject to independent review before A')
        text=replace(text,'## Eligibility in order','''The [participant policy](../filing_a/PEOPLE.md), [prior-use rules](../filing_a/PRIOR_USE.md), [archive checks](../filing_a/ARCHIVE.md) and [acquisition procedure](../filing_a/ACQUISITION.md) are integral. No protocol decision is deferred to an unblinded analyst.

## Eligibility in order''')
    elif name=='REVIEWERS.md':
        text=replace(text,'(README.md)','(../filing_a/PEOPLE.md)')
    elif name=='ACQUISITION.md':
        text=replace(text,'[form](../accelerated/REGISTRATION.txt)','[package guide](PUBLIC_GUIDE.md)')
        text=replace(text,'**Unfiled, offline review copy. No acquisition has been authorized or performed.**',
                     '**Filing does not authorize acquisition.**')
    return text.encode()


def source_blobs():
    files={key:{} for key in c.SLOTS}
    for slot,sources in SOURCES.items():
        for group,names in sources.items():
            folder=HERE.parents[1]/'experts' if group=='experts' else HERE.parent if group=='github' else HERE.parent/group
            for name in names.split():
                f=folder/name
                c.require(f.is_file() and not f.is_symlink(),'missing material '+str(f))
                files[slot][f.relative_to(ROOT).as_posix()]=edit(name,f.read_bytes())
    spec=c.read((A/'manifest.json').read_bytes())
    files['344-42'][c.BASE+'accelerated/manifest.json']=prior.design_bytes(spec)
    files['344-49'][c.BASE+'filing_a/exposure-summary.json']=pretty(exposure.summary(ROOT))
    return files


def form(index, uploads):
    draft=c.read((A/'osf_answers.json').read_bytes())
    schema=c.read((R/'schema.json').read_bytes())['fields']
    r=draft['registration_responses']
    def change(n,a,b):
        k='344-'+str(n)
        r[k]=replace(r[k],a,b)
    change(14,'The authors must confirm the prior-access declaration before filing. ',
           'Prior access includes earlier study results and selected public project examples. ')
    change(14,'The authors must verify this history for all contributors. ',
           'The access history covers preparation of this protocol. ')
    change(14,'Reconcile external registrations before filing. No new task search under either proposal before that check and approval A.',
           'Reconciliation of prior filings is mandatory before A. The two designs cannot be chosen by yield.')
    change(83,'Report blinded human agreement before adjudication on categorical decisions with full two-rater tables and missing counts.',
             'During analysis, report agreement from the locked initial masked ratings before any adjudication or revision is applied to those ratings. Include two-rater tables and missing counts.')
    change(40,'No replacements or adjustments to A at B.', 'B cannot replace a selected task or alter A.')
    change(2,"How much does the selection rule improve on uniform file choice?",
           "What is the signed difference in violation risk relative to uniform file choice?")
    change(14,"The access history covers preparation of this protocol. ",
           "The static feasibility checks used synthetic strings, registry metadata and renderer source only. ")
    r['344-47']="""Use the 30 fixed repository IDs in identity.json, in panel order. No project substitutions, popularity or keyword filters. After A, recruitment approval, documented staffing, consent, access permissions and explicit acquisition authorization, obtain two independent paginated listings of all public pull requests ordered by creation. Reconcile IDs, ties, completeness and source gaps. An unresolved local coverage gap withholds that repository. A global stop before complete frame dispositions permits only a feasibility report.

Require issue creation before PR creation, followed by integration into the then-default branch and final closure explicitly attributed to that PR. The two creations, merge and closure must be in the historical interval. Do not use present links as proof of past resolution. Verify an issue-specific observable requirement affirmed by a documented maintainer before implementation. Lock dated text, edits, role evidence, the applicable API and full change history. Check both author and committer times for every implementation revision and all recovered push times. No candidate execution or model decision during selection.

Two curators check source evidence, prior exposure, single-file comparability, rights, isolation, redaction and context. Resolve duplicates and rank before masked contract review. Select the first eligible rank per repository. An unknown higher rank blocks lower ones. Freeze membership before independent test construction. Follow RULES.md, CAPTURE.md, ARCHIVE.md and ACQUISITION.md for the complete audit including missing histories. No contact with maintainers for labels."""
    r['344-55']="""All intervals are UTC [start, end). Archived issue and PR creation, merge and final closure fall in [2026-01-01, 2026-12-01), 334 days. Require signed access history, ethics, licenses, verified host and all other prerequisites in RULES.md before filing. Submit, secure approval, verify public access and reconcile attachments of registration A in [2027-01-01, 2027-01-18). Require separate permission for recruitment and lock consent, roles and workloads in [2027-01-18, 2027-02-01). Capture source records in [2027-02-01, 2027-02-15). Screen and lock membership in [2027-02-15, 2027-03-01). Independently construct, verify and seal tests in [2027-03-01, 2027-03-15).

Submit and verify a distinct linked public registration B in [2027-03-15, 2027-03-22). For both records the last verified milestone controls. No candidate runs or study calls before A, B and explicit measurement permission. Lock responses in [2027-03-22, 2027-03-25), test both files in [2027-03-25, 2027-03-29) and lock traces before masked impact review in [2027-03-29, 2027-04-12). Unmask and analyze only after all locks in [2027-04-12, 2027-04-19).

Stop each stage on completion, its deadline or any earlier resource, safety, permission, identity or logging stop in RULES.md. Respect lower service limits and stop on denial. Limits include 20,000 HTTP requests, 10 GiB compressed source material, 120 calls of at most 120 seconds, four accelerator hours with one further free hour reserved, eight test hours and 240 specialist-hours. No paid services, task pilots, model or host substitutions, repeats of launched or uncertain calls, or automatic extensions. Preserve permitted partial evidence and unknown positions. A missed gate cancels dependent work."""
    r['344-86']="""This separate study prospectively specifies the evaluation of existing public changes. It does not alter XQ6EU (10.17605/OSF.IO/XQ6EU) or authorize a loader experiment. Its archival window replaces the local future-event proposal before any sampling under this design. Historical outcomes are excluded. OpenAI Codex (GPT-6) assisted with the protocol, instruments, software, checks and packaging. No AI rating counts as independent evidence. Disclose all deviations and missing stages even in a feasibility-only report.

The six attachments form one package. Extract them together. INDEX.json in A01 commits to the logical files using canonical UTF-8 JSON. Exclude the index itself, this form, its transcription and dependent receipts. Keep all signed private decisions and any commitments to restricted evidence in separate custody. Release only authorized material.

INDEX.json SHA-256 """ + index + "\n" + "\n".join(n+" "+c.digest(uploads[n]) for n in c.SLOTS.values())
    c.require(prior.form(draft,schema)=={'344-4':11,'344-17':23,'344-27':28,'344-32':36},
              'OSF classifications changed')
    for key,field in schema.items():
        if field['type']=='file-input':
            r[key]=[c.SLOTS[key]]
        if field['type']=='long-text-input':
            c.require(0<len(r[key])<2500,'editorial length check '+key)
    for lo,hi in c.read((A/'manifest.json').read_bytes())['dates_utc_exclusive_ends'].values():
        c.require(f'[{lo}, {hi})' in r['344-55'], 'calendar mismatch')
    text=prior.text_form(draft,schema).decode()
    text=replace(text,'UNFILED DRAFT FOR AUTHOR REVIEW\nNo new registration, recruitment or measurement authorized.',
        'OSF A | LOCAL TRANSCRIPTION ONLY | NO AUTHORIZATION\nUse the title, description and tags below. Match the 29 answers by question label.\nSelect the matching categorical options. For file fields upload the named ZIP from UPLOAD_ONLY.')
    return draft,text.encode()


def packet():
    prior.verify()
    sets=source_blobs()
    entries={name:c.digest(b) for group in sets.values() for name,b in group.items()}
    c.require(len(entries)==sum(map(len,sets.values())),'duplicate payload')
    index=c.canonical(entries)
    sha=c.digest(index)
    sets['344-42'][c.INDEX]=index
    uploads={c.SLOTS[key]:archive(group) for key,group in sets.items()}
    c.inspect(uploads,sha)
    doc,text=form(sha,uploads)
    products={'UPLOAD_ONLY/'+name:b for name,b in uploads.items()}
    products.update({'OSF_A.txt':text,'field_map.json':pretty(doc),'INDEX.json':index})
    for name in AUTHOR:
        products[name]=(HERE/name).read_bytes()
    gates=c.read((A/'manifest.json').read_bytes())['required_evidence']
    products['gate_catalog.json']=pretty(dict(required_evidence=gates))
    products['approval-blank.json']=pretty(dict(
        index_sha256=sha, transcription_sha256=c.digest(text),
        evidence=gates['before_filing_A']))
    products['SHA256SUMS']=''.join(c.digest(b)+'  '+k+'\n' for k,b in sorted(products.items())).encode()
    return products


def write(folder, files):
    """Never overwrite a working copy or include user-edited material in a bundle."""
    outer=folder.with_suffix('.zip')
    flat=archive({'OSF-A/'+k:b for k,b in files.items()})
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
    write(args.out,packet())
