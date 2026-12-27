"""Verify six proposed OSF A uploads using only the standard library. No extraction."""
import argparse
from hashlib import sha256
import io
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZipFile, ZIP_STORED

SLOTS = {
    '344-42': 'V201_Design.zip', '344-49': 'V202_Sources.zip',
    '344-60': 'V203_Displays.zip', '344-64': 'V204_Measurement.zip',
    '344-68': 'V205_Indices.zip', '344-73': 'V206_Analysis.zip'
}
INDEX = 'INDEX.json'
BASE = 'research_review/v2/'
DESIGN = 'f1bad2c3320549231000201501865c940787247acaf47992c14035d71ab5e56f'
SCHEMA = '42d4dda7e1f302bceda38ad64c699764844e8e9e239f3609a188881c969a7dc6'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(b):
    return sha256(b).hexdigest()


def canonical(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False,
                      allow_nan=False).encode()


def unique(pairs):
    data = {}
    for k,v in pairs:
        require(k not in data,'duplicate key '+k)
        data[k] = v
    return data


def read(b):
    return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:require(False,x))


def inspect(uploads, expected):
    """Verify logical attachments across the six transports against the OSF text."""
    require(set(uploads)==set(SLOTS.values()),'wrong upload set')
    members, seen, data = {}, set(), None
    for name,body in uploads.items():
        require(len(body)<2**21,'unexpected archive size')
        with ZipFile(io.BytesIO(body)) as z:
            require(0<len(z.infolist())<=80,'member count')
            for entry in z.infolist():
                key=entry.filename
                path=PurePosixPath(key)
                require(key.casefold() not in seen and key==path.as_posix() and
                        key==entry.orig_filename and not path.is_absolute() and '..' not in path.parts
                        and re.fullmatch('[A-Za-z0-9_./-]+',key) and not entry.is_dir() and
                        entry.external_attr>>16==0o100644 and entry.compress_type==ZIP_STORED and
                        entry.file_size<500000,'invalid member '+key)
                seen.add(key.casefold())
                b=z.read(entry)
                b.decode('utf8')
                if key==INDEX:
                    require(name==SLOTS['344-42'],'misplaced public index')
                    data=b
                else:
                    require((key.startswith((BASE,'research_review/power/')) or key in ('research_review/POWER_RESULTS.csv','research_review/POWER_ANALYSIS.md')) and 'PRIVATE' not in key,'unexpected file')
                    members[key]=b
    require(data is not None and digest(data)==expected, 'index differs from 344-86')
    require(data==canonical({k:digest(v) for k,v in members.items()}),'attachment set mismatch')
    design=members[BASE+'design.json']
    require(digest(design)==DESIGN and design==canonical(read(design)), 'design mismatch')
    require(digest(members[BASE+'schema.json'])==SCHEMA,'wrong OSF schema')
    for key,b in members.items():
        if key.endswith('.md'):
            for ref in re.findall(r'\]\(([^)]+)\)', b.decode()):
                if ref.startswith('https://'):
                    continue
                import posixpath
                target=posixpath.normpath(posixpath.join(posixpath.dirname(key),ref))
                require(target in members,'broken attachment reference in '+key+' to '+ref)
    return members


def schema_check(raw, projection):
    """Fail closed on changed fields, labels, required flags, choices or source bytes."""
    live=read(raw)['data']
    attrs=live['attributes']
    blocks=attrs['schema']['blocks']
    require(live['id']==projection['schema_id'] and attrs['name']==projection['name'] and
            attrs['schema_version']==projection['version']==attrs['schema']['version']==4 and
            attrs['active'] is True, 'registration template changed')
    positions={int(k.split('-')[1]):v for k,v in projection['fields'].items()}
    require({i for i,b in enumerate(blocks) if b['block_type'].endswith('-input')}==
            set(positions) and len(positions)==29,'input positions')
    for i,field in positions.items():
        block=blocks[i]
        label=blocks[i-1].get('display_text') or positions[i-2]['label']+' — File upload'
        require(block['block_type']==field['type'] and block['required'] is field['required']
                and field['label']==label, 'changed field '+str(i))
        opts={}
        for j in range(i+1,len(blocks)):
            if blocks[j]['block_type']!='select-input-option':
                break
            opts[str(j)]=digest(blocks[j]['display_text'].encode())
        require(opts==field.get('options',{}),'option drift')
    require(digest(raw)==projection['raw_sha256'],'schema bytes changed, review required')
    return digest(raw)


def directory(folder, expected):
    paths=list(folder.iterdir())
    require(all(p.is_file() and not p.is_symlink() and p.stat().st_size<2**21 for p in paths),
            'six regular files required')
    return inspect({f.name:f.read_bytes() for f in paths},expected)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('uploads',type=Path)
    parser.add_argument('index_sha256',help='copy from the separately stored field 344-86')
    parser.add_argument('--schema',type=Path,help='optional exact public OSF API response bytes')
    args=parser.parse_args()
    result=directory(args.uploads,args.index_sha256)
    if args.schema:
        print('Schema match',schema_check(args.schema.read_bytes(),
                                           read(result[BASE+'schema.json'])))
    print('Six archives and',len(result),'logical files verified. No authorizations inferred.')
