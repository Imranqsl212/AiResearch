"""Check the public guide and all current study Markdown against versioned paths."""
from pathlib import Path
from subprocess import check_output

from ..integrity.links import inspect_links, from_archive
from ..record import check


BASE = Path(__file__).resolve().parents[3]
STUDY = "paper/astra_next/"


def verify():
    paths = check_output(["git", "ls-files", "--cached", "-z"], cwd=BASE)
    tracked = {s for s in paths.decode().split("\0") if s}
    names = {"README.md", "CHANGELOG.md", "paper/README.md"}
    names.update(k for k in tracked if k.startswith(STUDY) and k.endswith(".md"))
    # This template is emitted as the root README in each finished packet.
    template = STUDY + "release/start.md"
    names.remove(template)
    names.remove(STUDY + 'submission/start-registration.md')
    def contents(relative):
        path = BASE / relative
        check(path.is_file() and not path.is_symlink(), "absent document " + relative)
        return path.read_bytes()
    n, tags = inspect_links(tracked, contents, names)
    for edition in ("study", "blind"):
        def packet_page(path):
            if path == "README.md":
                return contents(template).replace(b"@edition",edition.encode("ascii"))
            return contents(path)
        a,b = inspect_links(tracked,packet_page,{"README.md"})
        n,tags = n+a,tags+b
    a,b = from_archive(BASE / STUDY / "submission/registration-draft.zip")
    print(len(names), "Markdown files, two review covers and registration kit,", n+a, "local links,", tags+b, "explicit targets.")


if __name__ == "__main__":
    verify()
