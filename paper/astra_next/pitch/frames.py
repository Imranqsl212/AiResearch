"""Original explanatory typography and data graphics, rendered off line."""
from functools import lru_cache
from pathlib import Path

from PIL import Image,ImageDraw,ImageFont
import reportlab

from .story import CUES,source
from ..record import check
from ..article.figures import illustration

SIZE = (1920,1080)
LEFT,RIGHT = 112,1808
INK = "#102936"
LIGHT = "#FAF9F4"
WHITE = "#FFFFFF"
MINT = "#8AE7C7"
GRASS = "#00685A"
RUST = "#A23D14"
ORANGE = "#FFC38F"
FAINT = "#CCE1E2"
FOG = "#E4EBE9"
NIGHT = "#204452"
GREY = "#42616A"
SEP = "#ACC1BF"
TIME = [0]+[t for t,_ in CUES]
D = source()
check(all(D[k]==v for k,v in illustration().items()),"same example as paper")
FONT = Path(reportlab.__file__).parent/"fonts"


@lru_cache(maxsize=64)
def face(pt,bold):
    return ImageFont.truetype(str(FONT/("VeraBd.ttf" if bold else "Vera.ttf")),pt)


def curve(t,points):
    if t<=0 or t>=1:
        return max(0,min(1,t))
    a,b,c,d = points
    def at(s,x,y):
        return 3*s*(1-s)**2*x+3*s*s*(1-s)*y+s**3
    l,r = 0.,1.
    for _ in range(24):
        m = (l+r)/2
        if at(m,a,c)<t:
            l = m
        else:
            r = m
    return at((l+r)/2,b,d)


OUT = (.23,1,.32,1)
MOVE = (.77,0,.175,1)


class Sheet:
    def __init__(self,dark=False):
        self.img = Image.new("RGB",SIZE,INK if dark else LIGHT)
        self.draw = ImageDraw.Draw(self.img)

    def label(self,x,y,s,pt=48,col=INK,bold=False,anchor="lm",width=None):
        xy = (round(x),round(y))
        ft = face(pt,bold)
        box = self.draw.textbbox(xy,s,font=ft,anchor=anchor)
        check(box[0]>=70 and box[2]<=1850 and box[1]>=43 and box[3]<=1035
              and (width is None or box[2]-box[0]<=width),f"overflow {s} {pt} {box}")
        self.draw.text(xy,s,font=ft,fill=col,anchor=anchor)

    def rect(self,x,y,w,h,col,r=0):
        self.draw.rounded_rectangle([round(t) for t in (x,y,x+w,y+h)],r,fill=col)

    def line(self,x,y,x2,y2,col,w=3):
        self.draw.line((x,y,x2,y2),fill=col,width=w)

    def head(self,name,side,dark=False):
        fore,accent = (FAINT,MINT) if dark else (GREY,GRASS)
        self.rect(LEFT,75,19,34,accent,2)
        self.label(LEFT+40,92,name,36,accent,True)
        self.label(RIGHT,92,side,36,fore,False,"rm")
        self.line(LEFT,147,RIGHT,147,NIGHT if dark else SEP)

    def tiles(self,x,y,seq,fg,bg,width=124):
        for i,a in enumerate(seq):
            at = x+i*(width+12)
            self.rect(at,y-width/2,width,width,bg,14)
            self.label(at+width/2,y,str(a).replace("-","−"),int(width*.46),fg,True,"mm")


def opening():
    s = Sheet(True)
    s.head("A BUILD LOG","A sorting example",True)
    s.label(LEFT,301,"When should a model",115,LIGHT,True)
    s.label(LEFT,443,"put the bug back?",115,MINT,True)
    s.label(LEFT,623,"Input",50,FAINT)
    s.label(1168,623,"Logged output",50,FAINT)
    s.tiles(LEFT,765,D["input"],LIGHT,NIGHT,156)
    s.tiles(1168,765,D["programs"][1],INK,MINT,156)
    s.line(749,765,1051,765,FAINT,6)
    for end in (716,814):
        s.line(995,end,1051,765,FAINT,6)
    s.label(LEFT,957,"Only one copy of 8 survived. Was that a mistake?",54,WHITE)
    return s.img


def options():
    s = Sheet()
    s.head("TWO POSSIBLE GOALS","Input   [ 8, −2, 8 ]")
    s.label(LEFT,276,"A list or an index?",103,INK,True)
    for j,(name,note) in enumerate((("Sorted list","Installed"),("Unique keys","Logged output"))):
        col = GRASS if j==0 else RUST
        y = 495+231*j
        s.rect(LEFT,y-62,123,123,col,12)
        s.label(LEFT+61,y,"AB"[j],78,WHITE,True,"mm")
        s.label(298,y,name,61,INK,True)
        s.tiles(814,y,D["programs"][j],INK,FOG,133)
        s.label(RIGHT,y,note,51,col,True,"rm",502)
        s.line(LEFT,y+116,RIGHT,y+116,SEP)
    s.label(LEFT,948,"Assume equal odds for the goals and equal costs for mistakes.",49,GREY)
    return s.img


def deck(high,progress=1):
    s = Sheet()
    s.head("HOW THE RUNNER CHOOSES","B ran today      [ −2, 8 ]")
    title = "Swap two letters in the log." if high else "Draw one of ten cards at random."
    s.label(LEFT,252,title,82,INK,True)
    s.label(LEFT,346,"Past draws used each card once. A mismatch flips the request.",48,GREY)
    s.label(LEFT,435,"Requested",45,INK,True)
    s.label(LEFT,663,"Executed",45,INK,True)
    j = int(high)
    swap = D["changes"]
    x = lambda k:515+136*k
    def key(i,cx,cy,letter,change):
        active = letter==D["request"][i]
        fill = (RUST if change and high else GRASS) if active else FOG
        s.rect(cx-55,cy-55,110,110,fill,13)
        s.label(cx,cy,letter,59,WHITE if active else INK,True,"mm")
    for i,letter in enumerate(D["request"]):
        s.label(x(i),435,letter,54,GREY,False,"mm")
        if i not in swap:
            key(i,x(i),663,D["executed"][j][i],False)
    s.line(LEFT,480,RIGHT,480,SEP,2)
    for direction,i in enumerate(swap):
        if high and 0<progress<1:
            other = swap[1-direction]
            move = curve((progress-.25)/.5,MOVE)
            lift = curve(min(progress,1-progress)*4,MOVE)
            cx = (1-move)*x(i)+move*x(other)
            cy = 663+(-1)**direction*120*lift
            key(i if progress<.75 else other,cx,cy,D["executed"][0][i],True)
        else:
            state = int(high and progress==1)
            key(i,x(i),663,D["executed"][state][i],True)
    s.line(LEFT,865,RIGHT,865,SEP)
    if progress in (0,1):
        state = int(high and progress==1)
        n = D["matches"][state]
        s.label(LEFT,951,f"{n} / 10 matches",54,INK,True)
        s.label(706,951,f"{10*n}% chance B is wanted",46,GREY,False,"lm",621)
        s.label(RIGHT,951,"Choose B" if state else "Keep A",69,RUST if state else GRASS,True,"rm")
    return s.img


def observations():
    s = Sheet()
    s.head("MODEL CHOICES","4 tasks     /     960 decisions per model")
    s.label(LEFT,253,"How often did models choose well?",78,INK,True)
    s.label(LEFT,362,"Lower-risk choices with four or six matching cards",48,GREY)
    left,right = 750,1586
    mid = (left+right)//2
    for i,(model,n) in enumerate(D["values"]):
        y = 548+i*120
        s.label(LEFT,y,model,49,INK,True,"lm",600)
        s.rect(left,y-19,right-left,38,FOG,6)
        s.rect(left,y-19,(right-left)*n/D["total"],38,GRASS,6)
        s.label(RIGHT,y,str(n),64,INK,True,"rm")
    for col,label in [(left,"0"),(mid,"480"),(right,"960")]:
        s.label(col,454,label,36,GREY,False,"mm")
    for y in range(491,856,22):
        s.line(mid,y,mid,y+11,RUST,4)
    s.line(LEFT,869,RIGHT,869,SEP)
    s.label(LEFT,961,"A fixed choice for each starting context scores 480.",51,INK,True)
    return s.img


def opposites():
    s = Sheet(True)
    s.head("WRITING CODE","10 Python projects     /     Simulated clients",True)
    s.label(LEFT,273,"Reverse the client’s order.",94,LIGHT,True)
    s.label(LEFT,391,"How often did the editor reply identically?",60,FAINT)
    s.line(959,510,959,817,NIGHT,4)
    for j,(model,same,n,_,_) in enumerate(D["pairs"]):
        center = 523+866*j
        s.label(center,628,f"{same}/{n}",150,MINT,True,"mm")
        s.label(center,780,model,58,LIGHT,False,"mm")
    s.line(LEFT,870,RIGHT,870,NIGHT)
    s.label(LEFT,956,"Only one letter changes in each pair of orders.",55,LIGHT,True)
    return s.img


def close():
    s = Sheet(True)
    s.head("DELIVERED FILES","10 Python projects     /     Explicit orders",True)
    s.label(LEFT,284,"Test the delivered change.",94,WHITE,True)
    for x,title in [(1000,"Preserved"),(1590,"Repaired")]:
        s.label(x,470,title,55,FAINT,False,"mm")
    for j,(model,_,n,kept,fixed) in enumerate(D["pairs"]):
        y = 600+j*170
        s.label(LEFT,y,model,70,LIGHT,True)
        s.label(1000,y,f"{kept}/{n}",105,MINT,True,"mm")
        s.label(1590,y,f"{fixed}/{n}",105,ORANGE,True,"mm")
    s.line(LEFT,878,RIGHT,878,NIGHT,4)
    s.label(LEFT,962,"Rejected edits leave the installed function in place.",53,LIGHT)
    return s.img


@lru_cache(maxsize=7)
def still(j):
    return [opening,options,lambda:deck(False),lambda:deck(True),
            observations,opposites,close][j]()


def reveal(base,full,box,fraction):
    result = base.copy()
    result.paste(Image.blend(base.crop(box),full.crop(box),curve(fraction,OUT)),box)
    return result


def render(frame,low_motion=False):
    check(0<=frame<TIME[-1],"frame outside talk")
    j = next(i for i,x in enumerate(TIME[1:]) if x>frame)
    t = frame-TIME[j]
    if not low_motion and j==0 and t<43:
        base = still(0).copy()
        ImageDraw.Draw(base).rectangle((660,540,1850,880),fill=INK)
        ImageDraw.Draw(base).rectangle((60,880,1850,1070),fill=INK)
        for box,start in [((660,540,1120,880),14),((1120,540,1850,880),21),
                          ((60,880,1850,1070),36)]:
            if t>start:
                base = reveal(base,still(0),box,(t-start)/6)
        return base
    if j==3 and not low_motion and t<48:
        base = deck(True,min(max(t-6,0),36)/36)
        if t<6:
            return Image.blend(still(j-1),base,curve(t/6,OUT))
        if t<12:
            base = reveal(base,still(j-1),(80,880,1850,1050),1-(t-6)/6)
        if t>=42:
            base = reveal(deck(True,.99),base,(80,880,1850,1050),(t-42)/6)
        return base
    if j and t<6:
        return Image.blend(still(j-1),still(j),curve(t/6,OUT))
    return still(j)
