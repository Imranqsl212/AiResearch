"""Optional anonymous GitHub metadata refresh. The offline audit never calls this."""
import hashlib
import json
from urllib.request import Request, urlopen


REPOSITORIES = """
python/cpython numpy/numpy pandas-dev/pandas mholt/PapaParse prettier/prettier nodeca/js-yaml
markdown-it/markdown-it ljharb/qs yargs/yargs-parser npm/node-semver golang/go apache/commons-csv
FasterXML/jackson-databind google/guava pydantic/pydantic pallets/click jpvanhal/inflection
more-itertools/more-itertools Python-Markdown/markdown pallets/jinja sloria/TextBlob vaab/colour
un33k/python-slugify mahmoud/boltons django/django pypa/packaging Textualize/rich astanin/python-tabulate
""".split()


def read(repository):
    url = "https://api.github.com/repos/" + repository
    request = Request(url, headers={"Accept": "application/vnd.github+json",
                                   "User-Agent": "public-provenance-research"})
    with urlopen(request, timeout=30) as response:
        raw = response.read()
        timestamp = response.headers["Date"]
    data = json.loads(raw)
    if data["private"] or data["visibility"] != "public":
        raise ValueError("public repositories only")
    owner = data["owner"]
    return dict(api=url, date=timestamp, sha256=hashlib.sha256(raw).hexdigest(),
                id=data["id"], name=data["full_name"], owner=owner["login"], owner_id=owner["id"],
                owner_type=owner["type"], fork=data["fork"], parent=data.get("parent", {}).get("full_name"),
                source=data.get("source", {}).get("full_name"), mirror=data.get("mirror_url"),
                license=(data["license"] or {}).get("spdx_id"))


if __name__ == "__main__":
    print(json.dumps({repo: read(repo) for repo in REPOSITORIES}, indent=2, sort_keys=True))
