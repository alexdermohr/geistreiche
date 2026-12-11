"""Wortbrücken: öffentliche räumliche Zustände, exakte Build-Zeit-Strategie.
Die laufende Partie (Legalität, Besitz, Zugfolge, Wertung) bleibt Scratch-nativ.
Links beginnt der Angreifer, rechts der Verteidiger. Drei Runen in der Mitte.
"""
from functools import lru_cache as memo
from fractions import Fraction as F

# Pro Stätte zwei kuratierte 5×3-Bretter mit komplementärem Spielwert.
BOARDS=(
 ('Märchen','lampe','Märchen','buch','Lese','buch','Tier','lampe','Lese','buch','Bilder','buch','Tier','zeichen','Lese'),
 ('Lese','lampe','Bilder','zeichen','Märchen','zeichen','Tier','film','Märchen','film','Lese','film','Bilder','buch','Bilder'),
 ('Sommer','woche','Sport','woche','Schul','woche','Sport','schirm','Regen','tag','Regen','tag','Sommer','tag','Sommer'),
 ('Sport','fest','Sport','tag','Schul','fest','Sport','woche','Sport','tag','Sommer','schirm','Sport','schirm','Schul'),
 ('Regen','bogen','Kerzen','licht','Sonnen','bogen','Regen','strahl','Mond','licht','Mond','bogen','Regen','strahl','Mond'),
 ('Mond','licht','Regen','bogen','Regen','licht','Sonnen','bogen','Regen','licht','Kerzen','strahl','Sonnen','schein','Kerzen'),
 ('Tee','flasche','Milch','flasche','Wasser','glas','Tee','bogen','Regen','bogen','Tee','kanne','Tee','kanne','Milch'),
 ('Regen','flasche','Milch','flasche','Milch','flasche','Tee','bogen','Milch','kanne','Milch','glas','Regen','bogen','Wasser'),
 ('Winter','ferien','Sommer','wetter','Weihnachts','fest','Winter','mann','Weihnachts','fest','Schnee','mann','Sommer','ferien','Weihnachts'),
 ('Winter','mann','Schnee','ferien','Sommer','fest','Winter','mann','Weihnachts','fest','Winter','wetter','Sommer','fest','Winter'),
 ('Nuss','saft','Birnen','kuchen','Apfel','kuchen','Birnen','schale','Nuss','kuchen','Birnen','kuchen','Kirsch','kuchen','Nuss'),
 ('Kirsch','baum','Birnen','baum','Kirsch','kuchen','Nuss','schale','Apfel','baum','Nuss','schale','Birnen','kuchen','Kirsch'),
 ('Garten','hof','Schul','hof','Haus','tor','Baum','tor','Baum','haus','Garten','haus','Baum','haus','Schul'),
 ('Garten','tür','Haus','hof','Garten','haus','Garten','hof','Schul','haus','Schul','tor','Schul','haus','Schul'),
)
# Geschlossene, kindgerechte Brückenwortliste, keine Rechtschreibautorität.
WORDS=tuple(frozenset(s.split()) for s in (
 "Bilderbuch Bilderfilm Märchenbuch Märchenfilm Lesebuch Leselampe Lesezeichen Tierbuch Tierfilm",
 "Schulfest Schultag Schulwoche Sportfest Sporttag Sportwoche Sommerfest Sommertag Sommerwoche Regentag Regenwoche Regenschirm",
 "Sonnenlicht Sonnenschein Sonnenstrahl Mondlicht Mondschein Mondstrahl Kerzenlicht Kerzenschein Regenbogen",
 "Wasserglas Wasserkanne Wasserflasche Milchglas Milchkanne Milchflasche Teeglas Teekanne Teeflasche Regenbogen",
 "Winterfest Winterferien Winterwetter Sommerfest Sommerferien Sommerwetter Weihnachtsfest Weihnachtsferien Weihnachtsmann Schneewetter Schneemann",
 "Apfelbaum Apfelkuchen Apfelsaft Apfelschale Kirschbaum Kirschkuchen Kirschsaft Birnenbaum Birnenkuchen Birnensaft Nussbaum Nusskuchen Nussschale",
 "Gartenhaus Gartentür Gartentor Schulhaus Schultür Schultor Schulhof Baumhaus Haustür Haustor Haushof",
))
EDGES=tuple((i,j) for i in range(1,16) for j in (i+1,i+5)
            if j<=15 and (j-i==5 or (i-1)//5==(j-1)//5))
MASKS=tuple((1<<(i-1))|(1<<(j-1)) for i,j in EDGES)
NEIGHBORS={i:set() for i in range(1,16)}
for i,j in EDGES:
    NEIGHBORS[i].add(j); NEIGHBORS[j].add(i)
CONTACT=tuple(tuple(sorted((NEIGHBORS[i]|NEIGHBORS[j])-{i,j})) for i,j in EDGES)
CONTACT_MASK=tuple(sum(1<<(i-1) for i in ns) for ns in CONTACT)
HOME=tuple(sum(1<<(i-1) for i in ns) for ns in ((1,6,11),(5,10,15)))
RUNES=sum(1<<(i-1) for i in (3,8,13))
PAIR_EDGE=tuple(EDGES.index(tuple(sorted((i,j))))+1 if tuple(sorted((i,j))) in EDGES else 0
                for i in range(1,16) for j in range(1,16))
ALPHABET="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
def word(layout,edge):
    i,j=EDGES[edge-1]; a,b=BOARDS[layout-1][i-1],BOARDS[layout-1][j-1]
    return a+b if a[0].isupper() else b+a
VALID=tuple(tuple(e for e in range(1,23) if word(l,e) in WORDS[(l-1)//2]) for l in range(1,15))

@memo(None)
def moves(layout,a,d,side):
    own=(a,d)[side]
    return tuple(e for e in VALID[layout-1] if not MASKS[e-1]&(a|d)
                 and (MASKS[e-1]&HOME[side] or CONTACT_MASK[e-1]&own))
def score(a,d):
    return (a&RUNES).bit_count(),(d&RUNES).bit_count()
def step(a,d,side,e):
    return (a|MASKS[e-1],d) if side==0 else (a,d|MASKS[e-1])
@memo(None)
def optimal(layout,a,d,side):
    x,y=score(a,d)
    if max(x,y)>=2:return int(x>y)
    ms=moves(layout,a,d,side)
    if not ms:
        return optimal(layout,a,d,1-side) if moves(layout,a,d,1-side) else int(x>y)
    return (max if side==0 else min)(optimal(layout,*step(a,d,side,e),1-side) for e in ms)
@memo(None)
def policies(layout,a,d,side):
    ms=moves(layout,a,d,side)
    if not ms:return (),()
    quick=[(MASKS[e-1]&RUNES).bit_count() for e in ms]
    values=[optimal(layout,*step(a,d,side,e),1-side)*(1 if side==0 else -1) for e in ms]
    return tuple(e for e,q in zip(ms,quick) if q==max(quick)),tuple(e for e,v in zip(ms,values) if v==max(values))
@memo(None)
def response(layout,a,d,side,human,level):
    x,y=score(a,d)
    if max(x,y)>=2:return F((x>y)==(human==0))
    ms=moves(layout,a,d,side)
    if not ms:
        return response(layout,a,d,1-side,human,level) if moves(layout,a,d,1-side) else F((x>y)==(human==0))
    values={e:response(layout,*step(a,d,side,e),1-side,human,level) for e in ms}
    if side==human:return max(values.values())
    easy,hard=policies(layout,a,d,side)
    lo=sum(values[e] for e in easy)/len(easy); hi=sum(values[e] for e in hard)/len(hard)
    return lo if level==1 else hi if level==3 else (lo+hi)/2
def key(layout,a,d,side):
    return (((layout-1)*32768+a)*32768+d)*2+side
def states(layout):
    todo=[(0,0,0)]; seen=set()
    while todo:
        a,d,side=z=todo.pop()
        if z in seen or max(score(a,d))>=2:continue
        seen.add(z)
        ms=moves(layout,a,d,side)
        if not ms and moves(layout,a,d,1-side):todo.append((a,d,1-side))
        for e in ms:todo.append((*step(a,d,side,e),1-side))
    return seen
def bank():
    rows=[]
    for layout in range(1,15):
        for a,d,side in states(layout):
            easy,hard=policies(layout,a,d,side)
            if easy:
                rows.append((key(layout,a,d,side),''.join(ALPHABET[e] for e in easy),
                             ''.join(ALPHABET[e] for e in hard)))
    rows.sort()
    assert len({r[0] for r in rows})==len(rows)
    return tuple(list(x) for x in zip(*rows))
def hard_bank():
    # Omit states in which every legal move is optimal. Scratch can enumerate
    # those moves itself; the beginner's immediate-rune rule is native too.
    rows=sorted((key(l,a,d,s),''.join(ALPHABET[e] for e in h))
                for l in range(1,15) for a,d,s in states(l)
                if (ms:=moves(l,a,d,s)) and (h:=policies(l,a,d,s)[1])!=ms)
    return tuple(list(x) for x in zip(*rows))

def analysis():
    return tuple((tuple(optimal(l,0,0,0) for l in (2*i+1,2*i+2)),
                  tuple(tuple(sum(response(l,0,0,0,h,s) for l in (2*i+1,2*i+2))/2
                              for s in (1,2,3)) for h in (0,1))) for i in range(7))
if __name__=="__main__":
    for i,(values,rates) in enumerate(analysis(),1):print(i,values,[[float(v) for v in x] for x in rates])
    print("bank rows",len(bank()[0]))
