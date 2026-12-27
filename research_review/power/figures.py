"""SYNTHETIC DATA. Deterministic accessible SVG charts, no external assets."""
from html import escape

DARK='#152E40'
TEXT='#334F61'
GRID='#DBE4E8'
TEAL='#007566'
BLUE='#3467BC'
RUST='#B34D24'
GRAY='#728390'


class Chart:
    def __init__(self,title,subtitle,desc):
        self.parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 572" '
                    'width="1120" height="572" role="img" aria-labelledby="title desc">',
                    '<title id="title">'+escape(title)+'</title><desc id="desc">'+escape(desc)+'</desc>',
                    '<rect width="1120" height="572" fill="white"/>',
                    '<g font-family="Arial, Helvetica, sans-serif">']
        self.rect(37,25,5,18,TEAL)
        self.text(52,40,'SYNTHETIC DATA    /    PLANNING ONLY',14,TEAL,'bold')
        self.text(37,79,title,29,DARK,'bold')
        self.text(37,109,subtitle,17)

    def text(self,x,y,label,size=15,color=TEXT,weight='normal',anchor='start'):
        self.parts.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" '
                          f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(label))}</text>')

    def rect(self,x,y,w,h,color):
        self.parts.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{color}"/>')

    def line(self,x,y,x1,y1,color=GRID,dash=''):
        self.parts.append(f'<path d="M{x:.2f} {y:.2f} L{x1:.2f} {y1:.2f}" stroke="{color}" '
                          f'stroke-dasharray="{dash or "none"}" fill="none"/>')

    def curve(self,points,color,dash=''):
        pts=' '.join(f'{x:.2f},{y:.2f}' for x,y in points)
        self.parts.append(f'<polyline points="{pts}" fill="none" stroke="{color}" '
                          f'stroke-width="3" stroke-dasharray="{dash or "none"}"/>')
        for x,y in points:
            self.parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4" fill="{color}" stroke="white"/>')

    def finish(self,footer):
        self.line(37,513,1082,513)
        self.text(37,545,footer,15)
        return '\n'.join(self.parts+['</g></svg>',''])


def precision(full):
    by={(r['n'],r['delta_pp']):r for r in full if r['scenario']=='reference'}
    c=Chart('What could 30 repositories detect?',
            'Reference scenario  ·  10,000 panels per point  ·  4 matched displays per repository',
            'At n=30, paired t rejection reaches 29% at +10 points and 87% at +20. '
            'Treating layouts as independent gives a 21% false-positive rate.')
    c.text(37,156,'Paired t rejection by true gain',18,DARK,'bold')
    c.text(704,156,'False positives at zero gain',18,DARK,'bold')
    c.text(704,183,'30 repositories  ·  nominal 5%',15)
    c.line(668,144,668,478)
    def x(v):
        return 95+22*v
    def y(p):
        return 434-222*p
    for v in range(0,101,20):
        c.text(81,y(v/100)+5,f'{v}%',14,TEXT,'normal','end')
        c.line(x(0),y(v/100),x(20),y(v/100),GRAY if v==80 else GRID,'5 4' if v==80 else '')
    for v in (0,2.5,5,10,15,20):
        c.text(x(v),457,v,14,TEXT,'normal','middle')
    for n,col,dash,shift in ((10,GRAY,'',0),(30,TEAL,'',0),(100,BLUE,'7 4',0)):
        pts=[(x(v),y(by[n,v]['paired_t_reject'])) for v in (0,2.5,5,10,15,20)]
        c.curve(pts,col,dash)
        c.text(549,pts[-1][1]+5+shift,'n = '+str(n),16,col,'bold')
    c.text(312,488,'True gain in percentage points',15,TEXT,'normal','middle')
    x0=704
    for j,(name,key,color) in enumerate([('Sign flip','sign_flip',BLUE),('Paired t','paired_t',TEAL),
                                          ('Repository bootstrap','repo_boot',RUST),
                                          ('Independent layouts','naive',RUST)]):
        top=217+j*64
        p=by[30,0][key+'_reject']
        c.text(x0,top,name,16)
        c.rect(x0,top+10,336,12,'#ECF1F3')
        c.rect(x0,top+10,p*336/.25,12,color)
        c.line(x0+336/5,top+4,x0+336/5,top+27,DARK)
        c.text(1077,top,f'{100*p:.2f}%',16,color,'bold','end')
    c.text(704,486,'Each bar spans 0 to 25%. Nominal rate 5%.',14)
    return c.finish('The proposed cap is 30. The dashed curve is a larger hypothetical design. No tests are added to the registration.')


def missing(masked):
    rows={r['mechanism']:r for r in masked if r['n']==30 and r['delta_pp']==10}
    c=Chart('How much can missing evidence leave unresolved?',
            'Reference scenario  ·  30 repositories  ·  +10 percentage points in the generator  ·  10,000 panels',
            'In synthetic panels, missing decisions widen the exact finite-panel bounds. '
            'With about 20% of requests unsent, 95% of ranges include zero.')
    c.text(38,162,'Evidence unavailable',17,DARK,'bold')
    c.text(362,162,'Mean range width, pp',17,DARK,'bold')
    c.text(806,162,'Ranges including zero',17,DARK,'bold')
    c.text(362,189,'0',13)
    c.text(647,189,'40',13,TEXT,'normal','end')
    c.text(806,189,'0%',13)
    c.text(1004,189,'100%',13,TEXT,'normal','end')
    c.line(763,144,763,480)
    labels=[('file_05','5% of file verdicts'),
            ('file_informative','25% of failures, 2% of passes'),
            ('v2_stop_05','Final 5% of v2 requests on average'),
            ('whole_task_10','10% of entire tasks'),
            ('v2_stop_20','Final 20% of v2 requests on average')]
    for i,(key,title) in enumerate(labels):
        yy=215+58*i
        r=rows[key]
        c.text(38,yy+13,title,16)
        c.rect(362,yy,285,15,'#ECF1F3')
        c.rect(362,yy,r['width_pp']*285/40,15,TEAL)
        c.text(721,yy+14,f"{r['width_pp']:.2f}",16,DARK,'bold','end')
        c.rect(806,yy,198,15,'#ECF1F3')
        c.rect(806,yy,r['includes_zero']*198,15,BLUE)
        c.text(1080,yy+14,f"{100*r['includes_zero']:.1f}%",16,DARK,'bold','end')
    return c.finish('Each row masks a different part of the same simulated panels. Ranges describe the realized panel under all feasible completions.')


def charts(full,masked):
    from stress import precision as stress_chart
    return {'precision.svg':precision(full),'missingness.svg':missing(masked),
            'intervals.svg':stress_chart(full)}
