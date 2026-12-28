"""Reproduce the research bibliography offline, or compare DOI registry metadata.

Only the optional --network-check performs public GETs. No API tokens are used.
The audit stores factual publication fields, not abstracts, contact addresses
or copies of papers. Version and conference venue remain distinct.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path
import re
import subprocess
import sys
import time

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
from records import HERE, decode, pretty, render, require

METADATA = HERE / "evidence/publications.json"
CONFERENCES = HERE / "evidence/conferences.jsonl"
ACL = "https://aclanthology.org/2026.emnlp-main.157/"
NEURIPS = "https://neurips.cc/virtual/2026/poster/139459"
# Proceedings checked against the paper and/or the proceedings record.
# These four DataCite DOIs identify arXiv versions, not conference proceedings.
PROCEEDINGS = {
    "ambig": ("International Conference on Learning Representations", 2026),
    "zheng": ("International Conference on Learning Representations", 2024),
    "prag": ("Advances in Neural Information Processing Systems", 2020),
    "evalplus": ("Advances in Neural Information Processing Systems", 2023),
}
DOIS = {
    "defer": "10.1145/3786582.3786845",
    "staats": "10.1145/1985793.1985847",
    "maton": "10.1109/ESEM64174.2025.00063",
    "yin": "10.1093/pnasnexus/pgag246",
    "liuorder": "10.18653/2026.groundlm-1.61",
    "askassume": "10.18653/2026.findings-emnlp.15",
    "howard": "10.1109/TSSC.1966.300074",
    "libbench": "10.48550/arXiv.2606.25402",
    "ordera": "10.48550/arXiv.2608.11947",
    "specpath": "10.48550/arXiv.2608.09799",
    "letier": "10.1145/2568225.2568239",
    "dongvoi": "10.18653/v1/2026.acl-long.1987",
    "corrupt": "10.1145/3368089.3409732",
    "noisylaw": "10.48550/arXiv.2103.05030",
    "trap": "10.48550/arXiv.2610.05170",
    "clarify": "10.1145/3660810",
    "testora": "10.1145/3744916.3764527",
    "osel": "10.1145/3650212.3680308",
    "jaya": "10.1145/3643782",
    "mont": "10.1016/j.jss.2025.112460",
    "pez": "10.18653/v1/2024.findings-naacl.130",
    "barr": "10.1109/TSE.2014.2372785",
    "berger": "10.1007/978-1-4757-4286-2",
    "ambig": "10.48550/arXiv.2502.13069",
    "bbc": "10.48550/arXiv.2610.09267",
    "ips": "10.48550/arXiv.1703.03539",
    "prag": "10.48550/arXiv.2007.05060",
    "zheng": "10.48550/arXiv.2309.03882",
    "osf": "10.17605/OSF.IO/XQ6EU",
    "qiu": "10.1038/s41467-025-67998-6",
    "neighbours": "10.1109/TSE.2025.3612251",
    "libeval": "10.18653/v1/2025.naacl-long.348",
    "chameleon": "10.18653/v1/2026.acl-long.2170",
    "prob": "10.18653/2026.emnlp-main.37",
    "wei": "10.18653/v1/2024.findings-acl.333",
    "brucks": "10.1371/journal.pone.0319159",
    "evalplus": "10.48550/arXiv.2305.01210",
    "xin": "10.1145/3092703.3092718",
    "tests": "10.48550/arXiv.2607.26244",
    "sdk": "10.48550/arXiv.2612.04314",
    "oneq": "10.48550/arXiv.2612.17115",
    "field": "10.1111/j.1467-9868.2007.00593.x",
    "boot": "10.1080/00031305.2015.1089789"
}
PRIMARY = {
    "defer": "https://arxiv.org/abs/2605.19369",
    "franc": "https://jmlr.org/papers/v24/21-0048.html",
    "selcode": "https://proceedings.mlr.press/v306/jeong26a.html",
    "staats": "https://orbilu.uni.lu/handle/10993/10976",
    "maton": "https://mgnmtn.github.io/assets/pdf/Maton2025.pdf",
    "yin": "https://arxiv.org/abs/2506.14092",
    "liuorder": "https://aclanthology.org/2026.groundlm-1.61.pdf",
    "askassume": "https://aclanthology.org/2026.findings-emnlp.15/",
    "howard": "https://doi.org/10.1109/TSSC.1966.300074",
    "libbench": "https://arxiv.org/abs/2606.25402v2",
    "ordera": "https://arxiv.org/abs/2608.11947",
    "specpath": "https://arxiv.org/abs/2608.09799v1",
    "letier": "https://discovery.ucl.ac.uk/id/eprint/10054037/1/Emmanuel_TheValueOfInformation.pdf",
    "dongvoi": "https://aclanthology.org/2026.acl-long.1987/",
    "corrupt": "https://people.csail.mit.edu/rinard/paper/fse20.noisy.pdf",
    "noisylaw": "https://arxiv.org/abs/2103.05030v4",
    "trap": "https://arxiv.org/abs/2610.05170v1",
    "ambig": "https://arxiv.org/abs/2502.13069v3",
    "testora": "https://software-lab.org/publications/icse2026_Testora.pdf",
    "bbc": "https://arxiv.org/abs/2610.09267v1",
    "clarify": "https://www.eecs.yorku.ca/~wangsong/papers/fse24.pdf",
    "osel": "https://abhikrc.com/pdf/ISSTA24_Oracle_Guided.pdf",
    "jaya": "https://valerio-terragni.github.io/assets/pdf/jayasuriya-fse-2024.pdf",
    "mont": "https://arxiv.org/pdf/2408.05129",
    "prag": "https://proceedings.neurips.cc/paper/2020/hash/99c83c904d0d64fbef50d919a5c66a80-Abstract.html",
    "zheng": "https://proceedings.iclr.cc/paper_files/paper/2024/hash/54dd9e0cff6d9214e20d97eb2a3bae49-Abstract-Conference.html",
    "pez": "https://aclanthology.org/2024.findings-naacl.130.pdf",
    "barr": "https://discovery.ucl.ac.uk/id/eprint/1471263/1/06963470.pdf",
    "mck": "https://www.cs.tufts.edu/comp/150FP/archive/bill-mckeeman/DifferentailTesting.pdf",
    "ips": "https://www.microsoft.com/en-us/research/wp-content/uploads/2018/01/1703.03539.pdf",
    "berger": "https://link.springer.com/book/10.1007/978-1-4757-4286-2",
    "qiu": "https://pmc.ncbi.nlm.nih.gov/articles/PMC12864730/",
    "neighbours": "https://www.doc.ic.ac.uk/~afd/papers/2025/TSE.pdf",
    "libeval": "https://aclanthology.org/2025.naacl-long.348/",
    "chameleon": "https://aclanthology.org/2026.acl-long.2170/",
    "prob": "https://aclanthology.org/2026.emnlp-main.37/",
    "evalplus": "https://proceedings.neurips.cc/paper_files/paper/2023/file/43e9d647ccd3e4b7b5baab53f0368686-Paper-Conference.pdf",
    "wei": "https://aclanthology.org/2024.findings-acl.333/",
    "brucks": "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0319159",
    "sdk": "https://arxiv.org/abs/2612.04314",
    "tests": "https://arxiv.org/abs/2607.26244v2",
    "oneq": "https://arxiv.org/abs/2612.17115",
    "pragml": "https://proceedings.iclr.cc/paper_files/paper/2024/hash/abefcbce01c4e9645201c29559b3d499-Abstract-Conference.html",
    "field": "https://bemlar.ism.ac.jp/zhuang/Refs/Refs/field2007jrssb.pdf",
    "boot": "https://doi.org/10.1080/00031305.2015.1089789",
    "osf": "https://osf.io/xq6eu/overview",
    "xin": "https://cs.brown.edu/people/qxin/papers/testgen_issta17.pdf"
}
MANUAL = {
    "franc": dict(authors=[["Vojtech", "Franc"], ["Daniel", "Prusa"], ["Vaclav", "Voracek"]],
                  title="Optimal Strategies for Reject Option Classifiers",
                  venue="Journal of Machine Learning Research", year=2023, volume="24", number="11",
                  pages="1-49", kind="article"),
    "selcode": dict(authors=[["Jaewoo", "Jeong"], ["Taesoo", "Kim"], ["Sangdon", "Park"]],
                    title="Towards Functional Correctness of Code Models with Selective Generation",
                    venue="Proceedings of the 43rd International Conference on Machine Learning",
                    year=2026, volume="306", pages="51227-51249", kind="inproceedings"),
    "mck": dict(authors=[["William M.", "McKeeman"]], title="Differential Testing for Software",
                venue="Digital Technical Journal", year=1998, volume="10", number="1",
                pages="100-107", kind="article"),
    "pragml": dict(authors=[["Saujas", "Vaduguru"], ["Daniel", "Fried"], ["Yewen", "Pu"]],
                   title="Generating Pragmatic Examples to Train Neural Program Synthesizers",
                   venue="International Conference on Learning Representations", year=2024, kind="inproceedings")
}


def agency(key):
    return "DataCite" if DOIS[key].startswith(("10.48550/", "10.17605/")) else "Crossref"


def endpoint(key):
    return ("https://api.datacite.org/dois/" if agency(key) == "DataCite"
            else "https://api.crossref.org/works/") + DOIS[key]


def metadata(key, raw):
    entry = decode(raw)
    if agency(key) == "Crossref":
        item = entry["message"]
        require(item["DOI"].casefold() == DOIS[key].casefold(), "identifier " + key)
        record = dict(authors=[[r["given"],r["family"]] for r in item["author"]],
                      title=item["title"][0], year=item["issued"]["date-parts"][0][0],
                      venue=item["container-title"][0], publisher=item["publisher"],
                      kind={"journal-article":"article", "book":"book",
                            "monograph":"book", "proceedings-article":"inproceedings"}[item["type"]])
        for field, name in (("volume","volume"),("issue","number"),("page","pages"),
                            ("article-number","article")):
            if item.get(field):
                record[name] = str(item[field])
        if key == "berger":
            record["edition"] = "2"
        if item.get("subtitle"):
            require(len(item["subtitle"])==1, "multiple subtitles "+key)
            record["subtitle"] = item["subtitle"][0]
    else:
        item = entry["data"]["attributes"]
        require(item["doi"].casefold() == DOIS[key].casefold(), "identifier " + key)
        if key == "osf":
            require(len(item["creators"]) == 1 and item["creators"][0]["name"] == "Imran Zakirov"
                    and item["publisher"] == "OSF Registries", "registration metadata")
            authors = [["Imran", "Zakirov"]]
        else:
            authors = [[r["givenName"], r["familyName"]] for r in item["creators"]]
        record = dict(authors=authors, title=item["titles"][0]["title"], year=item["publicationYear"],
                      kind="misc", venue=item["publisher"], publisher=item["publisher"])
        if key != "osf":
            record["version"] = int(item["version"])
            record["archive_id"] = DOIS[key].split(".")[-2] + "." + DOIS[key].split(".")[-1]
            if key in PROCEEDINGS:
                record["registry_year"] = record["year"]
                record["venue"], record["year"] = PROCEEDINGS[key]
                record["kind"] = "inproceedings"
                if key in ("prag","evalplus"):
                    record["volume"] = "33" if key == "prag" else "36"
    return dict(record, doi=DOIS[key], registry=agency(key), source=PRIMARY[key])


def read():
    entries = decode(METADATA.read_bytes())
    require(set(entries) == set(DOIS) | set(MANUAL) == set(PRIMARY), "reference inventory")
    for key, record in entries.items():
        require(record["source"] == PRIMARY[key] and record["source"].startswith("https://"),
                "primary source " + key)
        if key in DOIS:
            require(record["doi"] == DOIS[key] and record["registry"] == agency(key), "DOI " + key)
        else:
            require(record == dict(MANUAL[key], source=PRIMARY[key]), "manual reference " + key)
        require(record["authors"] and all(len(x) == 2 and all(x) for x in record["authors"])
                and record["year"] <= 2026 and record["title"].strip(), "metadata " + key)
    require(len(set(v.lower() for v in DOIS.values())) == len(DOIS), "duplicate DOI")
    return entries


def current_record(key, r):
    """Resolve subsequent venue evidence without changing any DataCite record."""
    if key not in ("trap","libbench"):
        return r
    issued, poster = map(decode, CONFERENCES.read_bytes().splitlines())
    require(r["registry"]=="DataCite" and r["publisher"]=="arXiv", "expected archive")
    if key=="trap":
        f = issued["fields"]
        require(issued["key"]==key and issued["service"]=="Crossref" and
                issued["doi"]==f["DOI"]=="10.18653/2026.emnlp-main.157" and
                f["title"]==[r["title"]] and not f["subtitle"] and
                f["type"]=="proceedings-article" and len(f["container-title"])==1 and
                [[a["given"],a["family"]] for a in f["author"]]==r["authors"] and
                f["issued"]["date-parts"][0][0]==r["year"], "EMNLP paper identity")
        return dict(r,doi=issued["doi"],source=ACL,kind="inproceedings",registry="Crossref",
                    pages=f["page"],venue=f["container-title"][0],publisher=f["publisher"])
    f = poster["fields"]
    names = [" ".join(a) for a in r["authors"]]
    require(poster["key"]==key and poster["service"]=="NeurIPS" and poster["url"]==NEURIPS and
            f["name"]==r["title"] and f["creditText"]=="NeurIPS "+str(r["year"]) and
            names[-1]=="Arie van Deursen" and f["authors"]==names[:-1]+["Arie v Deursen"],
            "NeurIPS listing or abbreviated last author")
    # Acceptance is reported in arXiv v2 and the program lists a poster.
    # Do not infer a volume, page range or proceedings DOI.
    return dict(r,source=NEURIPS,venue="Accepted at NeurIPS, Evaluations and Datasets Track")


def bibtex(key, r):
    r = current_record(key,r)
    # Preserve capitalisation of software and benchmark names.
    title = r["title"] + (": "+r["subtitle"] if r.get("subtitle") else "")
    fields = dict(author=" and ".join(f"{family}, {given}" for given,family in r["authors"]),
                  title="{"+title+"}", year=r["year"])
    kind = r["kind"]
    if kind == "book":
        fields.update(publisher=r["publisher"], edition=r["edition"], series=r["venue"])
    elif kind == "inproceedings":
        fields["booktitle"] = r["venue"]
    elif kind == "article":
        fields["journal"] = r["venue"]
    else:
        fields["howpublished"] = r["venue"]
    for name in ("volume", "number"):
        if name in r:
            fields[name] = r[name]
    if "article" in r:
        fields["note"] = "Art. " + r["article"]
    elif "pages" in r:
        fields["pages"] = r["pages"].replace("-", "--")
    if "archive_id" in r:
        fields["eprint"] = r["archive_id"]
        fields["archivePrefix"] = "arXiv"
        if key in PROCEEDINGS or key=="libbench":
            fields["note"] = "Preprint DOI " + r["doi"]
        elif key=="trap":
            fields["doi"] = r["doi"]
        else:
            fields["doi"] = r["doi"]
            fields["note"] = "arXiv:" + r["archive_id"] + "v" + str(r["version"])
    elif "doi" in r:
        fields["doi"] = r["doi"]
    fields["url"] = r["source"]
    lines = []
    for name, val in fields.items():
        value = str(val) if name == "url" else re.sub(r"([&%_#])", r"\\\1", str(val))
        # Palatino's encoded TeX fonts need TeX quotes, unlike the registry JSON.
        if name != "url":
            value = value.replace("“","``").replace("”","''")
            value = value.replace("ć",r"{\'c}").replace("–","--")
        lines.append("  " + name + " = {" + value + "}")
    return "@"+kind+"{"+key+",\n"+",\n".join(lines)+"\n}\n"


def fresh(key):
    time.sleep(1)
    return subprocess.check_output(["/usr/bin/curl","-q","--proto","=https","--fail","--silent","--show-error",
                                    "--max-filesize","1048576","--max-time","20",endpoint(key)], timeout=25)


def mapping(refs):
    with (HERE/"review/comparison.tsv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    require(len(rows) == len(refs)-1 and {r["key"] for r in rows} == set(refs)-{"osf"},
            "all research references except the registration must have one comparison")
    sections = {
        "tests":"Selection, testing and clarification", "barr":"Oracles and software evolution",
        "prag":"Example selection and statistical decisions", "zheng":"Presentation",
        "field":"Uncertainty and dependence", "franc":"Withholding automatic decisions"}
    out = ["""# What the study adds

This is a targeted comparison updated on 28 December 2026. It is a positioning exercise, with no claim of exhaustive retrieval or priority. Searches combined program selection, false premises, synthesis from noisy examples, differential testing, test correctness, API evolution, ambiguity, probabilistic inference, pragmatic examples, option order and resampling. Candidate papers came from the previous article, web searches, proceedings, publisher pages, arXiv and citations in relevant work. A comparison concerns the intervention and endpoint in the cited work. It does not rule out other research by those authors.

[Liang et al.](https://arxiv.org/abs/2607.26244v2) already test whether programs follow opposite rules on unseen inputs. [Fan et al.](https://doi.org/10.1145/3650212.3680308) already combine distinguishing inputs, multiple choice and program selection. [Pu et al.](https://proceedings.neurips.cc/paper/2020/hash/99c83c904d0d64fbef50d919a5c66a80-Abstract.html) already make the choice of an example informative. [Handa and Rinard](https://arxiv.org/abs/2103.05030v4) formalize loss under an explicit noise process. [He et al.](https://aclanthology.org/2026.emnlp-main.157/) study how a false premise affects selection even when a correct program was generated. A defensible contribution is to hold both executable files and the observed result constant, vary knowledge of the example channel, reconstruct the resulting decisions and test which effects a second check masks. This claim can be evaluated without inferring a reasoning process from a letter.

SpecPath shows that equivalent final specifications can lead to different executable solutions. Value-of-information analysis in requirements engineering already separates uncertainty from the cost of resolving it. Here the extra signal has a known law and no acquisition cost. Both optimal risks and the effect of applying the observed selections can be computed even when those contrasts have opposite signs.

The review also covered oracle observability, preference reversals and pairwise judges. Reversing a pair, seeking order agreement and changing an oracle are established techniques. The [presentation audit](CONVENTIONS.md) asks whether equal frequencies of the two probability ranks suffice when rank and answer label are coupled. The [caller analysis](OBSERVERS.md) identifies exactly when a change of observation can reverse the signed comparison. These are retrospective consequences of two candidates, explicit references and a common simulated request distribution.

Full author lists, titles, dates and available page ranges are in the [bibliography](references.bib) and [registry projection](evidence/publications.json). The adjacent links identify primary versions. A preprint DOI identifies the archived version series, even for work that was subsequently accepted at a conference. BBCBench and BBCFixer belong to one preprint. The cited registration is a separate [OSF record](https://doi.org/10.17605/OSF.IO/XQ6EU)."""]
    for row in rows:
        key = row["key"]
        require(all(row.values()) and all("|" not in value for value in row.values()), "comparison " + key)
        if key in sections:
            out.extend(["", "## "+sections[key], "",
                        "| Work | Question | Method | Material | Boundary | Shared concern | What to check here |",
                        "|---|---|---|---|---|---|---|"])
        r = current_record(key,refs[key])
        label = r["authors"][0][1]
        if len(r["authors"]) == 2:
            label += " and " + r["authors"][1][1]
        elif len(r["authors"]) > 2:
            label += " et al."
        citation = f"[{label} ({r['year']})]({r['source']})"
        if "doi" in r:
            kind = "preprint DOI" if r["doi"].startswith("10.48550/") else "DOI"
            url = "https://doi.org/" + r["doi"]
            if url != r["source"]:
                citation += f" [{kind}]({url})"
        out.append("| " + " | ".join([citation, *list(row.values())[1:]]) + " |")
    out.extend(["", """## Editorial notes

* The [capacity comparison](REVIEW_BUDGET.md) uses the known conditional-risk principle in Franc et al., Section 2.3. The empirical question is how much mismatch a second presentation leaves at a fixed referral volume. The request probabilities are supplied by construction. Jeong et al. and Franc et al. are cited through their proceedings and journal entries. The Rathnasuriya and Yang author version identifies the ICSE NIER track and the published DOI.

* The Yin et al. link points to the authors' manuscript. The DOI identifies the PNAS Nexus article. Liu, Lin and Hao report a GroundLM workshop study. Maton et al. use the ESEM 2025 proceedings year and DOI. Staats et al. have a separately deposited title and subtitle. The [title check](evidence/subtitles.jsonl) retains both fields for all Crossref sources in the article.

* Titles and author order use published metadata where available. The author PDF for ClarifyGPT has a placeholder DOI. The [ACM record](https://doi.org/10.1145/3660810) supplies the assigned identifier. The [ACL record](https://aclanthology.org/2026.emnlp-main.37/) uses a different DOI path from earlier Anthology entries.
* The [Ambig-SWE author record](https://arxiv.org/abs/2502.13069v3) reports acceptance at ICLR 2026. [Zheng et al.](https://proceedings.iclr.cc/paper_files/paper/2024/hash/54dd9e0cff6d9214e20d97eb2a3bae49-Abstract-Conference.html), [Pu et al.](https://proceedings.neurips.cc/paper/2020/hash/99c83c904d0d64fbef50d919a5c66a80-Abstract.html) and [Liu et al.](https://proceedings.neurips.cc/paper_files/paper/2023/file/43e9d647ccd3e4b7b5baab53f0368686-Paper-Conference.pdf) have separate proceedings records. Later proceedings dates do not change the first arXiv deposit date.
* He et al. now use the [EMNLP paper](https://aclanthology.org/2026.emnlp-main.157/) and its proceedings DOI. The earlier [author version](https://arxiv.org/abs/2610.05170v1) has a [separate DOI](https://doi.org/10.48550/arXiv.2610.05170). The [LibEvoBench author version](https://arxiv.org/abs/2606.25402v2) reports acceptance at NeurIPS 2026. The program lists a poster. We retain the author spelling of van Deursen and identify the DOI as a preprint DOI. [Conference evidence](evidence/conferences.jsonl) is separate from the original registry responses.
* The formal study of noisy synthesis and the 2026 accounts of single-turn clarification, ClarifySDK, paired test interventions and BBCFixer are cited as preprints. No acceptance of a competition report is inferred from its mention of a future venue. For McKeeman and the ICLR paper on PraX we use primary links without asserting a DOI.
* The earlier AiResearch studies share data and concepts with this revision. The [history tables](results/history.json) and [deviation log](DEVIATIONS.md) delineate that reuse. The registered study predates this manuscript revision. Results known to the analysts constrain any claim about prediction, replication or novelty."""])
    return ("\n".join(out) + "\n").encode()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--registry-cache", type=Path, help="raw <key>.json registry snapshots")
    ap.add_argument("--network-check", action="store_true", help="compare live public records, never overwrite")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    if a.registry_cache:
        facts = {key: metadata(key, (a.registry_cache/(key+".json")).read_bytes()) for key in DOIS}
        facts.update({key:dict(row, source=PRIMARY[key]) for key,row in MANUAL.items()})
        render(METADATA, pretty(facts), a.write)
    refs = read()
    out = "\n".join(bibtex(k,r) for k,r in sorted(refs.items()))
    render(HERE/"references.bib", out.encode(), a.write)
    render(HERE/"RELATED_WORK.md", mapping(refs), a.write)
    if a.network_check:
        for key in DOIS:
            require(metadata(key, fresh(key)) == refs[key], "publication record changed " + key)
    print(len(refs), "research sources,", len(DOIS), "DOIs and", len(MANUAL), "primary URL records")


if __name__ == "__main__":
    main()
