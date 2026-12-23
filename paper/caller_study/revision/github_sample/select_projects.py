"""Recreate the three frames from saved, filtered search metadata. No network."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
PLAN = (HERE / "PROTOCOL.md").read_text(encoding="utf8")
PLAN_ID = "1c4e98948364ab4b9cfa06edd62b4e2e32bc0d3633c8a6a869f7fe79288cc723"
TOPICS = ("django", "flask", "fastapi", "starlette", "aiohttp",
          "django-rest-framework", "web-framework", "rest-api")
E, T = (tuple(re.findall(r"^    (.*\S)$", part, re.M))
        for part in (PLAN.split("E phrases in order")[1].split("T phrases in order")[0],
                     PLAN.split("T phrases in order")[1].split("Use qualifiers")[0]))
EXCLUDED = set("""encode/httpx encode/starlette kludex/starlette fastapi/fastapi
litestar-org/litestar django/django encode/django-rest-framework pallets/flask
sanic-org/sanic aio-libs/aiohttp tornadoweb/tornado colin-b/pytest_httpx lundberg/respx
vitalik/django-ninja psf/requests imranqsl212/airesearch""".split())
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}")
SHA = re.compile("[0-9a-f]{40}")
FIELDS = ("frame", "source", "rank", "repo", "repo_id", "priority1", "priority2", "priority3", "tie_sha256")


def queries():
    if hashlib.sha256(PLAN.encode()).hexdigest() != PLAN_ID or (len(E), len(T)) != (18, 10):
        raise ValueError("Check fixed design")
    for frame, phrases, limit in (("R", TOPICS, 1), ("E", E, 5), ("T", T, 3)):
        for num, term in enumerate(phrases, 1):
            if frame == "R":
                q = ("topic:" + term + " language:Python is:public archived:false "
                     "fork:false stars:>=50 size:10..32768")
            else:
                # The legacy code endpoint interprets is:public as search text.
                # Drop nonpublic entries at the API boundary before any processing.
                q = '"' + term + '" in:file language:Python extension:py size:300..524288'
            yield frame + str(num).zfill(2), term, q, limit


def validated(folder):
    for key, term, query, limit in queries():
        for page in range(1, limit + 1):
            path = folder / f"{key}-{page}.json"
            doc = json.loads(path.read_bytes())
            if (doc["key"], doc["page"], doc["query"]) != (key, page, query):
                raise ValueError("Wrong page metadata")
            if not doc["failed"] and len(doc["rows"]) > 100:
                raise ValueError("Page size")
            for r in doc["rows"]:
                if not NAME.fullmatch(r["repo"]) or r["repo"].split("/")[1] in (".", "..") or not (
                        type(r["id"]) == int and r["id"] > 0):
                    raise ValueError("Invalid repository metadata")
                if key[0] != "R" and not (SHA.fullmatch(r["blob"])
                        and all(type(r[k]) is bool for k in ("test","strong","weak","literal","excerpt"))):
                    raise ValueError("Invalid screening metadata")
            yield key, term, doc
            if doc["last"]:
                break


def roster(folder):
    selected, ids, slugs = [], set(), set(EXCLUDED)
    universe = {}
    for key, term, part in validated(folder):
        group = key[0], ("E" if key[0]=="E" else term)
        by_project = universe.setdefault(group, {})
        for row in part["rows"]:
            if key[0] == "E" and not row["test"]:
                continue
            if row["repo"].lower() in EXCLUDED:
                continue
            by_project.setdefault(row["id"], []).append(row)

    funnel = []
    for (frame, label), candidates in universe.items():
        ranked = []
        for repo_id, rows in candidates.items():
            name = rows[0]["repo"]
            if name.lower() in slugs or repo_id in ids:
                continue
            def distinct(flag=None):
                return min(3, len({r["blob"] for r in rows if not flag or r[flag]}))
            if frame == "R":
                priority = (0, 0, 0)
            elif frame == "E":
                priority = (distinct("strong"), distinct("weak"), distinct())
            else:
                priority = (int(any(r["literal"] for r in rows)), distinct(), 0)
            tie = hashlib.sha256(f"github-v2|{label}|{name.lower()}".encode()).hexdigest()
            ranked.append((tuple(-x for x in priority), tie, name, repo_id))

        target = dict(R=15, E=420, T=16)[frame]
        n = 0
        for key, tie, name, repo_id in sorted(ranked):
            if name.lower() in slugs or repo_id in ids:
                continue
            ids.add(repo_id)
            slugs.add(name.lower())
            n += 1
            selected.append(dict(zip(FIELDS, (frame, label, n, name, repo_id,
                         *(-x for x in key), tie), strict=True)))
            if n >= target:
                break
        funnel.append(dict(frame=frame, source=label, candidates=len(candidates),
                           still_available=len(ranked), target=target, selected=n))
    return selected, funnel


def write_csv(path, rows, columns=None):
    with path.open("w", newline="", encoding="utf-8") as stream:
        w = csv.DictWriter(stream, fieldnames=columns or list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def load_roster(path):
    with path.open(encoding="utf8", newline="") as f:
        records = list(csv.DictReader(f))
    if not (0 < len(records) <= 700 and len({r["repo"].lower() for r in records}) == len(records)
            and len({r["repo_id"] for r in records}) == len(records)
            and all(NAME.fullmatch(r["repo"]) and r["repo"].split("/")[1] not in (".","..")
                    and r["repo"].lower() not in EXCLUDED and r["frame"] in ("R","E","T")
                    and r["repo_id"].isdigit() for r in records)):
        raise ValueError("invalid roster")
    return records


def export(folder, out):
    out.mkdir(exist_ok=True, parents=True)
    projects, totals = roster(folder)
    write_csv(out / "roster.csv", projects, FIELDS)
    write_csv(out / "selection.csv", totals)
    pages = [dict({k: v for k,v in d.items() if k != "rows"}, retained=len(d["rows"]))
             for key,term,d in validated(folder)]
    write_csv(out / "search.csv", pages)
    print("Selected", len(projects), "from",len(pages),"search pages", flush=True)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pages", type=Path)
    p.add_argument("out", type=Path)
    a = p.parse_args()
    export(a.pages, a.out)
