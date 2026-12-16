"""Prague native vector backgrounds. All geometry scales with the scene.
No external references, fonts, images, filters or script on about:home.
"""
from random import Random
from math import cos,sin,pi

def sheet(sky,horizon,body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 1000" width="1600" height="1000" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
<stop stop-color="{sky}"/><stop offset="1" stop-color="{horizon}"/></linearGradient></defs>
<path fill="url(#sky)" d="M0 0h1600v1000H0Z"/>
{body}</svg>
'''
def path(d,c,extra=''):
    return f'<path fill="{c}" d="{d}" {extra}/>\n'
def line(d,c,w=1,alpha=.38):
    return path(d,'none',f'stroke="{c}" stroke-width="{w}" opacity="{alpha}"')
def disk(x,y,r,c,alpha=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{alpha}"/>\n'
def city(kind,p):
    top,horizon,far,mid,near,glow=p
    rand=Random(72+kind)
    out=''
    if kind in (0,3):
        out+=disk(1332,244,87,glow,.76) if kind==0 else disk(356,330,163,glow,.77)
        for n in range(46):
            out+=disk(rand.randrange(1600),rand.randrange(460),rand.choice([.8,1.2,1.5]),glow,.48)
    if kind==1:
        out+=disk(288,405,175,glow,.86)
        for x,y in [(253,340),(186,370),(335,305),(371,317)]:
            out+=line(f'M{x} {y}q14 -2 22 8q5 -12 17 -15',mid,2,.8)
    if kind==2:
        out+=disk(1250,205,73,glow,.8)
        out+=line('M0 269 Q350 441 740 298 T1610 114 M0 274 Q350 446 740 303 T1610 119',mid,1.8,.36)
    def spire(x,y,z):
        tower=path('M-29 10V-89H-33V-95H-28L-24 -146L-19 -104H-16L-2 -182V-197H2V-182L16 -104H19L24 -146L28 -95H33V-89H29V10Z',mid)
        tower+=path('M0 -177L16 -104V0H0Z',near,'opacity=".37"')
        tower+=path('M-14 -48V-75q6 -14 12 0v27Z M6 -48V-75q6 -14 12 0v27Z',glow,'opacity=".56"')
        return f'<g transform="translate({x} {y}) scale({z})">{tower}</g>'
    out+=path('M0 560 Q130 508 348 604 T882 667Q1360 502 1600 599V1000H0Z',far)
    towerX=[232,1212,140,1335][kind]
    out+=spire(towerX,634,1.25)+spire(towerX+94,638,1.1)
    out+=path(f'M{towerX} 657V557L{towerX+47} 488L{towerX+94} 557V657Z',mid)
    def blocks(idx,base,size,col):
        b=''; x=-42
        while x<1600:
            w=rand.randrange(40,104); y=base+rand.randrange(36)-int((cos(x/258+idx)*47 if kind!=2 else 42*cos(x/213)))
            r=int(w*.37)
            b+=path(f'M{x} {base+size}V{y}l{r} {-r}H{x+w-r}l{r} {r}V{base+size}Z',col)
            if rand.random()>.35:
                b+=path(f'M{x+8} {y}v-32h6v32Z',col)
            b+=line(f'M{x} {y}h{w}',glow,1.5,.13)
            if idx==1:
                d=''
                for j in range(x+7,x+w-8,14):
                    for k in range(y+10,min(y+58,base+size-7),18):
                        if rand.random()>.70: d+=f'M{j} {k}h5v8h-5Z'
                if d: b+=path(d,glow,'opacity=".62"')
            x+=w-1
        return b
    out+=blocks(0,648,99,mid)
    out+=blocks(1,703,116,near)
    if kind in (0,1,3):
        out+=path('M0 779H1600V1000H0Z',mid)
        for i in range(128):
            x=rand.randrange(1600); y=rand.randrange(782,995); w=rand.randrange(6,93)
            out+=line(f'M{x} {y}h{w}',glow,rand.choice([1,2.5]),.16)
        if kind!=3:
            d='M0 751H1600V939'
            for x in range(1600,0,-200):
                d+=f'H{x-15}V914C{x-15} 742 {x-185} 742 {x-185} 914V939H{x-200}'
            out+=path(d+'Z',near)
            for x in range(0,1601,200):
                out+=path(f'M{x-2} 755v-47h-4l-4 -15h20l-4 15h-4v47Z',near)
                out+=disk(x,699,5,glow,.76)
            out+=line('M0 758H1600',glow,2,.28)
        else:
            out+=path('M0 736L322 868H606L975 1000H0Z M1600 772L1350 876L1220 1000H1600Z',near)
    else:
        out+=path('M0 739L98 702H502L588 772H934L1144 702H1546L1600 740V1000H0Z',near)
        for x in (295,1390):
            out+=path(f'M{x} 1000v-790h9v790Z',near)
            out+=line(f'M{x-24} 284h89M{x-23} 284l24 48l55 -48',near,4,.9)
    return sheet(top,horizon,out)

def paper(k,p):
    top,horizon,far,mid,near,glow=p
    ds=''
    if k==0:
        for i in range(12):
            d=f'M{-600+i*145} 1000L{20+i*145} {400+i*18}L{950+i*145} 1000Z'
            ds+=path(d,near,f'opacity="{.11+i*.04:.2f}"')
            ds+=line(d,glow,1.5,.19)
    if k==1:
        for i in range(15):
            x=1710-i*86; y=95+i*42
            ds+=path(f'M{x} {y}l762 578v414H-10V{y+653}Z',near,'opacity=".18"')
            ds+=line(f'M{x} {y}l-1656 653M{x} {y}l762 578',glow,1.8,.24)
    if k==2:
        for i in range(20):
            x=252-i*46
            ds+=path(f'M{x} 0H{-1200}V1000H{x+895}C{x-100} 645 {x+386} 544 {x} 0',near,'opacity=".107"')
            ds+=line(f'M{x+895} 1000C{x-100} 645 {x+386} 544 {x} 0',glow,1.2,.21)
    if k==3:
        for i in range(8):
            ds+=path(f'M{-50+i*83} 1040V{730+i*55}L{610+i*115} {248+i*54}L{920+i*120} {420+i*51}L1710 {12+i*51}V1040Z',near,'opacity=".25"')
            ds+=line(f'M{-50+i*83} {730+i*55}L{610+i*115} {248+i*54}L{920+i*120} {420+i*51}L1710 {12+i*51}',glow,1.4,.33)
    return sheet(top,horizon,ds)

def sky(k,p):
    top,horizon,far,mid,near,glow=p
    rnd=Random(298+k)
    x,y,r=((1240,245,139),(295,310,138),(1070,35,420),(205,358,107))[k]
    ds=''
    for n in range(92):
        ds+=disk(rnd.randrange(1600),rnd.randrange(605),rnd.choice([.7,1.2,1.9]),glow,.5)
    ds+=disk(x,y,r,glow,.68)
    if k==0: ds+=disk(x-42,y-24,r-4,top,.94)
    if k==1:
        ds+=line('M-20 434L755 150M-20 443L755 159',glow,1.5,.82)
        ds+=disk(635,208,33,mid)
    if k==2:
        ds+=disk(x,y,r-3,far,.78)+disk(x,y,r-9,mid,.82)+disk(x,y-10,r-15,near,.86)
        ds+=disk(500,308,49,glow,.71)
    if k==3:
        for n in range(12):
            xx=rnd.randrange(1040,1620); yy=rnd.randrange(370)
            ds+=line(f'M{xx} {yy}l-81 57',glow,1.1,.51)
    for layer,col in enumerate([far,mid,near]):
        d='M0 1000'
        for i in range(0,1750,86):
            dy=645+99*layer+rnd.randrange(84)-85*cos(i/237+k+layer*.8)
            d+=f'L{i} {int(dy)}'
        ds+=path(d+'V1000Z',col)
    return sheet(top,horizon,ds)

def prague_gallery():
    palettes=[
      ('#101820','#677b87','#414f5b','#283741','#131e25','#f3ebce'),
      ('#e2e4da','#f1d4ba','#c0ad98','#8b877e','#484d4b','#fff6de'),
      ('#223b34','#97af95','#536e5c','#2c453c','#152e26','#ddd9b5'),
      ('#302632','#a97c68','#674956','#493540','#291f28','#f4d6b5'),
      ('#151618','#596264','#4d5458','#303437','#101214','#e2ede9'),
      ('#faf7ed','#cfcdc3','#daddda','#9ca6a8','#6c7a7f','#fffef7'),
      ('#1e3535','#637e79','#304d47','#2c5b48','#0a2320','#bae1d7'),
      ('#353444','#747b99','#464454','#3b3d50','#191e31','#dde4f9'),
      ('#131a2b','#475571','#47536d','#293951','#101622','#f1f5fa'),
      ('#313536','#798078','#4e5e5e','#293639','#131d22','#eedcb7'),
      ('#080d13','#555865','#424a54','#282d3a','#11151c','#f4dac6'),
      ('#251e30','#9c7274','#6f4c59','#433043','#231d2d','#ffccaf')]
    names=[
      ('vltava','Влтава','Vltava'),('charles','Карлов мост','Charles Bridge'),
      ('tram','Трамвайная линия','Tramway'),('quays','Набережные','Quays'),
      ('fold','Складки','Pleats'),('limestone','Известняк','Limestone'),
      ('silk','Шёлк','Silk'),('edge','Грани','Facets'),
      ('crescent','Серп луны','Crescent'),('orbit','Орбита','Orbit'),
      ('transit','Затмение','Eclipse'),('shower','Звездопад','Meteor shower')]
    for i,(key,ru,en) in enumerate(names):
        group,fn=[('firefox',city),('abstracts',paper),('celestial',sky)][i//4]
        yield group,key,ru,en,'light' if i in (1,5) else 'dark',fn(i%4,palettes[i])
    for i,(key,ru,en,col) in enumerate([
         ('coal','Уголь','Coal','#151618'),('pine','Хвоя','Pine','#1f3532'),
         ('iron','Сталь','Steel','#374759'),('ink','Чернила','Ink','#2d2838'),
         ('cloud','Дымка','Haze','#bfcbd1'),('leaves','Шалфей','Sage','#bfd2c5'),
         ('chalk','Мел','Chalk','#e5e8e5'),('linen','Лён','Linen','#ebe3d3')]):
        yield 'solid-colors',key,ru,en,'dark' if i<4 else 'light',col

