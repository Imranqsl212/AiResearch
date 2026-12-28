"""Read local pinned bytes only. No execution, download, inference or approval."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import re
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import masking as m
from test_masking import task
sys.path.pop(0)

HEADER_SIZE = 3939969
HEADER = '9ece7805eddd08707aebe2e5b5e3d5eb14340ee24b5c303dbe7b935bddd3f6bb'
RENDERER = '86d7d2cc021fb5768acefaff8b5be0f715d78b350e2ce1194a4587b39a2c53a0'
DESIGN = 'd2826a5ab1ddaae0dd61a42d3b2dfeb102a59d40833b26d4474aa46080a7145f'
SCALAR = {0:"B",1:"b",2:"H",3:"h",4:"I",5:"i",6:"f",7:"?",10:"Q",11:"q",12:"d"}


def config():
    spec = json.loads((HERE.parent/'accelerated/manifest.json').read_bytes())
    fields = ('historical_S8_sha256','roster','profile_target','request','dates_utc_exclusive_ends','ceilings')
    m.require(m.sha(m.wire({k:spec[k] for k in fields})) == DESIGN, 'design drift')
    return spec


def tokenizer(raw):
    m.require(len(raw) == HEADER_SIZE and m.sha(raw)==HEADER, 'pinned metadata bytes required')
    stream = io.BytesIO(raw)

    def num(code):
        return struct.unpack('<'+code, stream.read(struct.calcsize('<'+code)))[0]

    def string():
        return stream.read(num("Q")).decode('utf8')

    def item(kind):
        return string() if kind == 8 else num(SCALAR[kind])

    m.require(struct.unpack('<4sIQQ',stream.read(24)) == (b'GGUF',3,355,33), 'header format')
    tok = {}
    for _ in range(33):
        key, kind = string(), num('I')
        if kind == 9:
            elem, length = num('I'), num('Q')
            value = [item(elem) for _ in range(length)]
        else:
            value = item(kind)
        if key.startswith('tokenizer.') and key != 'tokenizer.chat_template':
            tok[key] = value
    m.require(stream.tell()==len(raw), 'incomplete parse')
    scores = tok['tokenizer.ggml.scores']
    m.require(all(type(x) is float and x.is_integer() and abs(x)<2**24 for x in scores), 'score')
    tok['tokenizer.ggml.scores'] = list(map(int,scores))
    m.require(m.sha(m.wire(tok)) == m.PIN['tokenizer_info'], 'tokenizer projection')
    return tok


def framing(raw):
    m.require(m.sha(raw)==RENDERER, 'pinned renderer source required')

    def phrase(name):
        entry, = re.findall(r'^\s*'+name+r'\s*=\s*("[^"\n]*")\s*$', raw.decode(), re.M)
        return json.loads(entry)

    system = phrase('olmo3DefaultSystemMessage')+phrase('olmo3NoFunctionsMessage')+'<functions></functions>'
    return ('<|im_start|>system\n'+system+'<|im_end|>\n<|im_start|>user\n',
            '<|im_end|>\n<|im_start|>assistant\n')


def synthetic(header, source):
    spec = config()
    checks = m.inspect(**task(), profile_target=spec['profile_target'], request=spec['request'],
                       tokenizer=tokenizer(header), template=b'{{ .Prompt }}', framing=framing(source))
    return dict(scope="static synthetic display check only", header=HEADER, renderer=RENDERER,
                tokenizer=m.PIN['tokenizer_info'], framing=m.FRAME, template=m.PIN['template'],
                displays=checks)


def check_file(path, expected, size=None):
    m.require(path.is_file() and not path.is_symlink(), 'expected ordinary local file '+path.name)
    m.require(size is None or path.stat().st_size == size,'artifact size '+path.name)
    with path.open('rb') as f:
        m.require(hashlib.file_digest(f,'sha256').hexdigest()==expected,'artifact digest '+path.name)
    return expected


def installation(directory):
    """Read the future host's staged files without installing or starting them."""
    target = config()['profile_target']
    profile = target['profile']
    checks = {}
    for name,h in [('manifest.json',profile['manifest']),('ollama',profile['engine']),
                   ('ollama-linux-amd64.tar.zst',target['linux_amd64_archive_sha256']),
                   ('show-template.txt',profile['template']),('olmo3.go',RENDERER)]:
        checks[name] = check_file(directory/name,h)
    for part in target['model_parts']:
        name = part['digest'].replace(':','-')
        checks[name] = check_file(directory/name, part['digest'][7:],part['size'])
        if part['mediaType']=='application/vnd.ollama.image.model':
            with (directory/name).open('rb') as f:
                header = f.read(HEADER_SIZE)
    report = synthetic(header,(directory/'olmo3.go').read_bytes())
    m.require(report==json.loads((HERE/'synthetic.json').read_bytes()),'synthetic replay')
    return dict(scope="static artifacts only, no machine or rights attestation", files=checks)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--prefix',type=Path,help='directory with header and olmo3.go')
    group.add_argument('--installation',type=Path,help='directory of approved host artifacts')
    args = parser.parse_args()
    if args.prefix:
        result = synthetic((args.prefix/'header').read_bytes(),(args.prefix/'olmo3.go').read_bytes())
    else:
        result = installation(args.installation)
    print(json.dumps(result,sort_keys=True,indent=2))
