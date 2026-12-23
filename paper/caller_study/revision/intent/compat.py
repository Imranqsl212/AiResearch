"""Platform and wheel adapter for three pre-output failures, macOS CPython 3.11.

Delegate to the unchanged driver. Import no external code before confinement.
The first driver could not query uname within its sandbox (P01), record a
FigletString subclass (P15) or expose JSON package data by path (P23).
"""
from hashlib import sha256
import json
from pathlib import Path
import platform
import runpy
import sys
from zipfile import ZipFile

CORE='99ca56fc1573557a999b8c4745eb861f2a080d99b62bc4b3b1bb6a6e4392428f'
HERE=Path(__file__).resolve().parent
RETRY={'P01','P15','P23'}

def run(task):
    code=task['pid']
    driver=HERE/'isolated.py'
    if sha256(driver.read_bytes()).hexdigest()!=CORE or code not in RETRY:
        raise ValueError('unexpected retry')
    backend=runpy.run_path(str(driver))
    main=backend['main']
    if code=='P01':
        if sys.platform!='darwin':
            raise RuntimeError('expected Darwin')
        platform.system=lambda:'Darwin'
    if code=='P15':
        normal=backend['stable']
        def stable(v):
            if isinstance(v,str) and type(v).__name__=='FigletString':
                return ['FigletString',str(v)]
            return normal(v)
        main.__globals__['stable']=stable
    # Temporary files are removed by the parent after the confined child has exited.
    if code=='P23':
        # The parent verified the pinned wheel. No install scripts are run.
        filename,=task['wheels']
        directory=Path(task['data_folder']).resolve(strict=True)
        if directory.parent!=Path.cwd().resolve() or any(directory.iterdir()):
            raise ValueError('unexpected folder')
        with ZipFile(filename) as z:
            if sum(f.file_size for f in z.infolist())>5000000:
                raise ValueError('data size')
            for name in z.namelist():
                if not name.startswith('pypinyin/'):
                    continue
                if '..' in Path(name).parts or '\\' in name:
                    raise ValueError('package path')
                z.extract(name,directory)
        task=dict(task,wheels=[str(directory)])
    return main(task)

if __name__=='__main__':
    print(json.dumps(run(json.loads(sys.stdin.buffer.read())),separators=(',',':'),allow_nan=False))
