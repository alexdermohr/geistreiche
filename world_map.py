"""Illustrated fantasy map; no game rules, questions or runtime dependencies."""
import math
import random

def p(d,fill="none",stroke="none",w=1):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def c(x,y,r,fill,stroke="none",w=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'
def e(x,y,rx,ry,fill,stroke="none",w=1):
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'
def r(x,y,w,h,fill,rx=0,stroke="none",sw=1):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
INK="#394538"
def tree(x,y,scale=1,pine=False):
    if pine:
        art=p("M0 -12L-7 0H-4L-9 7H-2V11H2V7H9L4 0H7Z","#54765b","#46634e",.6)
    else:
        art=p("M-1 10V0","#785f49","#785f49",2)+c(-4,0,6,"#6f995e")+c(4,0,6,"#7da56a")+c(0,-5,7,"#88ac70")+c(-2,-6,3,"#a4bf82")
    return f'<g transform="translate({x} {y}) scale({scale})">{art}</g>'
def mountain(x,y,s=1):
    return f'<g transform="translate({x} {y}) scale({s})">'+p("M-20 11L-10 -5L-4 0L6 -19L24 11Z","#92938f","#666f75",.8)+p("M6 -19L-2 -3L5 -6L11 -2L15 -4Z","#f6f0df")+p("M6 -19L24 11H10Z","#747d83")+'</g>'
def route(a,b,nodes):
    x,y=nodes[a-1][1]+240,180-nodes[a-1][2]
    u,v=nodes[b-1][1]+240,180-nodes[b-1][2]
    if (x<240<u) or (u<240<x):
        return f"M{x} {y}L{u} {v}"
    dx,dy=u-x,v-y; length=math.hypot(dx,dy)
    bend=(8 if (a+b)%2 else -8)
    nx,ny=-dy/length*bend,dx/length*bend
    return f"M{x} {y}C{x+dx*.3+nx:.1f} {y+dy*.3+ny:.1f} {x+dx*.7+nx:.1f} {y+dy*.7+ny:.1f} {u} {v}"
def landscape(nodes,edges):
    q=['<defs><linearGradient id="grass" x1="0" y1="0" x2="0.85" y2="1"><stop stop-color="#e0e4b7"/><stop offset="1" stop-color="#c5d5a0"/></linearGradient></defs>',
       r(0,0,480,360,"url(#grass)"),
       p("M0 25H201Q197 69 162 95T66 101Q21 138 0 124Z","#adc69a"),
       p("M262 25H480V125Q430 111 394 87T327 105Q288 85 262 25Z","#c0c6c2"),
       p("M0 196Q66 210 88 248T193 260L213 308H0Z","#e0cba3"),
       p("M276 210Q337 195 371 230T480 219V308H266Z","#aac9aa"),
       p("M0 143Q59 127 92 155T204 140L202 199Q124 220 70 191T0 204Z","#cdd7a1"),
       p("M274 121Q343 139 378 115T480 147V208Q431 198 389 210T273 190Z","#d3dfaa")]
    # Patches of woods, hills and little flowers are decorative, never routes.
    rng=random.Random(3107)
    for i in range(165):
        x=rng.randrange(6,474);y=rng.randrange(28,307)
        if abs(x-240)<30 or any(abs(x-(n[1]+240))<29 and abs(y-(180-n[2]))<25 for n in nodes):continue
        color=rng.choice(["#a6bd83","#dce4b8","#b0c58e","#e8e5be"])
        q.append(e(x,y,rng.uniform(1,3),rng.uniform(.7,1.8),color))
    for x,y,s in [(18,86,.65),(78,87,.72),(147,91,.76),(143,145,.65),(72,198,.65),(136,260,.7),(200,95,.65),(195,255,.7),(285,149,.7),(338,150,.75),(414,90,.65),(402,202,.72),(340,260,.7),(415,260,.72)]:
        q.append(tree(x,y,s,y<100))
    for x,y,s in [(290,36,.67),(322,39,.63),(402,38,.68),(195,304,.48),(285,304,.48)]:
        q.append(mountain(x,y,s))
    # Narrow meandering river, two real bridges. No extra decorative crossing.
    river="M239 -8C222 27 253 48 239 79S228 125 241 153S254 211 239 243S225 284 241 368"
    q.extend([p(river,"none","#8fa997",30),p(river,"none","#6399ad",24),p(river,"none","#8ec7d4",17),p(river,"none","#b9e0db",2)])
    for a,b in edges:
        d=route(a,b,nodes)
        q.extend([p(d,"none","#9c8b69",6),p(d,"none","#f2ddb0",3.9)])
        x,y=nodes[a-1][1]+240,180-nodes[a-1][2]
        u,v=nodes[b-1][1]+240,180-nodes[b-1][2]
        if (x<240<u) or (u<240<x):
            cy=y+(v-y)*(240-x)/(u-x)
            angle=math.degrees(math.atan2(v-y,u-x))
            if angle>90 or angle< -90:angle+=180
            q.append(f'<g transform="translate(240 {cy:.2f}) rotate({angle:.2f})">'+r(-22,-7,44,14,"#99744f",2,"#735a43",1.3)+''.join(p(f"M{i} -6V6","none","#d8b484",1) for i in range(-19,22,6))+p("M-22 -7H22M-22 7H22","none","#6f543c",1.4)+'</g>')
    q.append(c(240,180,43,"#c0d29a","#93b275",1.5))
    for a in range(0,360,40):
        x=240+math.sin(math.radians(a))*38;y=180+math.cos(math.radians(a))*38
        q.append(c(round(x,1),round(y,1),1.7,"#f7e4a4"))
    return "".join(q)

def landmark(label,kind,color,fallback):
    # A recognisable place, not a generic subject icon. 66 x 50 local space.
    roof="#a56f57"; wall="#f0ddae"
    house=lambda x,y,w,h: r(x,y,w,h,wall,1,INK,.8)+p(f"M{x-3} {y}l{w/2+3} -{h*.65} {w/2+3} {h*.65}Z",roof,INK,1)+r(x+w*.4,y+h*.47,w*.22,h*.53,"#705b49",1)
    if label=="Windmühle":
        return p("M22 44L25 14H42L46 44Z",wall,INK)+p("M20 15L33 2L47 15Z",roof,INK)+p("M33 21L11 7L13 3L35 17L51 1L55 5L37 22L54 40L50 44L32 25L15 41L11 37Z","#e7d4ac",INK,1)+c(34,21,3,"#79614d")
    if label in ("Rätselhöhle","Silbermine","Rechenfels","Kristalltor"):
        art=p("M5 45L15 24L28 7L40 14L60 45Z","#95998d",INK)+p("M18 45V31Q33 12 48 31V45Z","#454e48")
        if label=="Kristalltor":art+=p("M12 41L8 24L16 18L23 27L20 41M46 43L46 19L54 12L60 22L57 43Z","#a5d6e0","#587f95",1.3)
        return art
    if label in ("Sternenturm","Frostturm","Mondwarte"):
        dome="#7995aa" if label!="Frostturm" else "#a5cddd"
        return r(22,17,23,29,wall,2,INK)+p("M17 18Q18 2 33 2Q49 2 50 18Z",dome,INK,1.4)+r(30,26,7,10,"#6e8996",3,INK)+p("M33 2V-1","none",INK,2)+c(33,1,2,"#f4cb70")
    if label in ("Silbenhain","Klangwald","Kartenwald","Sonnenhain","Zaubergarten","Pilzgarten"):
        art=tree(15,28,1.25)+tree(48,27,1.4)+house(25,27,17,16)
        if label=="Pilzgarten":art+=r(17,34,4,10,"#eedfc4")+p("M9 35Q19 17 29 35Z","#bb6959",INK)+c(17,29,2,"#fae2bd")
        return art
    if label in ("Wasserwerk","Quellenhof","Wortquell","Runenbrück"):
        return e(33,38,27,10,"#9ccfda","#709ba7",1)+house(12,18,24,20)+c(45,34,11,"#ab8057",INK)+p("M34 34H56M45 23V45M37 26L53 42M53 26L37 42","none","#f0d7a4",2)
    if label=="Muffinbank":
        return house(9,24,47,20)+p("M10 24H56L52 16H14Z","#b97965",INK)+p("M15 16V23M25 16V23M35 16V23M45 16V23","none","#f2d5a3",3)+p("M25 14L28 25H40L43 14Z","#a67c53",INK)+c(34,12,10,"#d4a36a",INK)
    if label in ("Bibliothek","Buchentor","Märcheneck"):
        return house(7,25,24,20)+house(36,21,23,24)+p("M20 10Q27 7 33 13Q40 7 48 10V26Q40 23 33 28Q27 23 20 26Z","#f4e4bc",INK)+p("M33 13V27","none",INK,1)
    if label in ("Wortdorf","Glockenhof","Gansenpost"):
        return house(7,27,23,17)+house(34,18,25,26)+r(42,25,7,9,"#86aeb9",1,INK)
    if label=="Runenwerk":
        return house(7,22,43,23)+r(47,4,8,36,"#9c8b75",1,INK)+c(51,4,4,"#d2c8a9")+c(29,31,9,"#a99a78",INK)+c(29,31,3,"#f0d9a1",INK)
    return fallback(kind,color)
