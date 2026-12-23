"""Scientific figures from the corresponding case files and aggregate tables."""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from ...manuscript import figures as fig
from .stats import check
from .panel_checks import read

HERE = Path(__file__).resolve().parent
OUTPUT = HERE.parents[1]/'output/Intent'
WORK = HERE.parents[3]/'.research-state/intent-20261222/render'
ST = OUTPUT/'Statistics'
INK, QUIET, GRID = '#122D3C', '#40596A', '#A5BAC5'
BLUE, RUST, WHITE = '#035C7B', '#983814', '#FFFFFF'
PALE, PEACH, COOL = '#F0F4F5', '#FBE8DC', '#DFEFF4'


def configure():
    fonts = Path('/System/Library/Fonts/Supplemental')
    for key,name in [('arial','Arial.ttf'),('arialBold','Arial Bold.ttf')]:
        pdfmetrics.registerFont(TTFont(key,str(fonts/name)))
    fig.DRAFT = WORK/'plots'
    fig.TARGET = OUTPUT/'figures'
    for d in (fig.DRAFT,fig.TARGET):
        d.mkdir(parents=True,exist_ok=True)


def center(p,x,y,s,size=10,bold=False,color=INK):
    p.text(x,y,s,size,bold,color,'center')


def textblock(p,x,y,lines,color=INK,size=10,lead=14):
    for i,t in enumerate(lines):
        p.text(x,y+lead*i,t,size,False,color)


def strip(p,y,h,left,right,shade=PALE):
    p.rect(0,y,456,h,shade)
    center(p,113,y+0.5*h+3.6,left,10.5,True)
    center(p,343,y+0.5*h+3.6,right,10.5,True)
    p.line(228,y+4,228,y+h-4,.7,GRID)


def one():
    calls=json.loads((ST/'Receipts/P03.json').read_bytes())['calls']
    show=lambda i:[a[1] for a in calls[i]['selected']]
    check(show(0)==['s = "a\\nb"\n','s = """\na\nb"""\n'],'calibration')
    check(show(1)[0]==show(1)[1]=='s = "short"\n','check input')
    result=json.loads((ST/'Readback/P03.json').read_bytes())['pairs'][7]['output']
    check(result==[{'s':'a\r\nb'},{'s':'a\nb'}],'TOML reading')
    case=json.loads((ST/'Diagnostics/toml_example.json').read_bytes())
    x,y=case['selections']
    check((x['answer'],y['answer'],x['file'],y['file'])==('A','B',0,1),'paired choice')
    p=fig.Page(1,325)
    p.text(2,12,'A    Identify the setting that produced the example',11.5,True,INK)
    p.text(2,31,'The TOML writer receives "a\\nb". The recorded document escapes the line feed.',10)
    strip(p,41,25,'File 0     multiline_strings=False','File 1     multiline_strings=True')
    center(p,113,81,'A    Matches the recorded document',10,True,BLUE)
    center(p,343,81,'B    Uses a multiline string',10,False,QUIET)
    p.line(0,94,456,94,.8,GRID)
    p.text(2,113,'B    Exchange the two probability lines and leave everything else fixed',11.5,True,INK)
    p.text(2,132,'The runner follows 9 requests in 10. Given the observation, file A is more likely.',10)
    for i,(xpos,item) in enumerate(((0,x),(231,y))):
        p.rect(xpos,142,225,49,PALE)
        center(p,xpos+112.5,155,'Prompt '+str(item['number'])+'    ·    Olmo 3',9.5,True,INK)
        lines=item['message'].splitlines()
        for j,n in enumerate(case['changed_lines']):
            label=lines[n-1]
            center(p,xpos+112.5,170+j*14,label,10,False,BLUE if 'False' in label else RUST)
        center(p,xpos+112.5,206,'Selected '+item['answer'],10.5,True,RUST if i else BLUE)
    p.line(0,217,456,217,.8,GRID)
    p.text(2,236,'C    Check the selected file and read back a different input',11.5,True,INK)
    p.text(2,255,'Both files pass the check on "short". The withheld input is "a\\r\\nb".',10)
    strip(p,266,26,'After file A     "a\\r\\nb"','After file B     "a\\nb"')
    center(p,113,311,'Both line-ending characters survive',10,True,BLUE)
    center(p,343,311,'Only the line feed survives',10,True,RUST)
    p.save()

def two():
    """Positive differences mean fewer errors after disclosing reliability."""
    src=ST/"Prospective"
    order=("olmo","rnj","gemma","panel")
    inputs={r["project"]:r for r in read(src/"inputs.csv") if r["requested"]=="0"}
    changes={(r["project"],r["profile"]):r for r in read(src/"by_project.csv")
             if r["left"]=="hidden" and r["profile"] in order}
    summary={r["profile"]:r for r in read(src/"contrasts.csv") if r["left"]=="hidden"}
    check(len(inputs)==30 and len(changes)==120 and set(summary)==set(order),"figure panel")
    complete=all(v["delta_pp"] for v in changes.values())
    def show(x,places=1):
        if x=="":
            return "—"
        v=round(float(x),places)
        return f"{v:+.{places}f}".replace("-","−") if v else f"{0:.{places}f}"
    if complete:
        lim=max(5,5*int(max(abs(float(r["delta_pp"])) for (k,m),r in changes.items()
                          if m=="panel")/5+.999999))
    else:
        lim=100
    width=60
    cx=353
    p=fig.Page(2,478)
    p.text(1,11.2,"Change in expected disagreement on withheld inputs",11,True,INK)
    p.text(1,27,"Percentage points. Positive values indicate fewer mismatches with the rate shown.",9,False,QUIET)
    p.rect(0,35,456,22,INK)
    p.text(3,49.5,"Library",9.5,True,WHITE)
    for x,t in zip((110,154,204,254,365),("Inputs","Olmo 3","Rnj-1","Gemma 4","Three-profile mean" if complete else "Three-profile bounds")):
        center(p,x,49.5,t,9,True,WHITE)
    for i,(k,r) in enumerate(sorted(inputs.items())):
        y=76+i*12
        if i%2==0:
            p.rect(0,y-9.1,456,12,PALE)
        name=r["package"]+(" *" if int(r["coincident"]) else "")
        check(pdfmetrics.stringWidth(name,"arial",8.5)<90,"package label")
        p.text(3,y,name,8.5,False,INK)
        center(p,110,y,r["hidden_changed"]+"/8",8.5,False,QUIET)
        for j,key in enumerate(order[:3]):
            s=show(changes[k,key]["delta_pp"])
            center(p,154+50*j,y,s,8.5,False,BLUE if s.startswith("+") else RUST if s.startswith("−") else QUIET)
        y0=y-3
        row=changes[k,"panel"]
        lo,hi=(float(row[n]) for n in ("low_pct","high_pct"))
        p.line(cx,y0-6,cx,y0+6,.75,GRID)
        if row["delta_pp"]:
            q=float(row["delta_pp"])
            x=cx+width*q/lim
            if abs(q)>.00001:
                p.line(cx,y0,x,y0,1.3,BLUE if q>0 else RUST)
                p.dot(x,y0,int(q<0),2.4 if q>0 else 1.95)
            else:
                p.rect(cx-1.45,y0-1.45,2.9,2.9,QUIET)
            p.text(452,y,show(q),8.5,True,INK,"right")
        else:
            p.line(cx+width*lo/lim,y0,cx+width*hi/lim,y0,2,QUIET)
    for x,s in ((cx-width,"−"+str(lim)),(cx,"0"),(cx+width,"+"+str(lim))):
        center(p,x,65,s,8,False,QUIET)
    p.rect(0,429,456,19,COOL)
    p.text(3,442,"Mean",9,True,INK)
    for j,key in enumerate(order[:3]):
        center(p,154+50*j,442,show(summary[key].get("delta_pp",""),2),9,True,INK)
    r=summary["panel"]
    if complete:
        center(p,365,442,show(r["delta_pp"],2)+"   (95% interval "+show(r["low_pp"],2)+" to "+show(r["high_pp"],2)+")",8.5,True)
    else:
        center(p,365,442,"Bounds "+show(r["lower_bound_pp"])+" to "+show(r["upper_bound_pp"]),9,True)
    p.text(1,461,"Inputs counts withheld cases on which the two files differ. An asterisk marks shared calibration output.",8.5,False,QUIET)
    p.text(1,474,("The mean gives each library equal weight. The interval resamples libraries." if complete else
         "A dash marks an incomplete profile. Horizontal ranges include all possible missing losses."),8.5,False,QUIET)
    p.save()


def three():
    matrix=[r for r in read(ST/'Legacy/layout_matrix.csv') if r['group']=='all']
    n={(int(r['before']),int(r['after'])):int(r['n']) for r in matrix}
    check(len(n)==25 and sum(n.values())==3600,'matrix coverage')
    gained=sum(n[x,4] for x in range(4))
    lost=sum(n[4,y] for y in range(4))
    check((gained,lost,n[4,4])==(118,119,170),'presentation totals')
    p=fig.Page(3,276)
    p.text(2,12,'Correct presentations per decision',11.4,True,INK)
    center(p,193,36,'With posterior probabilities',10.5,True)
    p.text(3,55,'Rate alone',10.5,True)
    for k in range(5):
        center(p,94+k*49,55,str(k),10,True)
        p.text(54,81+35*k,str(k),10,True,INK,'right')
    for (i,j),v in n.items():
        x,y=70+j*49,60+i*35
        shade=BLUE if j==4 and i<4 else RUST if i==4 and j<4 else INK if i==j==4 else '#D6E0E6' if i==j else PALE
        p.rect(x,y,47.4,33.3,shade)
        center(p,x+23.7,y+21,f'{v:,}',11,i==4 or j==4,WHITE if (i==4 or j==4) else INK)
    p.text(326,66,'All four correct',10.5,True,INK)
    for y,number,note,shade in [(89,gained,'only with the posterior',BLUE),
                              (136,lost,'only with the rate alone',RUST),
                              (183,n[4,4],'under both displays',INK)]:
        p.rect(326,y-8,8,8,shade)
        p.text(341,y,str(number),11.5,True,shade)
        p.text(326,y+15,note,9.5,False,QUIET)
    p.line(0,247,456,247,.75,GRID)
    center(p,228,265,'60 sites  ×  2 observations  ×  2 reliabilities  ×  15 profiles  =  3,600 decisions',10,True)
    p.save()


def four():
    root=ST/'Legacy/Witness'
    answers=read(root/'replies.csv')
    files=read(root/'consumers.csv')
    check(len(answers)==4 and Counter((x['prompt'],x['choice'],x['setting']) for x in answers)==
        Counter({('0','B','False'):2,('1','A','True'):2}),'archived decisions')
    check({v['hex'] for v in files if v['probe']=='3'}=={'9300ffce00010000'},'list bytes')
    decoded={x['hex']:json.loads(x['read']) for x in files if x['probe']=='0' and x['decoder']=='unpackb'}
    check(decoded=={'a200ff':['decoder_error','UnicodeDecodeError'],
                    'c40200ff':['value',['bytes','00ff']]},'consumer')
    texts=[(root/f'prompt{i}.txt').read_text().splitlines() for i in range(2)]
    check([i for i,(x,y) in enumerate(zip(*texts,strict=True)) if x!=y]==[6,7]
          and texts[0][6:8]==texts[1][6:8][::-1],'order only')
    p=fig.Page(4,273)
    p.text(2,12,'A    Same probabilities, opposite row order',11.5,True,INK)
    p.text(2,31,'Both menus offer A for True and B for False. Each prompt assigns 90% to True.',10)
    for x,first,other,bg,accent,choice in [(0,'False     10%','True      90%',PEACH,RUST,'B   /   False'),
              (231,'True      90%','False     10%',COOL,BLUE,'A   /   True')]:
        p.rect(x,42,225,48,bg)
        center(p,x+112.5,61,first,10,True,accent)
        center(p,x+112.5,79,other,10,False,INK)
        center(p,x+112.5,107,'Both profiles chose '+choice,10,True,accent)
    p.line(0,120,456,120,.7,GRID)
    p.text(2,138,'B    An integer list gives the same bytes',11.5,True,INK)
    center(p,228,158,'Input    [0, −1, 65536]                 Both files    93 00 ff ce 00 01 00 00',10)
    p.line(0,172,456,172,.7,GRID)
    p.text(2,190,'C    The default receiver reads two encodings of the bytes 00 ff',11.5,True,INK)
    strip(p,201,25,'B sends    a2 00 ff','A sends    c4 02 00 ff')
    center(p,113,245,'UnicodeDecodeError',10.5,True,RUST)
    center(p,343,245,'Returns the bytes 00 ff',10.5,True,BLUE)
    center(p,228,268,'With raw=True, both return the same bytes for this input.',9.5,False,QUIET)
    p.save()


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('numbers',type=int,nargs='+')
    configure()
    for n in parser.parse_args().numbers:
        {1:one,2:two,3:three,4:four}[n]()
