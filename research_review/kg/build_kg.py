"""Build only an offline KG proposal from the pinned, unfiled December 27 release."""
import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parent / 'v2'
sys.path[:0] = [str(HERE), str(V2)]
import build as old
import clearance

c = old.c
KIT = 'OSF-A-v2-KG'
DEFAULT = old.ROOT / 'output/review' / KIT
ORIGINAL = '817f41a1cfd2955e16c046720e143a5a3b529238ada64158df303956d5722ea1'
SLOTS = {k: ('KG_' + v if k in ('344-42','344-49','344-68') else v)
         for k,v in c.SLOTS.items()}
KEY_CHANGES = {
    'institutional_decision_and_privacy':'filing_ethics_and_privacy',
    'source_rights_and_limits':'filing_rights_and_limits',
    'resources_and_feasibility':'conditional_resource_plan'
}
BEFORE = [KEY_CHANGES.get(k,k) for k in old.approval.KEYS]


def once(text, before, after):
    c.require(text.count(before) == 1, 'unexpected base text '+before[:50])
    return text.replace(before,after)


def minimize(spec):
    """Preserve the equivalence relation used for the owner sensitivity analysis."""
    groups = {}
    for row in spec['roster']:
        owner = row.pop('github').split('/')[0].casefold()
        row['owner_group'] = groups.setdefault(owner, f'owner-{len(groups)+1:02}')
    spec['filing_variant'] = 'A-KG'
    return spec


def materials():
    groups = old.members()
    design = groups['344-42']
    spec = minimize(c.read(design[c.BASE+'design.json']))
    design[c.BASE+'design.json'] = c.canonical(spec)
    pin = c.digest(design[c.BASE+'design.json'])
    checker = once(design[c.BASE+'check_public.py'].decode(), c.DESIGN, pin)
    for field,filename in SLOTS.items():
        if filename != c.SLOTS[field]:
            checker = once(checker,c.SLOTS[field],filename)
    design[c.BASE+'check_public.py'] = checker.encode()
    for name in ('clearance.py','CONDITIONS.md'):
        design[c.BASE+name] = (HERE/name).read_bytes()

    def edit(slot, filename, before, after):
        files = groups['344-'+slot]
        path = c.BASE+filename
        files[path] = once(files[path].decode(),before,after).encode()

    edit('42','STUDY.md','**Proposed OSF A · issue-contrast-v2.**',
         '**Proposed OSF A · issue-contrast-v2 · KG variant.** See [conditions](CONDITIONS.md) before considering any activity.')
    edit('42','LOCKS.md',
         'On 27 December 2026 the unfiled draft was revised solely to allow earlier submission of A. Use actual timestamps. All author decisions must precede submission.',
         'The KG proposal retains the 27 December opening. Use actual timestamps. Obtain all A-specific decisions before submission and meet every other requirement before the activity it governs.')
    edit('42','LOCKS.md',
         'Before submission check author identities and roles, rights, licensing, funding, attribution, prior research exposure, ability to meet the ceilings, local institutional determination and all applicable platform and privacy requirements. Obtain the responsible determination on whether ethics review or other approval is required for public artifacts.',
         'Apply [CONDITIONS.md](CONDITIONS.md) at each stage. Before A clear the protocol itself and sign the disclosure and prior-access register. The proposed investigator has no affiliated institution. Establish any applicable obligations at planning and filing, including any required formal review. Before acquisition establish and document the responsible determination on research review, privacy and permissions for the proposed data and verify free resources. Never defer a legally required earlier step.')
    edit('49','SOURCES.md',
         'Use the proposed public paths and numeric IDs in [provenance.FRAME](provenance.py).',
         'After all [clearances](CONDITIONS.md), resolve the same historical paths from the restricted pre-A roster and verify the exact IDs in [provenance.FRAME](provenance.py). Never substitute another repository. No live lookup to prepare A.')
    edit('68','strata.md','Repository owner segment in the frozen roster.',
         'Use owner_group in design.json. Codes are assigned in first-appearance order to the case-folded owner segments of the frozen roster. Do not refit groups from live ownership.')
    return groups,pin


def responses():
    doc = c.read((V2/'answers.json').read_bytes())
    r = doc['registration_responses']
    r['344-14'] = once(r['344-14'],
        'This prospective evaluation is an alternative to earlier local plans, including a full-file draft without expert ratings. Confirm actual prior filings, searches, pilot work and access by all contributors before filing. Retain one signed plan and exclusion register before case lookup.',
        'This is the KG variant of an unfiled plan. It supersedes earlier drafts only if selected before filing. The independent author reports no additional case searches, pilot or filings for this study beyond the previous work disclosed here. Sign one plan and a prior-access and exclusion register before A.')
    r['344-55'] += (
        '\n\nA-KG registers a conditional protocol. Before A resolve any duties applicable to planning and archiving these materials. Before case access and by the exclusive end of preparation, document ethics and AI obligations, privacy and indirect notice, source rights, data protection and an authorized free site. Require separate written acquisition permission last. No contact with contributors. Unresolved conditions mean no acquisition and a report of non-initiation, with eligibility unknown. Follow CONDITIONS.md. No deferred legal duty, replacement cohort or extension.')
    r['344-86'] = once(r['344-86'],'INDEX.json in V201','INDEX.json in KG_V201')
    r['344-86'] += (
        '\n\nIndependent researcher based in Kyrgyzstan. No funding or competing interests reported. No ethics exemption or allocation of hardware is claimed. This variant distinguishes approval to archive the plan from evidence required to start the study. Use a permitted no-fee open-access route for resulting publications. Do not release raw GitHub texts, test files or personal profiles. Owner group codes preserve the historical partition. Project identifiers remain linkable.')
    return old.pretty(doc)


def packet():
    base = old.packet()
    c.require(old.release(base)['author_archive_sha256'] == ORIGINAL, 'base version changed')
    groups,pin = materials()
    entries = {path:c.digest(data) for group in groups.values() for path,data in group.items()}
    c.require(len(entries)==sum(map(len,groups.values())), 'duplicate logical path')
    index = c.canonical(entries)
    sha = c.digest(index)
    groups['344-42'][c.INDEX] = index
    uploads = {SLOTS[k]:old.archive(group) for k,group in groups.items()}
    doc,form = old.form(sha,uploads,answers=responses(),slots=SLOTS,edition='v2-KG')
    items = {'UPLOAD_ONLY/'+k:v for k,v in uploads.items()}
    items.update({'INDEX.json':index,'field_map.json':old.pretty(doc),'OSF_A_V2.txt':form,
                  'check_public.py':groups['344-42'][c.BASE+'check_public.py']})
    meta = c.read(base['manifest.json'])
    meta.update(filing_variant='A-KG',design_sha256=pin,index_sha256=sha,files=len(entries),
                form_sha256=c.digest(form),uploads={k:dict(file=n,sha256=c.digest(uploads[n]))
                    for k,n in SLOTS.items()})
    items['manifest.json'] = old.pretty(meta)
    items['gate_catalog.json'] = old.pretty(dict(required_evidence=dict(
        before_filing_A=dict.fromkeys(BEFORE),before_acquisition=dict.fromkeys(clearance.CHECKS))))
    items['approval-blank.json'] = old.pretty(dict(index_sha256=sha,
        transcription_sha256=c.digest(form),evidence=dict.fromkeys(BEFORE)))
    checker = base['approval.py'].decode()
    for a,b in KEY_CHANGES.items():
        checker = once(checker,a,b)
    checker = once(checker, "source['design']=='issue-contrast-v2'",
                   "source['design']=='issue-contrast-v2' and source['filing_variant']=='A-KG'")
    items['approval.py'] = checker.encode()
    for name in ('AUTHOR_DECISIONS.md','REGISTRATION_CHECKLIST.md','README_RU.md'):
        items[name] = (HERE/name).read_bytes()
    # The transcription exists only inside the generated bundle.
    items['README_RU.md'] = once(items['README_RU.md'].decode(),
        'английский текст `OSF_A_V2.txt` из авторского комплекта',
        '[английский текст](OSF_A_V2.txt)').encode()
    items['STATISTICAL_JUSTIFICATION.md'] = base['STATISTICAL_JUSTIFICATION.md']
    items['CONDITIONS.md'] = (HERE/'CONDITIONS.md').read_bytes()
    items['clearance.py'] = (HERE/'clearance.py').read_bytes()
    schema = c.read((old.R/'schema.json').read_bytes())
    html = old.filing_guide.render(doc,schema).decode().replace('OSF A v2 ·','OSF A v2-KG ·')
    html = once(html,'</header>', '</header><aside><strong>Локальная редакция KG. Требуется решение автора.</strong> '
                'Сохранённый в OSF черновик содержит предыдущую версию. При выборе KG замените ответы 14, 55 и 86 и вложения 42, 49 и 68 по <a href="REGISTRATION_CHECKLIST.md">памятке</a>. '
                'Не подавайте обе версии. Доступ к данным закрыт.</aside>')
    items['START.html'] = html.encode()
    items['SHA256SUMS'] = ''.join(c.digest(v)+'  '+k+'\n' for k,v in sorted(items.items())).encode()
    return items


def release(files):
    return old.release(files,kit=KIT,slots=SLOTS)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=DEFAULT)
    args=parser.parse_args()
    files=packet()
    c.require(release(files)==c.read((HERE/'release.json').read_bytes()),'KG release drift')
    old.write(args.out,files,kit=KIT)
