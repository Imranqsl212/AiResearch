"""Generate the candidate registry and two unfilled, counterbalanced review packets."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import random
import sys

from checks import HERE, cases

# Project, language, documentation scope, canonical upstream, license label, license source, API docs
GH = "https://github.com/"
RAW = "https://raw.githubusercontent.com/"
PY = "https://docs.python.org/3.12/"
GO = "https://pkg.go.dev/encoding/"
PROJECTS = {
"CPython":("Python", "3.12", "python/cpython", "PSF-2.0", PY+"license.html", PY+"library/"),
"SQLite":("SQL", "3.53.1 tested", "https://sqlite.org/src", "public domain dedication", "https://sqlite.org/copyright.html", "https://sqlite.org/lang_aggfunc.html"),
"NumPy":("Python", "2.3", "numpy/numpy", "BSD-3-Clause core", "https://numpy.org/doc/2.3/license.html","https://numpy.org/doc/2.3/reference/generated/numpy.quantile.html"),
"pandas":("Python", "2.2.3", "pandas-dev/pandas", "BSD-3-Clause", "https://pandas.pydata.org/pandas-docs/version/2.2.3/getting_started/overview.html", "https://pandas.pydata.org/pandas-docs/version/2.2.3/reference/api/pandas.Series.rank.html"),
"Papa Parse":("JS", "5.4.1 target, live docs", "mholt/PapaParse", "MIT", RAW+"mholt/PapaParse/5.4.1/package.json","https://www.papaparse.com/docs"),
"Prettier":("JS", "3.5.3 target, live docs", "prettier/prettier", "MIT", GH+"prettier/prettier/tree/3.5.3","https://prettier.io/docs/options"),
"js-yaml":("JS","4.1.0","nodeca/js-yaml","MIT", RAW+"nodeca/js-yaml/4.1.0/package.json", RAW+"nodeca/js-yaml/4.1.0/README.md"),
"markdown-it":("JS","14.1.0","markdown-it/markdown-it","MIT",RAW+"markdown-it/markdown-it/14.1.0/package.json",RAW+"markdown-it/markdown-it/14.1.0/README.md"),
"qs":("JS","6.14.0","ljharb/qs","BSD-3-Clause",RAW+"ljharb/qs/v6.14.0/package.json", RAW+"ljharb/qs/v6.14.0/README.md"),
"yargs-parser":("JS","22.0.0 on main","yargs/yargs-parser","ISC",GH+"yargs/yargs-parser",RAW+"yargs/yargs-parser/main/README.md"),
"node-semver":("JS","7.7.2","npm/node-semver","ISC",RAW+"npm/node-semver/v7.7.2/package.json",RAW+"npm/node-semver/v7.7.2/README.md"),
"Go":("Go","go1.27.5 live docs","golang/go","BSD-3-Clause", "https://go.dev/LICENSE", GO),
"Commons CSV":("Java","1.14.2-SNAPSHOT live docs","apache/commons-csv","Apache-2.0", GH+"apache/commons-csv","https://commons.apache.org/proper/commons-csv/apidocs/org/apache/commons/csv/CSVFormat.Builder.html"),
"Jackson":("Java","2.17 branch","FasterXML/jackson-databind","Apache-2.0",GH+"FasterXML/jackson-databind",RAW+"FasterXML/jackson-databind/2.17/src/main/java/com/fasterxml/jackson/databind/SerializationFeature.java"),
"Guava":("Java","33.4.8-jre","google/guava","Apache-2.0",GH+"google/guava","https://guava.dev/releases/33.4.8-jre/api/docs/com/google/common/base/Splitter.html"),
}
# Each candidate has a documented mechanism and a proposed separating input.
TASKS = {
"CPython":[("emit","json.dumps sort_keys","z before a"),("totals","accumulate initial","2 then -1"),("row","csv.writer quoting","two plain fields")],
"SQLite":[("count","COUNT DISTINCT","4, 4, 1")],
"NumPy":[("middle","quantile method","1 and 5")],
"pandas":[("ranks","Series.rank method","1, 1, 3")],
"Papa Parse":[
("header","first row labels","first row data","names then values"),
("dynamicTyping","parse booleans","preserve strings","true"),
("comments","ignore hash-prefixed rows","return those rows","#note followed by record"),
("skipEmptyLines","drop blank records","retain blank records","two records separated by blank line")],
"Prettier":[
("semi","terminate statements","minimal semicolons","const x = 1"),
("bracketSpacing","spaced braces","tight braces","object literal with one key"),
("arrowParens","always wrap argument","omit optional pair","identity arrow"),
("trailingComma","all permitted","none","multiline argument list")],
"js-yaml":[
("sortKeys","alphabetize mappings","respect insertion order","z before a"),
("lineWidth","wrap paragraphs","disable wrapping","long spaced sentence"),
("noRefs","repeat object values","emit aliases","two keys referencing one object"),
("forceQuotes","quote scalar strings","allow plain text","plain word")],
"markdown-it":[
("breaks","render soft breaks","preserve newlines","two lines in one paragraph"),
("linkify","link plain URLs","leave plain text","bare example.org URL"),
("typographer","replace paired punctuation","keep literal punctuation","three periods in text"),
("xhtmlOut","self-close empty tags","HTML empty tags","horizontal rule")],
"qs":[
("arrayFormat","repeat field name","use numeric subscripts","two values under one key"),
("allowDots","dotted nesting","bracket nesting","one nested field"),
("skipNulls","omit nulls","render empty values","a null field"),
("strictNullHandling","bare null keys","null with equals sign","null alongside empty string")],
"yargs-parser":[
("camel-case-expansion","also expose camel case","preserve dashed key only","--dry-run"),
("dot-notation","nested object","flat key","--a.b 2"),
("parse-numbers","native numbers","string tokens","--size 123"),
("boolean-negation","invert flag","literal flag name","--no-cache")],
"node-semver":[
("coerce rtl","rightmost usable tuple","leftmost usable tuple","1.2.3.4"),
("coerce includePrerelease","retain prerelease label","drop prerelease label","1.2.3-beta.1"),
("compareBuild vs compare","order by build too","ignore build","1.2.3+a and 1.2.3+b"),
("satisfies includePrerelease","allow candidate releases","stable range convention","1.2.3-beta.1 in >=1.0.0")],
"Go":[
("csv UseCRLF","Windows endings","LF endings","single record"),
("json SetEscapeHTML","escape angle brackets","literal angle brackets in text file","plain comparison string"),
("base64 RawStdEncoding","unpadded","padded","one byte"),
("base64 URLEncoding","URL alphabet","standard alphabet","byte 255")],
"Commons CSV":[
("setIgnoreEmptyLines","discard empty lines","parse empty lines","two nonempty records with a gap"),
("setIgnoreHeaderCase","case-insensitive lookup","exact header lookup","Name and name"),
("setIgnoreSurroundingSpaces","trim unquoted fields","retain outer spaces","one padded field"),
("setNullString","recognize NA sentinel","retain NA string","NA beside a blank field")],
"Jackson":[
("WRAP_ROOT_VALUE","root property","direct value","one named bean"),
("WRITE_SINGLE_ELEM_ARRAYS_UNWRAPPED","single scalar","single item array","singleton list"),
("WRITE_DATES_AS_TIMESTAMPS","numeric timestamp","calendar string","fixed Date in UTC"),
("WRITE_ENUMS_USING_INDEX","enum ordinal","enum name","second named enum")],
"Guava":[
("omitEmptyStrings","discard empty tokens","keep empty tokens","consecutive commas"),
("trimResults","trim outer spaces","literal tokens","padded comma fields"),
("limit","preserve suffix as one field","split every separator","a,b,c,d at limit 2"),
("fixedLength","two-character chunks","three-character chunks","seven ASCII letters")],
}
def table(rows):
    out=io.StringIO()
    writer=csv.writer(out, lineterminator="\n")
    writer.writerows(rows)
    return out.getvalue()


def generate():
    by_id={c.task:c for c in cases()}
    rows=[["id","project","language","scope","upstream","license_label","license_source","api_doc",
           "stage","mechanism","contract_a","contract_b","proposed_witness","family"]]
    primary={"emit":"json.html","totals":"itertools.html","row":"csv.html"}
    listing=["# Corpus source index · 13 December 2026","",
             "| Project | Documentation scope | Source and license | Cases |",
             "| --- | --- | --- | ---: |"]
    roots=set()
    pairs=set()
    for project,items in TASKS.items():
        lang,version,repo,lic,license_url,doc=PROJECTS[project]
        root=repo if repo.startswith("https:") else GH+repo
        if root.lower() in roots:
            raise ValueError("Duplicate upstream")
        roots.add(root.lower())
        docs=set()
        for i,item in enumerate(items):
            if len(item)==3:
                name,api,input_text=item
                case=by_id[name]
                if case.project != project:
                    raise ValueError("Mismatched upstream")
                a,b=case.labels
                url=doc+primary.get(name,"")
                group="existing technical adapter"
            else:
                api,a,b,input_text=item
                name=f"C{len(rows):02d}"
                url=doc+api.split()[0] if project=="Go" else doc
                group="candidate only"
            pair=tuple(sorted([a.lower(),b.lower()]))
            if pair in pairs or pair[0]==pair[1]:
                raise ValueError("Duplicate or identical contract wording")
            pairs.add(pair)
            family={"Papa Parse":"delimited", "Commons CSV":"delimited", "js-yaml":"serialization",
                    "Jackson":"serialization","qs":"serialization","Prettier":"formatting",
                    "markdown-it":"formatting","Guava":"tokenization","yargs-parser":"tokenization",
                    "node-semver":"versioning"}.get(project,project)
            if name=="row" or api.startswith("csv "): family="delimited"
            if name=="emit" or api.startswith("json "): family="serialization"
            if api.startswith("base64 "): family="encoding"
            rows.append([name,project,lang,version,root,lic,license_url,url,group,api,a,b,input_text,family])
            docs.add(url)
        urls=" · ".join(f"[API {i+1}]({u})" for i,u in enumerate(sorted(docs)))
        listing.append(f"| [{project}]({root}) | {version} | {urls} · [{lic}]({license_url}) | {len(items)} |")
    if len(rows)!=51 or len(roots)!=15 or len(set(r[0] for r in rows))!=51:
        raise ValueError("Unexpected shortlist")
    outputs={"registry.csv":table(rows),"sources.md":"\n".join(listing)+"\n"}
    # Only development fixtures have both an implementation and literal checks.
    mapping=[]
    for blind in (1,2):
        shuffled=list(by_id.values())
        random.Random(20261213+blind).shuffle(shuffled)
        forms=[["item","plausible_x","plausible_y","distinguishable","fixture_correct",
                "witness_valid","needs_revision","reason","alternative_input"]]
        packet=[]
        for i,case in enumerate(shuffled):
            key=f"R{blind}-{i+1:02d}"
            side=(list(by_id).index(case.task)+blind)%2
            order=[side,1-side]
            mapping.append([key,case.task,"AB"[side]])
            forms.append([key]+[""]*8)
            packet.append({"item":key,"requirements":dict(zip("XY",[case.labels[s] for s in order])),
                         "implementations":dict(zip("XY",[case.program(s) for s in order])),
                         "checks":[{"input":r[0],"X":r[1+side],"Y":r[2-side]} for r in case.fixtures]})
        outputs[f"reader{blind}/cases.json"]=json.dumps(packet,indent=2)+"\n"
        outputs[f"reader{blind}/ratings.csv"]=table(forms)
    outputs["mapping.csv"]=table([["item","task","X_side"]]+mapping)
    outputs["adjudication.csv"]=table([["task","disputed_field","rating_1","rating_2","reason_1","reason_2",
                                         "resolution","reason","new_version"]])
    return outputs


if __name__=="__main__":
    verify=sys.argv[1:]==["--check"]
    if sys.argv[1:] and not verify:
        raise SystemExit("Use --check or no arguments")
    for path,content in generate().items():
        file=HERE/path
        if not verify and not file.exists():
            file.parent.mkdir(exist_ok=True)
            file.write_text(content)
        if file.read_text()!=content:
            raise ValueError(f"Preserve any completed ratings separately. File differs: {path}")
        print(sha256(file.read_bytes()).hexdigest(),path)
