"""Ortskampf 4: Daten und exakte Build-Zeit-Referenzmodelle.

Spielzustände und Legalität bleiben in nativen Scratch-Blöcken. Die Tabellen
enthalten ausschließlich Züge zu öffentlich sichtbaren Zuständen, nie die
künftigen Zufallsziehungen. Keine zweite Laufzeit-Engine.
"""
from functools import lru_cache as memo
from fractions import Fraction as F
from itertools import product

BANN, MENGE, WIND, ZAHL, WORT, NATUR = range(1,7)
# Site IDs remain the map's existing 1-based order.
GRUPPEN={
 BANN:("Morgenfeder","Krawallkamm"),
 MENGE:("Muffinbank","Rechenfels","Silbermine","Zifferntor","Wasserwerk","Quellenhof"),
 WIND:("Gansenpost","Kartenwald","Runenbrück","Rätselhöhle","Kristalltor","Nordwacht"),
 ZAHL:("Runenwerk","Windmühle","Glockenhof","Sternenturm","Mondwarte","Frostturm"),
 WORT:("Bibliothek","Wortdorf","Silbenhain","Wortquell","Klangwald","Märcheneck","Buchentor"),
 NATUR:("Zaubergarten","Sonnenhain","Pilzgarten"),
}
ORT={name:(kind,i+1) for kind,ns in GRUPPEN.items() for i,name in enumerate(ns)}
NAMEN={BANN:"Bann",MENGE:"Mengen",WIND:"Windflug",ZAHL:"Zahlen",WORT:"Wörter",NATUR:"Natur"}
ZEICHEN={BANN:"B",MENGE:"M",WIND:"W",ZAHL:"Z",WORT:"S",NATUR:"N"}
FARBEN={BANN:"#777687",MENGE:"#a76c2b",WIND:"#397b9a",ZAHL:"#6658a0",WORT:"#a35463",NATUR:"#387b49"}
MENGEN_NAMEN=("Muffins","Rechensteine","Erz","Ziffernsteine","Wasser","Quellwasser")
# Three independent public rounds, first to two round points. Random draw
# within the site's pair; no future round is sampled in advance.
RUNDEN=3
ZAHL_ZUEGE=4
ZAHL_LAGEN=(
 (7,11,16),(7,5,2),
 (9,13,22),(9,7,4),
 (10,22,15),(10,8,14),
 (12,14,17),(12,7,2),
 (14,26,21),(14,9,6),
 (16,10,13),(16,7,4),
)
ZAHL_OPS=("+ 1","- 1","+ 3","× 2","÷ 2")
# A curated closed set of assignments, not a purported complete dictionary.
# Each commission omits a different combination of the second root.
# The two graphs are intentionally complementary under optimal play; graph
# 119 has three winning opening moves rather than a single forced opening.
# Other words are not
# classified as incorrect German; they are simply not on this card.
WORT_PAKETE=(
 (("Tier","Kinder","Bilder"),("buch","film","geschichte")),
 (("Schul","Sport","Sommer"),("fest","tag","woche")),
 (("Sonnen","Mond","Kerzen"),("licht","schein","strahl")),
 (("Wasser","Milch","Tee"),("glas","kanne","flasche")),
 (("Winter","Sommer","Weihnachts"),("fest","ferien","wetter")),
 (("Apfel","Kirsch","Birnen"),("baum","kuchen","saft")),
 (("Garten","Schul","Baum"),("haus","tür","tor")),
)
WORT_GRAPH=(95,119)
NATUR_LAGEN=(47,122,173)
NATUR_RUNDEN=3
ALPHABET="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
def encode(moves):return "".join(ALPHABET[i] for i in moves)
def bit(mask,i):return bool(mask&(1<<(i-1)))
def avg(xs):return sum(xs,F(0))/len(xs)
def best(moves,values):
    return tuple(m for m,v in zip(moves,values) if v==max(values))
def mix_value(values,easy,hard,level):
    e=avg([values[i] for i in easy]);h=avg([values[i] for i in hard])
    return e if level==1 else h if level==3 else (e+h)/2

# Zahlenmaschine: one shared integer; five operators, exact division only,
# no unchanged value, 1..30. Each player aims at their own public target.
# At the final action the closer target wins, ties to defender.
def zahl_next(x,i):
    if i==1:y=x+1
    elif i==2:y=x-1
    elif i==3:y=x+3
    elif i==4:y=x*2
    elif i==5:y=x//2 if x%2==0 else 0
    else:return None
    return y if 1<=y<=30 and y!=x else None
def zahl_moves(x):return tuple(i for i in range(1,6) if zahl_next(x,i) is not None)
def zahl_winner(x,a,d):return int(abs(x-a)<abs(x-d))
@memo(None)
def zahl_value(x,a,d,t,side,i):
    y=zahl_next(x,i)
    return int(side==0) if y==(a,d)[side] else zahl_opt(y,a,d,t-1,1-side)
@memo(None)
def zahl_opt(x,a,d,t,side):
    if not t:return zahl_winner(x,a,d)
    return (max if side==0 else min)(zahl_value(x,a,d,t,side,i) for i in zahl_moves(x))
@memo(None)
def zahl_policies(x,a,d,t,side):
    moves=zahl_moves(x);target=(a,d)[side]
    easy=best(moves,[100 if zahl_next(x,i)==target else -abs(zahl_next(x,i)-target) for i in moves])
    hard=best(moves,[zahl_value(x,a,d,t,side,i)*(1 if side==0 else -1) for i in moves])
    return easy,hard
@memo(None)
def zahl_response(x,a,d,t,side,human,level):
    if not t:return F(zahl_winner(x,a,d)==(human==0))
    values={}
    for i in zahl_moves(x):
        y=zahl_next(x,i)
        values[i]=F(side==human) if y==(a,d)[side] else zahl_response(y,a,d,t-1,1-side,human,level)
    if side==human:return max(values.values())
    return mix_value(values,*zahl_policies(x,a,d,t,side),level)
def zahl_bank():
    e=[];h=[]
    for _,a,d in ZAHL_LAGEN:
        for t in range(1,ZAHL_ZUEGE+1):
            side=(ZAHL_ZUEGE-t)%2
            for x in range(1,31):
                easy,hard=zahl_policies(x,a,d,t,side)
                e.append(encode(easy));h.append(encode(hard))
    return e,h

# Word matching: all six visible roots/endings are one-use tiles. Only
# the displayed commissions are accepted. Each match earns one word.
# The round point goes to the side with more words; ties defender.
def wort_moves(graph,l,r):
    return tuple(3*(i-1)+j for i,j in product(range(1,4),repeat=2)
                 if bit(l,i) and bit(r,j) and bit(graph,3*(i-1)+j))
def wort_step(l,r,m):
    i,j=divmod(m-1,3)
    return l^(1<<i),r^(1<<j)
@memo(None)
def wort_opt(g,l,r,side):
    moves=wort_moves(g,l,r)
    if not moves:return int(side==1)
    return (max if side==0 else min)(wort_opt(g,*wort_step(l,r,m),1-side) for m in moves)
@memo(None)
def wort_policies(g,l,r,side):
    moves=wort_moves(g,l,r)
    if not moves:return (),()
    return moves,best(moves,[wort_opt(g,*wort_step(l,r,m),1-side)*(1 if side==0 else -1) for m in moves])
@memo(None)
def wort_response(g,l,r,side,human,level):
    moves=wort_moves(g,l,r)
    if not moves:return F((side==1)==(human==0))
    values={m:wort_response(g,*wort_step(l,r,m),1-side,human,level) for m in moves}
    if side==human:return max(values.values())
    return mix_value(values,*wort_policies(g,l,r,side),level)
def wort_bank():
    e=[];h=[]
    for g in WORT_GRAPH:
        for l,r in product(range(8),repeat=2):
            side=(3-l.bit_count())%2
            a,b=wort_policies(g,l,r,side)
            e.append(encode(a));h.append(encode(b))
    return e,h
def wort_auftraege(pack,graph):
    l,r=WORT_PAKETE[pack-1]
    return tuple(l[i]+r[j] for i,j in product(range(3),repeat=2) if graph&(1<<(3*i+j)))

# Nature: a 3x3 garden with sun/shade fields. Each round a public random
# seed (sunflower or shade-loving fern) is shared by both players.
# Plant one compatible free field, or pass only when none exists.
# Each own planting gives one point plus one per orthogonal own neighbour.
# The bonus is explicitly a game scoring rule, not a biological claim.
NATUR_LINKS=tuple((1<<i)|(1<<j) for i in range(9) for j in range(i+1,9)
                  if abs(i//3-j//3)+abs(i%3-j%3)==1)
NATUR_NACHBARN=tuple(tuple(j+1 for j in range(9) if abs(i//3-j//3)+abs(i%3-j%3)==1) for i in range(9))
@memo(None)
def natur_points(mask):return mask.bit_count()+sum(mask&k==k for k in NATUR_LINKS)
@memo(None)
def natur_moves(terrain,a,d,k):
    mask=(terrain if k else 511^terrain)&~(a|d)
    return tuple(i for i in range(1,10) if bit(mask,i)) or (10,)
def natur_step(a,d,side,i):
    if i==10:return a,d
    return (a|1<<(i-1),d) if side==0 else (a,d|1<<(i-1))
def natur_winner(a,d):return int(natur_points(a)>natur_points(d))
@memo(None)
def natur_value(terrain,a,d,r,k,side,i):
    aa,dd=natur_step(a,d,side,i)
    if side==0:return natur_opt(terrain,aa,dd,r,k,1)
    if r==1:return F(natur_winner(aa,dd))
    return (natur_opt(terrain,aa,dd,r-1,0,0)+natur_opt(terrain,aa,dd,r-1,1,0))/2
@memo(None)
def natur_opt(terrain,a,d,r,k,side):
    return (max if side==0 else min)(natur_value(terrain,a,d,r,k,side,i) for i in natur_moves(terrain,a,d,k))
@memo(None)
def natur_policies(terrain,a,d,r,k,side):
    m=natur_moves(terrain,a,d,k)
    # A novice prefers corner beds before planning connected groups. This
    # visibly fallible but always legal strategy gives children a learnable
    # counterplay; normal mixes it with the unchanged optimal policy.
    return (best(m,[int(i in (1,3,7,9)) for i in m]),
            best(m,[natur_value(terrain,a,d,r,k,side,i)*(1 if side==0 else -1) for i in m]))
@memo(None)
def natur_response(terrain,a,d,r,k,side,human,level):
    values={}
    for i in natur_moves(terrain,a,d,k):
        aa,dd=natur_step(a,d,side,i)
        if side==0:v=natur_response(terrain,aa,dd,r,k,1,human,level)
        elif r==1:v=F(natur_winner(aa,dd)==(human==0))
        else:v=avg([natur_response(terrain,aa,dd,r-1,j,0,human,level) for j in (0,1)])
        values[i]=v
    if side==human:return max(values.values())
    return mix_value(values,*natur_policies(terrain,a,d,r,k,side),level)
def natur_key(layout,a,d,r,k,side):
    return (((((layout-1)*512+a)*512+d)*3+r-1)*2+k)*2+side
def natur_states(layout):
    t=NATUR_LAGEN[layout-1];seen=set()
    todo=[(0,0,NATUR_RUNDEN,k,0) for k in (0,1)]
    while todo:
        a,d,r,k,side=z=todo.pop()
        if z in seen:continue
        seen.add(z)
        for i in natur_moves(t,a,d,k):
            aa,dd=natur_step(a,d,side,i)
            if side==0:todo.append((aa,dd,r,k,1))
            elif r>1:todo.extend((aa,dd,r-1,j,0) for j in (0,1))
    return seen
def natur_bank():
    rows=[]
    for l,t in enumerate(NATUR_LAGEN,1):
        for a,d,r,k,side in natur_states(l):
            e,h=natur_policies(t,a,d,r,k,side)
            rows.append((natur_key(l,a,d,r,k,side),encode(e),encode(h)))
    rows.sort()
    assert len({r[0] for r in rows})==len(rows)
    return tuple(list(x) for x in zip(*rows))

def majority(p):return p*p*(3-2*p)
def analysis():
    """Exact best-response upper bounds; not empirical child win rates."""
    out={}
    for i in range(6):
        seeds=ZAHL_LAGEN[2*i:2*i+2]
        p=tuple(zahl_opt(x,a,d,4,0) for x,a,d in seeds)
        br=tuple(tuple(majority(avg([zahl_response(x,a,d,4,0,h,l) for x,a,d in seeds])) for l in (1,2,3)) for h in (0,1))
        out["Zahl",i+1]=(p,br)
    p=tuple(wort_opt(g,7,7,0) for g in WORT_GRAPH)
    br=tuple(tuple(majority(avg([wort_response(g,7,7,0,h,l) for g in WORT_GRAPH])) for l in (1,2,3)) for h in (0,1))
    out["Wort",1]=(p,br)
    for i,t in enumerate(NATUR_LAGEN,1):
        p=tuple(natur_opt(t,0,0,3,k,0) for k in (0,1))
        br=tuple(tuple(avg([natur_response(t,0,0,3,k,0,h,l) for k in (0,1)]) for l in (1,2,3)) for h in (0,1))
        out["Natur",i]=(p,br)
    return out

if __name__=="__main__":
    for key,(p,br) in analysis().items():print(key,p,[[float(v) for v in x] for x in br])
    print("bank rows",len(zahl_bank()[0]),len(wort_bank()[0]),len(natur_bank()[0]))
