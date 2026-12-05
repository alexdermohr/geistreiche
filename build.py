#!/usr/bin/env python3
"""Hirnreiche — builds an editable, extension-free Scratch 3 adventure."""
import hashlib, html, io, json, math, random, struct, wave, zipfile
from pathlib import Path
from content import FAMILIES, BANK, WORDS, LETTERS
ROOT=Path(__file__).resolve().parent
assets={}
def svg(w,h,body):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
def asset(name,body,cx=240,cy=180):
    data=body.encode();md5=hashlib.md5(data).hexdigest();assets[md5+'.svg']=data
    return dict(name=name,assetId=md5,md5ext=md5+'.svg',dataFormat='svg',bitmapResolution=1,rotationCenterX=cx,rotationCenterY=cy)
def txt(x,y,s,size=16,color='#fff2d6',weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(str(s))}</text>'
def rect(x,y,w,h,fill,rx=0,stroke='none'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'
def circle(x,y,r,fill,stroke='none'):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}"/>'
def sound(name,notes):
    rate=22050;n=int(rate*.45);buf=io.BytesIO()
    with wave.open(buf,'wb') as w:
        w.setparams((1,2,rate,n,'NONE','not compressed'))
        for i in range(n):
            t=i/rate;f=notes[min(len(notes)-1,int(i*len(notes)/n))]
            w.writeframesraw(struct.pack('<h',int(math.sin(2*math.pi*f*t)*(1-i/n)**1.4*9000)))
    data=buf.getvalue();h=hashlib.md5(data).hexdigest();assets[h+'.wav']=data
    return dict(name=name,assetId=h,md5ext=h+'.wav',dataFormat='wav',format='',rate=rate,sampleCount=n)
SOUNDS=[sound('Fanfare',[392,523,659,784]),sound('Versuch',[392,330,294]),sound('Honig',[659,784,1047])]
V="""Phase Runde Blau Rot XP Stufe Honig Held Klasse Gestalt Modus Auswahl Ansicht Seite BX BY RX RY BOrt ROrt Start Ziel SeiteAkteur Akteur Knoten Nachbar Kante Index Kopf EndeIndex Cursor Punkt WegX WegY PfadOK Sattel Zielwert BestWert BestZiel GrenzWert Besuch Besitzer Wächter Bedarf Anzahl Treffer Fehler Reparatur Extra HonigGenutzt HilfeWahl AntwortOK Gewonnen Sieg Art Fach FrageID AltFrage AntwortArt AufgabenKey Zusatz A B C D Lösung Text1 Text2 Erklärung Hinweis Eingabe Fehlerwort I J AnzahlWörter LernRichtig LernVersuche Korrekturen Limit Skill SkillMathe SkillSprache SkillRoute Entdeckt KopfSlot HandSlot FußSlot BesitzVorschau PX PY NX NY Schritte Schrittlimit Raster Abbruch Profilcode WerkA WerkB WerkOp""".split()
vars={n:'v'+str(i) for i,n in enumerate(V)}
L="""X Y Namen Typ FachID Besitz Schutz Ertrag BeuteMarke N1 N2 N3 N4 N5 Eltern Warteschlange Route Wortliste Gefunden Beute FragenBenutzt""".split()
lists={n:'l'+str(i) for i,n in enumerate(L)}
messages={}
lid=lists['Beute']
class B:
    serial=0
    def __init__(self):self.d={};self.comments={}
    def new(self,op,inputs=None,fields=None,shadow=False):
        B.serial+=1;k='b'+str(B.serial)
        x=dict(opcode=op,next=None,parent=None,inputs={},fields=fields or {},shadow=shadow,topLevel=False)
        self.d[k]=x
        for name,value in (inputs or {}).items():
            if isinstance(value,tuple):
                typ,ref=value
                if typ=='rep':x['inputs'][name]=[3,ref,[10,'']]
                elif typ in ('bool','sub'):x['inputs'][name]=[2,ref]
                elif typ=='menu':x['inputs'][name]=[1,ref]
                elif typ=='broadcast':x['inputs'][name]=[1,[11,ref,messages[ref]]];continue
                else:raise ValueError(value)
                if ref is not None:self.d[ref]['parent']=k
            else:x['inputs'][name]=[1,[4,str(value)]] if isinstance(value,(int,float)) else [1,[10,str(value)]]
        return k
    def menu(self,op,field,value):return ('menu',self.new(op,fields={field:[value,None]},shadow=True))
    def rep(self,op,**kw):return ('rep',self.new(op,kw))
    def bool(self,op,**kw):return ('bool',self.new(op,kw))
    def var(self,n):return ('rep',self.new('data_variable',fields={'VARIABLE':[n,vars[n]]}))
    def seq(self,*items):
        ids=[]
        for item in items:
            if isinstance(item,list):ids.extend(item)
            elif item is not None:ids.append(item)
        for a,b in zip(ids,ids[1:]):self.d[a]['next']=b;self.d[b]['parent']=a
        return ids[0] if ids else None
    def sub(self,*ids):return ('sub',self.seq(*ids))
    def hat(self,op,items,x=40,y=40,fields=None):
        h=self.new(op,fields=fields);self.d[h].update(topLevel=True,x=x,y=y);first=self.seq(*items)
        if first:self.d[h]['next']=first;self.d[first]['parent']=h
        return h
    def set(self,n,v):return self.new('data_setvariableto',{'VALUE':v},{'VARIABLE':[n,vars[n]]})
    def change(self,n,v):return self.new('data_changevariableby',{'VALUE':v},{'VARIABLE':[n,vars[n]]})
    def showvar(self,n,show=True):return self.new('data_showvariable' if show else 'data_hidevariable',fields={'VARIABLE':[n,vars[n]]})
    def addloot(self,s):return self.new('data_addtolist',{'ITEM':s},{'LIST':['Beute',lid]})
    def listop(self,op):return self.new(op,fields={'LIST':['Beute',lid]})
    def say(self,s,t=None):return self.new('looks_say' if t is None else 'looks_sayforsecs',{'MESSAGE':s} if t is None else {'MESSAGE':s,'SECS':t})
    def wait(self,t):return self.new('control_wait',{'DURATION':t})
    def ask(self,s):return self.new('sensing_askandwait',{'QUESTION':s})
    def ans(self):return self.rep('sensing_answer')
    def eq(self,a,b):return self.bool('operator_equals',OPERAND1=a,OPERAND2=b)
    def lt(self,a,b):return self.bool('operator_lt',OPERAND1=a,OPERAND2=b)
    def gt(self,a,b):return self.bool('operator_gt',OPERAND1=a,OPERAND2=b)
    def neg(self,a):return self.bool('operator_not',OPERAND=a)
    def both(self,a,b):return self.bool('operator_and',OPERAND1=a,OPERAND2=b)
    def either(self,a,b):return self.bool('operator_or',OPERAND1=a,OPERAND2=b)
    def plus(self,a,b):return self.rep('operator_add',NUM1=a,NUM2=b)
    def minus(self,a,b):return self.rep('operator_subtract',NUM1=a,NUM2=b)
    def times(self,a,b):return self.rep('operator_multiply',NUM1=a,NUM2=b)
    def join(self,a,b):return self.rep('operator_join',STRING1=a,STRING2=b)
    def rand(self,a,b):return self.rep('operator_random',FROM=a,TO=b)
    def iff(self,c,yes,no=None):
        inputs={'CONDITION':c,'SUBSTACK':self.sub(*yes)}
        if no is not None:inputs['SUBSTACK2']=self.sub(*no)
        return self.new('control_if_else' if no is not None else 'control_if',inputs)
    def until(self,c,items):return self.new('control_repeat_until',{'CONDITION':c,'SUBSTACK':self.sub(*items)})
    def waituntil(self,c):return self.new('control_wait_until',{'CONDITION':c})
    def back(self,n):return self.new('looks_switchbackdropto',{'BACKDROP':self.menu('looks_backdrops','BACKDROP',n)})
    def play(self,n):return self.new('sound_play',{'SOUND_MENU':self.menu('sound_sounds_menu','SOUND_MENU',n)})
    def send(self,n):return self.new('event_broadcast',{'BROADCAST_INPUT':('broadcast',n)})
    def go(self,x,y):return self.new('motion_gotoxy',{'X':x,'Y':y})
    def timer(self):return self.rep('sensing_timer')
    def key(self,k):return self.bool('sensing_keypressed',KEY_OPTION=self.menu('sensing_keyoptions','KEY_OPTION',k))
    def visible(self,on):return self.new('looks_show' if on else 'looks_hide')
    def round(self,a):return self.rep('operator_round',NUM=a)
    def valid(self):return self.either(self.eq(self.ans(),'1'),self.either(self.eq(self.ans(),'2'),self.eq(self.ans(),'3')))
    def choose(self,prompt):
        return [self.ask(prompt),self.until(self.valid(),[self.ask('Bitte 1, 2 oder 3 eingeben.')])]
    def choose2(self,prompt):
        return [self.ask(prompt),self.until(self.either(self.eq(self.ans(),'1'),self.eq(self.ans(),'2')),[self.ask('Bitte 1 oder 2 eingeben.')])]
    def costume(self,n):return self.new('looks_switchcostumeto',{'COSTUME':self.menu('looks_costume','COSTUME',n)})
    def letter(self,n,s):return self.rep('operator_letter_of',LETTER=n,STRING=s)
    def length(self,s):return self.rep('operator_length',STRING=s)
    def mathop(self,op,n):return ('rep',self.new('operator_mathop',{'NUM':n},{'OPERATOR':[op,None]}))


    def item(self,n,i):return ('rep',self.new('data_itemoflist',{'INDEX':i},{'LIST':[n,lists[n]]}))
    def llen(self,n):return ('rep',self.new('data_lengthoflist',fields={'LIST':[n,lists[n]]}))
    def contains(self,n,x):return ('bool',self.new('data_listcontainsitem',{'ITEM':x},{'LIST':[n,lists[n]]}))
    def replace(self,n,i,v):return self.new('data_replaceitemoflist',{'INDEX':i,'ITEM':v},{'LIST':[n,lists[n]]})
    def add(self,n,x):return self.new('data_addtolist',{'ITEM':x},{'LIST':[n,lists[n]]})
    def clear(self,n):return self.new('data_deletealloflist',fields={'LIST':[n,lists[n]]})
    def insert(self,n,i,x):return self.new('data_insertatlist',{'INDEX':i,'ITEM':x},{'LIST':[n,lists[n]]})
    def delete(self,n,i):return self.new('data_deleteoflist',{'INDEX':i},{'LIST':[n,lists[n]]})
    def showlist(self,n,yes=True):return self.new('data_showlist' if yes else 'data_hidelist',fields={'LIST':[n,lists[n]]})
    def repeat(self,n,body):return self.new('control_repeat',{'TIMES':n,'SUBSTACK':self.sub(*body)})
    def forever(self,body):return self.new('control_forever',{'SUBSTACK':self.sub(*body)})
    def floor(self,v):return self.mathop('floor',v)
    def div(self,a,b):return self.rep('operator_divide',NUM1=a,NUM2=b)
    def mod(self,a,b):return self.rep('operator_mod',NUM1=a,NUM2=b)
    def dynback(self,v):return self.new('looks_switchbackdropto',{'BACKDROP':v})
    def dynco(self,v):return self.new('looks_switchcostumeto',{'COSTUME':v})
    def has(self,s,x):return self.bool('operator_contains',STRING1=s,STRING2=x)
    def mark(self,bid,text):
        cid='comment'+bid;self.comments[cid]=dict(blockId=bid,x=400,y=100,width=270,height=110,minimized=True,text=text);self.d[bid]['comment']=cid;return bid

# Map topology: 32 sites on a 64×48 world. River crossing only at rows 1 and 3.
# IDs 33 and 34 are castles. IDs 1..16 and 17..32 contain one of every family,
# placed in an alternating mirrored distribution. No duplicate game state.
N=34
coords=[(4+c*8,6+r*12) for r in range(4) for c in range(8)]+[(1,6),(62,42)]
# distribute families evenly across west/east (mirrored)
types=[];names=[];fids=[]
for r in range(4):
    for c in range(8):
        f=r*4+(c if c<4 else 7-c)
        subj,na,nb=FAMILIES[f];types.append(f+1);names.append(na if c<4 else nb)
        fids.append({'Mathe':1,'Deutsch':2,'Sachunterricht':3,'Englisch':4,'Orientierung':5}[subj])
types += [0,0];names += ['Burg Morgenfeder','Burg Krawallkamm'];fids += [0,0]
adj=[[] for _ in range(N)]
def edge(a,b):
    adj[a-1].append(b);adj[b-1].append(a)
for r in range(4):
    for c in range(8):
        i=r*8+c+1
        if c<7 and (c!=3 or r in (0,2)):edge(i,i+1)
        if r<3:edge(i,i+8)
edge(33,1);edge(34,32)
for a in adj:assert len(a)<=5
seen={33};todo=[33]
while todo:
    for n in adj[todo.pop()-1]:
        if n not in seen:seen.add(n);todo.append(n)
assert len(seen)==N
assert len(set(names))==N and all(types.count(t)==2 for t in range(1,17))
assert all(set(w.upper())<=set(LETTERS) and 'e' in w and len(w)>=3 for w in WORDS)
assert any(set(w.upper())==set(LETTERS) for w in WORDS)
# Original vector art: a parchment-like fantasy map with distinct landscapes.
backs=[]
def world_art(page=None):
    if page is None:x0=y0=0;scale=6;vw=64;vh=48
    else:x0=(page%4)*16;y0=(page//4)*12;scale=24;vw=16;vh=12
    ox,oy=48,43
    def px(x):return ox+(x-x0)*scale
    def py(y):return oy+(y-y0)*scale
    body=rect(0,0,480,360,'#213847')+rect(48,43,384,288,'#b7c88c',0,'#e1c88c')
    body+='<defs><clipPath id="map"><rect x="48" y="43" width="384" height="288"/></clipPath></defs><g clip-path="url(#map)">'
    for x,y,w,h,col in [(0,0,32,24,'#9bb87b'),(32,0,32,24,'#c7b995'),(0,24,32,24,'#b9bf86'),(32,24,32,24,'#9db9a4')]:
        body+=rect(px(x),py(y),w*scale,h*scale,col)
    rng=random.Random(137)
    for _ in range(420):
        x=rng.uniform(0,64);y=rng.uniform(0,48)
        if not (x0-1<=x<=x0+vw+1 and y0-1<=y<=y0+vh+1):continue
        if any(abs(x-xx)<1.6 and abs(y-yy)<1.6 for xx,yy in coords):continue
        if x<32 and y<24:
            s=scale*.36
            body+=f'<path d="M{px(x)} {py(y)-s}l{-s} {2*s}h{2*s}z" fill="#597d55" stroke="#48724d" stroke-width=".6"/>'
        elif x>32 and y<24:
            s=scale*.45
            body+=f'<path d="M{px(x)-s} {py(y)+s}l{s} {-2*s}l{s} {2*s}z" fill="#978b73" stroke="#817760" stroke-width=".6"/>'
        else:
            body+=f'<ellipse cx="{px(x)}" cy="{py(y)}" rx="{scale*.25}" ry="{scale*.13}" fill="#6d966f" opacity=".42"/>'
    body+=rect(px(31),py(0),scale*2,48*scale,'#72a5b9')
    body+=rect(px(31.5),py(0),scale,48*scale,'#9cc8ce')
    for i,ns in enumerate(adj,1):
        for j in ns:
            if j<i:continue
            a,b=coords[i-1],coords[j-1]
            body+=f'<path d="M{px(a[0])} {py(a[1])}L{px(b[0])} {py(b[1])}" stroke="#987d56" stroke-width="{scale*.8}" fill="none" stroke-linecap="round"/>'
            body+=f'<path d="M{px(a[0])} {py(a[1])}L{px(b[0])} {py(b[1])}" stroke="#f1dfb2" stroke-width="{scale*.55}" fill="none" stroke-linecap="round"/>'
            if abs(a[0]-b[0])==8 and min(a[0],b[0])==28:
                body+=rect(px(30.7),py(a[1]-.48),2.6*scale,.96*scale,'#b38b58',1,'#796344')
    # landmarks, labels only on close view; flags are separate interactive sprites.
    for i,(x,y) in enumerate(coords,1):
        if not (x0<=x<x0+vw and y0<=y<y0+vh):continue
        body+=circle(px(x),py(y),scale*.67,'#e7d7a4','#8d805e')
        if page is not None:
            label=names[i-1]
            body+=rect(px(x)-min(82,len(label)*3.2),py(y)+scale*.9,min(164,len(label)*6.4),15,'#2e4650',4)
            body+=txt(px(x),py(y)+scale*.9+11,label,10,'#fff0cf',600,'middle')
    body+='</g>'
    body+=rect(3,332,474,26,'#263f4c',5)+txt(12,349,'Stätte anklicken · Karte / Hain / Rucksack rechts',12,'#f3db9c',700)
    if page is not None:
        body+=rect(4,45,40,19,'#263f4c',4)+txt(24,58,str(page+1)+'/16',10,'#f3db9c',700,'middle')
    return asset('Übersicht' if page is None else 'Region '+str(page+1),svg(480,360,body))
backs.append(world_art());backs.extend(world_art(i) for i in range(16))
def panel(name,title,lines,accent='#e5c27a'):
    body=rect(0,0,480,360,'#203744')+rect(12,48,456,260,'#304d58',13,'#b99e64')+rect(22,58,436,43,'#233d4b',9)
    body+=txt(35,87,title,22,accent,700)
    for i,line in enumerate(lines):body+=txt(35,125+24*i,line,15 if len(line)<52 else 12.5,'#fff2d6',500)
    body+=rect(12,314,456,36,'#21313e',8)
    return asset(name,svg(480,360,body))
backs += [
panel('Start','HIRNREICHE',['Der Wettstreit um die goldene Wissenskrone','Baron Brokkolbert will den Mittwoch abschaffen.','Rette das Reich mit Wissen statt Waffen!','1 = kurze Schulmission (4 Runden)','2 = große Kampagne (24 Runden)']),
panel('Name','Burg Morgenfeder',['Wie heißt deine Heldin oder dein Held?','Wähle danach eine Gestalt und eine Klasse.','Du reist per Klick zu den Lernstätten.']),
panel('Gestalt','Deine Heldenfigur',['1 = Eule   •   2 = Waschbär   •   3 = Gans','Dein Gegner: Baron Brokkolbert.','Der hält ein Lexikon für einen Eierkarton.']),
panel('Klasse','Wähle deine Berufung',['1 = Zahlenritter: Rechenbeispiele','2 = Wortmagier: Sprachhinweise','3 = Entdecker: Orientierungshinweise','Die Klasse beeinflusst Hilfestellungen.']),
panel('Briefing','Eine neue Herausforderung',['Lies die Angaben unten in Ruhe.','1 = Start   2 = zurück zur Karte','3 = Honigbeispiel (1 Honig)','4 = zusätzliche Korrektur (2 Honig)','Der Gegner wartet auf deinen Abschluss.']),
panel('Rechnen','Die Zahlenwerkstatt',['Rechne in deinem Tempo.','Die Aufgabe steht in den beiden Zeilen.','Kein Timer. Tippe deine Antwort ein.']),
panel('Feedback','Der Wächter erklärt',['Richtige Antworten und Fehler sind Lernmaterial.','Du entscheidest, wann es weitergeht.']),
panel('Rucksack','Dein Rucksack',['1 Brille   2 Zählstab   3 Kompass','4 Stiefel   5 Hut   6 Laterne','7 Skillpunkt   8 Werkstatt   9 Lernbuch','0 zurück · Kopf, Hand und Füße']),
panel('Ende','Die Wissenskrone',['Die Partie ist beendet.','Auch aus Fehlern entstehen neue Erkenntnisse.','Dein Lernfortschritt steht unten.','Neue Partie: grüne Flagge.']),
panel('Hinweis','Ein wichtiger Hinweis',['Lies die Nachricht, bevor du weitergehst.']),
]
def wrap(s,width=48):
    import textwrap
    return textwrap.wrap(s,width=width,break_long_words=False,break_on_hyphens=False)
for f,bank in BANK.items():
    for qi,(q,opts,ans,expl) in enumerate(bank,1):
        body=rect(0,0,480,360,'#203744')+rect(12,48,456,268,'#304d58',12,'#b99e64')
        body+=txt(25,74,FAMILIES[f-1][0].upper()+' · '+('WÄCHTER' if qi>8 else 'PRÜFUNG'),13,'#f0cb80',700)
        for k,line in enumerate(wrap(q,46)):body+=txt(25,102+20*k,line,17,'#fff2d6',600)
        for i,opt in enumerate(opts,1):
            h=34 if len(opts)==4 else 40
            y=165+(i-1)*(h+4)
            body+=rect(23,y,434,h,'#3b5b67',7)+rect(29,y+5,27,24,'#e8c67d',5)+txt(42,y+22,i,16,'#253c45',700,'middle')
            for k,line in enumerate(wrap(opt,45)):body+=txt(65,y+15+14*k,line,13,'#fff2d6',600)
        if not opts:body+=txt(25,190,'Tippe das gesuchte Wort oder die Zahl.',15,'#f3d48f',600)
        backs.append(asset(f'F{f}-{qi}',svg(480,360,body)))
# Word flower
hive=rect(0,0,480,360,'#334d41')+rect(10,45,460,272,'#405e48',12,'#d7c58b')+txt(25,68,'HAIN DER WEISEN SUMMSE',15,'#f8d77f',700)
for l,(x,y) in zip('KARTNS',[(240,109),(287,137),(287,193),(240,221),(193,193),(193,137)]):
    pts=' '.join(f'{x+27*math.cos(math.radians(30+i*60)):.1f},{y+27*math.sin(math.radians(30+i*60)):.1f}' for i in range(6))
    hive+=f'<polygon points="{pts}" fill="#f3e7b6" stroke="#ac9453" stroke-width="2"/>'+txt(x,y+8,l,23,'#4d4934',700,'middle')
hive+=circle(240,165,25,'#f0be4d','#a88034')+txt(240,174,'E',26,'#4d4934',700,'middle')
hive+=txt(25,264,'Mindestens 3 Buchstaben. E ist Pflicht.',14)+txt(25,284,'Buchstaben dürfen wiederholt werden.',14)+txt(25,304,'Jedes neue Wort = 1 Honig + 1 XP.  0 = zurück.',13)
backs.append(asset('Hain',svg(480,360,hive)))
backs.append(panel('Werkstatt','Wissenswerkstatt',['Erfinde selbst eine Rechenaufgabe.','Wähle zwei Zahlen und eine Rechenart.','Löse sie, prüfe sie und erkläre deinen Weg.','Keine strategischen Punkte für Wiederholungen.']))
backs.append(panel('Lernbuch','Deine Wissensspuren',['Fehler sind eine Gelegenheit zum Lernen.','Schau auf deine bearbeiteten Aufgaben.','Hier wird keine Schulnote vergeben.']))
# Reproducible, solvable mazes with no clock. Each is a genuine movement challenge.
MAZES=[]
def shortest(grid):
    from collections import deque
    q=deque([(0,0,0)]);seen={(0,0)}
    while q:
        x,y,d=q.popleft()
        if (x,y)==(6,4):return d
        for nx,ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if 0<=nx<7 and 0<=ny<5 and (nx,ny) not in seen and grid[ny*7+nx]!='#':
                seen.add((nx,ny));q.append((nx,ny,d+1))
    return None
for tier in (0,1):
    rng=random.Random(231+tier)
    while len(MAZES)<8*(tier+1):
        wall=set(rng.sample(range(1,34),6 if tier==0 else 12))
        grid=''.join('#' if i in wall else '.' for i in range(35))
        d=shortest(grid)
        if d is None or grid in {g for g,_ in MAZES}:continue
        MAZES.append((grid,d+(5 if tier==0 else 2)))
for mi,(grid,budget) in enumerate(MAZES,1):
    body=rect(0,0,480,360,'#213847')+txt(18,65,'LUFTPOST DER GANS • PAKETROUTE',16,'#f1d08a',700)
    body+=txt(18,84,'Pfeile oder Nachbarfeld klicken. Leertaste = aufgeben.',11,'#fff2d6',500)
    for row in range(5):
        for col in range(7):
            x=72+48*col;y=86+40*row;wall=grid[row*7+col]=='#'
            body+=rect(x+1,y+1,46,38,'#806b64' if wall else '#d8d6a5',4,'#59685d')
            if wall:
                body+=f'<path d="M{x+4} {y+10}H{x+43}M{x+4} {y+27}H{x+43}M{x+22} {y+2}V{y+10}M{x+13} {y+10}V{y+27}M{x+31} {y+27}V{y+38}" stroke="#b09b88" stroke-width="2"/>'
            if (col,row)==(6,4):
                body+=rect(x+9,y+10,29,23,'#c69b58',3,'#765c3e')+txt(x+24,y+25,'ZIEL',9,'#3b4039',700,'middle')
    body+=txt(18,305,'Plane zuerst den Weg. Es zählt die Zahl der Schritte, nicht die Zeit.',11,'#fff2d6')
    backs.append(asset('Parcours '+str(mi),svg(480,360,body)))
# Decorative, distinct, small landmark silhouettes. Three owner states + boosted shields.
COL={0:'#e6d9ac',1:'#5a8bd0',2:'#d37b69'}
def landmark(i,state,boost=False):
    f=types[i-1];col=COL[state]
    body=circle(25,26,23,'#e9dcb2','#50625c')
    if f==0:
        body+=rect(8,16,27,26,'#a6ada2',1,'#59645e')+rect(5,12,10,30,'#c0c3b4',0,'#59645e')+rect(29,12,10,30,'#c0c3b4',0,'#59645e')
        body+='<path d="M4 13L10 3L16 13M28 13L34 3L40 13" fill="#71828b" stroke="#435763"/>'
    elif f<=5:
        body+=rect(10,20,27,22,'#ac956e',2,'#766549')+'<path d="M6 22L24 5L41 22Z" fill="#788c9a" stroke="#52636c"/>'
        body+=txt(24,36,['','123','+','cm','△','≡'][f],10,'#fff3d4',700,'middle')
    elif f<=8:
        body+='<path d="M8 16Q17 11 25 17Q34 11 42 16V38Q34 33 25 38Q17 33 8 38Z" fill="#f2e7c7" stroke="#725e51" stroke-width="2"/>'
        body+=txt(25,30,['','','','','','','A','abc','?'][f],13,'#71578a',700,'middle')
    elif f<=13:
        body+=rect(11,26,27,16,'#b69c70',2,'#78674d')+circle(24,19,12,'#80a67d','#557d57')+txt(24,23,['','','','','','','','','','✿','☁','N','⌛','⚙'][f],12,'#fff4d8',700,'middle')
    elif f<=15:
        body+=rect(9,18,30,24,'#d5af77',3,'#93754e')+rect(8,9,32,13,'#b97f69',4,'#805d49')+txt(24,34,'EN',12,'#284854',700,'middle')
    else:
        body+=circle(24,23,14,'#c9dd91','#66825d')+'<path d="M16 28L24 10L32 28L24 24Z" fill="#3c5962"/>'
    if state:
        body+='<path d="M40 43V7" stroke="#465b5c" stroke-width="2"/>'+f'<path d="M40 8L53 12L40 22Z" fill="{col}" stroke="#465b5c"/>'
        body+=circle(43,38,7,col,'#43575d')+txt(43,41,'+' if boost else ('●' if state==1 else '▲'),9,'#fff4d8',700,'middle')
    return asset(f'{state}-{int(boost)}',svg(56,50,body),25,25)
def hero_art(name,col,kind):
    face='#e2c47e' if kind!=2 else '#a9b5b8'
    body='<ellipse cx="22" cy="39" rx="18" ry="5" fill="#243f4b" opacity=".3"/>'
    body+=f'<path d="M13 24L6 40H38L31 24Z" fill="{col}" stroke="#3b4b55" stroke-width="2"/>'+circle(22,17,13,face,'#4e6465')
    if kind==1:body+='<path d="M9 10L10 1L18 8M35 10L34 1L26 8" fill="#ba985e" stroke="#6b674e"/>'
    if kind==2:body+='<path d="M9 13Q15 7 21 15Q29 7 35 13L31 24L22 18L13 24Z" fill="#52616e"/>'
    body+=circle(17,16,4,'#fff')+circle(27,16,4,'#fff')+circle(17,16,1.9,'#273b45')+circle(27,16,1.9,'#273b45')
    body+='<path d="M18 22L26 22L22 27Z" fill="#d99049"/>'
    return asset(name,svg(44,46,body),22,23)
hero_cost=[hero_art(str(i),'#527fc3',i) for i in (1,2,3)];enemy_cost=hero_art('Brokkolbert','#c46c58',2)
def control_art(name,label,color):
    return asset(name,svg(44,34,rect(1,1,42,32,color,7,'#bfa67a')+txt(22,21,label,10,'#fff4d8',700,'middle')),22,17)
# Runtime lists are immutable except the five authoritative progression lists and scratch queues.
initial={
'X':[x for x,y in coords],'Y':[y for x,y in coords],'Namen':names,'Typ':types,'FachID':fids,
'Besitz':[0]*32+[1,2],'Schutz':[0]*34,'Ertrag':[0]*34,'BeuteMarke':[0]*34,
'Wortliste':WORDS,'Gefunden':[],'Beute':[],'FragenBenutzt':[],'Eltern':[],'Warteschlange':[],'Route':[]}
for k in range(5):initial['N'+str(k+1)]=[a[k] if k<len(a) else 0 for a in adj]
# Single writer controller.
b=B();v=b.var
def item(n,i):return b.item(n,i)
def eq(n,x):return b.eq(v(n),x)
def gt(n,x):return b.gt(v(n),x)
def lt(n,x):return b.lt(v(n),x)
def not_(c):return b.neg(c)
def both(*xs):
    out=xs[0]
    for x in xs[1:]:out=b.both(out,x)
    return out
def either(*xs):
    out=xs[0]
    for x in xs[1:]:out=b.either(out,x)
    return out
def join(*xs):
    r=xs[0]
    for x in xs[1:]:r=b.join(r,x)
    return r
def choose(prompt,vals):
    def ok():return either(*[b.eq(b.ans(),str(x)) for x in vals])
    return [b.ask(prompt),b.until(ok(),[b.ask('Bitte '+', '.join(map(str,vals))+' eingeben.')])]
def note(msg):
    return [b.back('Hinweis'),b.ask(join(msg,' | Enter = weiter'))]
def count_owners():
    return [b.set('Blau',0),b.set('Rot',0),b.set('Index',1),b.repeat(32,[
        b.iff(b.eq(item('Besitz',v('Index')),1),[b.change('Blau',1)]),
        b.iff(b.eq(item('Besitz',v('Index')),2),[b.change('Rot',1)]),b.change('Index',1)])]
def levels():
    return [b.set('Punkt',b.plus(1,b.floor(b.div(v('XP'),100)))),b.iff(lt('Stufe',v('Punkt')),[b.change('Skill',b.minus(v('Punkt'),v('Stufe'))),b.set('Stufe',v('Punkt'))])]
def can_siege(side):
    # distinct subject count, no separate persistent authority.
    return both(b.gt(v('Runde'),8),b.gt(v('Blau' if side==1 else 'Rot'),5),b.gt(v('Fach'),2))
def subject_count(side):
    # uses Fach as result, I/J scratch. No other state changes.
    return [b.set('Fach',0),b.set('I',1),b.repeat(4,[
        b.set('J',1),b.set('Punkt',0),b.repeat(32,[
            b.iff(both(b.eq(item('Besitz',v('J')),side),b.eq(item('FachID',v('J')),v('I'))),[b.set('Punkt',1)]),b.change('J',1)]),
        b.change('Fach',v('Punkt')),b.change('I',1)])]
# BFS: owned locations are traversable; frontier neutral/foreign locations are terminal.
def bfs():
    return [b.clear('Eltern'),b.repeat(N,[b.add('Eltern',0)]),b.clear('Warteschlange'),b.add('Warteschlange',v('Start')),b.replace('Eltern',v('Start'),v('Start')),b.set('Kopf',1),
        b.until(b.gt(v('Kopf'),b.llen('Warteschlange')),[
            b.set('Knoten',item('Warteschlange',v('Kopf'))),b.change('Kopf',1),
            *[z for k in range(1,6) for z in [b.set('Nachbar',item('N'+str(k),v('Knoten'))),b.iff(both(gt('Nachbar',0),b.eq(item('Eltern',v('Nachbar')),0)),[
                b.replace('Eltern',v('Nachbar'),v('Knoten')),
                b.iff(b.eq(item('Besitz',v('Nachbar')),v('Akteur')),[b.add('Warteschlange',v('Nachbar'))])])]]
        ])]
def page(x,y):
    return b.plus(2,b.plus(b.floor(b.div(v(x),16)),b.times(4,b.floor(b.div(v(y),12)))))
def refresh_page(x,y):
    return [b.set('Seite',page(x,y)),b.dynback(v('Seite'))]
def route(x,y):
    return [b.clear('Route'),b.set('Cursor',v('Ziel')),
        b.until(eq('Cursor',v('Start')),[b.insert('Route',1,v('Cursor')),b.set('Cursor',item('Eltern',v('Cursor')))]),
        b.set('Ansicht',1),*refresh_page(x,y),b.set('Index',1),
        b.until(b.gt(v('Index'),b.llen('Route')),[
            b.set('WegX',item('X',item('Route',v('Index')))),b.set('WegY',item('Y',item('Route',v('Index')))),
            b.until(both(eq(x,v('WegX')),eq(y,v('WegY'))),[
                b.iff(b.lt(v(x),v('WegX')),[b.change(x,1)],[b.iff(b.gt(v(x),v('WegX')),[b.change(x,-1)])]),
                b.iff(b.lt(v(y),v('WegY')),[b.change(y,1)],[b.iff(b.gt(v(y),v('WegY')),[b.change(y,-1)])]),
                b.iff(not_(eq('Seite',page(x,y))),refresh_page(x,y)),(b.iff(eq('FußSlot','Stiefel'),[b.wait(.025)],[b.wait(.045)]) if x=='BX' else b.wait(.045))]),b.change('Index',1)])]
def overview():
    return [b.set('Akteur',1),b.set('Start',v('BOrt')),*bfs(),b.set('Ansicht',0),b.set('Seite',1),b.back('Übersicht'),b.set('Auswahl',0),b.set('Phase','Karte')]
def reset_pos(x,y,loc):
    return [b.set(x,item('X',v(loc))),b.set(y,item('Y',v(loc)))]
# Math generation; neutral and guardian share a family, but guardian uses transfer.
def math_question(f):
    hard=lambda:gt('Wächter',0)
    if f==1:
        return [b.set('A',b.rand(2,9)),b.set('B',b.rand(1,9)),b.set('C',b.rand(1,9)),b.set('D',b.plus(b.times(v('A'),1000),b.plus(b.times(v('B'),100),b.times(v('C'),10)))),
            b.iff(hard(),[b.set('Lösung',v('D')),b.set('Text1',join(v('A'),' Tausender, ',v('B'),' Hunderter')),b.set('Text2',join(v('C'),' Zehner, 0 Einer. Welche Zahl?'))],[b.set('Lösung',v('B')),b.set('Text1',join('Die Zahl lautet ',v('D'),'.')),b.set('Text2','Welche Ziffer steht bei den Hundertern?')]),
            b.set('Erklärung',join('Tausender, Hunderter, Zehner: ',v('D'),'.'))]
    if f==2:
        return [b.set('A',b.rand(3,12)),b.set('B',b.rand(3,9)),b.set('C',b.rand(1,8)),b.set('D',b.times(v('A'),v('B'))),b.set('Text1',join(v('A'),' Gnome brauchen je ',v('B'),' Schrauben.')),
            b.iff(hard(),[b.set('Lösung',b.minus(v('D'),v('C'))),b.set('Text2',join(v('C'),' liegen bereit. Wie viele fehlen?'))],[b.set('Lösung',v('D')),b.set('Text2','Wie viele Schrauben insgesamt?')]),
            b.set('Erklärung',join('Erst multiplizieren: ',v('A'),' × ',v('B'),' = ',v('D'),'.'))]
    if f==3:
        return [b.set('A',b.rand(2,9)),b.set('B',b.rand(10,90)),b.set('D',b.times(v('A'),100)),
            b.iff(hard(),[b.set('Lösung',b.plus(v('D'),v('B'))),b.set('Text1',join('Ein Band ist ',v('A'),' m und ',v('B'),' cm lang.')),b.set('Text2','Wie viele Zentimeter sind das?')],[b.set('Lösung',v('D')),b.set('Text1',join(v('A'),' Meter = ? Zentimeter')),b.set('Text2','1 m = 100 cm.')]),b.set('Erklärung','Meter zuerst in Zentimeter umrechnen.')]
    if f==4:
        return [b.set('A',b.rand(3,12)),b.set('B',b.rand(2,8)),b.set('Text1',join('Ein Rechteck: ',v('A'),' cm lang, ',v('B'),' cm breit.')),
            b.iff(hard(),[b.set('Lösung',b.times(v('A'),v('B'))),b.set('Text2','Wie groß ist die Fläche in cm²?'),b.set('Erklärung','Fläche = Länge × Breite.')],[b.set('Lösung',b.times(2,b.plus(v('A'),v('B')))),b.set('Text2','Wie groß ist der Umfang in cm?'),b.set('Erklärung','Umfang = 2 × (Länge + Breite).')])]
    return [b.set('A',b.rand(8,24)),b.set('B',b.rand(2,7)),b.set('C',b.plus(v('A'),v('B'))),b.set('Text1',join('Mo: ',v('A'),' Drachen. Di: ',v('C'),' Drachen.')),
        b.iff(hard(),[b.set('Lösung',b.plus(v('A'),v('C'))),b.set('Text2','Wie viele Drachen an beiden Tagen zusammen?')],[b.set('Lösung',v('B')),b.set('Text2','Wie viele mehr am Dienstag?')]),b.set('Erklärung',join('Montag ',v('A'),', Dienstag ',v('C'),'.'))]
def math_variant(f):
    hard=lambda:gt('Wächter',0)
    if f==1:
        return [b.set('A',b.rand(2,8)),b.set('B',b.rand(1,9)),b.set('C',b.rand(1,9)),
            b.set('D',b.plus(b.times(v('A'),1000),b.plus(b.times(v('B'),100),b.times(v('C'),10)))),
            b.set('Text1',join('Die Zahl lautet ',v('D'),'.')),
            b.iff(hard(),[b.set('Lösung',b.plus(v('D'),300)),b.set('Text2','Welche Zahl ist um 300 größer?'),b.set('Erklärung','Addiere 3 Hunderter.')],[b.set('Lösung',b.times(b.round(b.div(v('D'),1000)),1000)),b.set('Text2','Runde auf Tausender.'),b.set('Erklärung','Ab 500 wird auf den nächsten Tausender aufgerundet.')])]
    if f==2:
        return [b.set('A',b.rand(3,10)),b.set('B',b.rand(3,9)),b.set('C',b.rand(2,5)),b.set('D',b.times(v('A'),v('B'))),
            b.set('Text1',join(v('D'),' Kekse für ',v('A'),' Gänse, gleich verteilt.')),
            b.iff(hard(),[b.set('Lösung',b.plus(v('B'),v('C'))),b.set('Text2',join('Jede erhält noch ',v('C'),'. Wie viele pro Gans?')),b.set('Erklärung','Erst teilen, dann die Zusatzkekse addieren.')],[b.set('Lösung',v('B')),b.set('Text2','Wie viele Kekse bekommt jede Gans?'),b.set('Erklärung','Teile die Anzahl der Kekse durch die Anzahl der Gänse.')])]
    if f==3:
        return [b.set('A',b.rand(2,8)),b.set('B',b.rand(2,9)),b.set('C',b.rand(1,5)),b.set('D',b.plus(b.times(v('A'),100),b.times(v('B'),10))),
            b.iff(hard(),[b.set('Text1',join('Du hast 10 Euro. Der Einkauf kostet ',v('D'),' Cent.')),b.set('Text2','Wie viel Wechselgeld in Cent?'),b.set('Lösung',b.minus(1000,v('D'))),b.set('Erklärung','10 Euro sind 1000 Cent. Ziehe den Preis ab.')],[b.set('Text1',join('Die Reise dauert ',v('A'),' Stunden.')),b.set('Text2','Wie viele Minuten sind das?'),b.set('Lösung',b.times(v('A'),60)),b.set('Erklärung','Eine Stunde hat 60 Minuten.')])]
    if f==4:
        return [b.set('A',b.rand(5,12)),b.set('B',b.rand(3,8)),b.set('C',2),
            b.iff(hard(),[b.set('Text1',join('Ein Rechteck: ',v('A'),' × ',v('B'),' Kästchen.')),b.set('Text2','4 Kästchen fehlen. Wie viele bleiben?'),b.set('Lösung',b.minus(b.times(v('A'),v('B')),4)),b.set('Erklärung','Multipliziere Länge und Breite, ziehe 4 ab.')],[b.set('Text1',join('Ein Quadrat hat die Seitenlänge ',v('A'),' cm.')),b.set('Text2','Wie groß ist der Umfang in cm?'),b.set('Lösung',b.times(4,v('A'))),b.set('Erklärung','Ein Quadrat hat vier gleich lange Seiten.')])]
    return [b.set('A',b.rand(7,18)),b.set('B',b.rand(5,15)),b.set('C',b.rand(2,9)),
        b.set('Text1',join('Mo: ',v('A'),' | Di: ',v('B'),' | Mi: ',v('C'),' Fische.')),
        b.iff(hard(),[b.set('Text2','Wie viele Fische an allen drei Tagen?'),b.set('Lösung',b.plus(v('A'),b.plus(v('B'),v('C')))),b.set('Erklärung','Addiere die drei Werte.')],[b.set('Text2','Wie viele Fische am Montag und Mittwoch?'),b.set('Lösung',b.plus(v('A'),v('C'))),b.set('Erklärung','Addiere den ersten und letzten Wert.')])]
HINTS=[
("Schau auf die Stellenwerte.","Zerlege etwa 3250 in 3000 + 200 + 50."),
("Überlege, ob du Gruppen bildest oder verteilst.","Drei Gruppen mit vier ergeben 12; 12 geteilt durch 3 ergibt 4."),
("Achte auf die gesuchte Einheit.","Ein Meter hat 100 cm, eine Stunde 60 Minuten."),
("Zeichne die Form oder zähle ihre Seiten.","Umfang zählt außen entlang, Fläche zählt innen."),
("Lies genau, welche Werte verglichen werden.","Bei einer Tabelle erst die passenden Zeilen auswählen."),
("Bestimme die Funktion der Wörter im Satz.","Nomen benennen, Verben beschreiben Tätigkeiten, Adjektive Eigenschaften."),
("Probiere Verlängern oder Ableiten.","Bei Hund hilft Hunde, bei Bäume hilft Baum."),
("Suche die entscheidende Textstelle.","Trenne das, was im Text steht, von einer Vermutung."),
("Denke an Bedürfnisse und Lebensräume.","Überlege, wer was zum Leben braucht und wer wen frisst."),
("Verfolge den Weg von Wasser oder Licht.","Wasser kann fest, flüssig oder gasförmig sein."),
("Stelle dir eine Karte mit Norden oben vor.","Osten ist rechts, Süden unten, Westen links."),
("Trenne Zeitfolge, Meinung und Beleg.","Eine Quelle zeigt einen bestimmten Blick auf die Vergangenheit."),
("Überlege, was bei einem Versuch gleich bleiben muss.","Nur die untersuchte Größe soll sich ändern."),
("Lies den ganzen englischen Satz, auch bekannte Wörter.","Achte auf Personen, Dinge und Tätigkeiten."),
("Zeichne die Richtung oder die Zeit auf.","Left und right sind Gegensätze; on und under beschreiben Orte."),
("Gehe die einzelnen Schritte im Kopf nach.","Bei x,y ändert rechts/links x, oben/unten y."),
]
def hint_fields():
    return [b.set('Hinweis','Zerlege die Aufgabe in kleine Schritte.'),b.set('Zusatz','Lies die Frage noch einmal und prüfe deinen Lösungsweg.'),
        *[b.iff(eq('Art',f),[b.set('Hinweis',h),b.set('Zusatz',ex)]) for f,(h,ex) in enumerate(HINTS,1)]]
def is_math():return both(gt('Art',0),lt('Art',6))
def is_language():return either(both(gt('Art',5),lt('Art',9)),eq('Art',14),eq('Art',15))
def is_route():return either(eq('Art',11),eq('Art',16))
def special_hint():
    return either(
        both(is_math(),either(eq('Klasse',1),eq('SkillMathe',1),eq('HandSlot','Stab'))),
        both(is_language(),either(eq('Klasse',2),eq('SkillSprache',1),eq('KopfSlot','Brille'),eq('KopfSlot','Hut'))),
        both(is_route(),either(eq('Klasse',3),eq('SkillRoute',1),eq('HandSlot','Kompass'))),
        both(gt('Art',8),lt('Art',14),eq('HandSlot','Laterne')))
def answer_entry(prompt,choice=False):
    # The answer is the last ask response; help never advances the turn.
    def enter():return b.ask(prompt)
    body=[b.iff(b.eq(b.ans(),'h'),[
        b.ask(join('Tipp: ',v('Hinweis'),' | Enter')),
        b.iff(special_hint(),[b.ask(join('Deine besondere Hilfe: ',v('Zusatz'),' | Enter'))]),enter()
    ],[enter()])]
    def ok():
        if choice:return either(b.eq(b.ans(),1),b.eq(b.ans(),2),b.eq(b.ans(),3))
        return not_(b.eq(b.ans(),'h'))
    return [enter(),b.until(ok(),body)]
def standard_question():
    # Siege switches among four subject families, same engine.
    return [b.iff(eq('Art',0),[b.set('FrageID',b.rand(1,4)),b.iff(eq('FrageID',1),[b.set('Art',2)],[b.iff(eq('FrageID',2),[b.set('Art',6)],[b.iff(eq('FrageID',3),[b.set('Art',9)],[b.set('Art',14)])])])]),
        b.set('AntwortOK',0),*hint_fields(),b.iff(lt('Art',6),[
            b.set('AufgabenKey',''),b.until(both(not_(eq('AufgabenKey','')),not_(b.contains('FragenBenutzt',v('AufgabenKey')))),[
                b.set('A',0),b.set('B',0),b.set('C',0),b.set('D',0),b.set('AltFrage',b.rand(1,2)),
                *[b.iff(eq('Art',f),[b.iff(eq('AltFrage',1),math_question(f),math_variant(f))]) for f in range(1,6)],
                b.set('AufgabenKey',join('M',v('Art'),'-',v('Text1'),'-',v('Text2')))
            ]),b.add('FragenBenutzt',v('AufgabenKey')),
            b.back('Rechnen'),b.showvar('Text1'),b.showvar('Text2'),*answer_entry('Deine Zahl (ohne Einheit; h = Tipp):'),
            b.showvar('Text1',False),b.showvar('Text2',False)
        ],[
            b.set('AufgabenKey',''),b.until(both(not_(eq('AufgabenKey','')),not_(b.contains('FragenBenutzt',v('AufgabenKey')))),[
                b.iff(gt('Wächter',0),[b.set('FrageID',b.rand(9,16))],[b.set('FrageID',b.rand(1,8))]),
                b.set('AufgabenKey',join('F',v('Art'),'-',v('FrageID')))
            ]),b.add('FragenBenutzt',v('AufgabenKey')),
            *[b.iff(eq('Art',f),[b.iff(eq('FrageID',i),[b.back(f'F{f}-{i}'),b.set('Lösung',ans),b.set('Erklärung',expl),b.set('AntwortArt',1 if isinstance(ans,int) else 2)]) for i,(_,opts,ans,expl) in enumerate(bank,1)]) for f,bank in BANK.items()],
            b.iff(eq('AntwortArt',1),answer_entry('Wähle 1, 2 oder 3. h = Tipp',True),answer_entry('Wort, Zahl oder Ziffernfolge. h = Tipp'))
        ]),
        b.iff(b.eq(b.ans(),v('Lösung')),[b.set('AntwortOK',1),b.change('LernRichtig',1),b.play('Fanfare')],[b.play('Versuch')]),
        b.change('LernVersuche',1),b.back('Feedback'),b.iff(eq('AntwortOK',1),[b.ask(join('Richtig! ',v('Erklärung'),' | Enter'))],[b.ask(join('Noch nicht. Lösung: ',v('Lösung'),'. ',v('Erklärung'),' | Enter'))])]
def parc_question():
    # Movement and collision logic share the exact same row-major grid as the artwork.
    def valid():
        return both(gt('NX',0),lt('NX',8),gt('NY',0),lt('NY',6),
            b.eq(b.plus(b.mathop('abs',b.minus(v('NX'),v('PX'))),b.mathop('abs',b.minus(v('NY'),v('PY')))),1),
            not_(b.eq(b.letter(b.plus(v('NX'),b.times(7,b.minus(v('NY'),1))),v('Raster')),'#')))
    def done():
        return either(both(eq('PX',7),eq('PY',5)),not_(lt('Schritte',v('Schrittlimit'))),eq('Abbruch',1))
    return [b.set('AufgabenKey',''),b.until(both(not_(eq('AufgabenKey','')),not_(b.contains('FragenBenutzt',v('AufgabenKey')))),[
        b.iff(gt('Wächter',0),[b.set('FrageID',b.rand(9,16))],[b.set('FrageID',b.rand(1,8))]),
        b.set('AufgabenKey',join('P',v('FrageID')))
    ]),b.add('FragenBenutzt',v('AufgabenKey')),
    *[b.iff(eq('FrageID',i),[b.back('Parcours '+str(i)),b.set('Raster',g),b.set('Schrittlimit',n)]) for i,(g,n) in enumerate(MAZES,1)],
    b.iff(eq('FußSlot','Stiefel'),[b.change('Schrittlimit',2)]),
    b.iff(eq('SkillRoute',1),[b.change('Schrittlimit',2)]),
    b.set('PX',1),b.set('PY',1),b.set('Schritte',0),b.set('Abbruch',0),b.set('AntwortOK',0),b.showvar('Schritte'),b.showvar('Schrittlimit'),
    b.ask('Lies die Karte. Enter = Start, danach Pfeile oder Felder anklicken.'),
    b.set('Phase','Parcours'),b.until(done(),[
        b.set('NX',v('PX')),b.set('NY',v('PY')),
        b.iff(b.key('left arrow'),[b.change('NX',-1)]),b.iff(b.key('right arrow'),[b.change('NX',1)]),
        b.iff(b.key('up arrow'),[b.change('NY',-1)]),b.iff(b.key('down arrow'),[b.change('NY',1)]),
        b.iff(b.bool('sensing_mousedown'),[
            b.set('NX',b.plus(1,b.floor(b.div(b.plus(b.rep('sensing_mousex'),168),48)))),
            b.set('NY',b.plus(1,b.floor(b.div(b.minus(94,b.rep('sensing_mousey')),40))))]),
        b.iff(b.key('space'),[b.set('Abbruch',1)]),
        b.iff(valid(),[b.set('PX',v('NX')),b.set('PY',v('NY')),b.change('Schritte',1),b.wait(.15)]),b.wait(.025)
    ]),b.iff(both(eq('PX',7),eq('PY',5)),[b.set('AntwortOK',1),b.change('LernRichtig',1),b.play('Fanfare')],[b.play('Versuch')]),
    b.change('LernVersuche',1),b.set('Phase','Aufgabe'),b.showvar('Schritte',False),b.showvar('Schrittlimit',False),b.back('Feedback'),
    b.iff(eq('AntwortOK',1),[b.ask('Paket zugestellt! Du hast den Weg geplant. Enter.')],[b.ask('Plane einen Umweg um die Mauern. Die Schrittgrenze ist kein Zeitlimit. Enter.')])]
def question():
    return [b.iff(both(eq('Art',16),b.eq(b.mod(v('EndeIndex'),2),1)),parc_question(),standard_question())]
GEAR=[(7,'Brille der Großbuchstaben','KopfSlot','Brille'),(2,'Zählstab der Zahldrachen','HandSlot','Stab'),
    (11,'Kompass der Eule','HandSlot','Kompass'),(16,'Stiefel der Gans','FußSlot','Stiefel'),
    (8,'Hut der Merkzettel','KopfSlot','Hut'),(13,'Laterne der Wissensspuren','HandSlot','Laterne')]
def reward():
    return [b.iff(both(lt('Besuch',33),b.eq(item('BeuteMarke',v('Besuch')),0)),[
        b.replace('BeuteMarke',v('Besuch'),1),
        *[b.iff(both(eq('Art',f),not_(b.contains('Beute',name))),[b.add('Beute',name),b.iff(eq(slot,'leer'),[b.set(slot,short)]),*note('Beute: '+name+'! Im Rucksack kannst du sie ausrüsten.')]) for f,name,slot,short in GEAR]
    ])]
def honig(n):
    return [b.change('Honig',-n),b.set('HonigGenutzt',1)]
def allowed_honey(n):
    return both(eq('HonigGenutzt',0),b.gt(v('Honig'),n-1))
def example():
    return [*honig(1),*hint_fields(),*note(join('Summse: ',v('Zusatz')))]
def hive_loop():
    return [b.set('Phase','Hain'),b.iff(eq('Entdeckt',0),[b.set('Entdeckt',1),*note('Professorin Summse: Wörter sind mein Nektar. Ich bin nur für dich da!')]),b.back('Hain'),b.showvar('AnzahlWörter'),b.set('Eingabe',''),
        b.until(eq('Eingabe','0'),[
            b.ask('Dein Wort (0 = zurück, ? = Wortfunde):'),b.set('Eingabe',b.ans()),
            b.iff(eq('Eingabe','?'),[b.showlist('Gefunden'),b.ask('Deine Wortfunde. Enter = weiter'),b.showlist('Gefunden',False)]),
            b.iff(both(not_(eq('Eingabe','0')),not_(eq('Eingabe','?'))),[
                b.set('Fehlerwort',0),b.set('I',1),
                b.repeat(b.length(v('Eingabe')),[b.iff(not_(b.has(LETTERS.lower(),b.letter(v('I'),v('Eingabe')))),[b.set('Fehlerwort',1)]),b.change('I',1)]),
                b.iff(both(b.gt(b.length(v('Eingabe')),2),b.lt(b.length(v('Eingabe')),33),b.has(v('Eingabe'),'e'),eq('Fehlerwort',0)),[
                    b.iff(b.contains('Gefunden',v('Eingabe')),[b.ask('Schon gefunden! Enter.')],[
                        b.iff(b.contains('Wortliste',v('Eingabe')),[b.add('Gefunden',v('Eingabe')),b.change('Honig',1),b.change('XP',1),b.change('AnzahlWörter',1),*levels(),b.play('Honig'),b.ask('Summse: köstlich! +1 Honig, +1 XP. Enter.')],[b.ask('Nicht in unserem Spielwortschatz. Das Wort kann trotzdem gültig sein. Enter.')])])
                ],[b.ask('Mindestens 3 Zeichen, E als Pflichtbuchstabe, nur die Blütenbuchstaben. Enter.')])
            ])
        ]),b.showvar('AnzahlWörter',False),*overview()]
def workshop():
    return [b.back('Werkstatt'),b.showlist('Beute',False),b.showvar('Skill',False),
        b.ask('Erste ganze Zahl zwischen 1 und 100:'),
        b.until(both(b.gt(b.ans(),0),b.lt(b.ans(),101),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Ganze Zahl 1–100:')]),b.set('WerkA',b.ans()),
        b.ask('Zweite ganze Zahl zwischen 1 und 100:'),
        b.until(both(b.gt(b.ans(),0),b.lt(b.ans(),101),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Ganze Zahl 1–100:')]),b.set('WerkB',b.ans()),
        *choose('Rechenart: 1 plus, 2 mal',[1,2]),b.set('WerkOp',b.ans()),
        b.iff(eq('WerkOp',1),[b.set('Lösung',b.plus(v('WerkA'),v('WerkB'))),b.set('Text1',join(v('WerkA'),' + ',v('WerkB')))],[b.set('Lösung',b.times(v('WerkA'),v('WerkB'))),b.set('Text1',join(v('WerkA'),' × ',v('WerkB')))]),
        b.ask(join('Deine Aufgabe: ',v('Text1'),' = ?')),
        b.iff(b.eq(b.ans(),v('Lösung')),[b.ask('Richtig! Erkläre jemandem deinen Rechenweg. Enter.')],[b.ask(join('Dein Beispiel ergibt ',v('Lösung'),'. Erkläre den Rechenweg. Enter.'))]),
        b.back('Rucksack'),b.showlist('Beute'),b.showvar('Skill')]
def learnbook():
    return [b.back('Lernbuch'),b.showlist('Beute',False),b.showvar('Skill',False),
        b.ask(join('Versuche: ',v('LernVersuche'),' | richtig: ',v('LernRichtig'),' | korrigiert: ',v('Korrekturen'),' | Wörter: ',v('AnzahlWörter'),'. Enter.')),
        b.back('Rucksack'),b.showlist('Beute'),b.showvar('Skill')]
def inventory():
    return [b.set('Phase','Inventar'),b.back('Rucksack'),b.set('HilfeWahl',-1),
        b.showlist('Beute'),b.showvar('Skill'),
        b.until(eq('HilfeWahl',0),[
            *choose(join('Kopf: ',v('KopfSlot'),' / Hand: ',v('HandSlot'),' / Füße: ',v('FußSlot'),' | 0–9'),range(10)),b.set('HilfeWahl',b.ans()),
            *[b.iff(eq('HilfeWahl',i),[
                b.iff(b.contains('Beute',name),[b.set(slot,short),b.ask('Ausgerüstet! Enter.')],[b.ask('Dieses Artefakt hast du noch nicht. Enter.')])
            ]) for i,(_,name,slot,short) in enumerate(GEAR,1)],
            b.iff(eq('HilfeWahl',7),[
                b.iff(gt('Skill',0),[
                    *choose('Skill: 1 Mathe, 2 Sprache, 3 Route, 0 zurück',[0,1,2,3]),b.set('J',b.ans()),
                    *[b.iff(eq('J',i),[b.iff(eq(n,0),[b.set(n,1),b.change('Skill',-1),b.ask('Fertigkeit gelernt! Enter.')],[b.ask('Schon gelernt. Punkt bleibt erhalten. Enter.')])]) for i,n in enumerate(['SkillMathe','SkillSprache','SkillRoute'],1)]
                ],[b.ask('Du erhältst einen Skillpunkt pro 100 XP. Enter.')])
            ]),b.iff(eq('HilfeWahl',8),workshop()),b.iff(eq('HilfeWahl',9),learnbook())
        ]),b.showlist('Beute',False),b.showvar('Skill',False),*overview()]
# Startup resets mutable lists, never source content. 
main=[b.visible(False)]
for n in V:main.append(b.set(n,'Start' if n=='Phase' else 0))
for n,values in initial.items():
    if n in ('Besitz','Schutz','Ertrag','BeuteMarke','Gefunden','Beute','FragenBenutzt','Eltern','Warteschlange','Route'):
        main.append(b.clear(n))
        if n=='Besitz':main += [b.repeat(32,[b.add(n,0)]),b.add(n,1),b.add(n,2)]
        elif n in ('Schutz','Ertrag','BeuteMarke'):main.append(b.repeat(34,[b.add(n,0)]))
main += [b.showvar('Text1',False),b.showvar('Text2',False),b.showvar('AnzahlWörter',False),b.showvar('Skill',False),b.showvar('Schritte',False),b.showvar('Schrittlimit',False),b.showvar('Profilcode',False),b.showlist('Gefunden',False),b.showlist('Beute',False),b.set('Runde',1),b.set('Stufe',1),b.set('KopfSlot','leer'),b.set('HandSlot','leer'),b.set('FußSlot','leer'),b.set('BOrt',33),b.set('ROrt',34),
    *reset_pos('BX','BY','BOrt'),*reset_pos('RX','RY','ROrt'),b.back('Start'),*choose('1 = Schulmission, 2 = Kampagne',[1,2]),b.set('Modus',b.ans()),b.iff(eq('Modus',1),[b.set('Limit',4)],[b.set('Limit',24)]),
    b.back('Name'),b.ask('Dein Fantasyname:'),b.set('Held',b.ans()),b.back('Gestalt'),*choose('Gestalt: 1 Eule, 2 Waschbär, 3 Gans',[1,2,3]),b.set('Gestalt',b.ans()),b.back('Klasse'),*choose('Klasse: 1 Zahlenritter, 2 Wortmagier, 3 Entdecker',[1,2,3]),b.set('Klasse',b.ans()),
    *note('Klicke eine neutrale Stätte an. Du reist über erlaubte Wege. Der Gegner spielt erst nach deiner Aufgabe.'),*overview()]
# One player map interaction loop. Special selection 35 Hain, 36 bag, 37 view.
turn=[b.set('Auswahl',0),b.waituntil(gt('Auswahl',0)),b.set('Phase','Menü'),
      b.iff(eq('Auswahl',35),hive_loop(),[b.iff(eq('Auswahl',36),inventory(),[
        b.iff(eq('Auswahl',37),[b.iff(eq('Ansicht',0),[b.set('Ansicht',1),*refresh_page('BX','BY')],[b.set('Ansicht',0),b.set('Seite',1),b.back('Übersicht')]),b.set('Phase','Karte')],[
            b.set('Besuch',v('Auswahl')),b.set('Besitzer',item('Besitz',v('Besuch'))),
            b.iff(eq('Besitzer',1),[
                b.iff(both(lt('Besuch',33),allowed_honey(3),b.eq(item('Schutz',v('Besuch')),1)),[
                    *choose(join('Wächter bei ',item('Namen',v('Besuch')),' verstärken? 1 = ja (3 Honig), 2 = nein'),[1,2]),
                    b.iff(b.eq(b.ans(),1),[*honig(3),b.replace('Schutz',v('Besuch'),2)])
                ],[*note('Diese Stätte gehört bereits dir. Eigene Orte dienen als Durchgang.')]),*overview()
            ],[
                b.set('Akteur',1),b.set('Start',v('BOrt')),b.set('Ziel',v('Besuch')),*subject_count(1),*bfs(),
                b.iff(both(b.gt(item('Eltern',v('Besuch')),0),either(lt('Besuch',33),can_siege(1))),[
                    b.set('Phase','Reise Blau'),*route('BX','BY'),
                    b.set('Phase','Briefing'),b.set('Wächter',item('Schutz',v('Besuch'))),b.iff(eq('Besitzer',2),[b.iff(eq('Wächter',0),[b.set('Wächter',1)])]),
                    b.set('Extra',0),b.set('HilfeWahl',0),b.set('Art',item('Typ',v('Besuch'))),b.back('Briefing'),
                    b.until(either(eq('HilfeWahl',1),eq('HilfeWahl',2)),[
                        *choose(join(item('Namen',v('Besuch')),' · ',('Wächter '),v('Wächter'),' | 1 Start, 2 zurück, 3/4 Honig'),[1,2,3,4]),b.set('HilfeWahl',b.ans()),
                        b.iff(eq('HilfeWahl',3),[b.iff(allowed_honey(1),example(),[*note('Honig fehlt oder wurde in dieser Runde schon genutzt.')]),b.back('Briefing')]),
                        b.iff(eq('HilfeWahl',4),[b.iff(allowed_honey(2),[*honig(2),b.set('Extra',1),*note('Eine zusätzliche Reparaturaufgabe ist freigeschaltet.')],[*note('Honig fehlt oder wurde in dieser Runde schon genutzt.')]),b.back('Briefing')])
                    ]),
                    b.iff(eq('HilfeWahl',2),[*reset_pos('BX','BY','BOrt'),*overview()],[
                        b.set('BOrt',v('Besuch')),b.set('Phase','Aufgabe'),b.set('Gewonnen',0),b.set('Treffer',0),b.set('Reparatur',0),b.clear('FragenBenutzt'),
                        b.set('Art',item('Typ',v('Besuch'))),b.set('Anzahl',b.plus(3,v('Wächter'))),b.iff(eq('Modus',1),[b.change('Anzahl',-1)]),
                        b.iff(eq('Besuch',34),[b.set('Anzahl',5),b.set('Wächter',1)]),b.set('Bedarf',b.minus(v('Anzahl'),1)),b.set('EndeIndex',1),
                        b.repeat(v('Anzahl'),[
                            b.iff(eq('Besuch',34),[b.set('Art',0)]),*question(),
                            b.iff(eq('AntwortOK',0),[b.iff(lt('Reparatur',b.plus(1,v('Extra'))),[
                                b.change('Reparatur',1),b.ask('Ein neuer Versuch zum gleichen Thema. Enter = bereit.'),*question(),b.iff(eq('AntwortOK',1),[b.change('Korrekturen',1)])])]),
                            b.iff(eq('AntwortOK',1),[b.change('Treffer',1),b.iff(both(lt('Besuch',33),b.lt(item('Ertrag',v('Besuch')),30)),[b.change('XP',10),b.replace('Ertrag',v('Besuch'),b.plus(item('Ertrag',v('Besuch')),10)),*levels()])]),b.change('EndeIndex',1)
                        ]),
                        b.set('Phase','Auflösung'),b.iff(b.gt(v('Treffer'),b.minus(v('Bedarf'),1)),[
                            b.replace('Besitz',v('Besuch'),1),b.replace('Schutz',v('Besuch'),1),b.set('Gewonnen',1),b.play('Fanfare'),*reward(),
                            b.iff(eq('Besuch',34),[b.set('Sieg',1)],[*note(join('Erobert: ',item('Namen',v('Besuch')),'. Dein Wächter übernimmt!'))])
                        ],[
                            b.iff(eq('Wächter',2),[b.replace('Schutz',v('Besuch'),1)]),*note(join('Noch nicht erobert: ',v('Treffer'),' von ',v('Anzahl'),'. Dein Lernfortschritt bleibt.'))
                        ]),*count_owners(),b.set('Phase','Gegenzug')
                    ])
                ],[*note('Dieser Ort ist derzeit nicht erreichbar. Nimm zuerst eine Stätte auf dem Weg ein.'),*overview()])
            ])
        ])
      ])])]
# Enemy decision: same BFS; legal frontier target. neutral preference with distance and random tie break.
enemy=[b.set('Akteur',2),b.set('Start',v('ROrt')),*subject_count(2),*bfs(),b.set('BestWert',-1000),b.set('BestZiel',0),b.set('I',1),
    b.repeat(34,[
        b.iff(both(b.gt(item('Eltern',v('I')),0),not_(b.eq(item('Besitz',v('I')),2)),either(lt('I',33),both(eq('I',33),can_siege(2)))),[
            b.set('Zielwert',b.rand(0,5)),b.iff(b.eq(item('Besitz',v('I')),0),[b.change('Zielwert',30)],[b.change('Zielwert',10)]),
            b.iff(eq('I',33),[b.change('Zielwert',50)]),
            b.change('Zielwert',b.times(-.2,b.plus(b.mathop('abs',b.minus(item('X',v('I')),v('RX'))),b.mathop('abs',b.minus(item('Y',v('I')),v('RY')))))),
            b.iff(b.eq(item('Schutz',v('I')),2),[b.change('Zielwert',-5)]),
            b.iff(b.gt(v('Zielwert'),v('BestWert')),[b.set('BestWert',v('Zielwert')),b.set('BestZiel',v('I'))])
        ]),b.change('I',1)]),
    b.iff(gt('BestZiel',0),[
        b.set('Ziel',v('BestZiel')),b.set('Phase','Reise Rot'),*route('RX','RY'),b.set('ROrt',v('Ziel')),b.set('Besitzer',item('Besitz',v('Ziel'))),b.set('Wächter',item('Schutz',v('Ziel'))),
        b.set('Phase','Gegnerprüfung'),b.set('Gewonnen',0),
        b.iff(eq('Besitzer',0),[b.set('Gewonnen',1)],[
            b.set('Anzahl',b.plus(3,v('Wächter'))),b.iff(eq('Modus',1),[b.change('Anzahl',-1)]),b.iff(eq('Ziel',33),[b.set('Anzahl',5)]),
            b.set('Treffer',0),b.set('Reparatur',0),
            b.repeat(v('Anzahl'),[b.iff(b.lt(b.rand(1,100),69),[b.change('Treffer',1)],[b.iff(eq('Reparatur',0),[b.set('Reparatur',1),b.iff(b.lt(b.rand(1,100),69),[b.change('Treffer',1)])])])]),
            b.iff(b.gt(v('Treffer'),b.minus(v('Anzahl'),2)),[b.set('Gewonnen',1)])
        ]),
        b.iff(eq('Gewonnen',1),[b.replace('Besitz',v('Ziel'),2),b.replace('Schutz',v('Ziel'),1),b.iff(eq('Ziel',33),[b.set('Sieg',2)]),
            *note(join('Brokkolbert erobert ',item('Namen',v('Ziel')),' und stellt einen Wächter auf.'))],
            [b.iff(eq('Wächter',2),[b.replace('Schutz',v('Ziel'),1)]),*note(join('Dein Wächter bei ',item('Namen',v('Ziel')),' hat Brokkolbert aufgehalten!'))])
    ],[*note('Brokkolbert findet keinen weiteren erreichbaren Ort.')]),
    *count_owners(),b.iff(both(eq('Sieg',0),either(eq('Blau',32),eq('Rot',32),not_(lt('Runde',v('Limit'))))),[
        b.iff(b.gt(v('Blau'),v('Rot')),[b.set('Sieg',1)],[b.iff(b.lt(v('Blau'),v('Rot')),[b.set('Sieg',2)],[b.set('Sieg',3)])])]),
    b.change('Runde',1),b.set('HonigGenutzt',0),*overview()]
main += [b.until(gt('Sieg',0),[
    *turn,b.iff(both(eq('Phase','Gegenzug'),eq('Sieg',0)),enemy)
]),b.set('Phase','Ende'),b.back('Ende'),b.showlist('Beute'),
b.ask(join('Ergebnis: ',v('Blau'),' blau / ',v('Rot'),' rot. ',v('LernRichtig'),' richtige Antworten; ',v('Korrekturen'),' Korrekturen. Enter.')),
b.iff(eq('Sieg',1),[b.ask('Du gewinnst die Wissenskrone! Mittwoch bleibt Mittwoch.')],[b.iff(eq('Sieg',2),[b.ask('Brokkolbert gewinnt diesmal. Du behältst dein Wissen und deine Erfahrung.')],[b.ask('Unentschieden! Die Krone bleibt im Museum.')])]),
# Compact, human-readable, versioned export. No private name, no hidden server.
b.set('Profilcode',join('HR1-',v('XP'),'-',v('Klasse'),'-',v('Gestalt'),'-',v('SkillMathe'),v('SkillSprache'),v('SkillRoute'),'-',v('Skill'),'-')),
*[b.iff(b.contains('Beute',name),[b.set('Profilcode',join(v('Profilcode'),'1'))],[b.set('Profilcode',join(v('Profilcode'),'0'))]) for _,name,_,_ in GEAR],
b.set('Profilcode',join(v('Profilcode'),'-',v('KopfSlot'),'-',v('HandSlot'),'-',v('FußSlot'),'-',v('Modus'))),
b.showvar('Profilcode'),b.ask('Dein Profilcode steht unten. Für spätere Karten notieren. Enter.')]
b.hat('event_whenflagclicked',main)
# Arrow keys pan the zoomed map without changing the hero's logical position.
for key,delta,cond in [
    ('left arrow',-1,lambda:b.gt(b.mod(b.minus(v('Seite'),2),4),0)),
    ('right arrow',1,lambda:b.lt(b.mod(b.minus(v('Seite'),2),4),3)),
    ('up arrow',-4,lambda:b.gt(v('Seite'),5)),
    ('down arrow',4,lambda:b.lt(v('Seite'),14))]:
    b.hat('event_whenkeypressed',[b.iff(both(eq('Phase','Karte'),eq('Ansicht',1),cond()),[b.change('Seite',delta),b.dynback(v('Seite'))])],400,900,{'KEY_OPTION':[key,None]})
# Map rendering and input sprites: no ownership writes. View is pure projection.
def is_map(bb):return bb.either(bb.eq(bb.var('Phase'),'Karte'),bb.either(bb.eq(bb.var('Phase'),'Reise Blau'),bb.eq(bb.var('Phase'),'Reise Rot')))
def draw_coord(bb,x,y):
    # overview scale 6; close view 24. World top-left = stage (-192,137).
    return [bb.iff(bb.eq(bb.var('Ansicht'),0),[
        bb.go(bb.plus(-192,bb.times(x(),6)),bb.minus(137,bb.times(y(),6)))
    ],[
        bb.go(bb.plus(-192,bb.times(bb.minus(x(),bb.times(16,bb.mod(bb.minus(bb.var('Seite'),2),4))),24)),
            bb.minus(137,bb.times(bb.minus(y(),bb.times(12,bb.floor(bb.div(bb.minus(bb.var('Seite'),2),4)))),24)))
    ])]
def in_page(bb,x,y):
    return bb.either(bb.eq(bb.var('Ansicht'),0),bb.eq(bb.var('Seite'),bb.plus(2,bb.plus(bb.floor(bb.div(x(),16)),bb.times(4,bb.floor(bb.div(y(),12)))))))
def sprite(name,bb,co,sounds=(),layer=1):
    return dict(isStage=False,name=name,variables={},lists={},broadcasts={},blocks=bb.d,comments=bb.comments,currentCostume=0,costumes=co if isinstance(co,list) else [co],sounds=list(sounds),volume=55,layerOrder=layer,visible=False,x=0,y=0,size=100,direction=90,draggable=False,rotationStyle="don't rotate")
targets=[]
for i,(x,y) in enumerate(coords,1):
    q=B();owner=lambda:q.item('Besitz',i);boost=lambda:q.item('Schutz',i)
    q.hat('event_whenflagclicked',[q.visible(False),q.forever([
        q.iff(q.both(is_map(q),in_page(q,lambda:x,lambda:y)),[
            *draw_coord(q,lambda:x,lambda:y),q.iff(q.eq(q.var('Ansicht'),0),[q.new('looks_setsizeto',{'SIZE':58})],[q.new('looks_setsizeto',{'SIZE':100})]),
            q.iff(q.eq(boost(),2),[q.dynco(q.join(owner(),'-1'))],[q.dynco(q.join(owner(),'-0'))]),
            q.iff(q.both(q.eq(q.var('Phase'),'Karte'),q.either(q.eq(q.var('HandSlot'),'Kompass'),q.eq(q.var('SkillRoute'),1))),[
                q.iff(q.gt(q.item('Eltern',i),0),[q.new('looks_seteffectto',{'VALUE':12},{'EFFECT':['BRIGHTNESS',None]})],[q.new('looks_seteffectto',{'VALUE':-25},{'EFFECT':['BRIGHTNESS',None]})])
            ],[q.new('looks_cleargraphiceffects')]),q.visible(True)
        ],[q.visible(False)]),q.wait(.05)
    ])])
    q.hat('event_whenthisspriteclicked',[q.iff(q.both(q.eq(q.var('Phase'),'Karte'),q.eq(q.var('Auswahl'),0)),[q.set('Auswahl',i)])],400,40)
    targets.append(sprite(names[i-1],q,[landmark(i,o,g) for o in range(3) for g in (False,True)],layer=i+1))
for side,x,y,co,name in [(1,'BX','BY',hero_cost,'Held'),(2,'RX','RY',[enemy_cost],'Baron Brokkolbert')]:
    q=B();xx=lambda:q.var(x);yy=lambda:q.var(y)
    q.hat('event_whenflagclicked',[q.visible(False),q.forever([
        q.iff(q.both(is_map(q),in_page(q,xx,yy)),[
            *draw_coord(q,xx,yy),q.iff(q.eq(q.var('Ansicht'),0),[q.new('looks_setsizeto',{'SIZE':38})],[q.new('looks_setsizeto',{'SIZE':58})]),
            *([q.dynco(q.join('',q.var('Gestalt')))] if side==1 else []),q.visible(True)
        ],[q.visible(False)]),q.wait(.035)])])
    targets.append(sprite(name,q,co,layer=40+side))
# Physical landmark for the exclusive word garden, close to the home castle.
q=B()
bee_body=circle(25,25,23,'#f5de93','#8c784c')+'<ellipse cx="17" cy="15" rx="9" ry="13" fill="#c6e1e9"/><ellipse cx="34" cy="15" rx="9" ry="13" fill="#c6e1e9"/><ellipse cx="25" cy="30" rx="17" ry="12" fill="#edb94e" stroke="#675740" stroke-width="2"/><path d="M17 20V40M29 19V41" stroke="#675740" stroke-width="5"/><circle cx="40" cy="27" r="2" fill="#263946"/>'
bee=asset('Summse',svg(50,50,bee_body),25,25)
q.hat('event_whenflagclicked',[q.visible(False),q.forever([
    q.iff(q.both(is_map(q),in_page(q,lambda:1,lambda:10)),[*draw_coord(q,lambda:1,lambda:10),
        q.iff(q.eq(q.var('Ansicht'),0),[q.new('looks_setsizeto',{'SIZE':55})],[q.new('looks_setsizeto',{'SIZE':80})]),q.visible(True)],[q.visible(False)]),q.wait(.05)])])
q.hat('event_whenthisspriteclicked',[q.iff(q.both(q.eq(q.var('Phase'),'Karte'),q.eq(q.var('Auswahl'),0)),[q.set('Auswahl',35)])],400,40)
targets.append(sprite('Buchstabenhain',q,bee,layer=43))
q=B()
q.hat('event_whenflagclicked',[q.visible(False),q.forever([q.iff(q.eq(q.var('Phase'),'Parcours'),[q.go(q.plus(-144,q.times(48,q.minus(q.var('PX'),1))),q.minus(74,q.times(40,q.minus(q.var('PY'),1)))),q.new('looks_setsizeto',{'SIZE':72}),q.visible(True)],[q.visible(False)]),q.wait(.025)])])
targets.append(sprite('Paketgans',q,hero_art('Postgans','#d0a252',3),layer=44))
for i,(label,col,y) in enumerate([('HAIN','#806c39',85),('BEUTE','#695d86',40),('KARTE','#4b7480',-5)],35):
    q=B()
    q.hat('event_whenflagclicked',[q.go(216,y),q.forever([q.visible(False),q.iff(q.eq(q.var('Phase'),'Karte'),[q.visible(True),q.wait(.05)],[q.wait(.05)])])])
    q.hat('event_whenthisspriteclicked',[q.iff(q.both(q.eq(q.var('Phase'),'Karte'),q.eq(q.var('Auswahl'),0)),[q.set('Auswahl',i)])],400,40)
    targets.append(sprite(label,q,control_art(label,label,col),layer=50+i))
stage=dict(isStage=True,name='Stage',variables={id:[n,0] for n,id in vars.items()},lists={lists[n]:[n,initial[n]] for n in L},broadcasts={},blocks={},comments={},currentCostume=0,costumes=backs,sounds=[],volume=80,layerOrder=0,tempo=60,videoTransparency=50,videoState='off',textToSpeechLanguage=None)
monitor=[]
for n,x,y,visible in [('Runde',5,4,True),('Blau',88,4,True),('Rot',161,4,True),('XP',236,4,True),('Stufe',305,4,True),('Honig',384,4,True),('Text1',25,180,False),('Text2',25,210,False),('AnzahlWörter',25,82,False),('Skill',320,105,False),('Schritte',8,26,False),('Schrittlimit',170,26,False),('Profilcode',8,302,False)]:
    monitor.append(dict(id=vars[n],mode='default',opcode='data_variable',params={'VARIABLE':n},spriteName=None,value=0,width=0,height=0,x=x,y=y,visible=visible,sliderMin=0,sliderMax=100,isDiscrete=True))
monitor.append(dict(id=lists['Gefunden'],mode='list',opcode='data_listcontents',params={'LIST':'Gefunden'},spriteName=None,value=[],width=150,height=190,x=12,y=88,visible=False))
monitor.append(dict(id=lists['Beute'],mode='list',opcode='data_listcontents',params={'LIST':'Beute'},spriteName=None,value=[],width=280,height=108,x=90,y=202,visible=False))
controller=sprite('Spielregie',b,asset('Regie',svg(1,1,''),0,0),SOUNDS,1)
project=dict(targets=[stage,controller]+targets,monitors=monitor,extensions=[],meta=dict(semver='3.0.0',vm='0.2.0',agent='Hirnreiche native Scratch generator'))
# Validate every reference and asset, including exact incoming parent edges.
for target in project['targets']:
    dd=target['blocks'];incoming={i:[] for i in dd}
    for i,bl in dd.items():
        if bl['next']:incoming[bl['next']].append(i)
        for val in bl['inputs'].values():
            if isinstance(val[1],str):incoming[val[1]].append(i)
        for fld in bl['fields'].values():
            if len(fld)>1 and fld[1] is not None:assert fld[1] in vars.values() or fld[1] in lists.values(),(i,fld)
    for i,bl in dd.items():assert incoming[i]==([] if bl['topLevel'] else [bl['parent']]),(target['name'],i,bl,incoming[i])
    for co in target['costumes']+target['sounds']:assert co['md5ext'] in assets
out=ROOT/'Hirnreiche.sb3'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    def put(name,data):
        info=zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,data)
    put('project.json',json.dumps(project,ensure_ascii=False,separators=(',',':')))
    for name,data in sorted(assets.items()):put(name,data)
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(f'{out}: {out.stat().st_size} bytes, {sum(len(t["blocks"]) for t in project["targets"])} blocks, {len(assets)} assets, {len(WORDS)} words')
print('SHA256',hashlib.sha256(out.read_bytes()).hexdigest())
