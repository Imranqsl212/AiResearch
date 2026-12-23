"""Rebuild the two original supplementary archives, offline, from extracted files."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path,PurePosixPath
from zipfile import ZipFile,ZipInfo,ZIP_STORED,ZIP_DEFLATED

def require(ok,msg):
    if not ok:
        raise ValueError(msg)

def digest(path):
    state=sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda:file.read(512*1024),b""):
            state.update(chunk)
    return state.hexdigest()

def restore(folder,destination):
    folder=folder.resolve()
    data=json.loads((folder/"original_members.json").read_bytes())
    require(set(data)=={"S2_File.zip","S3_File.zip"},"Unexpected archive names")
    destination.mkdir(parents=True,exist_ok=False)
    for name,archive in data.items():
        target=destination/name
        names=set()
        with ZipFile(target,"x",allowZip64=False) as result:
            for m,code,expected in archive["entries"]:
                path=folder/m
                require(not PurePosixPath(m).is_absolute() and ".." not in PurePosixPath(m).parts
                        and "\\" not in m and path.resolve().is_relative_to(folder)
                        and path.is_file() and not path.is_symlink() and path.stat().st_size<20_000_000,
                        "Missing or unsafe input "+m)
                require(m not in names and code in (ZIP_STORED,ZIP_DEFLATED),"Manifest error")
                names.add(m)
                raw=path.read_bytes()
                require(sha256(raw).hexdigest()==expected,"Input checksum "+m)
                result.writestr(ZipInfo(m),raw,compress_type=code,
                                compresslevel=9 if code==ZIP_DEFLATED else None)
        with ZipFile(target) as z:
            require(len(z.namelist())==len(names),"Unexpected member count")
            for m,_,expected in archive["entries"]:
                require(sha256(z.read(m)).hexdigest()==expected,"Rebuilt member "+m)
        same=digest(target)==archive["sha256"]
        print(name,len(names),"content hashes verified. Original container hash matches:",same)

if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("new_folder",type=Path)
    a=ap.parse_args()
    restore(Path(__file__).resolve().parent,a.new_folder)
