"""Read exact source trees and pure Python dependencies without a package build."""
import argparse
from hashlib import sha1
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import tarfile
import zipfile

from ..record import check, digest, obj_hash
from ..trees.acquire import read
from .oracle import load, RELEASES

HERE = Path(__file__).resolve().parent
ROOTS = ("jsons", "src/utilities", "src/rapidfuzz", "ftfy", "lib3/yaml")
DEPS = ("typish", "typing_extensions", None, "setuptools", None)
TASKS = (("jsons",), ("one_str","merge_str_mappings"), ("qratio",), ("fix_text",), ("dump_all",))


def spec():
    s = json.loads((HERE/"sources.json").read_bytes())
    tags = json.loads((HERE/"tags.json").read_bytes())
    goals = load()["tasks"]
    check(len(tags)==len(s["versions"])==5 and set(goals)==set(sum(TASKS,())), "five events")
    for i, (t, entry) in enumerate(zip(tags,s["versions"])):
        check(t["repo"]==entry["repo"] and t["path"]==entry["path"]
              and len(t["versions"])==len(entry["versions"])==2, "source")
        for tag,info,release in zip(t["versions"],entry["versions"],RELEASES):
            check(all(info[key]==value for key,value in tag.items()), "tag pin")
            for k in TASKS[i]:
                row = goals[k]
                check(tag["tag"]==row["refs"][release] and t["repo"]==row["repository"]
                      and info["path"]==row["source"], "prediction source "+k)
    requirements = "".join(k.split("-")[0]+"=="+k.split("-")[1]+" --hash=sha256:"+v+"\n"
                           for k,v in sorted(s["dependencies"].items()))
    check(requirements==(HERE/"requirements.txt").read_text(), "wheel pins")
    return s


def dependency(cache, dep, pins):
    if dep is None:
        return {}
    name, = [k for k in pins if k.startswith(dep+"-")]
    data = (cache/name).read_bytes()
    check(digest(data)==pins[name], "wheel pin")
    out = {}
    with zipfile.ZipFile(BytesIO(data)) as archive:
        for f in archive.infolist():
            path = PurePosixPath(f.filename)
            check(not path.is_absolute() and ".." not in path.parts and f.file_size <= 16*1024**2,
                  "wheel member")
            if f.filename.endswith(".py") or f.filename=="setuptools/_vendor/jaraco/text/Lorem ipsum.txt":
                check(f.filename not in out, "wheel duplicate")
                out[f.filename] = archive.read(f)
    return out


def sources(cache, i, j, online=False):
    s = spec()
    rec = s["versions"][i]
    pin = rec["versions"][j]
    paths,files = read(cache,rec["repo"],pin,online)
    check(obj_hash(paths)==pin["tree_sha256"], "entire source archive")
    src = files[pin["path"]]
    blob = sha1(b"blob "+str(len(src)).encode()+b"\0"+src).hexdigest()
    for k in TASKS[i]:
        check(load()["tasks"][k]["blobs"][RELEASES[j]]==blob, "Git blob "+k)
    if i==3:
        item = "ftfy/char_classes.dat"
        with tarfile.open(cache/(pin["revision"]+".tar.gz"),mode="r:gz") as z:
            m, = [m for m in z if m.isfile() and m.name.endswith("/"+item)]
            files[item] = z.extractfile(m).read()
        check(digest(files[item])==paths[item],"unicode data")
    root = ROOTS[i]
    drop = len(root)-len(root.split("/")[-1])
    docs = {k[drop:]:v for k,v in files.items() if k.startswith(root+"/")}
    extra = dependency(cache,DEPS[i],s["dependencies"])
    check(not (docs.keys() & extra.keys()),"duplicate file")
    return docs|extra,pin["path"][drop:],pin


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    p.add_argument("--download",action="store_true",help="obtain pinned source trees only")
    args = p.parse_args()
    if args.download:
        args.cache.mkdir(parents=True,exist_ok=True)
    for i in range(5):
        for j in range(2):
            files,path,pin = sources(args.cache,i,j,args.download)
            print(path,pin["tag"],len(files))


if __name__=="__main__":
    main()
