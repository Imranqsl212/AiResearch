"""Optional public CLI argument for Rnj-1 in a separately verified notebook.

No binary patches or edits to the model. See LOADER.md. Functions inside the
source markers are included only in the dedicated, one-profile notebook.
"""
from .run_clients import require as check
from ...kaggle.worker import sha,digest,report,write
from pathlib import Path
import os

# begin adapter
RNJ_MANIFEST = 'd20e29ab8d0f11423b1e8da33764c8bdafc1d0abbb9971f68edd0f6d4176435f'
RNJ_BLOB = 'e0785291058ca42a1338fa800e73fa4ec07d8d3176510616dae9af9e83ddc372'
RNJ_HEADER = '6f70ab13323ca83abb1e82fb8d5e27ffadd4b993ff860170628dda285ce7253c'
RNJ_OPTION = 'gemma3.attention.sliding_window=int:0'
RNJ_LOADER = 'rnj-full-attention-v1'


def inspect_attention(chunk):
    import io, struct
    check(len(chunk)==65536 and sha(chunk)==RNJ_HEADER,'unexpected Rnj header')
    f=io.BytesIO(chunk)
    check(f.read(4)==b'GGUF', 'format')
    def number(spec):
        return struct.unpack('<'+spec, f.read(struct.calcsize('<'+spec)))[0]
    check(number('I')==3 and number('Q')==418 and number('Q')==35,'GGUF v3 directory')
    data={}
    for _ in range(8):
        key=f.read(number('Q')).decode()
        kind=number('I')
        if kind==9:
            check(number('I')==7 and number('Q')==32, 'layer mask type')
            data[key]=list(f.read(32))
        else:
            data[key]=number({4:'I',6:'f'}[kind])
    layers=data['gemma3.block_count']
    window=data['gemma3.attention.sliding_window']
    mask=data['gemma3.attention.sliding_window_pattern']
    check(layers==32 and window==32768 and mask==[0]*32, 'only full attention allowed')
    return dict(header=sha(chunk), layers=layers, advertised_window=window, mask=mask)


def prepare_rnj(binary, models, study):
    # Runs only after the entire upstream distribution, weights and layers
    # have been checked. Do not install anything outside the temporary tree.
    entry,=study['assets']
    check(study['loader']==RNJ_LOADER and entry['key']=='rnj' and entry['manifest']==RNJ_MANIFEST
          and entry['layers']['model']['digest']=='sha256:'+RNJ_BLOB,'Rnj-only runtime')
    model=models/'blobs'/('sha256-'+RNJ_BLOB)
    with model.open('rb') as f:
        proof=inspect_attention(f.read(65536))
    engine=binary.parent.parent
    check(binary.name=='ollama' and binary.parent.name=='bin' and engine.name=='install'
          and engine.parent==models.parent,'temporary engine root')
    servers=sorted(p for p in (engine/'lib/ollama').rglob('llama-server') if p.is_file())
    check(len(servers)==1, 'expected one bundled server, got '+str(len(servers)))
    exe=servers[0]
    check(exe.resolve().is_relative_to(engine.resolve()) and os.access(exe,os.X_OK),
          'bundled server location')
    original=exe.with_name('llama-server.upstream')
    marker=exe.with_name('rnj-option-used')
    check(not original.exists() and not marker.exists(), 'not a fresh installation')
    proof.update(loader=RNJ_LOADER,option=RNJ_OPTION,blob=RNJ_BLOB,server=digest(exe))
    # Pass the option only when the pinned file is opened. Hardware discovery
    # and unrelated invocations keep their original arguments.
    launcher = """#!/usr/bin/env python3
import os,sys
from pathlib import Path
exe=Path(__file__).absolute().with_name('llama-server.upstream')
args=sys.argv[1:]
if '--model' in args:
    if Path(args[args.index('--model')+1]).name != 'sha256-""" + RNJ_BLOB + """' or '--override-kv' in args:
        raise SystemExit('unexpected Rnj invocation')
    args.extend(['--override-kv','""" + RNJ_OPTION + """'])
    exe.with_name('rnj-option-used').write_text('""" + RNJ_OPTION + """')
os.execv(str(exe), [str(exe), *args])
"""
    compile(launcher,str(exe),'exec')
    exe.rename(original)
    with exe.open('x') as f:
        f.write(launcher)
    exe.chmod(0o700)
    check(digest(original)==proof['server'],'server drift')
    proof['launcher']=digest(exe)
    report('Verified 32 full-attention layers, server',proof['server'])
    return proof,marker


def verify_rnj(node, profile):
    options=getattr(node,'rnj_options',None)
    if options is None:
        return
    proof,marker=options
    check(profile['manifest']==RNJ_MANIFEST and marker.is_file() and
          marker.read_text()==RNJ_OPTION, 'loading argument not used')
    profile['loader']=proof
    report('Verified Rnj load',RNJ_OPTION)
# end adapter


def attach(core):
    adapter=Path(__file__).read_text().split('# begin adapter\n',1)[1].split('# end adapter\n',1)[0]
    def patch(t,left,right):
        check(t.count(left)==1,'runner injection point')
        return t.replace(left,right)
    core=patch(core,"            n=min(2,len(gpu),len(study['assets']))",
        "            rnj_options=prepare_rnj(binary,models_root,study)\n"
        "            n=min(2,len(gpu),len(study['assets']))")
    core=patch(core,'                    node.start()',
             '                    node.rnj_options=rnj_options\n                    node.start()')
    core=patch(core,"    test=node.decision(pre,profile)",
              "    test=node.decision(pre,profile)\n    verify_rnj(node,profile)")
    return adapter+'\n\n'+core
