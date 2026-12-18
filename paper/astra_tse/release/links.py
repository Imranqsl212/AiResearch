"""Check Markdown in the journal tree against tracked paths and both delivered ZIPs."""
from subprocess import check_output

from paper.astra_next.integrity.links import inspect_links, from_archive
from ..distribution.packing import WORKSPACE, require
from .source import OUTPUT


def main():
    listed = check_output(["git","ls-files","--cached","-z"],cwd=WORKSPACE)
    paths = {n for n in listed.decode("utf-8").split("\0") if n}
    names = {n for n in paths if n.startswith("paper/astra_tse/") and n.endswith(".md")}
    names.update(("README.md","CHANGELOG.md","paper/README.md","FINAL_RESEARCH_STATUS.md"))
    def read(name):
        f = WORKSPACE/name
        require(f.is_file() and not f.is_symlink(), "unexpected Markdown target "+name)
        return f.read_bytes()
    total,anchors = inspect_links(paths,read,names)
    print(len(names),"versioned documents,",total,"local links including",anchors,"fragments.")
    for name in ("study","study-review"):
        n,frags = from_archive(OUTPUT/(name+".zip"))
        print(name,n,"local links including",frags,"fragments.")


if __name__=="__main__":
    main()
