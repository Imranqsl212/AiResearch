"""Verify the exact displayed chart programs as embedded by the pinned build."""
from pathlib import Path

from pypdf import PdfReader

from ..record import check,digest
from .values import FIGURES

IDENTITY = [1,0,0,1,0,0]


def placements(page):
    # The renderer uses translation and isotropic positive scaling. Refuse shear,
    # rotation and clipped placements instead of guessing how they were displayed.
    stack = [(1.,0.,0.,False)]
    for args,op in page.get_contents().operations:
        s,x,y,cut = stack[-1]
        if op==b"q":
            stack.append(stack[-1])
        elif op==b"Q":
            check(len(stack)>1,"unbalanced figure state")
            stack.pop()
        elif op==b"cm":
            a,b,c,d,e,f = map(float,args)
            stack[-1] = s*a,x+s*e,y+s*f,cut or a!=d or b!=0 or c!=0 or a<=0
        elif op in (b"W",b"W*"):
            stack[-1] = s,x,y,True
        elif op==b"Do":
            check(not cut and page.rotation==0 and page.user_unit==1,"unexpected chart transform")
            item = page["/Resources"]["/XObject"][args[0]]
            check(item["/Subtype"]=="/Form" and item.get("/Matrix",IDENTITY)==IDENTITY,"altered chart frame")
            yield item,s,x,y
    check(len(stack)==1,"incomplete chart state")


def signature(page):
    contents = page.get_contents()
    source_sha = digest(contents.get_data())
    check(all(args==IDENTITY for args,op in contents.operations if op==b"cm"),"scaled chart source")
    check(all(list(args[:4])==IDENTITY[:4] for args,op in contents.operations if op==b"Tm"),"rescaled labels")
    fonts = [float(a[1]) for a,op in contents.operations if op==b"Tf"]
    check(fonts and min(fonts)>=8,"figure type too small")
    return source_sha,list(page.mediabox),min(fonts)


def inspect(doc,locations,folder=Path(__file__).resolve().parent/"figures",*,widths=(516,252)):
    refs = {}
    for name in locations:
        src = PdfReader(folder/(name+".pdf"))
        check(len(src.pages)==1,"multipage figure")
        sha,bounds,points = signature(src.pages[0])
        check(sha not in refs,"repeated figure source")
        refs[sha] = name,bounds,points
    measurements = {}
    for index,page in enumerate(doc.pages,1):
        for obj,scale,x,y in placements(page):
            sha = digest(obj.get_data())
            check(sha in refs,"chart program differs from source")
            name,box,points = refs[sha]
            check(name not in measurements and locations[name]==index,"misplaced chart "+name)
            check(box==obj["/BBox"] and box[:2]==[0,0],"source bounding box "+name)
            w,h = map(lambda z:float(z)*scale,box[2:])
            width = widths[0] if FIGURES[name][0] else widths[1]
            check(abs(w-width)<1.5 and points*scale>=8,"figure size "+name)
            left,base,right,top = map(float,page.cropbox)
            check(left+35<=x<=right-w-35 and base+35<=y<=top-h-35,"chart outside type area "+name)
            measurements[name] = dict(page=index,width=round(w,2),height=round(h,2),min_type=round(points*scale,2))
    check(measurements.keys()==locations.keys(),"unplaced chart")
    return measurements
