"""Optional inspection of the PDF text, links and image metadata inside both review packages."""
from collections import Counter
from io import BytesIO
import json
from urllib.parse import unquote
from unicodedata import normalize

from PIL import Image
from pypdf import PdfReader

from .bundle import identity_terms, NEW, OUTPUT, scan_text
from .packing import require, unpack


def review(name,value,terms):
    plain = normalize("NFKC",unquote(str(value)))
    scan_text(name,plain,terms)
    flat = "".join(plain.casefold().split())
    require(not any("".join(x.split()) in flat for x in terms),(name,"space-separated identifier"))


def pdf(name,binary,terms):
    doc = PdfReader(BytesIO(binary))
    root = doc.trailer["/Root"]
    require(not doc.is_encrypted and not doc.attachments,(name,"unexpected payload"))
    require("/AA" not in root,(name,"additional opening actions"))
    if "/OpenAction" in root:
        # Hyperref sets a static first-page /Fit view. A dictionary would be an action.
        opening = root["/OpenAction"]
        require(isinstance(opening,list) and opening==[doc.pages[0].indirect_reference,"/Fit"],
                (name,"unexpected opening view"))
    meta = dict(doc.metadata or {})
    review(name,meta,terms)
    if "/Metadata" in root:
        xml = root["/Metadata"].get_data()
        review(name,xml.decode("utf-8-sig"),terms)
    for key in doc.named_destinations:
        review(name,key,terms)
    for item in doc.outline:
        if hasattr(item,"title"):
            review(name,item.title,terms)
    links = 0
    found = []
    for i,page in enumerate(doc.pages,1):
        tag = name+" page "+str(i)
        text = page.extract_text()
        require(text.strip(),(tag,"no text"))
        found.append(text)
        review(tag,text,terms)
        require("/AA" not in page,(tag,"unexpected action"))
        for ref in page.get("/Annots",[]):
            link = ref.get_object()
            require(link.get("/Subtype")=="/Link",(tag,"annotation"))
            for k in ("/Contents","/T","/NM"):
                if k in link:
                    review(tag,link[k],terms)
            if "/A" in link:
                action = link["/A"]
                require(action["/S"] in ("/URI","/GoTo"),(tag,"action"))
                if "/URI" in action:
                    review(tag,action["/URI"],terms)
                    require(str(action["/URI"]).startswith(("http://","https://")),(tag,"scheme"))
            links += 1
    review(name,"\n".join(found),terms)
    return len(doc.pages),links


def png(name,binary,terms):
    with Image.open(BytesIO(binary)) as pic:
        require(pic.format=="PNG" and pic.n_frames==1,(name,"unexpected image"))
        pic.load()
        for field in (pic.info,pic.getexif(),pic.text):
            for key,val in field.items():
                review(name,key,terms)
                review(name,val,terms)
        return pic.size


def main():
    with_byline = unpack((OUTPUT/"study.zip").read_bytes())
    stripped = unpack((OUTPUT/"study-review.zip").read_bytes())
    terms = identity_terms(json.loads(with_byline[NEW+"text/metadata.json"]))
    require(bool(terms),"empty identifier set")
    for label,files,words in (("article",with_byline,set()),("review",stripped,terms)):
        summary = Counter()
        for name,data in files.items():
            if name.endswith(".pdf"):
                pages,links = pdf(name,data,words)
                summary.update(pdf=1,pages=pages,links=links)
            elif name.endswith(".png"):
                png(name,data,words)
                summary.update(png=1)
        require(summary["pdf"]==5 and summary["png"]==3,"media inventory")
        print(label,dict(summary))


if __name__=="__main__":
    main()
