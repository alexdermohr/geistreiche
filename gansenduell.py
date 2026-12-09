"""Gansenpost: offener Wind-Transportkampf, native Scratch-Zugbank.

Das Python-Modell dient ausschließlich dem reproduzierbaren Build und Tests.
Beide Seiten teilen die ausgeloste Windweite einer Runde. Je Flug darf die
Gans 1 bis Windweite Felder geradeaus ziehen oder warten. Hindernisse werden
auf jedem Zwischenfeld geprüft; Briefe werden dort aufgenommen/zugestellt.
Nach sieben Runden oder zwei Zustellungen einer Seite endet das Duell.
Gleichstand gewinnt der Verteidiger. Der Solver normiert den Angreifer zu Blau;
bei rotem Angreifer werden Farben und Brett um 180 Grad getauscht.
"""
from functools import lru_cache
from collections import deque, Counter
from fractions import Fraction
from itertools import product

BREITE, HOEHE = 5, 3
STATIONEN = ((0, 1), (4, 1))
RICHTUNGEN = ((0,-1),(1,0),(0,1),(-1,0),(0,0))
FELSEN = ((0,0),(4,2))
BRIEFE = ((1,0),(3,2),(2,1))
LAGEN = ((FELSEN, BRIEFE),)
ZUEGE = 7
WINDE = (2,3)
STUFEN = (1,2,3)
ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
FELDSYMBOLE = ALPHABET[:16]
# 4 (role,wind) pairs x 3 base36 digits for each immediate mask.
# Then 7 rounds x 2 winds x 2 roles, one hard target digit each.
# Normal reuses both existing policies with equal probability.
MASKEN_BREITE = 12
ZEILEN_BREITE = 40


def feld(pos):
    return pos[0]+5*pos[1]+1


def koordinate(n):
    if not 1<=n<=15: raise ValueError(n)
    return ((n-1)%5,(n-1)//5)


def drehen(p): return (4-p[0],2-p[1])


def spiegeln(z):
    """Same public physical position with exchanged colours, rotated board."""
    a,d,bs=z
    swap=(0,2,1,4,3)
    return drehen(d),drehen(a),tuple(swap[bs[j]] for j in (1,0,2))


class Brett:
    felsen=FELSEN
    briefe=BRIEFE

    def __init__(self):
        self.distanz=tuple(self._bfs(seite) for seite in (0,1))

    def frei(self,seite,p):
        x,y=p
        return 0<=x<5 and 0<=y<3 and p not in FELSEN and p!=STATIONEN[1-seite]

    def _bfs(self,seite):
        out={}
        for y in range(3):
            for x in range(5):
                p=(x,y)
                if not self.frei(seite,p):continue
                dist={p:0};todo=deque([p])
                while todo:
                    q=todo.popleft()
                    for dx,dy in RICHTUNGEN[:4]:
                        t=(q[0]+dx,q[1]+dy)
                        if self.frei(seite,t) and t not in dist:
                            dist[t]=dist[q]+1;todo.append(t)
                out[p]=dist
        return out

    def start(self):return STATIONEN[0],STATIONEN[1],(0,0,0)

    def punkte(self,z,seite):return z[2].count(3+seite)

    def fertig(self,z):return max(self.punkte(z,0),self.punkte(z,1))>=2

    def _step(self,z,seite,richtung):
        """One legal elementary move; no separate flight-level scoring."""
        dx,dy=RICHTUNGEN[richtung-1]
        p=z[seite];q=(p[0]+dx,p[1]+dy)
        if not self.frei(seite,q) or q==z[1-seite]:return None
        letters=list(z[2]);carried=seite+1
        if carried not in letters:
            for j,pos in enumerate(BRIEFE):
                if letters[j]==0 and q==pos:
                    letters[j]=carried;break
        if q==STATIONEN[seite] and carried in letters:
            letters[letters.index(carried)]=seite+3
        pos=[z[0],z[1]];pos[seite]=q
        return pos[0],pos[1],tuple(letters)

    @lru_cache(None)
    def fluege(self,z,seite,wind):
        if wind not in WINDE:raise ValueError(wind)
        # Match the reference probe order: wait, N/E/S/W, short before long.
        out=[(feld(z[seite]),z)]
        for richtung in range(1,5):
            q=z
            for _ in range(wind):
                q=self._step(q,seite,richtung)
                if q is None:break
                out.append((feld(q[seite]),q))
        return tuple(out)

    def zuege(self,z,seite,wind):return tuple(n for n,_ in self.fluege(z,seite,wind))

    def schritt(self,z,seite,wind,ziel):
        for n,q in self.fluege(z,seite,wind):
            if n==ziel:return q
        raise ValueError("Ungültiger Flug")

    def wert_seite(self,z,seite):
        v=20*self.punkte(z,seite)
        if seite+1 in z[2]:
            return v+10-self.distanz[seite][z[seite]][STATIONEN[seite]]
        wege=[self.distanz[seite][z[seite]].get(p,99) for j,p in enumerate(BRIEFE) if z[2][j]==0]
        return v-(min(wege) if wege else 0)

    def bewertung(self,z,seite):
        if self.fertig(z):
            return 1000*(1 if self.punkte(z,seite)>self.punkte(z,1-seite) else -1)
        return self.wert_seite(z,seite)-self.wert_seite(z,1-seite)


BRETT=Brett()


def punkte(z):return BRETT.punkte(z,0),BRETT.punkte(z,1)


def angreifer_gewinnt(z):
    a,d=punkte(z)
    return int(a>d)


@lru_cache(None)
def optimal(z,seite,runde,wind):
    """Exact integer sums over all equally likely remaining wind tails.

    Primary: maximize/minimize attacker-win probability. Secondary: maximize
    own deliveries, then total deliveries. No choice sees any future draw.
    """
    if BRETT.fertig(z):
        a,d=punkte(z);scale=2**(runde-1)
        return (int(a>d)*scale,a*scale,d*scale),None
    values=[]
    for n,q in BRETT.fluege(z,seite,wind):
        if seite==0:
            v=optimal(q,1,runde,wind)[0]
        elif runde==1:
            a,d=punkte(q);v=(int(a>d),a,d)
        else:
            v=tuple(map(sum,zip(*(optimal(q,0,runde-1,k)[0] for k in WINDE))))
        values.append((v,n))
    return max(values,key=lambda e:((e[0][0] if seite==0 else -e[0][0]),e[0][seite+1],e[0][1]+e[0][2],e[0][2-seite]))


@lru_cache(None)
def einfache_zuege(z,seite,wind):
    """Immediate position value, uniform over tied targets."""
    scores=[(BRETT.bewertung(q,seite),n) for n,q in BRETT.fluege(z,seite,wind)]
    best=max(v for v,_ in scores)
    return tuple(n for v,n in scores if v==best)


def bot_zuege(z,seite,runde,wind,stufe):
    """Uniform draw over this tuple; duplicates express normal-level weights.

    Easy uses the immediate policy. Hard uses the optimal, delivery-aware
    policy. Normal flips a fair coin between them, then samples easy ties.
    This gives a measured intermediate difficulty in both human roles and
    needs no separate medium-level bank.
    """
    if BRETT.fertig(z):return ()
    if stufe==1:return einfache_zuege(z,seite,wind)
    hard=(optimal(z,seite,runde,wind)[1],)
    if stufe==3:return hard
    if stufe!=2:raise ValueError(stufe)
    easy=einfache_zuege(z,seite,wind)
    return easy+hard*len(easy)


@lru_cache(None)
def erreichbar():
    todo=[(BRETT.start(),0,ZUEGE,w) for w in WINDE];seen=set()
    while todo:
        s=todo.pop()
        if s in seen:continue
        z,seite,runde,wind=s
        if BRETT.fertig(z):continue
        seen.add(s)
        for _,q in BRETT.fluege(z,seite,wind):
            if seite==0:todo.append((q,1,runde,wind))
            elif runde>1:todo.extend((q,0,runde-1,w) for w in WINDE)
    return frozenset(seen)


def schluessel(z):
    a,d,l=z
    return "G"+"".join(str(v) for v in (*a,*d,*l))


def masken_offset(seite,wind):
    return (seite*2+wind-2)*3


def schwer_offset(seite,runde,wind):
    return MASKEN_BREITE+((runde-1)*2+wind-2)*2+seite


def maske_encode(moves):
    mask=sum(1<<(n-1) for n in moves)
    return "".join(ALPHABET[(mask//(36**k))%36] for k in (2,1,0))


def maske_decode(code):
    mask=0
    for ch in code:mask=36*mask+ALPHABET.index(ch)
    return tuple(n for n in range(1,16) if mask&(1<<(n-1)))


def bank_decode(row,seite,runde,wind,stufe):
    n=FELDSYMBOLE.index(row[schwer_offset(seite,runde,wind)])
    if not n:return ()
    hard=(n,)
    if stufe==3:return hard
    offset=masken_offset(seite,wind)
    easy=maske_decode(row[offset:offset+3])
    return easy if stufe==1 else easy+hard*len(easy)


@lru_cache(None)
def bank():
    """Compact one physical-key -> fixed 40-character native row.

    Unreachable hard slots are '0'; immediate masks contain only legal
    targets. A single physical key works for both actual colours via mirror.
    """
    rows={}
    for z,side,r,w in erreichbar():
        k=schluessel(z)
        row=rows.setdefault(k,["0"]*ZEILEN_BREITE)
        idx=masken_offset(side,w)
        code=maske_encode(einfache_zuege(z,side,w))
        old="".join(row[idx:idx+3])
        assert old in ("000",code)
        row[idx:idx+3]=code
        idx=schwer_offset(side,r,w)
        row[idx]=FELDSYMBOLE[bot_zuege(z,side,r,w,3)[0]]
    keys=sorted(rows)
    return keys,["".join(rows[k]) for k in keys]


@lru_cache(None)
def policy(z,seite,r,w,a,d):
    """Win frequency under specified public policies; no best-response claim."""
    if BRETT.fertig(z):return float(angreifer_gewinnt(z))
    moves=bot_zuege(z,seite,r,w,(a,d)[seite])
    def value(n):
        q=BRETT.schritt(z,seite,w,n)
        if seite==0:return policy(q,1,r,w,a,d)
        if r==1:return float(angreifer_gewinnt(q))
        return sum(policy(q,0,r-1,k,a,d) for k in WINDE)/2
    return sum(value(n) for n in moves)/len(moves)


@lru_cache(None)
def best_response(z,seite,r,w,mensch,stufe):
    if BRETT.fertig(z):return float(bool(angreifer_gewinnt(z))==(mensch==0))
    def value(n):
        q=BRETT.schritt(z,seite,w,n)
        if seite==0:return best_response(q,1,r,w,mensch,stufe)
        if r==1:return float(bool(angreifer_gewinnt(q))==(mensch==0))
        return sum(best_response(q,0,r-1,k,mensch,stufe) for k in WINDE)/2
    moves=BRETT.zuege(z,seite,w) if seite==mensch else bot_zuege(z,seite,r,w,stufe)
    vals=[value(n) for n in moves]
    return max(vals) if seite==mensch else sum(vals)/len(vals)


def analyse():
    z=BRETT.start()
    p=tuple(Fraction(optimal(z,0,ZUEGE,w)[0][0],2**(ZUEGE-1)) for w in WINDE)
    scores=Counter();lengths=[]
    for sequence in product(WINDE,repeat=ZUEGE):
        q=z;moves=0
        for i,w in enumerate(sequence):
            for side in (0,1):
                if BRETT.fertig(q):break
                n=optimal(q,side,ZUEGE-i,w)[1]
                q=BRETT.schritt(q,side,w,n);moves+=1
            if BRETT.fertig(q):break
        scores[punkte(q)]+=1;lengths.append(moves)
    return {"opening":p,"scores":dict(scores),"actions":Fraction(sum(lengths),len(lengths)),
            "policy":{(a,d):sum(policy(z,0,ZUEGE,w,a,d) for w in WINDE)/2 for a,d in product(STUFEN,repeat=2)},
            "best_response":{(m,s):sum(best_response(z,0,ZUEGE,w,m,s) for w in WINDE)/2 for m,s in product((0,1),STUFEN)}}


if __name__=="__main__":
    print(analyse(),flush=True)
    k,r=bank()
    print("bank",len(erreichbar()),len(k),sum(map(len,r)),flush=True)
