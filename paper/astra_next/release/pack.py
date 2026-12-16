"""Build deterministic, local review copies from a bounded repository inventory."""
import argparse
import gzip
import json
from io import BytesIO
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tempfile
import zipfile
import zlib

from PIL import Image
from pypdf import PdfReader

from ..record import ROOT, check, digest, obj_hash
from ..integrity.check import rosters
from ..integrity.links import inspect_links

BASE = ROOT.parents[1]
HERE = ROOT/'release'
BUNDLES = ROOT/'output/bundles'
FOLDER = ROOT.relative_to(BASE).as_posix()
PREVIOUS = {
    "anonymous":"0c3e3ee4bde890c96083028e3b6cae5639274579afa901b73741d82db558e447",
    "authors":"6a61a4484cfde0cfd7bd9db723d164575277c5e682213c09f501e19fef49607f",
}
ALLOWED = set("py md json jsonl gz txt pdf tex src html cjs mjs js c cc png svg in csv tsv bib sha256".split())
OMIT = {"release","review","press","talk","pitch","letters","private","submission","tmlr"}
NAMED = {"article/authors.txt","article/study.tex","article/study.md","output/pdf/study.pdf"}
PATHS = re.compile(r"(?<![a-zA-Z])(?:/Users/[^ \t\n'\x22\]/]+/|/home/[^ \t\n'\x22\]/]+/|/private/(?:tmp|var)/[^ \n'\x22]+|[A-Z]:\\Users\\|file://[^/ ]*/\w)",re.I)
ADDRESS = re.compile(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b")
BLIND = re.compile(r"(?i)Zakirov|Iosifova|Kramich|Imranqsl212|AiResearch\b|imranmzakirov|Nuriya I|Nuriia I|Imran Z|Anna Kram")
STAMP = (2026,12,15,0,0,0)


def filename(name):
    p = PurePosixPath(name)
    check(bool(p.parts) and not p.is_absolute() and p.as_posix()==name
          and all(not s.startswith('.') for s in p.parts) and '\\' not in name and ':' not in name
          and '\n' not in name and '\r' not in name and '\0' not in name, 'unexpected member '+name)
    check(not set(p.parts).intersection(('__pycache__','node_modules','venv')), 'local state')
    check(p.name in {'Makefile','SHA256SUMS','CITATION.cff'} or p.suffix[1:] in ALLOWED, 'file type '+name)


def text_data(key,raw):
    check(not zipfile.is_zipfile(BytesIO(raw)), 'nested archive '+key)
    if key.endswith('.gz'):
        check(raw[:3]==b'\x1f\x8b\x08' and raw[3]==0, 'unexpected gzip flags '+key)
        decoder = zlib.decompressobj(31)
        data = decoder.decompress(raw)
        check(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail, 'nested gzip '+key)
        check(key.endswith(('.json.gz','.jsonl.gz')), 'unrecognized compressed document')
        return data.decode('utf-8')
    if key.endswith('.png'):
        with Image.open(BytesIO(raw)) as image:
            check(image.format=='PNG' and image.n_frames==1, 'unexpected image')
            text = str(image.info)
            image.verify()
        return text
    if key.endswith('.pdf'):
        pdf = PdfReader(BytesIO(raw))
        check(not pdf.is_encrypted and not pdf.attachments, 'unexpected PDF attachment')
        pieces = [str(pdf.metadata),str(pdf.outline),str(pdf.xmp_metadata)]
        root = pdf.trailer['/Root']
        action = root.get('/OpenAction')
        fit = (isinstance(action,list) and len(action)==2 and action[1]=='/Fit'
               and action[0]==pdf.pages[0].indirect_reference)
        check((action is None or fit) and '/AA' not in root, 'PDF action '+key)
        if '/Metadata' in root:
            pieces.append(root['/Metadata'].get_data().decode('utf-8','replace'))
        for page in pdf.pages:
            pieces.append(page.extract_text())
            for obj in page.annotations or []:
                ann = obj.get_object()
                act = ann.get('/A',{})
                pieces += [str(ann.get(k,'')) for k in ('/Contents','/T','/Subj','/NM')]
                if act:
                    act = act.get_object() if hasattr(act,'get_object') else act
                    check(str(act.get('/S','')) in ('/GoTo','/URI'), 'active annotation '+key)
                    if '/URI' in act:
                        link = str(act['/URI'])
                        check(link.startswith(('http://','https://')), 'external link type')
                        pieces.append(link)
        return '\n'.join(pieces)
    return raw.decode('utf-8')


def audit(files, blind):
    count,fragments = inspect_links(files,files.__getitem__)
    print("Local Markdown destinations",count,"including",fragments,"fragments",flush=True)
    check(len(files)==len({k.casefold() for k in files}), 'case collision')
    for name,data in files.items():
        filename(name)
        text = name+'\n'+text_data(name,data)
        folded = text.casefold()
        for label,pattern in [('machine path',PATHS),('mail address',ADDRESS),('byline',BLIND)]:
            if pattern is ADDRESS and '@' not in text:
                continue
            if pattern is PATHS and not any(part in folded for part in ('/users/','/home/','/private/',':\\users\\','file://')):
                continue
            if pattern is BLIND and not blind:
                continue
            match = pattern.search(text)
            check(not match, f"inspect {label} in {name}")
    if blind:
        check(not any(FOLDER+'/'+k in files for k in NAMED),'named files in blind review')
    else:
        check(all(FOLDER+'/'+k in files for k in NAMED),'missing named sources')
    for name in ('article/blind.tex','article/blind.md','output/pdf/blind.pdf','article/article.bib'):
        check(FOLDER+'/'+name in files,'missing document '+name)


def sums(files):
    return ''.join(digest(data)+'  '+key+'\n' for key,data in sorted(files.items())).encode()


def previous(label):
    data = (ROOT.parent/'astra/dist'/(label+'.zip')).read_bytes()
    check(digest(data)==PREVIOUS[label],'historical packet changed')
    with zipfile.ZipFile(BytesIO(data)) as z:
        files = {k:z.read(k) for k in z.namelist()}
        check(len(files)==len(z.namelist()),'historical member duplication')
    recorded = files.pop('SHA256SUMS')
    check(recorded==sums(files),'previous hashes')
    files['paper/astra/REVIEW.md'] = files.pop('README.md')
    # The earlier README linked this small receipt, omitted from that ZIP.
    # Supply its tracked copy without modifying any earlier member.
    path = 'paper/astra/demo/browser-test.txt'
    data = (BASE/path).read_bytes()
    check(path not in files and digest(data)=='1f7b0064909f3dc1748626a256f398f81afcc0b8cbba3edacecdd094b0c6de2f',
          'historical browser test receipt')
    files[path] = data
    return files


def sealed_members(files):
    """Reject unpaired or stale trial archives in both interim and final packages."""
    suffixes = {"events.jsonl.gz","seal.json"}
    batches = set()
    for name in files:
        path = PurePosixPath(name)
        if not name.startswith(FOLDER+"/") or path.name not in suffixes:
            continue
        rel = path.relative_to(FOLDER)
        if rel.parts[0]=="runs" or rel.parts[1:2]==("rosters",):
            batches.add(str(path.parent)+"/")
    for folder in sorted(batches):
        for file in (*sorted(suffixes),"freeze.json","plan.jsonl.gz"):
            check(folder+file in files,"incomplete packet roster "+folder+file)
        head = json.loads(files[folder+"freeze.json"])
        check(head["wave"]==PurePosixPath(folder).name,"misplaced roster "+folder)
        plan = gzip.decompress(files[folder+"plan.jsonl.gz"])
        check(digest(plan)==head["plan_sha256"] and len(plan.splitlines())==head["count"],
              "packet schedule changed "+folder)
        data = gzip.decompress(files[folder+"events.jsonl.gz"])
        seal = json.loads(files[folder+"seal.json"])
        check(seal==dict(freeze=obj_hash(head),events=digest(data),count=head["count"]),
              "receipt drift "+folder)
    return len(batches)


def coverage_note(files, n_closed, final=False):
    """Count just assignment rosters, excluding the sealed laboratory examples."""
    def groups(suffix):
        out = {"core":set(), "modules":set(), "extra":set()}
        for key in files:
            if not key.startswith(FOLDER+"/") or not key.endswith("/"+suffix):
                continue
            p = PurePosixPath(key).relative_to(FOLDER)
            if len(p.parts)==3 and p.parts[0]=="runs":
                group = "modules" if p.parent.name.startswith("modules_") else "core"
            elif len(p.parts)==4 and p.parts[1]=="rosters":
                group = "extra"
            else:
                continue
            out[group].add(str(p.parent))
        return out
    plans, seals = groups("freeze.json"), groups("seal.json")
    planned = {k:len(v) for k,v in plans.items()}
    closed = {k:len(v) for k,v in seals.items()}
    total = sum(planned.values())
    check(planned==dict(core=25,modules=2,extra=24) and n_closed==sum(closed.values())
          and all(seals[k]<=plans[k] for k in plans), "unexpected roster scope")
    headers = []
    for folder in sorted(set.union(*plans.values())):
        stem = FOLDER+"/"+folder+"/"
        header = json.loads(files[stem+"freeze.json"])
        check(header["wave"]==PurePosixPath(folder).name and stem+"plan.jsonl.gz" in files,
              "unpaired schedule "+folder)
        headers.append(header)
    assignments = sum(h["count"] for h in headers)
    budget = sum(h["maximum_output_tokens"] for h in headers)
    check(len({h["wave"] for h in headers})==total and (assignments,budget)==(50060,5086528),
          "roster reservations")
    note = (f"The [{total} scheduled rosters](paper/astra_next/disposition/series.md) "
            f"list {assignments:,} assignments including conditional work. This copy contains "
            f"{n_closed} sealed rosters ({closed['core']}/{planned['core']} required, "
            f"{closed['modules']}/{planned['modules']} modules and "
            f"{closed['extra']}/{planned['extra']} additional).")
    if not final:
        return note+" A missing journal by itself does not establish zero dispatches."
    ledger = json.loads(files[FOLDER+"/retirement/final.json"])
    c = ledger["combined"]
    check((ledger["assigned_rosters"],ledger["sealed_rosters"])==(total,n_closed) and
          (c["assigned"],c["max_output_tokens"])==(assignments,budget) and
          c["assigned"]==c["received"]+c["no_record"]+c["unresolved"],
          "terminal roster accounting")
    return (note+f" The [final ledger](paper/astra_next/retirement/final.json) records "
            f"{c['received']:,} replies, {c['no_record']:,} assignments without dispatch records "
            f"and {c['unresolved']:,} unresolved sends.")


def study(label,preview):
    blind = label=='anonymous'
    included = previous(label)
    check(not preview or not (ROOT/'output/bundles/preview').exists(), 'preview inside release')
    # The Git index supplies only a path allowlist. No repository metadata enters a packet.
    paths = subprocess.check_output(['git','ls-files','-z','--',FOLDER],cwd=BASE)
    for key in paths.decode().split('\0'):
        if not key:
            continue
        rel = PurePosixPath(key).relative_to(FOLDER)
        top = rel.parts[0]
        if top in OMIT or (top=='output' and rel.parts[1]!='pdf'):
            continue
        if top in ('bridge','reissue','migrations','pivots','identity','wording','full_rows','compact','menu_order','dual_tally','three_cards') and rel.parts[1]=='rosters' and rel.name=='events.jsonl':
            continue
        if top=='runs' and len(rel.parts)>2 and rel.parts[2] not in (
                'plan.jsonl.gz','freeze.json','events.jsonl.gz','seal.json'):
            raise ValueError('non-archival run file')
        if rel.name in ('.gitignore','.gitattributes') or blind and rel.as_posix() in NAMED:
            continue
        src = BASE/key
        check(src.resolve().is_relative_to(ROOT) and not src.is_symlink() and src.is_file(),'source '+key)
        content = src.read_bytes()
        if blind and rel.as_posix()=='article/README.md':
            content = content.replace(b'(study.md)',b'(blind.md)').replace(b'(study.tex)',b'(blind.tex)')
        check(key not in included,'duplicate member')
        included[key] = content
    if not blind:
        included["CITATION.cff"] = (BASE/"CITATION.cff").read_bytes()
    n_closed = sealed_members(included)
    notice = ("**Development copy.** "
              "Active collection logs are excluded. The final disposition remains open." if preview else
              "**Local review edition.** The supplementary methods and results are in the "
              "[supplement](paper/astra_next/output/pdf/supplement.pdf).")
    notice += " "+coverage_note(included,n_closed,final=not preview)
    if not preview:
        ext = json.loads(included[FOLDER+"/binding/results.json"])
        check(len(ext)==10 and sum(x["usage"]["responses"] for x in ext.values())==2640,
              "new study inventory")
        closed = json.loads(included[FOLDER+"/binding/closure.json"])
        prefix = gzip.decompress(included[FOLDER+"/binding/runs/release_c/prefix.jsonl.gz"])
        check(digest(prefix)==closed["release_c"]["events"] and closed["release"]==
              dict(planned=3600,received=2670,unresolved=1,unstarted=929),"partial release accounting")
        for key,record in ext.items():
            folder=FOLDER+"/binding/runs/"+key+"/"
            seal=json.loads(included[folder+"seal.json"])
            head=json.loads(included[folder+"freeze.json"])
            data=gzip.decompress(included[folder+"events.jsonl.gz"])
            check(seal==dict(freeze=obj_hash(head),events=digest(data),count=record["usage"]["responses"])
                  and head["plan_sha256"]==digest(gzip.decompress(included[folder+"plan.jsonl.gz"])),
                  "binding study seal")
        notice += (" A separate [release study](paper/astra_next/binding/results.md) contains "
                   "2,400 matched release replies, 270 partial-roster replies and 240 synthetic development replies.")
    verification = ("This development check tests the controls and table sources. The complete-results "
                    "command requires closed experiments." if preview else
                    "This checks every file and replays the measurements from the archived responses. "
                    "The final tables and the recorded counts must agree.")
    start = (HERE/'start.md').read_text().replace('@notice',notice).replace('@verification',verification)
    included['README.md'] = start.replace('@edition','blind' if blind else 'study').replace(
        '@flag',' --quick' if preview else '').encode()
    for key in rosters():
        for member in ('plan.jsonl.gz','freeze.json'):
            check(FOLDER+'/runs/'+key+'/'+member in included, 'missing run artifact '+key+'/'+member)
    from ..migration_usage import PLAN_PATHS
    from ..pivots.usage import PATHS
    from ..identity.usage import PATHS as IDENTITY_PATHS
    from ..wording.usage import PATHS as WORDING_PATHS
    from ..full_rows.usage import PATHS as ROWS_PATHS
    from ..compact.usage import PATHS as COMPACT_PATHS
    from ..menu_order.usage import PATHS as MENU_PATHS
    from ..dual_tally.usage import PATHS as DUAL_PATHS
    from ..three_cards.usage import PATHS as SIX_PATHS
    from ..retirement.close import gate
    check(all(FOLDER+'/'+p in included for p in SIX_PATHS),'missing three-card roster')
    check(all(FOLDER+'/'+p in included for p in DUAL_PATHS),'missing equivalent counts roster')
    check(all(FOLDER+'/'+p in included for p in MENU_PATHS),'missing action order roster')
    check(all(FOLDER+'/'+p in included for p in COMPACT_PATHS),'missing compact roster')
    check(all(FOLDER+'/'+p in included for p in ROWS_PATHS),'missing complete history roster')
    check(all(FOLDER+'/'+p in included for p in PATHS),'missing interaction roster')
    check(all(FOLDER+'/'+p in included for p in IDENTITY_PATHS),'missing identity roster')
    check(all(FOLDER+'/'+p in included for p in WORDING_PATHS),'missing order roster')
    check(all(FOLDER+"/"+p in included for p in PLAN_PATHS), "missing release-pair roster")
    if not preview:
        for relative in gate()[1]:
            check(FOLDER+'/'+relative in included,'missing release evidence '+relative)
        check(FOLDER+'/output/pdf/supplement.pdf' in included,'missing supplement')
    audit(included,blind)
    included['SHA256SUMS'] = sums(included)
    return included


def encode(files):
    stream = BytesIO()
    with zipfile.ZipFile(stream,'w') as z:
        for key,raw in sorted(files.items()):
            entry = zipfile.ZipInfo(key,STAMP)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            z.writestr(entry,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    return stream.getvalue()


def verify(data,blind,preview,again=True):
    with zipfile.ZipFile(BytesIO(data)) as z:
        names = z.namelist()
        check(names==sorted(set(names)) and not z.comment,'duplicate or noncanonical packet')
        files = {}
        for e in z.infolist():
            filename(e.filename)
            check(not e.comment and not e.extra and e.date_time==STAMP and e.external_attr>>16==0o100644,
                  'metadata '+e.filename)
            files[e.filename] = z.read(e)
        check(files.pop('SHA256SUMS')==sums(files),'wrong review checksum')
        if again:
            audit(files,blind)
        with tempfile.TemporaryDirectory() as tmp:
            z.extractall(tmp)
            env={"LC_ALL":"C","PYTHONNOUSERSITE":"1","PYTHONUTF8":"1","PYTHONHASHSEED":"123"}
            args=[sys.executable,'-B','-S','-m','paper.astra_next.replay']
            if preview:
                args.append('--quick')
            subprocess.run(args,cwd=tmp,check=True,env=env)
            if preview:
                subprocess.run(args[:-1]+['--design'],cwd=tmp,check=True,env=env)
            subprocess.run([sys.executable,'-B','-S','-m','paper.astra.replay'],cwd=tmp,check=True,env=env)
    return len(names)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--preview',type=Path,help='Private destination for an interim build')
    p.add_argument('--verify',action='store_true',help='Verify delivered archives and compare to checkout')
    p.add_argument('--edition',choices=('authors','anonymous'))
    args = p.parse_args()
    preview = args.preview is not None
    destination = args.preview.resolve() if preview else BUNDLES
    check(not preview or not destination.is_relative_to(ROOT),'keep interim proofs private')
    directory = destination
    directory.mkdir(exist_ok=True,parents=True)
    ledger = {}
    for label in ([args.edition] if args.edition else ('anonymous','authors')):
        target = directory/(label+'.zip')
        files = study(label,preview)
        generated = encode(files)
        data = target.read_bytes() if args.verify else generated
        check(data==generated,'delivered packet differs from assembled contents')
        count = verify(data,label=='anonymous',preview,again=args.verify)
        if not args.verify:
            with tempfile.NamedTemporaryFile(dir=directory,delete=False) as tmp:
                tmp.write(data)
            Path(tmp.name).replace(target)
            check(data==target.read_bytes(),'write mismatch')
        ledger[target.name] = digest(data)
        print(target.name,count,len(data),ledger[target.name],flush=True)
    if not args.edition:
        manifest = directory/'SHA256SUMS'
        content = ''.join(d+'  '+n+'\n' for n,d in sorted(ledger.items()))
        if not args.verify:
            manifest.write_text(content)
        check(manifest.read_text()==content,'release digest mismatch')


if __name__=='__main__':
    main()
