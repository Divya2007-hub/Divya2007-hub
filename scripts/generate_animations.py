"""DIVYA KUMARI. Pure SVG sprite renderer; no browser scripting."""
from pathlib import Path
from base64 import b64encode
from html import escape
import math,random
ROOT=Path(__file__).resolve().parents[1]
A=ROOT/'assets'
ink='#25122c'; cocoa='#914c3a'; cream='#fff0cd'; blush='#ff9ebd'; lilac='#d7b7ff'; gold='#ffce73'; bg='#211739'
def rect(x,y,w,h,c,r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{r}"/>'
def group(content,x=0,y=0,s=1):
    return f'<g transform="translate({x} {y}) scale({s})">{content}</g>'
def move(b,v,d,kind='translate',start=0):
    return f'<g>{b}<animateTransform attributeName="transform" type="{kind}" values="{v}" dur="{d}s" begin="{start}s" repeatCount="indefinite"/></g>'
def pulse(v,d):
    return f'<animate attributeName="opacity" values="{v}" dur="{d}s" repeatCount="indefinite"/>'
def timed(body,a,b,d=16):
    return f'<g opacity="{int(a==.001)}">{body}<animate attributeName="opacity" values="{int(a==.001)};1;0;0" keyTimes="0;{a/d};{min(.999999,b/d)};1" calcMode="discrete" dur="{d}s" repeatCount="indefinite"/></g>'
def text(x,y,msg,size=24,color=cream,anchor='start',weight=600):
    return f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" font-size="{size}" font-family="Segoe UI,Arial,sans-serif" font-weight="{weight}">{escape(str(msg))}</text>'
def picture(path,w,h):
    data=b64encode((A/path).read_bytes()).decode()
    return f'<image width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice" xlink:href="data:image/jpeg;base64,{data}"/>'
def svg(w,h,body,title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><title>{escape(title)}</title><style>@media(prefers-reduced-motion:reduce){{.motion{{display:none}}.rest{{display:inline!important}}}}</style>{body}</svg>'
def choice(m,r):
    return f'<g class="motion">{m}</g><g class="rest" style="display:none">{r}</g>'
def save(path,w,h,content,title):
    (A/path).write_text(svg(w,h,content,title),encoding='utf8')
def oval(x,y,w,h,c):
    steps=[round(w*math.sqrt(max(0,1-((j+.5-h)/h)**2))) for j in range(2*h)]
    coords=[]
    for i,k in enumerate(steps):coords.extend([(x+k,y-h+i),(x+k,y-h+i+1)])
    coords+= [(2*x-a,b) for a,b in coords[::-1]]
    return '<path fill="'+c+'" d="M'+' '.join(f'{a} {b}' for a,b in coords)+'Z"/>'
def star(x,y,s=1,c=gold):
    return group(f'<path fill="{c}" d="M-1 -5h2v3h1v1h3v2h-3v1h-1v3h-2v-3h-1v-1h-3v-2h3v-1h1Z"/>',x,y,s)
def heart(x,y,s=1):
    return group('<path fill="#ffa6c7" d="M0 2h2V0h4v2h2V0h4v2h2v5h-2v2h-2v2H8v2H6v-2H4V9H2V7H0Z"/>',x,y,s)
def eye(x):
    op=oval(0,0,5,7,ink)+oval(0,3,4,3,'#682f3e')+rect(-3,-5,4,4,'white')+rect(2,0,2,2,cream)+rect(-1,4,3,1,'#ffae79')
    return group('<g>'+op+'<animateTransform attributeName="transform" type="scale" dur="6s" values="1 1;1 1;1 .08;1 .08;1 1;1 1;1 .08;1 1;1 1" keyTimes="0;.3;.316;.33;.345;.8;.817;.835;1" repeatCount="indefinite"/></g>',x,32)
def cans():
    b='<path fill="none" stroke="#321b45" stroke-width="8" d="M-29 31V24C-29 -5 29 -5 29 24V31"/><path fill="none" stroke="#ad83ee" stroke-width="5" d="M-29 31V24C-29 -5 29 -5 29 24V31"/>'
    b+=rect(-12,1,24,2,'#ffe2ff')
    for x in (-30,30):
        b+=oval(x,32,9,13,ink)+oval(x,32,7,11,'#9565c7')+oval(x,30,6,9,lilac)+rect(x-3,22,6,2,'#fff1ff')+star(x,31,1,cream)+rect(x-1,30,2,2,gold)
    return b
def paw():
    return oval(0,0,6,6,ink)+oval(0,0,5,5,cocoa)+oval(0,-1,4,3,'#bf7551')+rect(-2,-3,3,1,'#f2ab73')
def mascot(mode='wave',hp=True):
    sleep=mode in ('sleep','yawn','sip')
    b=oval(0,53,23,17,ink)+oval(0,53,21,15,cocoa)+oval(0,55,15,13,cream)
    for side in [-1,1]:
        b+=group(paw(),side*14,65)
        b+=group(move(oval(0,0,10,17,ink)+oval(0,0,8,15,'#713844')+oval(0,4,6,9,'#ad604e'),'0;6;0;-5;0',3,'rotate'),side*32,36)
    face=oval(0,29,29,24,ink)+oval(0,29,27,22,'#653342')+oval(0,27,26,21,cocoa)+oval(-1,24,23,17,'#a55a40')+oval(-4,16,14,6,'#b96846')
    face+=rect(-13,14,6,2,'#df8b61')+rect(-15,16,3,2,'#df8b61')
    for side in [-1,1]:
        face+=oval(side*17,40,5,2,'#ff899e')
        face+=group('<path d="M-5 0v2h2v2h6v-2h2V0" fill="none" stroke="#321c30" stroke-width="2"/>',side*12,32) if sleep else eye(side*12)
    face+=oval(0,40,3,4,ink) if mode=='yawn' else '<path fill="#321629" d="M-5 37h2v2h2v-2h2v2h2v-2h2v3H3v1H1v-1h-2v1h-2v-1h-2Z"/>'
    if hp:face+=cans() if mode!='wake' else move(cans(),'0 -34;0 0;0 0;0 0;0 0',2)
    b+=move(face,'0 0;0 1;0 0',2)
    for j in [-1,1]:
        p=group(paw(),j*18,52)
        if mode=='wave' and j==1 or mode in ('stretch','wake'):
            p=group(move(group(paw(),j*12,-7),'-24;12;-24;12;-24',2,'rotate'),j*20,50)
        if mode=='type':p=group(move(paw(),'0 0;0 4;0 0;0 1;0 0',.84,start=j*.15),j*8+6,56)
        if mode=='sip':p=group(paw(),j*8,45)
        b+=p
    if mode=='sleep':
        b+=oval(0,62,26,12,ink)+oval(0,62,24,11,'#9464d0')+rect(-22,55,44,5,lilac)+''.join(star(x,65,.6,cream) for x in (-14,0,14))
        b+=move(text(28,20,'z',10)+text(35,12,'Z',12),'0 0;3 -8;0 0',2)
    return '<g shape-rendering="crispEdges">'+b+'</g>'
def mug():
    return rect(7,-12,9,10,gold,3)+rect(9,-10,5,6,ink)+rect(-11,-16,22,17,ink,4)+rect(-10,-15,20,15,cream,3)+rect(-8,-14,16,2,cocoa)+heart(-4,-10,.6)+''.join(move(f'<g opacity=".6"><path d="M0 0q-4 -5 0 -9t0 -8" stroke="#fff3ed" stroke-width="1.6" fill="none"/>{pulse("0;.8;0",2)}</g>',f'{i} -15;{i+2} -26;{i} -31',2,start=i*.15) for i in (-4,3))
def laptop(opening=False):
    lid=rect(-20,-22,40,23,ink,2)+rect(-19,-21,38,21,'#9877cd',2)+rect(-18,-20,36,2,lilac)+star(0,-10,1,cream)
    if opening:lid=move(lid,'1 .1;1 1;1 1;1 1;1 1;1 1;1 .1',6,'scale')
    return lid+rect(-26,0,52,4,ink,1)+rect(-25,0,50,2,lilac)
def sparkles(w,h,n=15):
    rng=random.Random(45)
    return ''.join('<g>'+star(rng.randrange(15,w-15),rng.randrange(9,h-7),rng.choice([.6,1,1.4]),rng.choice([cream,lilac,blush]))+pulse('.1;1;.1',rng.choice([2,3,4,5]))+'</g>' for _ in range(n))


# Compact 5 by 7 lettering, encoded by row.
glyphs=dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ'É! ",[
"0e11111f111111","1e11111e11111e","0f10101010100f","1e11111111111e","1f10101e10101f","1f10101e101010","0f10101711110f","1111111f111111","1f04040404041f","0702020212120c","11121418141211","1010101010101f","111b1515111111","11191513111111","0e11111111110e","1e11111e101010","0e11111115120d","1e11111e141211","0f10100e01011e","1f040404040404","1111111111110e","11111111110a04","1111111515150a","11110a040a1111","11110a04040404","1f01020408101f","04040800000000","1f10101e10101f","04040404040004","00000000000000"]))
def pixel(msg,x,y,s,c):
    path=''
    for j,ch in enumerate(msg):
        for row,bits in enumerate(bytes.fromhex(glyphs[ch])):
            for k in range(5):
                if bits&(16>>k):path+=f'M{6*j+k} {row}h1v1h-1Z'
        if ch=='É':path+=f'M{6*j+2} -1h1v-1h1v-1h-1v1h-1Z'
    return group(f'<path d="{path}" fill="{c}" shape-rendering="crispEdges"/>',x,y,s)
def frame(w,h):
    return ''.join(f'<rect x="{p}" y="{p}" width="{w-2*p}" height="{h-2*p}" rx="9" stroke="{c}" stroke-width="{z}" fill="none"/>' for p,c,z in [(3,'#4a315e',6),(7,'#c496d6',2)])+''.join(star(x,y,1,gold) for x in (8,w-8) for y in (8,h-8))
def rainy():
    r=random.Random(17);streaks=''
    for i in range(100):
        x=r.randint(660,1180);y=r.randint(0,300)
        streaks+=f'<path d="M{x} {y}l-4 15" stroke="#eadfff" stroke-width="1.4" opacity=".45"/>'
    return '<clipPath id="glass"><path d="M666 290V125Q680 8 900 8T1110 125V290Z"/></clipPath><g clip-path="url(#glass)">'+move(group(streaks,0,-300)+streaks+group(streaks,0,300),'0 0;-60 300',1.25)+'</g>'
def backdrop():
    b=picture('banners/night.jpg',1200,400)+rainy()
    b+='<defs><radialGradient id="light"><stop stop-color="#fffac2"/><stop offset="1" stop-color="#ff9956" stop-opacity="0"/></radialGradient></defs>'
    for x,y in [(369,65),(737,98),(1123,110),(143,41),(503,57),(215,56)]:
        b+=f'<circle cx="{x}" cy="{y}" r="45" opacity=".25" fill="url(#light)">{pulse(".08;.45;.08",x%3+4)}</circle>'
    return b+sparkles(1200,325,10)
def banner():
    b='<defs><linearGradient id="base" x2="1" y2=".5"><stop stop-color="#10131f"/><stop offset="1" stop-color="#211d34"/></linearGradient><radialGradient id="halo"><stop stop-color="#a88af9" stop-opacity=".24"/><stop offset="1" stop-color="#8b73e6" stop-opacity="0"/></radialGradient></defs>'
    b+=rect(0,0,1200,330,'url(#base)',24)+'<ellipse cx="957" cy="167" rx="328" ry="286" fill="url(#halo)"/>'
    b+=rect(69,59,66,6,'#b8a2ff',3)+text(63,151,'DIVYA KUMARI',79,'#fafaff','start',750)
    b+=text(68,209,'AI & Full-Stack Developer',37,'#c8b8ff','start',600)+text(69,267,'Brewing code, creativity and a little bit of magic.',25,'#d6d5e5','start',400)
    b+=oval(966,278,154,10,'#171526')+group(choice(timed(mascot(),.001,3,8)+timed(mascot('type'),3,8,8),mascot()),949,55,3.18)+group(laptop(),1030,276,2.24)
    save('banners/welcome.svg',1200,330,b,'DIVYA KUMARI | AI & Full-Stack Developer')
def closing():
    b=backdrop()+group('<g opacity=".93">'+rect(0,0,540,186,bg,8)+'</g>'+frame(540,186),76,135)
    b+=text(346,195,'Thanks for stopping by!',35,cream,'middle')+text(346,254,"See you in the next commit. ♡",30,blush,'middle',750)+star(346,287,2)
    timeline=[(.001,2,'sip'),(2,3,'stretch'),(3,4,'yawn'),(4,8,'sleep'),(8,9,'stretch'),(9,10,'wake'),(10,13,'type'),(13,16,'wave')]
    m=''
    for a,z,mode in timeline:
        action=mascot(mode,mode in ('wake','type','wave'))
        if mode=='wake':action=action.replace('dur="2s" begin="0s"','dur="2s" begin="9s"')
        if mode=='sip':action+=group(mug(),0,56,.92)
        else:action+=group(mug(),-49,69,.78)
        if mode=='wave':action+=move(heart(35,19,.8)+heart(46,10,.45),'0 0;3 -18;0 0',2)
        m+=timed(action,a,z)
    b+=group(choice(m,mascot('sleep',False)),861,126,3.06)+group(laptop(),933,343,2.15)
    save('animations/goodnight.svg',1200,304,group(b,0,-85)+frame(1200,304),"Thanks for stopping by DIVYA KUMARI!")
def build():
    banner()
    closing()
    icons=['M13 10L4 20L13 30M27 10L36 20L27 30M24 5L16 35','M4 7H36V33H4ZM4 15H36M9 11H13','M6 6H34V17H6ZM6 23H34V34H6ZM10 11H15M10 29H15','M10 10H30V30H10ZM16 4V10M24 4V10M16 30V36M24 30V36M4 16H10M4 24H10M30 16H36M30 24H36','M6 10Q20 1 34 10V30Q20 39 6 30ZM6 10Q20 20 34 10M6 20Q20 30 34 20','M10 31C0 29 3 14 11 15C17 0 32 9 31 19C40 18 39 31 30 31Z','M6 6H34V34H6ZM11 14L17 20L11 26M21 26H29','M11 5V34M11 24L28 14V5M7 5H15M24 5H32M7 34H15']
    for i,path in enumerate(icons):
        if i not in (0,1,3,5,6): continue
        save(f'tech-icons/{i}.svg',48,48,rect(0,0,48,48,'#392554',9)+group(f'<path d="{path}" fill="none" stroke="{lilac}" stroke-width="3"/>',4,4), 'Tech menu')

if __name__=="__main__": build()
