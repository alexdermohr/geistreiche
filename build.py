#!/usr/bin/env python3
"""Geistreiche — builds an editable, extension-free Scratch 3 adventure."""
import hashlib, html, io, json, math, random, struct, wave, zipfile
from pathlib import Path
from content import FAMILIES, BANK, WORDS, WORD_DISPLAY, LETTERS
from flowers import FLOWERS, ALL_WORDS, ALL_DISPLAY
import blockmagic as bm
import hotseat as hs
import guardians as gd
import opponent as op
import learning as le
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
def music_score():
    # Original 16-beat modal theme, softly synthesized; no third-party music.
    rate=22050;beat=.55;melody=[293.66,349.23,440,392,349.23,293.66,261.63,293.66,329.63,392,523.25,440,392,349.23,329.63,293.66]
    roots=[146.83,146.83,130.81,130.81,116.54,116.54,130.81,146.83]
    n=int(rate*beat*len(melody));buf=io.BytesIO()
    with wave.open(buf,'wb') as w:
        w.setparams((1,2,rate,n,'NONE','not compressed'));frames=bytearray()
        for i in range(n):
            t=i/rate;j=min(len(melody)-1,int(t/beat));u=t-j*beat;f=melody[j];root=roots[j//2]
            env=min(1,u/.035)*math.exp(-3.2*u)*min(1,(beat-u)/.035)
            pad=.16*(math.sin(2*math.pi*root*t)+.5*math.sin(2*math.pi*root*1.5*t))
            fade=min(1,t/.12,(n/rate-t)/.12)
            val=(env*(.55*math.sin(2*math.pi*f*t)+.12*math.sin(4*math.pi*f*t))+pad)*fade
            frames.extend(struct.pack('<h',int(9500*val)))
        w.writeframes(frames)
    data=buf.getvalue();h=hashlib.md5(data).hexdigest();assets[h+'.wav']=data
    return dict(name='Morgenfeder',assetId=h,md5ext=h+'.wav',dataFormat='wav',format='',rate=rate,sampleCount=n)
MUSIC=music_score()
V="""Phase Runde Blau Rot XP Stufe Honig Held Klasse Gestalt Modus Auswahl Ansicht Seite BX BY RX RY BOrt ROrt Start Ziel SeiteAkteur Akteur Knoten Nachbar Kante Index Kopf EndeIndex Cursor Punkt WegX WegY VonX VonY ReiseSchritt ReiseLänge PfadOK Sattel Zielwert BestWert BestZiel GrenzWert Besuch Besitzer Schutzgeist Bedarf Anzahl Treffer Fehler Reparatur Extra HonigGenutzt HilfeWahl AntwortOK Gewonnen Sieg Art Fach FrageID AltFrage AntwortArt AufgabenKey Zusatz A B C D Lösung Text1 Text2 Erklärung Hinweis Eingabe Fehlerwort I J AnzahlWörter LernRichtig LernVersuche Korrekturen Limit Skill SkillMathe SkillSprache SkillRoute Entdeckt KopfSlot HandSlot FußSlot BesitzVorschau Meldung Ortsinfo RückzugOrt ProfilGeladen ProfilWunsch ProfilGültig ProfilEingabe ProfilTeil ProfilIndex ProfilZeichen ProfilZahl ProfilSumme Musik AntwortText KlickAntwort FrageIndex Akzeptiert Kandidat BestAlter BestFrage AuswahlStart AufgabenBild BildIndex BildDaten PX PY NX NY Schritte Schrittlimit Raster Abbruch Profilcode WerkA WerkB WerkOp Weiter DialogText DialogWort DialogPuffer DialogNr DialogIndex Dialog1 Dialog2 Dialog3 Dialog4 Dialog5 FeedbackLösung Aufgabe ProfilSichtbar MenüArt MenüAktiv MenüWahl MenüErlaubt MenüNr MenüInfo MenüInfo2 Schnellstart HainAktion HainPuffer HainZeile1 HainZeile2 ProfilBlau ProfilRot ErgebnisBlau ErgebnisRot""".split()
V+=bm.VARS+hs.VARS+gd.VARS+op.VARS+le.VARS+['Blüte','Blütenzeichen','Blütenlimit','Pangramm']
vars={n:'v'+str(i) for i,n in enumerate(V)}
L="""X Y Namen Typ FachID Besitz Schutz Ertrag BeuteMarke N1 N2 N3 N4 N5 Eltern Distanz FachBesitz Warteschlange Route Wortliste WortAnzeige Gefunden Beute FragenBenutzt FrageLösung FrageErklärung FrageTyp FrageAlternativen FrageZuletzt BildA BildB BildC Profilteile Gestalten Klassen""".split()
L+=bm.LISTS+hs.LISTS+gd.LISTS+gd.SCRATCH_LISTS+op.LISTS+le.LISTS+['Blüten']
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
    def procedure(self,name,items,x=40,y=40,warp=False):
        definition=self.new('procedures_definition')
        prototype=self.new('procedures_prototype',shadow=True)
        self.d[prototype]['parent']=definition
        self.d[prototype]['mutation']={'tagName':'mutation','children':[],'proccode':name,'argumentids':'[]','argumentnames':'[]','argumentdefaults':'[]','warp':str(warp).lower()}
        self.d[definition]['inputs']={'custom_block':[1,prototype]}
        self.d[definition].update(topLevel=True,x=x,y=y)
        first=self.seq(*items)
        if first:self.d[definition]['next']=first;self.d[first]['parent']=definition
        return definition
    def call(self,name,warp=False):
        k=self.new('procedures_call')
        self.d[k]['mutation']={'tagName':'mutation','children':[],'proccode':name,'argumentids':'[]','warp':str(warp).lower()}
        return k
    def mark(self,bid,text):
        cid='comment'+bid;self.comments[cid]=dict(blockId=bid,x=400,y=100,width=270,height=110,minimized=True,text=text);self.d[bid]['comment']=cid;return bid

# Map topology: 32 sites on a 64×48 world. River crossing only at rows 1 and 3.
# IDs 33 and 34 are castles. IDs 1..16 and 17..32 contain one of every family,
# placed in an alternating mirrored distribution. No duplicate game state.
N=34
coords=[
 (4,5),(12,6),(21,4),(28,7),(36,7),(44,4),(53,6),(60,5),
 (5,18),(14,20),(22,16),(28,20),(36,19),(43,16),(50,20),(59,18),
 (4,30),(12,28),(20,32),(28,29),(36,29),(44,32),(52,28),(60,30),
 (5,43),(13,41),(21,44),(28,42),(36,42),(43,44),(51,41),(59,43),
 (10,12),(54,12)]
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
        # Keep two crossing bridges; vary the interior links without disconnecting any site.
        if c<7 and (c!=3 or r in (0,2)) and (r,c) not in ((1,1),(1,5),(3,2),(3,4)):edge(i,i+1)
        if r<3 and (r,c) not in ((0,0),(0,7),(1,3),(1,4),(2,1),(2,6)):edge(i,i+8)
# Two equal opening choices: arithmetic and language on both banks.
edge(33,2);edge(33,10);edge(34,7);edge(34,15)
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
    # Water, woodland and rocky outcrops are drawn from world coordinates, not viewport randomness.
    def poly(points,fill,stroke='none',sw=1):
        ps=' '.join(f'{px(x):.2f},{py(y):.2f}' for x,y in points)
        return f'<polygon points="{ps}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    for points,col in [
        ([(0,0),(19,0),(24,10),(17,15),(9,14),(0,10)],'#87a86c'),
        ([(0,22),(8,20),(16,25),(13,36),(5,40),(0,34)],'#9cad73'),
        ([(38,0),(64,0),(64,13),(51,11),(45,6)],'#b0a58d'),
        ([(40,24),(49,22),(64,25),(64,39),(54,37),(43,34)],'#89b0a0'),
        ([(9,38),(19,36),(28,44),(28,48),(9,48)],'#c6c58e')]:
        body+=poly(points,col)
    for x,y,rx,ry in [(7,24,2.4,2.2),(48,24,2.4,1.9),(60,36,2.2,2.1),(18,10,1.7,1.1)]:
        body+=f'<ellipse cx="{px(x)}" cy="{py(y)}" rx="{rx*scale}" ry="{ry*scale}" fill="#769eaa" stroke="#71937e" stroke-width="{scale*.25}"/><ellipse cx="{px(x-.3)}" cy="{py(y-.35)}" rx="{rx*.62*scale}" ry="{ry*.48*scale}" fill="#a2c6c5" opacity=".8"/>'
    rng=random.Random(137)
    for _ in range(520):
        x=rng.uniform(0,64);y=rng.uniform(0,48)
        if not (x0-1<=x<=x0+vw+1 and y0-1<=y<=y0+vh+1):continue
        if any(abs(x-xx)<1.6 and abs(y-yy)<1.6 for xx,yy in coords):continue
        if x<32 and y<24:
            s=scale*.43
            body+=f'<ellipse cx="{px(x)+s*.28}" cy="{py(y)+s}" rx="{s*.9}" ry="{s*.3}" fill="#496d48" opacity=".28"/><path d="M{px(x)} {py(y)+s*.6}v{s*.55}" stroke="#735d44" stroke-width="{max(.7,s*.25)}"/><path d="M{px(x)} {py(y)-s*1.35}l{-s*.7} {s*1.5}h{s*.34}l{-s*.44} {s*.9}h{s*1.6}l{-s*.44} {-s*.9}h{s*.34}z" fill="#597d55" stroke="#48724d" stroke-width=".6"/>'
        elif x>32 and y<24:
            s=scale*.45
            body+=f'<path d="M{px(x)-s} {py(y)+s}l{s} {-2*s}l{s} {2*s}z" fill="#978b73" stroke="#817760" stroke-width=".6"/><path d="M{px(x)} {py(y)-s}l{-s*.26} {s*.52}l{s*.24} {-s*.12}l{s*.2} {s*.13}z" fill="#e1dcc5"/><path d="M{px(x)} {py(y)-s}l{s} {2*s}h{-s*.58}z" fill="#746f61" opacity=".35"/>'
        else:
            body+=f'<ellipse cx="{px(x)}" cy="{py(y)}" rx="{scale*.25}" ry="{scale*.13}" fill="#6d966f" opacity=".42"/>'
    river=f'M{px(32)} {py(-1)} Q{px(29.8)} {py(3)} {px(32)} {py(7)} T{px(32)} {py(18)} T{px(32)} {py(29)} T{px(32)} {py(40)} T{px(32)} {py(49)}'
    body+=f'<path d="{river}" stroke="#759986" stroke-width="{scale*3.1}" fill="none"/><path d="{river}" stroke="#6b9eb6" stroke-width="{scale*2.35}" fill="none"/><path d="{river}" stroke="#a1c8cc" stroke-width="{scale*.65}" fill="none" opacity=".9"/>'
    for i,ns in enumerate(adj,1):
        for j in ns:
            if j<i:continue
            a,b=coords[i-1],coords[j-1]
            body+=f'<path d="M{px(a[0])} {py(a[1])}L{px(b[0])} {py(b[1])}" stroke="#987d56" stroke-width="{scale*.8}" fill="none" stroke-linecap="round"/>'
            body+=f'<path d="M{px(a[0])} {py(a[1])}L{px(b[0])} {py(b[1])}" stroke="#f1dfb2" stroke-width="{scale*.55}" fill="none" stroke-linecap="round"/>'
            if min(a[0],b[0])==28 and max(a[0],b[0])==36:
                body+=rect(px(30.7),py(a[1]-.48),2.6*scale,.96*scale,'#b38b58',1,'#796344')
    # landmarks, labels only on close view; flags are separate interactive sprites.
    for i,(x,y) in enumerate(coords,1):
        if not (x0<=x<x0+vw and y0<=y<y0+vh):continue
        body+=circle(px(x),py(y),scale*.67,'#e7d7a4','#8d805e')
        if page is not None:
            label=names[i-1];lw=min(158,max(66,len(label)*6.2));lx=max(50+lw/2,min(430-lw/2,px(x)));ly=min(314,py(y)+scale*.9)
            body+=rect(lx-lw/2,ly,lw,15,'#2e4650',4)
            body+=txt(lx,ly+11,label,10,'#fff0cf',600,'middle')
    if page is None:
        for x,y,label in [(9,2,'WÖRTERWALD'),(49,2,'RECHENGEBIRGE'),(12,46,'ERFINDERTAL'),(48,46,'NEBELMOOR')]:
            body+=txt(px(x),py(y),label,8.5,'#405c47',700,'middle')
    body+='</g>'
    body+=rect(3,332,474,26,'#263f4c',5)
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
def title_screen():
    body=rect(0,0,480,360,'#213847')+'<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#334d68"/><stop offset="1" stop-color="#b7c8a0"/></linearGradient></defs>'+rect(8,8,464,336,'url(#sky)',12,'#c4a66f')
    body+='<path d="M8 178L75 100L116 152L166 93L234 167L298 109L353 149L417 95L472 156V263H8Z" fill="#728e89"/><path d="M8 213Q84 172 166 221T330 208T472 201V285H8Z" fill="#86a27b"/>'
    for x,y,col in [(90,205,'#648dca'),(390,205,'#c46c58')]:
        body+=f'<g transform="translate({x} {y})"><ellipse cy="28" rx="57" ry="12" fill="#3c5956" opacity=".3"/><path d="M-46-17V-40L-36-54L-26-40V-11H26V-40L36-54L46-40V26H-46Z" fill="#c6bd9f" stroke="#51696a" stroke-width="2"/><path d="M-48-39L-36-58L-24-39M24-39L36-58L48-39" fill="{col}" stroke="#51696a" stroke-width="2"/><path d="M-10 26V9Q0-2 10 9V26Z" fill="#53686b"/><path d="M0-12V-44L23-36L0-28" fill="{col}" stroke="#51696a" stroke-width="2"/></g>'
    body+='<g transform="translate(240 164)"><circle r="49" fill="#f3d37d" opacity=".23"/><circle r="38" fill="#f3d37d" opacity=".20"/><path d="M-38-25L-22-9L0-34L22-9L38-25L29 21H-29Z" fill="#f4ce72" stroke="#9e7a43" stroke-width="3"/><rect x="-28" y="13" width="56" height="10" rx="3" fill="#e1ae55" stroke="#9e7a43"/><circle cy="3" r="8" fill="#b68eae" stroke="#936e8b"/></g>'
    body+=rect(20,21,440,88,'#243b4a',10,'#c4a66f')+txt(240,62,'GEISTREICHE',35,'#f3d38e',700,'middle')+txt(240,86,'BEKÄMPFT DIE ENTGEISTERUNG',16,'#fff2d6',700,'middle')
    body+=rect(20,204,440,28,'#243b4a',7,'#c4a66f')+txt(240,223,'Rette den Mittwoch mit Wissen!',16,'#f1d08a',700,'middle')
    return asset('Start',svg(480,360,body))
backs += [
title_screen(),
panel('Profil','Profil laden',['HR1- oder HR2-Code eingeben.','Deine Erfahrung und Ausrüstung bleiben.','0 = neue Kampagne.']),
panel('Name','Wie möchtest du heißen?',['Du kannst den Namen auch unverändert lassen.']),
panel('Rechnen','Rechenaufgabe',[]),
panel('Tipp','Tipp',[]),
panel('Hinweis','Hinweis',[]),
]
# Small visual punchlines tied to the learning domain, never to the child's worth.
def feedback_scene(f,ok):
    body=rect(0,0,480,360,'#213847')+rect(12,46,456,259,'#304d58',13,'#b99e64')
    body+=txt(25,77,'Richtig!' if ok else 'Noch nicht',25,'#c7e3a8' if ok else '#efce98',700)
    body+='<g transform="translate(270 -12) scale(.44)">'
    # Large character, rounded shapes, expressive eyes. Objects illustrate the subject.
    body+='<ellipse cx="240" cy="271" rx="84" ry="13" fill="#213847" opacity=".5"/>'
    if f==1:
        body+='<path d="M183 231L165 266H315L297 231Z" fill="#827db0" stroke="#525878" stroke-width="2"/><circle cx="240" cy="200" r="44" fill="#e1be87" stroke="#927751" stroke-width="2"/><path d="M197 186L218 145L240 164L263 145L283 186Z" fill="#d2a55e" stroke="#947749" stroke-width="2"/><path d="M206 224Q240 251 274 224Q268 262 240 266Q213 261 206 224Z" fill="#e9e1c9" stroke="#b3a487"/>'
        for i,(x,y) in enumerate([(131,174),(337,173),(122,242),(355,240)]):
            body+=f'<g transform="translate({x} {y}) rotate({(-18+i*13) if ok else (27-i*23)})">'+rect(-17,-18,34,36,'#d7c6a0',5,'#8b7f62')+txt(0,7,'2468'[i] if ok else '8?26'[i],21,'#4e5860',700,'middle')+'</g>'
    elif f==2:
        body+='<path d="M188 184L189 147L217 163Q240 150 263 163L291 147L292 184Q308 250 240 267Q172 250 188 184Z" fill="#bba184" stroke="#796851" stroke-width="2"/><circle cx="219" cy="198" r="25" fill="#f3e5bb"/><circle cx="261" cy="198" r="25" fill="#f3e5bb"/><path d="M232 221L248 221L240 235Z" fill="#cf964f"/>'
        for i,(x,y) in enumerate([(132,160),(341,163),(125,239),(355,239)]):
            body+=f'<g transform="translate({x} {y}) rotate({0 if ok else (i-1)*23})">'+rect(-17,-18,34,36,'#dfc99a',5,'#9b8150')+txt(0,7,'WORT'[i] if ok else 'W?RT'[i],21,'#5f537a',700,'middle')+'</g>'
    elif f==3:
        body+='<ellipse cx="240" cy="228" rx="68" ry="44" fill="#92b477" stroke="#567b58" stroke-width="3"/><circle cx="208" cy="190" r="25" fill="#a5c483" stroke="#567b58" stroke-width="2"/><circle cx="272" cy="190" r="25" fill="#a5c483" stroke="#567b58" stroke-width="2"/>'
        if ok:
            body+=circle(340,173,29,'#f2cd72','#bc9953')
            for i in range(8):
                t=i*math.pi/4;body+=f'<path d="M{340+34*math.cos(t)} {173+34*math.sin(t)}L{340+43*math.cos(t)} {173+43*math.sin(t)}" stroke="#e9bb60" stroke-width="4" stroke-linecap="round"/>'
        else:
            body+='<path d="M310 171Q302 147 326 146Q339 122 355 145Q380 140 382 164Q392 180 370 184H318Z" fill="#c1d9d9" stroke="#789da3" stroke-width="2"/><path d="M320 190l-8 17m25-15l-8 17m26-15l-8 17" stroke="#91c6db" stroke-width="3" stroke-linecap="round"/>'
    else:
        body+='<ellipse cx="240" cy="237" rx="58" ry="35" fill="#eacb77" stroke="#a3894d" stroke-width="2"/><circle cx="240" cy="191" r="43" fill="#f3d992" stroke="#a3894d" stroke-width="2"/><path d="M218 220Q240 208 262 220Q240 244 218 220Z" fill="#d89955" stroke="#a7734b" stroke-width="2"/><path d="M205 167L212 138L269 138L275 167Z" fill="#c48b68" stroke="#8c654d" stroke-width="2"/><ellipse cx="240" cy="169" rx="49" ry="9" fill="#d2a77e" stroke="#8c654d"/>'
        body+=rect(315,152,91,36,'#e7d8af',9,'#a4916d')+txt(360,175,'QUACK!' if ok else 'OOPS!',17,'#485c63',700,'middle')
    for x in (220,260):
        body+=circle(x,196,11,'#fff5dc','#8d9476')+circle(x+(2 if ok else -3),197,5,'#30434a')
    if f in (1,3):
        body+=f'<path d="M218 220Q240 {239 if ok else 212} 262 220" stroke="#52605a" stroke-width="3" fill="none" stroke-linecap="round"/>'
    return body+'</g>'
def feedback_scene_asset(f,ok):
    return asset(f'Reaktion {f}-{int(ok)}',svg(480,360,feedback_scene(f,ok)))
for f in range(1,5):
    for ok in (False,True):backs.append(feedback_scene_asset(f,ok))
def ending_scene(result):
    headline={1:'DIE WISSENSKRONE GEHÖRT DIR!',2:'BROKKOLBERT GEWINNT DIESE RUNDE',3:'DIE KRONE BLEIBT IM MUSEUM'}[result]
    col={1:'#87a879',2:'#c09475',3:'#a9a2c6'}[result]
    body=rect(0,0,480,360,'#213847')+rect(12,46,456,259,'#304d58',13,'#b99e64')
    body+=txt(240,82,headline,18,'#f4d18c',700,'middle')
    body+='<g transform="translate(302 33) scale(.34)">'
    for i in range(16):
        t=i*math.pi/8;body+=f'<path d="M240 180L{240+105*math.cos(t)} {180+105*math.sin(t)}" stroke="{col}" stroke-width="5" opacity=".3"/>'
    body+=circle(240,180,73,'#47636a','#d7bb79')+'<path d="M177 157L203 175L240 127L277 175L303 157L285 224H195Z" fill="#e9c36f" stroke="#967746" stroke-width="4"/><rect x="194" y="214" width="92" height="13" rx="4" fill="#c49a51" stroke="#967746"/><circle cx="240" cy="198" r="11" fill="#ae90ba" stroke="#785c84" stroke-width="2"/>'
    body+='</g>'
    body+=txt(26,121,'Dein Lernfortschritt',16,'#e5c27a',700)
    return asset('Finale '+str(result),svg(480,360,body))
for result in (1,2,3):backs.append(ending_scene(result))
def wrap(s,width=48):
    import textwrap
    return textwrap.wrap(s,width=width,break_long_words=False,break_on_hyphens=False)
# Rotate answer positions deterministically at build time; keep answer keys in the same data source.
TASKS=[]
ALTERNATIVES=[]
# Explicit acceptable variants; do not apply fuzzy matching to mathematical or spelling answers.
ALIASES={'Birne':['eine Birne','die Birne'],'Eule':['die Eule'],'Sonne':['die Sonne'],'Batterie':['eine Batterie','die Batterie'],
         'Magnet':['ein Magnet','einen Magneten','der Magnet'],'Eis':['das Eis'],'Blüten':['die Blüten'],'Westen':['West'],'Osten':['Ost'],
         'rot':['Rot'],'Hund':['der Hund'],'Kinder':['die Kinder']}
for f,bank in sorted(BANK.items()):
    for qi,(q,opts,ans,expl) in enumerate(bank,1):
        if isinstance(ans,int):
            opts=list(opts);shift=(qi+f-2)%len(opts);opts=opts[shift:]+opts[:shift]
            ans=1+(ans-1-shift)%len(opts)
        alternatives=[]
        if isinstance(ans,str):
            if opts and len(ans)==2 and ans.isdigit() and 'aufsteigend' in q:
                q=q.replace('Ziffern aufsteigend','beide Ziffern eingeben');alternatives.append(ans[::-1])
            elif not opts:
                if ans in ALIASES and f!=7:alternatives.extend(ALIASES[ans])
                if ',' in ans and all(x.isdigit() for x in ans.split(',')):
                    alternatives.extend([ans.replace(',',', '),'('+ans+')','('+ans.replace(',',', ')+')'])
        ALTERNATIVES.append('|'.join([str(ans),*alternatives]))
        TASKS.append((q,opts,ans,expl))
        if isinstance(ans,int):kind=1
        else:kind=2
        body=rect(0,0,480,360,'#203744')+rect(12,48,456,268,'#304d58',12,'#b99e64')
        body+=txt(25,74,FAMILIES[f-1][0].upper()+' · '+('SCHUTZGEIST' if qi>8 else 'PRÜFUNG'),13,'#f0cb80',700)
        for k,line in enumerate(wrap(q,46)):body+=txt(25,102+20*k,line,17,'#fff2d6',600)
        for i,opt in enumerate(opts,1):
            h=34 if len(opts)==4 else 40
            y=165+(i-1)*(h+4)
            body+=rect(23,y,434,h,'#3b5b67',7)+rect(29,y+5,27,24,'#e8c67d',5)+txt(42,y+22,i,16,'#253c45',700,'middle')
            for k,line in enumerate(wrap(opt,45)):body+=txt(65,y+15+14*k,line,13,'#fff2d6',600)
        if kind==1:body+=txt(25,332,'Wähle eine Antwort.',12,'#f3d48f',600)
        backs.append(asset(f'F{f}-{qi}',svg(480,360,body)))
        # Render the actual answer, not its numeric multiple-choice index.
        correct=opts[ans-1] if isinstance(ans,int) else ans
        domain=2 if f in (6,7,8) else 4 if f in (14,15) else 3 if 9<=f<=13 else 1
        for ok in (False,True):
            fb=feedback_scene(domain,ok)
            answer_lines=wrap(str(correct),38)
            expl_lines=wrap(expl,43)
            assert len(answer_lines)<=3 and len(expl_lines)<=5, (f,qi,correct,expl)
            y=116
            if not ok:
                fb+=txt(26,y,'Lösung:',13,'#e5c27a',700);y+=22
                for line in answer_lines:
                    fb+=txt(26,y,line,18,'#fff2d6',700);y+=21
                y+=6
            else:
                y=145
            for line in expl_lines:
                fb+=txt(26,y,line,17,'#fff2d6',500);y+=21
            assert y<=300,(f,qi,y)
            backs.append(asset(f'FB F{f}-{qi}-{int(ok)}',svg(480,360,fb)))
# Visual questions: values, graphics, and computed solutions share the same data.
VISUALS={
 3:[(a,k,0) for a,k in [(3,2),(4,1),(5,2),(6,2),(7,3),(8,2),(9,3),(10,4),(11,3),(12,4),(5,1),(7,2)]],
 4:[(a,c,0) for a,c in [(4,3),(5,3),(5,4),(6,3),(6,4),(7,3),(7,4),(8,3),(8,4),(4,4),(5,5),(6,5)]],
 5:[(2+i%5,3+(i*3)%8,2+(i*5)%7) for i in range(12)]
}
def visual_scene(f,i,a,c,d,hard):
    body=rect(0,0,480,360,'#213847')+rect(12,44,456,274,'#304d58',13,'#b99e64')
    title={3:'Die Waage des Gewichtsgnoms',4:'Das Spiegelschloss: Kästchenmosaik',5:'Die Drachenzählerei'}[f]
    body+=txt(25,70,title,18,'#f1d08a',700)
    if f==3:
        # Balanced scale: two equal stones plus a known mass.
        body+='<path d="M240 110L215 218H265Z" fill="#b99b6d" stroke="#76674d" stroke-width="2"/><path d="M103 112H377" stroke="#e0bf79" stroke-width="6" stroke-linecap="round"/><circle cx="240" cy="112" r="6" fill="#e6c981"/><path d="M103 112L63 191H143ZM377 112L337 191H417Z" fill="none" stroke="#cdbd97" stroke-width="2"/><path d="M55 191Q103 214 151 191M329 191Q377 214 425 191" fill="#a88e61" stroke="#d7bf8c" stroke-width="2"/>'
        for x in (72,101):            body+=rect(x-9,151,23,39,'#9b93c4',5,'#625f8d')+txt(x+2,175,'?' if hard else str(a),14,'#fff2d6',700,'middle')
        body+=rect(125,165,22,25,'#b99a69',3,'#816c4c')+txt(136,181,str(c),12,'#fff2d6',700,'middle')
        body+=rect(352,147,50,43,'#a58c64',4,'#7c674d')+txt(377,173,str(2*a+c) if hard else '?',18,'#fff2d6',700,'middle')
        body+=txt(25,251,'Alle Angaben in Kilogramm. Zwei Steine wiegen gleich viel.',14)
        body+=txt(25,276,'Wie viel wiegt ein lila Stein?' if hard else 'Wie viel wiegt alles auf der linken Seite?',17,'#f1d08a',700)
    elif f==4:
        size=26; x0=240-a*size/2;y0=92
        for row in range(c):
            for col in range(a):
                missing=hard and row<2 and col>=a-2
                body+=rect(x0+col*size+1,y0+row*size+1,size-2,size-2,'#304d58' if missing else '#82b9c9',3,'#6d9ba4' if missing else '#b3d3cc')
                if missing:body+=f'<path d="M{x0+col*size+6} {y0+row*size+6}l{size-12} {size-12}m{-size+12} 0l{size-12} {-size+12}" stroke="#78939b" stroke-width="1.5"/>'
        body+=txt(25,248,f'Das Rechteck hat {a} Spalten und {c} Reihen.',15)
        body+=txt(25,275,'Vier Kästchen fehlen. Wie viele sind noch blau?' if hard else 'Wie viele blaue Kästchen hat das Rechteck?',16,'#f1d08a',700)
    else:
        body+=txt(25,93,'Gezählte Drachen am Bahnhof',13)
        mx=max(a,c,d);base=218;unit=108/mx
        for value,x,label,col in [(a,125,'Mo','#83b5c3'),(c,240,'Di','#dcb371'),(d,355,'Mi','#a1b77a')]:
            h=value*unit;body+=rect(x-27,base-h,54,h,col,4,'#d7cba2')+txt(x,base-h-5,value,16,'#fff2d6',700,'middle')+txt(x,base+18,label,13,'#fff2d6',600,'middle')
        body+='<path d="M66 218H414" stroke="#d8caa1" stroke-width="1.5"/>'
        body+=txt(25,270,'Wie viele Drachen an allen drei Tagen?' if hard else 'Wie viele Drachen am Montag und Mittwoch?',16,'#f1d08a',700)
    return asset(f'V{f}-{i}-{int(hard)}',svg(480,360,body))
for f,rows in VISUALS.items():
    for i,(a,c,d) in enumerate(rows,1):
        for hard in (False,True):backs.append(visual_scene(f,i,a,c,d,hard))
# Word flower and its input surfaces share one geometry/letter source.
HIVE_POS=[(322,160),(322,105),(370,132),(370,188),(322,215),(274,188),(274,132)]
HIVE_CONTROLS=[(8,'Letzter weg',67,324,113,42,False),(9,'Leeren',184,324,104,42,False),(10,'Prüfen',301,324,112,42,True),(11,'Zur Karte',418,324,110,42,False),(12,'Nächste Blüte',82,277,145,38,False)]
def hive_cell(i,l,x,y):
    pts=' '.join(f'{x+27*math.cos(math.radians(30+j*60)):.1f},{y+27*math.sin(math.radians(30+j*60)):.1f}' for j in range(6))
    fill='#f0be4d' if i==1 else '#f3e7b6'
    return f'<polygon points="{pts}" fill="{fill}" stroke="#ac9453" stroke-width="2"/>'+txt(x,y+8,l,23,'#4d4934',700,'middle')
for flower,(letters,pangram,words) in enumerate(FLOWERS,1):
    hive=rect(0,0,480,360,'#334d41')+rect(8,44,464,308,'#405e48',12,'#d7c58b')
    hive+=txt(20,66,f'BUCHSTABIENE · Blüte {flower}',18,'#f8d77f',700)+txt(20,82,f'{letters[0]} ist Pflicht · ab 3 Buchstaben · Wiederholen erlaubt',12,'#fff2d6',600)
    hive+=rect(165,243,296,55,'#304b40',7,'#a89455')
    backs.append(asset('Hain' if flower==1 else f'Hain {flower}',svg(480,360,hive)))
backs.append(panel('Werkstatt','Wissenswerkstatt',['Wähle zwei Zahlen für deine eigene Aufgabe.']))
backs.extend(bm.art(globals()))
backs.extend(gd.art(globals()))
backs.append(panel('Mehrspieler Ende','Bekämpft die Entgeisterung',[]))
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
# Distinct silhouettes: the site identity is visible before a text label is read.
SITE_ART={
0:'<path d="M5 18V10H10V14H15V10H20V18M30 18V10H35V14H40V10H45V18" fill="#d2c8a9" stroke="#586b68" stroke-width="2"/><path d="M5 18H20V42H5ZM30 18H45V42H30ZM20 23H30V42H20Z" fill="#c6bc9d" stroke="#586b68" stroke-width="2"/><path d="M20 24V15L25 7L30 15V24Z" fill="#708b98" stroke="#536875"/><path d="M20 42V32Q25 23 30 32V42Z" fill="#53636b"/><path d="M10 24v7M40 24v7" stroke="#53636b" stroke-width="3"/>',
1:'<path d="M4 39L12 21L19 27L27 12L45 39Z" fill="#8f8b8b" stroke="#596565" stroke-width="2"/><path d="M20 39V30Q25 21 32 30V39Z" fill="#40545b"/><path d="M13 18L9 7L16 3L22 11L17 23Z" fill="#79c5cc" stroke="#497b85"/><path d="M29 12L34 4L42 11L39 23Z" fill="#b3a5d6" stroke="#71698e"/>',
2:'<rect x="7" y="23" width="36" height="19" rx="3" fill="#c39b63" stroke="#80694e" stroke-width="2"/><path d="M5 23Q5 13 13 14Q14 4 25 8Q36 3 39 14Q48 14 45 23Z" fill="#dd9c80" stroke="#976c58" stroke-width="2"/><circle cx="25" cy="8" r="3" fill="#b95760"/><path d="M13 26v14m8-14v14m8-14v14m8-14v14" stroke="#94724d"/>',
3:'<path d="M3 32Q25 11 47 32L47 39Q25 18 3 39Z" fill="#d7ae6f" stroke="#846847" stroke-width="2"/><path d="M6 20H44V26H6Z" fill="#e9d47f" stroke="#8c7847"/><path d="M11 20v5m6-5v3m6-3v5m6-5v3m6-3v5m6-5v3" stroke="#735d47"/><path d="M8 34V44M42 34V44" stroke="#78694c" stroke-width="3"/>',
4:'<path d="M9 10L25 3L41 10V38L25 45L9 38Z" fill="#a2c6d4" stroke="#5d7e8d" stroke-width="3"/><path d="M13 13L25 7L37 13V36L25 41L13 36Z" fill="#d5e8e4"/><path d="M15 31L31 12M23 37L37 22" stroke="#9abcc9" stroke-width="3"/><path d="M25 8V41" stroke="#7e8aa5" stroke-dasharray="3 3"/>',
5:'<rect x="7" y="24" width="8" height="18" rx="1" fill="#a6c58e" stroke="#65876c"/><rect x="20" y="12" width="8" height="30" rx="1" fill="#80b5bc" stroke="#5c7e8f"/><rect x="33" y="5" width="8" height="37" rx="1" fill="#d8ae68" stroke="#95734b"/><path d="M4 42H46" stroke="#627366" stroke-width="2"/>',
6:'<path d="M22 42V19H28V42" stroke="#765e42" stroke-width="4"/><path d="M25 3L10 19H17L5 31H45L33 19H40Z" fill="#729c69" stroke="#466e51" stroke-width="2"/><path d="M10 27Q17 23 25 27Q33 23 40 27V39Q33 36 25 39Q17 36 10 39Z" fill="#f2e4bb" stroke="#7f7251" stroke-width="1.5"/><path d="M25 27V39" stroke="#7f7251"/>',
7:'<path d="M7 25Q0 15 13 8Q25 3 38 8Q50 15 43 25V41H7Z" fill="#e7bc7c" stroke="#9b7549" stroke-width="2"/><path d="M13 20Q25 12 37 20" fill="none" stroke="#fff0bc" stroke-width="3"/><path d="M16 31h18m-9-8v16" stroke="#99734d" stroke-width="2.5"/>',
8:'<rect x="5" y="14" width="40" height="27" rx="3" fill="#f1dfb5" stroke="#9a7f55" stroke-width="2"/><path d="M5 15L25 31L45 15M5 41L18 26M45 41L32 26" stroke="#9a7f55" stroke-width="1.8" fill="none"/><circle cx="25" cy="30" r="5" fill="#b97367" stroke="#8c544b"/>',
9:'<path d="M21 25L16 43H34L29 25Z" fill="#e9d5a5" stroke="#8d7c58" stroke-width="1.5"/><path d="M4 25Q8 3 25 4Q42 3 46 25Q25 35 4 25Z" fill="#bd7868" stroke="#8c554d" stroke-width="2"/><circle cx="15" cy="17" r="4" fill="#f0d7ad"/><circle cx="29" cy="12" r="4" fill="#f0d7ad"/><circle cx="38" cy="22" r="3" fill="#f0d7ad"/>',
10:'<path d="M10 24Q4 14 15 12Q18 2 28 9Q41 7 42 17Q48 26 36 28H11Z" fill="#d7e4dc" stroke="#7d9fa5" stroke-width="2"/><path d="M13 32L9 40M25 32L21 43M37 32L33 40" stroke="#649cb8" stroke-width="3" stroke-linecap="round"/>',
11:'<circle cx="25" cy="25" r="20" fill="#d8c897" stroke="#86744e" stroke-width="2"/><circle cx="25" cy="25" r="15" fill="#f2e7c7" stroke="#9a8b61"/><path d="M25 7L19 27L25 25L31 23Z" fill="#b96c5a" stroke="#80614f"/><path d="M25 43L19 27L25 25L31 23Z" fill="#6897a3" stroke="#5c7981"/><circle cx="25" cy="25" r="2" fill="#564f40"/>',
12:'<path d="M11 7H39V12L29 24L39 37V43H11V37L21 24L11 12Z" fill="#d9e0ca" stroke="#877853" stroke-width="2"/><path d="M17 15H33L25 24ZM25 28L16 37H34Z" fill="#d3b26e"/><path d="M8 6H42M8 43H42" stroke="#9b8150" stroke-width="4" stroke-linecap="round"/>',
13:'<path d="M25 3L29 9L35 7L37 14L44 15L42 22L48 25L42 29L44 35L37 37L35 43L29 41L25 47L21 41L15 43L13 37L6 35L8 29L2 25L8 22L6 15L13 14L15 7L21 9Z" fill="#a3b2b6" stroke="#5e777d" stroke-width="2"/><circle cx="25" cy="25" r="13" fill="#6a858a" stroke="#546d74"/><circle cx="25" cy="25" r="6" fill="#f0d49c" stroke="#7e7153"/>',
14:'<path d="M8 12L14 4L21 11H29L36 4L42 12Q47 38 25 44Q3 38 8 12Z" fill="#a98a6e" stroke="#725c49" stroke-width="2"/><circle cx="17" cy="21" r="9" fill="#f1e4bf"/><circle cx="33" cy="21" r="9" fill="#f1e4bf"/><circle cx="17" cy="21" r="3" fill="#35464d"/><circle cx="33" cy="21" r="3" fill="#35464d"/><path d="M20 29L30 29L25 35Z" fill="#d6a150"/>',
15:'<path d="M6 29Q5 14 22 17Q19 3 32 4Q42 4 41 16L48 22L39 27Q39 42 25 43Q9 44 6 29Z" fill="#eed486" stroke="#a5894b" stroke-width="2"/><path d="M40 16L49 21L40 25Z" fill="#d18d52"/><circle cx="34" cy="13" r="2.5" fill="#34454c"/><path d="M12 30Q21 23 29 30Q22 38 12 30Z" fill="#e1bd6e" stroke="#b19253"/>',
16:'<rect x="8" y="11" width="34" height="32" rx="3" fill="#ca9e67" stroke="#856747" stroke-width="2"/><path d="M8 17L25 24L42 17M25 24V43" stroke="#93764d" stroke-width="2" fill="none"/><path d="M20 12L30 12L30 22L25 25L20 22Z" fill="#e9d2a0"/><path d="M6 32L1 36L6 40M44 32L49 36L44 40" stroke="#e9d2a0" stroke-width="3" fill="none"/>'
}
def landmark(i,state,boost=False,custom=False):
    f=types[i-1];col=COL[state]
    body=circle(25,26,23,'#e9dcb2','#50625c')+SITE_ART[f]
    # The current owner and guard are always visible in a single costume.
    if state:
        body+='<path d="M40 43V7" stroke="#465b5c" stroke-width="2"/>'+f'<path d="M40 8L53 12L40 22Z" fill="{col}" stroke="#465b5c"/>'
        body+=f'<path d="M36 35Q43 30 50 35V42L43 48L36 42Z" fill="{col}" stroke="#43575d" stroke-width="1.5"/>'+txt(43,41,'+' if boost else ('●' if state==1 else '▲'),9,'#fff4d8',700,'middle')
    if custom:body+='<path d="M9 29L12 35L19 36L14 41L15 48L9 45L3 48L4 41L-1 36L6 35Z" fill="#f5cb6b" stroke="#9b7543" stroke-width="1.3"/>'
    return asset(f'{state}-{int(boost)}'+('-w' if custom else ''),svg(56,50,body),25,25)
def hero_art(name,col,kind):
    face='#e2c47e' if kind!=2 else '#a9b5b8'
    body='<ellipse cx="22" cy="39" rx="18" ry="5" fill="#243f4b" opacity=".3"/>'
    body+=f'<path d="M13 24L6 40H38L31 24Z" fill="{col}" stroke="#3b4b55" stroke-width="2"/>'+circle(22,17,13,face,'#4e6465')
    if kind==1:body+='<path d="M9 10L10 1L18 8M35 10L34 1L26 8" fill="#ba985e" stroke="#6b674e"/>'
    if kind==2:body+='<path d="M9 13Q15 7 21 15Q29 7 35 13L31 24L22 18L13 24Z" fill="#52616e"/>'
    body+=circle(17,16,4,'#fff')+circle(27,16,4,'#fff')+circle(17,16,1.9,'#273b45')+circle(27,16,1.9,'#273b45')
    body+='<path d="M18 22L26 22L22 27Z" fill="#d99049"/>'
    return asset(name,svg(44,46,body),22,23)
hero_cost=[hero_art(str(i),'#527fc3',i) for i in (1,2,3)]
red_cost=[hero_art(str(i),'#b86e5e',i) for i in (1,2,3)]
def broccoli_art():
    body='<ellipse cx="22" cy="40" rx="18" ry="5" fill="#243f4b" opacity=".3"/><path d="M13 23L4 42H40L31 23Z" fill="#b76056" stroke="#583f48" stroke-width="2"/><path d="M16 17L18 33H26L28 17Z" fill="#a6b96c" stroke="#617c52" stroke-width="1.5"/>'
    for x,y,r in [(10,14,9),(20,9,10),(32,13,10),(16,19,10),(28,19,10)]:
        body+=circle(x,y,r,'#6d9d65','#476c4d')
    body+=circle(17,19,4,'#fff7dd')+circle(27,19,4,'#fff7dd')+circle(17,19,1.8,'#33423c')+circle(27,19,1.8,'#33423c')
    body+='<path d="M11 7L15 1L20 6L25 0L29 6L34 2L33 10H12Z" fill="#e5bc66" stroke="#9d794a" stroke-width="1.2"/><path d="M18 28Q22 24 26 28" stroke="#435942" fill="none" stroke-width="2"/>'
    return asset('Brokkolbert',svg(44,46,body),22,23)
enemy_cost=broccoli_art()
def control_art(name,label,color):
    return asset(name,svg(44,34,rect(1,1,42,32,color,7,'#bfa67a')+txt(22,21,label,10,'#fff4d8',700,'middle')),22,17)
# Runtime lists are immutable except the five authoritative progression lists and scratch queues.
initial={
'X':[x for x,y in coords],'Y':[y for x,y in coords],'Namen':names,'Typ':types,'FachID':fids,
'Besitz':[0]*32+[1,2],'Schutz':[0]*34,'Ertrag':[0]*34,'BeuteMarke':[0]*34,
'Wortliste':ALL_WORDS,'WortAnzeige':ALL_DISPLAY,'Blüten':[f[0] for f in FLOWERS],'Gefunden':[],'Beute':[],'FragenBenutzt':[],'Eltern':[],'Distanz':[],'FachBesitz':[],'Warteschlange':[],'Route':[],
'Fragetext':[q for q,o,a,e in TASKS],**{'Option '+str(i+1):[o[i] if len(o)>i else '' for q,o,a,e in TASKS] for i in range(3)},'FrageLösung':[a for q,o,a,e in TASKS],'FrageErklärung':[e for q,o,a,e in TASKS],'FrageTyp':[1 if isinstance(a,int) else 2 for q,o,a,e in TASKS],'FrageAlternativen':ALTERNATIVES,'FrageZuletzt':[0]*len(TASKS),
'BildA':[a for f in (3,4,5) for a,c,d in VISUALS[f]],'BildB':[c for f in (3,4,5) for a,c,d in VISUALS[f]],'BildC':[d for f in (3,4,5) for a,c,d in VISUALS[f]],'Profilteile':[]}
initial.update({n:[] for n in bm.LISTS+hs.LISTS+gd.SCRATCH_LISTS})
initial.update({n:[0]*34 for n in gd.LISTS})
initial.update(le.initial_data())
initial.update(Gestalten=['Eule','Waschbär','Gans'],Klassen=['Zahlenritter','Wortmagier','Entdecker'])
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
# One native choice control per digit/line, shared by every menu. No text
# entry for commands. The same data defines artwork, permitted choices and tests.
MENUS={}
def menu_button(btn,disabled=False):
    key,label,x,y,w,h,primary=btn
    fill='#314751' if disabled else '#e5c27a' if primary else '#456572'
    stroke='#66777a' if disabled else '#c6a864'
    color='#9caeb0' if disabled else '#203744' if primary else '#fff2d6'
    body=rect(x-w/2,y-h/2,w,h,fill,7,stroke)
    lines=label.split(' / ')
    size=min(16,max(10,(w-16)/(max(map(len,lines))*.57)))
    for i,line in enumerate(lines):
        body+=txt(x,y+(i-(len(lines)-1)/2)*(size+2)+size*.34,line,size,color,700,'middle')
    return body
def menu_rows(options,columns=1,y=150,step=47,width=None,height=40):
    w=width or (422 if columns==1 else 211)
    return [(k,label,240+(i%columns-(columns-1)/2)*(w+8),y+i//columns*step,w,height,primary)
            for i,(k,label,primary) in enumerate(options)]
def register_menu(name,title,buttons,*,backdrop=None,headings=(),disabled=()):
    if backdrop is None:
        backdrop='Menübild '+name
        body=rect(0,0,480,360,'#203744')+rect(12,40,456,312,'#304d58',13,'#b99e64')
        body+=txt(25,65,title,21,'#e5c27a',700)
        for x,y,t in headings:body+=txt(x,y,t,12,'#e5c27a',700)
        for btn in buttons:
            if btn[0] in disabled:body+=menu_button(btn,True)
        backs.append(asset(backdrop,svg(480,360,body)))
    MENUS[name]=(backdrop,buttons)
register_menu('Start','',menu_rows([(1,'Schulmission · sofort',True),(2,'Kampagne',False),
    (3,'Profil laden',False),(4,'Schulmission / eigener Held',False),(5,'Zu zweit · kurz',False),(6,'Zu zweit · Kampagne',False)],2,247,44,height=38),backdrop='Start')
register_menu('Held','Deine Spielfigur',[
    *[(i,name,95+145*(i-1),161,137,40,False) for i,name in enumerate(('Eule','Waschbär','Gans'),1)],
    *[(i,name,95+145*(i-4),235,137,40,False) for i,name in enumerate(('Zahlenritter','Wortmagier','Entdecker'),4)],
    (8,'Name ändern',131,312,211,42,False),(7,'Los geht’s',349,312,211,42,True)
],headings=[(25,130,'GESTALT'),(25,204,'BERUFUNG')])
register_menu('Passen','Zug abgeben?',menu_rows([(1,'Zug beenden',True),(2,'Zur Karte',False)],1,202,56))
register_menu('Startpartei','Wer beginnt?',menu_rows([(1,'Blau',True),(2,'Rot',False)],1,202,56))
register_menu('Übergabe','Spielerwechsel',menu_rows([(1,'Ich bin bereit',True)],1,244,56))
register_menu('Geistschmiede','Geistschmiede',menu_rows([(1,'Rechengeist bauen',True),(5,'Quizgeist bauen',False),(2,'Bauplan laden',False),(3,'Stationieren',False),(4,'Entfernen',False),(0,'Zur Karte',False)],2,149,58),disabled={5})
register_menu('Geistfach','Fach des Quizgeistes',menu_rows([(i,label,False) for i,label in enumerate(['Wortarten','Rechtschreibung','Lesen','Natur','Wasser','Karte','Gesellschaft','Technik','Englisch','Richtungen'],6)],2,135,44,height=38))
register_menu('QuizPrüfen','Fachliche Prüfung',[(1,'Korrekt und eindeutig',131,319,211,42,True),(2,'Ändern',349,319,211,42,False)])
register_menu('Geistregel','Rechenregel',menu_rows([(1,'Addieren',False),(2,'Multiplizieren',False),(3,'Mal, dann plus',False)],1,145,55))
register_menu('Geistform','Gestalt des Schutzgeistes',menu_rows([(1,'Eule',False),(2,'Waschbär',False),(3,'Gans',False)],1,145,55))
register_menu('ProfilHeld','Profil übernommen',menu_rows([(2,'Name ändern',False),(1,'Los geht’s',True)],1,224,53))
register_menu('Briefing','Deine Herausforderung',[
    (1,'Prüfung beginnen',240,154,422,44,True),
    (3,'Beispiel · 1 Honig',131,210,211,42,False),(4,'Extra-Versuch · 2 Honig',349,210,211,42,False),
    (5,'Blockduell beginnen',240,263,422,42,False),(2,'Zurück zur Karte',240,316,422,40,False)
],disabled={3,4})
for key,cost in [('SchutzgeistHonig','Verstärken · 3 Honig'),('SchutzgeistCode','Gratis verstärken')]:
    register_menu(key,'Schutzgeist verstärken',menu_rows([(1,cost,True),(2,'Zurück',False)],1,202,56))
register_menu('Rucksack','Dein Rucksack',menu_rows([
    (1,'Brille · Sprachhilfe',False),(2,'Zählstab · Mathekorrektur',False),
    (3,'Kompass · Weg +3',False),(4,'Stiefel · Weg +2',False),
    (5,'Hut · Lesekorrektur',False),(6,'Laterne · Sachkorrektur',False),
    (7,'Fertigkeiten',False),(8,'Rechenwerkstatt',False),(9,'Lernbuch',False),(10,'Muffinbank',False),(11,'Lernprofil',False),(0,'Zur Karte',True)
],2,137,39,height=34),disabled=set(range(1,8)))
register_menu('Fertigkeit','Fertigkeiten',menu_rows([(1,'Mathe verbessern',False),(2,'Sprache verbessern',False),
    (3,'Orientierung verbessern',False),(0,'Zurück zum Rucksack',True)],1,151,51),disabled={1,2,3})
register_menu('Rechenart','Wissenswerkstatt',menu_rows([(1,'+  Addieren',True),(2,'×  Multiplizieren',False)],1,202,56))
register_menu('Zauberbuch','Die Kunst der Blockmagie',menu_rows([
    (1,'1 · Ereignis',False),(2,'2 · Bewegung',False),(3,'3 · Wiederholung',False),
    (4,'4 · Falls / sonst',False),(5,'5 · Variablen',False),(6,'6 · Schutzgeistprüfung',False),
    (0,'Zur Karte',True)],2,142,54),disabled=set(range(1,7)))
register_menu('BlockZeile','Welche Programmzeile?',[
    *[(i,str(i),267+(i-1)%3*72,143+(i-1)//3*42,65,35,False) for i in range(1,13)],
    (0,'Zurück',350,318,211,39,True)
])
register_menu('BlockEdit','Programm ändern',[
    (1,'Löschen',350,141,211,38,False),(2,'Nach oben',350,187,211,38,False),
    (3,'Nach unten',350,233,211,38,False),(0,'Zurück',350,302,211,38,True)
])
for n,(_,question,answer,explanation) in enumerate(bm.EXAMPLES,1):
    a,c=question[2:].split(', 2 ',1)
    register_menu('Vorhersage '+str(n),'',menu_rows([(1,a,False),(2,c,False)],1,250,51),backdrop='Blockbeispiel '+str(n))
le.art(globals())
def menu(kind,info='',info2='',allowed=None):
    backdrop,buttons=MENUS[kind]
    allowed=allowed if allowed is not None else '|'+''.join(str(btn[0])+'|' for btn in buttons)
    setup=[b.set('MenüErlaubt',allowed)] if allowed is not False else []
    return [b.back(backdrop),b.set('MenüArt',kind),b.set('MenüWahl',-1),*setup,
        b.set('MenüInfo',info),b.set('MenüInfo2',info2),
        b.showvar('MenüInfo',info!=''),b.showvar('MenüInfo2',info2!=''),
        b.change('MenüNr',1),b.set('MenüAktiv',1),
        b.waituntil(not_(eq('MenüWahl',-1))),b.set('MenüAktiv',0),
        b.showvar('MenüInfo',False),b.showvar('MenüInfo2',False)]
def hero_select(imported=False):
    done,name= (1,2) if imported else (7,8)
    return [b.set('MenüWahl',-1),b.until(eq('MenüWahl',done),[
        *menu('ProfilHeld' if imported else 'Held',join(item('Gestalten',v('Gestalt')),' · ',item('Klassen',v('Klasse'))),join('Name: ',v('Held'))),
        b.iff(eq('MenüWahl',name),[b.back('Name'),b.ask('Dein Fantasyname (max. 18 Zeichen):'),
            b.iff(both(not_(b.eq(b.ans(),'')),b.lt(b.length(b.ans()),19)),[b.set('Held',b.ans())])]),
        *([] if imported else [
            b.iff(both(gt('MenüWahl',0),lt('MenüWahl',4)),[b.set('Gestalt',v('MenüWahl'))]),
            b.iff(both(gt('MenüWahl',3),lt('MenüWahl',7)),[b.set('Klasse',b.minus(v('MenüWahl'),3))])
        ])
    ])]
# Native, self-paced acknowledgement. No sensing_askandwait for non-answers.
def advance():
    return [b.set('Weiter',1),b.waituntil(eq('Weiter',2)),b.set('Weiter',0),b.waituntil(not_(b.key('space')))]
DIALOG_LINES=['Dialog'+str(i) for i in range(1,6)]
def dialog_lines(msg):
    return [b.set('DialogText',msg),b.call('Zeilen für den Dialog umbrechen',warp=True)]
def dialog_lines_body():
    def flush():
        return [b.iff(eq('DialogNr',i),[b.set(n,v('DialogPuffer'))]) for i,n in enumerate(DIALOG_LINES,1)]
    return [*[b.set(n,'') for n in DIALOG_LINES],b.set('DialogNr',1),b.set('DialogIndex',1),b.set('DialogWort',''),b.set('DialogPuffer',''),
        b.repeat(b.plus(b.length(v('DialogText')),1),[
            b.iff(either(b.gt(v('DialogIndex'),b.length(v('DialogText'))),b.eq(b.letter(v('DialogIndex'),v('DialogText')),' ')),[
                b.iff(not_(eq('DialogWort','')),[
                    b.iff(both(not_(eq('DialogPuffer','')),b.gt(b.plus(b.plus(b.length(v('DialogPuffer')),b.length(v('DialogWort'))),1),30)),[
                        *flush(),b.change('DialogNr',1),b.set('DialogPuffer',v('DialogWort'))
                    ],[b.iff(eq('DialogPuffer',''),[b.set('DialogPuffer',v('DialogWort'))],[b.set('DialogPuffer',join(v('DialogPuffer'),' ',v('DialogWort')))])]),
                    b.set('DialogWort','')
                ])
            ],[b.set('DialogWort',join(v('DialogWort'),b.letter(v('DialogIndex'),v('DialogText'))))]),
            b.change('DialogIndex',1)
        ]),*flush(),*[b.iff(not_(eq(n,'')),[b.showvar(n)]) for n in DIALOG_LINES]]
def hide_dialog():
    return [*[b.showvar(n,False) for n in DIALOG_LINES],b.showvar('FeedbackLösung',False)]
def note(msg):
    return [b.back('Hinweis'),*dialog_lines(msg),*advance(),*hide_dialog()]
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
    return [b.set('Fach',0),b.clear('FachBesitz'),b.set('I',1),b.repeat(4,[
        b.set('J',1),b.set('Punkt',0),b.repeat(32,[
            b.iff(both(b.eq(item('Besitz',v('J')),side),b.eq(item('FachID',v('J')),v('I'))),[b.set('Punkt',1)]),b.change('J',1)]),
        b.change('Fach',v('Punkt')),b.add('FachBesitz',v('Punkt')),b.change('I',1)])]
# BFS: owned locations are traversable; frontier neutral/foreign locations are terminal.
def bfs():
    return [b.clear('Eltern'),b.clear('Distanz'),b.repeat(N,[b.add('Eltern',0),b.add('Distanz',0)]),b.clear('Warteschlange'),b.add('Warteschlange',v('Start')),b.replace('Eltern',v('Start'),v('Start')),b.set('Kopf',1),
        b.until(b.gt(v('Kopf'),b.llen('Warteschlange')),[
            b.set('Knoten',item('Warteschlange',v('Kopf'))),b.change('Kopf',1),
            *[z for k in range(1,6) for z in [b.set('Nachbar',item('N'+str(k),v('Knoten'))),b.iff(both(gt('Nachbar',0),b.eq(item('Eltern',v('Nachbar')),0)),[
                b.replace('Eltern',v('Nachbar'),v('Knoten')),b.replace('Distanz',v('Nachbar'),b.plus(1,item('Distanz',v('Knoten')))),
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
            b.set('VonX',v(x)),b.set('VonY',v(y)),b.set('ReiseLänge',b.plus(b.mathop('abs',b.minus(v('WegX'),v('VonX'))),b.mathop('abs',b.minus(v('WegY'),v('VonY'))))),
            b.set('ReiseSchritt',0),b.repeat(v('ReiseLänge'),[
                b.change('ReiseSchritt',1),
                b.set(x,b.plus(v('VonX'),b.times(b.minus(v('WegX'),v('VonX')),b.div(v('ReiseSchritt'),v('ReiseLänge'))))),
                b.set(y,b.plus(v('VonY'),b.times(b.minus(v('WegY'),v('VonY')),b.div(v('ReiseSchritt'),v('ReiseLänge'))))),
                b.iff(not_(eq('Seite',page(x,y))),refresh_page(x,y)),(b.iff(eq('FußSlot','Stiefel'),[b.wait(.02)],[b.wait(.03)]) if x=='BX' else b.iff(both(eq('Hotseat',1),eq('FußSlot','Stiefel')),[b.wait(.02)],[b.wait(.03)]))]),
            b.set(x,v('WegX')),b.set(y,v('WegY')),b.change('Index',1)])]
def active_start():
    return [b.set('Akteur',v('Partei')),b.iff(eq('Partei',1),[b.set('Start',v('BOrt'))],[b.set('Start',v('ROrt'))])]
def active_route():
    return [b.iff(eq('Partei',1),[b.set('Phase','Reise Blau'),*route('BX','BY')],[b.set('Phase','Reise Rot'),*route('RX','RY')])]
def active_reset():
    return [b.iff(eq('Partei',1),reset_pos('BX','BY','BOrt'),reset_pos('RX','RY','ROrt'))]
def active_arrival():
    return [b.iff(eq('Partei',1),[b.set('BOrt',v('Besuch'))],[b.set('ROrt',v('Besuch'))])]
def active_siege():
    return either(both(eq('Partei',1),eq('Besuch',34),can_siege(1)),both(eq('Partei',2),eq('Besuch',33),can_siege(2)))
def resume_map():
    return [*hud('map'),*flower_state(),*active_start(),*bfs(),b.dynback(v('Seite')),b.set('Auswahl',0),b.set('Phase','Karte'),b.iff(eq('Hotseat',1),[b.iff(eq('Partei',1),[b.set('AmZug',join('BLAU: ',v('Held')))],[b.set('AmZug',join('ROT: ',v('Held')))]),b.showvar('AmZug'),b.showvar('Meldung',False)],[b.showvar('Meldung')]),b.iff(eq('Ansicht',0),[b.showvar('Ortsinfo')],[b.showvar('Ortsinfo',False)])]
def overview():
    return [b.set('Ansicht',0),b.set('Seite',1),*resume_map()]
def report(msg,secs=1.5):
    # Last result remains visible on the map; no extra confirmation.
    return [*hud('map'),b.set('Meldung',msg),b.set('Ansicht',0),b.set('Seite',1),b.back('Übersicht'),b.set('Phase','Kartenmeldung'),b.showvar('Meldung'),b.wait(secs),b.showvar('Meldung',False)]
def hud(mode):
    names={'map':{'Runde','Blau','Rot','Honig'},'briefing':{'Honig'},'task':{'Aufgabe'},'hive':{'XP','Stufe','Honig'},'bag':{'XP','Stufe','Honig'},'end':{'Blau','Rot'}}
    return [b.showvar(n,n in names.get(mode,set())) for n in ('Runde','Blau','Rot','XP','Stufe','Honig','Aufgabe')]
def reset_pos(x,y,loc):
    return [b.set(x,item('X',v(loc))),b.set(y,item('Y',v(loc)))]
# Math generation; neutral and guardian share a family, but guardian uses transfer.
def retreat(side,loc,x,y):
    # On a captured current tile retreat to an owned neighboring site if possible.
    # Otherwise fall back to the home castle. No extra turn or XP.
    return [b.set('RückzugOrt',33 if side==1 else 34),
        *[b.iff(both(b.gt(item('N'+str(k),v(loc)),0),b.eq(item('Besitz',item('N'+str(k),v(loc))),side)),[b.set('RückzugOrt',item('N'+str(k),v(loc)))]) for k in reversed(range(1,6))],
        b.set(loc,v('RückzugOrt')),*reset_pos(x,y,loc)]
def math_question(f):
    hard=lambda:gt('Aufgabenstufe',0)
    if f==1:
        return [b.set('A',b.rand(2,9)),b.set('B',b.rand(1,9)),b.set('C',b.rand(1,9)),b.set('D',b.plus(b.times(v('A'),1000),b.plus(b.times(v('B'),100),b.times(v('C'),10)))),
            b.iff(hard(),[b.set('Lösung',v('D')),b.set('Text1',join(v('A'),' Tausender, ',v('B'),' Hunderter')),b.set('Text2',join(v('C'),' Zehner, 0 Einer. Welche Zahl?'))],[b.set('Lösung',v('B')),b.set('Text1',join('Die Zahl lautet ',v('D'),'.')),b.set('Text2','Welche Ziffer steht bei den Hundertern?')]),
            b.set('Erklärung',join('Tausender, Hunderter, Zehner: ',v('D'),'.'))]
    if f==2:
        return [b.set('A',b.rand(3,12)),b.set('B',b.rand(3,9)),b.set('C',b.rand(1,8)),b.set('D',b.times(v('A'),v('B'))),b.set('Text1',join(v('A'),' Gnome brauchen je ',v('B'),' Schrauben.')),
            b.iff(hard(),[b.set('Lösung',b.minus(v('D'),v('C'))),b.set('Text2',join(v('C'),' liegen bereit. Wie viele fehlen?'))],[b.set('Lösung',v('D')),b.set('Text2','Wie viele Schrauben insgesamt?')]),
            b.iff(hard(),[b.set('Erklärung',join(v('A'),' × ',v('B'),' = ',v('D'),'; minus ',v('C'),' = ',v('Lösung'),'.'))],[b.set('Erklärung',join(v('A'),' × ',v('B'),' = ',v('D'),'.'))])]
    if f==3:
        return [b.set('A',b.rand(2,9)),b.set('B',b.rand(10,90)),b.set('D',b.times(v('A'),100)),
            b.iff(hard(),[b.set('Lösung',b.plus(v('D'),v('B'))),b.set('Text1',join('Ein Band ist ',v('A'),' m und ',v('B'),' cm lang.')),b.set('Text2','Wie viele Zentimeter sind das?')],[b.set('Lösung',v('D')),b.set('Text1',join(v('A'),' Meter = ? Zentimeter')),b.set('Text2','1 m = 100 cm.')]),b.set('Erklärung','Meter zuerst in Zentimeter umrechnen.')]
    if f==4:
        return [b.set('A',b.rand(3,12)),b.set('B',b.rand(2,8)),b.set('Text1',join('Ein Rechteck: ',v('A'),' cm lang, ',v('B'),' cm breit.')),
            b.iff(hard(),[b.set('Lösung',b.times(v('A'),v('B'))),b.set('Text2','Wie groß ist die Fläche in cm²?'),b.set('Erklärung','Fläche = Länge × Breite.')],[b.set('Lösung',b.times(2,b.plus(v('A'),v('B')))),b.set('Text2','Wie groß ist der Umfang in cm?'),b.set('Erklärung','Umfang = 2 × (Länge + Breite).')])]
    return [b.set('A',b.rand(8,24)),b.set('B',b.rand(2,7)),b.set('C',b.plus(v('A'),v('B'))),b.set('Text1',join('Mo: ',v('A'),' Drachen. Di: ',v('C'),' Drachen.')),
        b.iff(hard(),[b.set('Lösung',b.plus(v('A'),v('C'))),b.set('Text2','Wie viele Drachen an beiden Tagen zusammen?')],[b.set('Lösung',v('B')),b.set('Text2','Wie viele mehr am Dienstag?')]),b.set('Erklärung',join('Montag ',v('A'),', Dienstag ',v('C'),'.'))]
def visual_task(f):
    seq=[b.set('BildIndex',b.rand(1,12)),b.set('BildDaten',b.plus((f-3)*12,v('BildIndex'))),
        b.set('A',item('BildA',v('BildDaten'))),b.set('B',item('BildB',v('BildDaten'))),b.set('C',item('BildC',v('BildDaten'))),
        b.iff(gt('Aufgabenstufe',0),[b.set('AufgabenBild',join('V',f,'-',v('BildIndex'),'-1'))],[b.set('AufgabenBild',join('V',f,'-',v('BildIndex'),'-0'))]),
        b.set('Text1',v('AufgabenBild')),b.set('Text2','Bildaufgabe')]
    if f==3:
        return seq+[b.set('D',b.plus(b.times(v('A'),2),v('B'))),b.iff(gt('Aufgabenstufe',0),[
            b.set('Lösung',v('A')),b.set('Erklärung',join('Ziehe ',v('B'),' von ',v('D'),' ab und teile durch 2.'))],[
            b.set('Lösung',v('D')),b.set('Erklärung',join('Zwei Steine und das Gewicht: ',v('A'),' + ',v('A'),' + ',v('B'),'.'))])]
    if f==4:
        return seq+[b.set('D',b.times(v('A'),v('B'))),b.iff(gt('Aufgabenstufe',0),[b.set('Lösung',b.minus(v('D'),4)),b.set('Erklärung','Multipliziere Spalten und Reihen, ziehe 4 ab.')],[b.set('Lösung',v('D')),b.set('Erklärung','Multipliziere Spalten mit Reihen.')])]
    return seq+[b.iff(gt('Aufgabenstufe',0),[b.set('Lösung',b.plus(v('A'),b.plus(v('B'),v('C')))),b.set('Erklärung','Addiere die Werte über allen drei Balken.')],[b.set('Lösung',b.plus(v('A'),v('C'))),b.set('Erklärung','Addiere die Werte über Mo und Mi.')])]
def math_variant(f):
    hard=lambda:gt('Aufgabenstufe',0)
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
    return visual_task(f)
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
        both(is_math(),either(eq('Klasse',1),gt('SkillMathe',0),eq('HandSlot','Stab'))),
        both(is_language(),either(eq('Klasse',2),gt('SkillSprache',0),eq('KopfSlot','Brille'))),
        both(is_route(),either(eq('Klasse',3),gt('SkillRoute',0),eq('HandSlot','Kompass'))),
        both(gt('Art',8),lt('Art',14),eq('HandSlot','Laterne')))
def question_art():
    return [b.iff(eq('Phase','Schutzgeistduell'),[b.back('Eigener Schutzgeist'),b.showvar('Text1',False),b.showvar('Text2',False),b.set('FeedbackLösung',v('Text1')),b.showvar('FeedbackLösung'),*dialog_lines(v('GeistFrage'))],[
        b.iff(lt('Art',6),[b.dynback(v('AufgabenBild')),
            b.iff(eq('AufgabenBild','Rechnen'),dialog_lines(join(v('Text1'),' ',v('Text2'))))
        ],[b.dynback(v('AufgabenKey'))])
    ])]
def hint_dialog():
    return [*hide_dialog(),b.iff(eq('Phase','Schutzgeistduell'),[b.set('Phase','Schutzgeisttipp'),b.showvar('Text1',False),b.showvar('Text2',False)]),b.back('Tipp'),
        *dialog_lines(join(v('Hinweis'),' ',v('Zusatz'))),
        *advance(),*hide_dialog(),b.iff(eq('Phase','Schutzgeisttipp'),[b.set('Phase','Schutzgeistduell')]),*question_art()]
def answer_entry(prompt):
    # Only genuine free answers need the native Scratch input.
    def enter():return b.ask(prompt() if callable(prompt) else prompt)
    body=[b.iff(b.eq(b.ans(),'h'),[*hint_dialog(),enter()],[enter()])]
    return [enter(),b.until(both(not_(b.eq(b.ans(),'h')),not_(b.eq(b.ans(),''))),body),b.set('AntwortText',b.ans())]
def click_entry():
    return [b.set('AntwortText',''),b.until(not_(eq('AntwortText','')),[
        b.set('KlickAntwort',0),b.set('Phase','Auswahlfrage'),b.waituntil(not_(eq('KlickAntwort',0))),b.set('Phase','Aufgabe'),
        b.iff(eq('KlickAntwort',-1),hint_dialog(),[b.set('AntwortText',v('KlickAntwort'))])
    ])]
def bank_question():
    # Pick the least recently seen item of this family and tier, random tie order.
    # Eight candidates, maximum seven attempts per encounter, therefore bounded.
    return [b.set('AuswahlStart',b.rand(0,7)),b.set('BestAlter',1000000),b.set('BestFrage',0),b.set('Kandidat',0),
        b.repeat(8,[
            b.set('FrageID',b.plus(1,b.mod(b.plus(v('AuswahlStart'),v('Kandidat')),8))),
            b.iff(gt('Aufgabenstufe',0),[b.change('FrageID',8)]),
            b.set('FrageIndex',b.plus(b.times(b.minus(v('Art'),6),16),v('FrageID'))),
            b.set('AufgabenKey',join('F',v('Art'),'-',v('FrageID'))),
            b.iff(both(not_(b.contains('FragenBenutzt',v('AufgabenKey'))),b.lt(item('FrageZuletzt',v('FrageIndex')),v('BestAlter'))),[
                b.set('BestAlter',item('FrageZuletzt',v('FrageIndex'))),b.set('BestFrage',v('FrageID'))]),
            b.change('Kandidat',1)
        ]),b.set('FrageID',v('BestFrage')),
        b.set('FrageIndex',b.plus(b.times(b.minus(v('Art'),6),16),v('FrageID'))),
        b.set('AufgabenKey',join('F',v('Art'),'-',v('FrageID'))),b.add('FragenBenutzt',v('AufgabenKey')),
        b.iff(eq('Akteur',v('Partei')),[b.replace('FrageZuletzt',v('FrageIndex'),b.plus(v('LernVersuche'),1))]),
        b.set('Lösung',item('FrageLösung',v('FrageIndex'))),b.set('Erklärung',item('FrageErklärung',v('FrageIndex'))),
        b.set('AntwortArt',item('FrageTyp',v('FrageIndex'))),b.set('Akzeptiert',item('FrageAlternativen',v('FrageIndex'))),
        b.dynback(v('AufgabenKey'))]
def feedback(custom=False):
    return [b.set('Phase','Rückmeldung'),b.set('BildIndex',1),
        b.iff(is_language(),[b.set('BildIndex',2)]),
        b.iff(both(gt('Art',8),lt('Art',14)),[b.set('BildIndex',3)]),
        b.iff(either(eq('Art',14),eq('Art',15)),[b.set('BildIndex',4)]),
        b.iff(both(gt('Art',5),b.eq(int(custom),0)),[b.dynback(join('FB ',v('AufgabenKey'),'-',v('AntwortOK')))],[b.dynback(join('Reaktion ',v('BildIndex'),'-',v('AntwortOK'))),b.set('FeedbackLösung',join('Lösung: ',v('Lösung'))),b.showvar('FeedbackLösung'),*dialog_lines(v('Erklärung'))]),*advance(),*hide_dialog()]
def generate_standard():
    # Siege switches among four subject families, same engine.
    return [*le.tier(globals()),b.iff(eq('Art',0),[b.set('FrageID',b.plus(1,b.mod(b.minus(v('EndeIndex'),1),4))),b.iff(eq('FrageID',1),[b.set('Art',2)],[b.iff(eq('FrageID',2),[b.set('Art',6)],[b.iff(eq('FrageID',3),[b.set('Art',9)],[b.set('Art',14)])])])]),
        b.set('AntwortOK',0),b.set('Akzeptiert',''),b.set('AntwortArt',2),*hint_fields(),b.iff(lt('Art',6),[
            b.set('AufgabenKey',''),b.until(both(not_(eq('AufgabenKey','')),not_(b.contains('FragenBenutzt',v('AufgabenKey')))),[
                b.set('A',0),b.set('B',0),b.set('C',0),b.set('D',0),b.set('AufgabenBild','Rechnen'),b.set('AltFrage',b.rand(1,2)),
                b.iff(eq('Art',3),[b.set('AltFrage',b.rand(1,3))]),
                *[b.iff(eq('Art',f),[b.iff(eq('AltFrage',1),math_question(f),([b.iff(eq('AltFrage',3),visual_task(3),math_variant(3))] if f==3 else math_variant(f)))]) for f in range(1,6)],
                b.set('AufgabenKey',join('M',v('Art'),'-',v('Text1'),'-',v('Text2')))
            ]),b.add('FragenBenutzt',v('AufgabenKey')),
            b.dynback(v('AufgabenBild'))
        ],[
            *bank_question()
        ])]
def check_standard():
    return [b.set('AntwortOK',0),b.iff(either(b.eq(v('AntwortText'),v('Lösung')),both(gt('Art',5),eq('AntwortArt',2),not_(eq('AntwortText','')),not_(b.has(v('AntwortText'),'|')),b.has(join('|',v('Akzeptiert'),'|'),join('|',v('AntwortText'),'|')))),[b.set('AntwortOK',1)])]
b.procedure('Erzeuge eine Standardaufgabe',generate_standard(),4800,1000)
b.procedure('Prüfe eine Standardantwort',check_standard(),4800,2300)
def standard_question():
    return [b.call('Erzeuge eine Standardaufgabe'),b.iff(lt('Art',6),[*question_art(),*answer_entry('Deine Zahl (ohne Einheit; h = Tipp):'),*hide_dialog()],[b.iff(eq('AntwortArt',1),click_entry(),answer_entry('Wort, Zahl oder Ziffernfolge. h = Tipp'))]),b.call('Prüfe eine Standardantwort'),b.iff(eq('AntwortOK',1),[b.change('LernRichtig',1),b.play('Fanfare')],[b.play('Versuch')]),
        b.change('LernVersuche',1),*feedback(),b.set('Phase','Aufgabe')]
def parc_question():
    # Movement and collision logic share the exact same row-major grid as the artwork.
    def valid():
        return both(gt('NX',0),lt('NX',8),gt('NY',0),lt('NY',6),
            b.eq(b.plus(b.mathop('abs',b.minus(v('NX'),v('PX'))),b.mathop('abs',b.minus(v('NY'),v('PY')))),1),
            not_(b.eq(b.letter(b.plus(v('NX'),b.times(7,b.minus(v('NY'),1))),v('Raster')),'#')))
    def done():
        return either(both(eq('PX',7),eq('PY',5)),not_(lt('Schritte',v('Schrittlimit'))),eq('Abbruch',1))
    return [*le.tier(globals()),b.set('AufgabenKey',''),b.until(both(not_(eq('AufgabenKey','')),not_(b.contains('FragenBenutzt',v('AufgabenKey')))),[
        b.iff(gt('Aufgabenstufe',0),[b.set('FrageID',b.rand(9,16))],[b.set('FrageID',b.rand(1,8))]),
        b.set('AufgabenKey',join('P',v('FrageID')))
    ]),b.add('FragenBenutzt',v('AufgabenKey')),
    *[b.iff(eq('FrageID',i),[b.back('Parcours '+str(i)),b.set('Raster',g),b.set('Schrittlimit',n)]) for i,(g,n) in enumerate(MAZES,1)],
    b.iff(eq('FußSlot','Stiefel'),[b.change('Schrittlimit',2)]),b.iff(eq('HandSlot','Kompass'),[b.change('Schrittlimit',3)]),
    b.iff(gt('SkillRoute',0),[b.change('Schrittlimit',b.times(v('SkillRoute'),2))]),
    b.set('PX',1),b.set('PY',1),b.set('Schritte',0),b.set('Abbruch',0),b.set('AntwortOK',0),b.showvar('Schritte'),b.showvar('Schrittlimit'),
    *advance(),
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
    b.change('LernVersuche',1),b.set('Phase','Rückmeldung'),b.showvar('Schritte',False),b.showvar('Schrittlimit',False),b.dynback(join('Reaktion 1-',v('AntwortOK'))),
    b.iff(eq('AntwortOK',1),dialog_lines('Paket zugestellt!'),dialog_lines('Plane einen Umweg um die Mauern.')),*advance(),*hide_dialog(),b.set('Phase','Aufgabe')]
def question():
    return [*hud('task'),b.set('Aufgabe',join(v('EndeIndex'),'/',v('Anzahl'))),b.iff(both(eq('EndeIndex',1),b.gt(b.length(item('Geist am Ort',v('Besuch'))),3)),guardian_challenge(),[b.iff(both(eq('BlockDuell',1),eq('EndeIndex',1)),[
        b.set('BlockLektion',v('BlockFach')),b.set('BlockProbe',3),b.iff(gt('Schutzgeist',0),[b.set('BlockProbe',4)]),b.iff(eq('BlockLetzteProbe',v('BlockProbe')),[b.set('BlockProbe',b.minus(7,v('BlockProbe')))]),b.set('BlockLetzteProbe',v('BlockProbe')),b.call('Blockmagie: baue ein Programm'),b.set('AntwortOK',v('BlockErfolg')),b.set('Phase','Aufgabe'),b.change('LernVersuche',1),b.iff(eq('AntwortOK',1),[b.change('LernRichtig',1)])
    ],[b.iff(both(eq('Art',16),b.eq(b.mod(v('EndeIndex'),2),1)),parc_question(),standard_question())])])]
GEAR=[(7,'Brille der Großbuchstaben','KopfSlot','Brille'),(2,'Zählstab der Zahldrachen','HandSlot','Stab'),
    (11,'Kompass der Eule','HandSlot','Kompass'),(16,'Stiefel der Gans','FußSlot','Stiefel'),
    (8,'Hut der Merkzettel','KopfSlot','Hut'),(13,'Laterne der Wissensspuren','HandSlot','Laterne')]
def reward():
    return [b.set('Meldung',''),b.iff(both(lt('Besuch',33),b.eq(item('BeuteMarke',v('Besuch')),0)),[
        b.replace('BeuteMarke',v('Besuch'),1),
        *[b.iff(both(eq('Art',f),not_(b.contains('Beute',name))),[b.add('Beute',name),b.iff(eq(slot,'leer'),[b.set(slot,short)]),b.set('Meldung',' · '+short+' erhalten')]) for f,name,slot,short in GEAR]
    ])]
def honig(n):
    return [b.change('Honig',-n),b.set('HonigGenutzt',1)]
def allowed_honey(n):
    return both(eq('HonigGenutzt',0),b.gt(v('Honig'),n-1))
def example():
    return [*honig(1),*hint_fields(),*note(join('Summse: ',v('Zusatz')))]
def flower_state():
    return [b.set('Blütenlimit',v('Runde')),b.iff(gt('Blütenlimit',len(FLOWERS)),[b.set('Blütenlimit',len(FLOWERS))]),
        b.iff(either(lt('Blüte',1),gt('Blüte',v('Blütenlimit'))),[b.set('Blüte',1)]),
        b.set('Blütenzeichen',item('Blüten',v('Blüte')))]
def hive_scene():
    return [*flower_state(),b.iff(eq('Blüte',1),[b.back('Hain')],[b.dynback(join('Hain ',v('Blüte')))]),
        b.set('Meldung',join('Blüte ',v('Blüte'),' / ',v('Blütenlimit')))]
def hive_loop():
    # Eingabe is the only word buffer; the two display lines are projections.
    def display_word():
        return [b.set('HainZeile1',''),b.set('HainZeile2',''),b.set('I',1),
            b.repeat(b.length(v('Eingabe')),[
                b.iff(lt('I',17),[b.set('HainZeile1',join(v('HainZeile1'),b.letter(v('I'),v('Eingabe'))))],
                    [b.set('HainZeile2',join(v('HainZeile2'),b.letter(v('I'),v('Eingabe'))))]),
                b.change('I',1)]),
            b.showvar('HainZeile1'),b.iff(not_(eq('HainZeile2','')),[b.showvar('HainZeile2')],[b.showvar('HainZeile2',False)])]
    verify=[b.set('Fehlerwort',0),b.set('I',1),
        b.repeat(b.length(v('Eingabe')),[b.iff(not_(b.has(v('Blütenzeichen'),b.letter(v('I'),v('Eingabe')))),[b.set('Fehlerwort',1)]),b.change('I',1)]),
        b.iff(lt('Fehlerwort',1),[
            b.iff(b.lt(b.length(v('Eingabe')),3),[b.set('Meldung','Mindestens 3 Buchstaben.')],[
                b.iff(not_(b.has(v('Eingabe'),b.letter(1,v('Blütenzeichen')))),[b.set('Meldung',join(b.letter(1,v('Blütenzeichen')),' fehlt.'))],[
                    b.iff(b.contains('Gefunden',v('Eingabe')),[b.set('Meldung','Schon gefunden.'),b.set('Eingabe','')],[
                        b.iff(b.contains('Wortliste',v('Eingabe')),[b.set('Punkt',('rep',b.new('data_itemnumoflist',{'ITEM':v('Eingabe')},{'LIST':['Wortliste',lists['Wortliste']]}))),
                            b.add('Gefunden',item('WortAnzeige',v('Punkt'))),b.set('Meldung',join(item('WortAnzeige',v('Punkt')),'! +1 Honig, +1 XP')),
                            b.change('Honig',1),b.change('XP',1),b.change('AnzahlWörter',1),b.play('Honig'),
                            b.set('Pangramm',1),b.set('I',1),b.repeat(7,[b.iff(not_(b.has(v('Eingabe'),b.letter(v('I'),v('Blütenzeichen')))),[b.set('Pangramm',0)]),b.change('I',1)]),
                            b.iff(eq('Pangramm',1),[b.set('Meldung',join('Alle sieben Buchstaben! ',item('WortAnzeige',v('Punkt')),'! +1 Honig, +1 XP')),b.play('Fanfare')]),*levels(),b.set('Eingabe','')],
                            [b.set('Meldung','Nicht in unserer Wortliste – kann stimmen.')])
                    ])
                ])
            ])
        ],[b.set('Meldung','Nur Blütenbuchstaben.')])]
    return [*hud('hive'),b.set('Entdeckt',1),*hive_scene(),b.showvar('AnzahlWörter',False),
        b.showvar('Meldung'),b.showlist('Gefunden'),b.set('Eingabe',''),*display_word(),
        b.set('HainAktion',0),b.set('Phase','Hain'),
        b.until(eq('HainAktion',11),[
            b.set('HainAktion',0),b.waituntil(gt('HainAktion',0)),
            b.iff(both(lt('HainAktion',8),b.lt(b.length(v('Eingabe')),33)),[
                b.iff(b.lt(b.length(v('Eingabe')),32),[b.set('Eingabe',join(v('Eingabe'),b.letter(v('HainAktion'),v('Blütenzeichen'))))])
            ]),
            b.iff(eq('HainAktion',8),[
                b.iff(not_(eq('Eingabe','')),[b.set('HainPuffer',''),b.set('I',1),
                    b.repeat(b.minus(b.length(v('Eingabe')),1),[b.set('HainPuffer',join(v('HainPuffer'),b.letter(v('I'),v('Eingabe')))),b.change('I',1)]),b.set('Eingabe',v('HainPuffer'))])
            ]),
            b.iff(eq('HainAktion',9),[b.set('Eingabe','')]),
            b.iff(eq('HainAktion',10),verify),b.iff(both(eq('HainAktion',12),gt('Blütenlimit',1)),[b.change('Blüte',1),b.set('Eingabe',''),*hive_scene()]),*display_word()
        ]),b.set('Phase','Menü'),b.showlist('Gefunden',False),b.showvar('HainZeile1',False),b.showvar('HainZeile2',False),
        b.set('HainAktion',0),b.set('Meldung','Summse wartet auf weitere Wörter.'),*resume_map()]
def workshop():
    return [b.back('Werkstatt'),b.showlist('Beute',False),b.showvar('Skill',False),
        b.ask('Erste ganze Zahl zwischen 1 und 100:'),
        b.until(both(b.gt(b.ans(),0),b.lt(b.ans(),101),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Ganze Zahl 1–100:')]),b.set('WerkA',b.ans()),
        b.ask('Zweite ganze Zahl zwischen 1 und 100:'),
        b.until(both(b.gt(b.ans(),0),b.lt(b.ans(),101),b.eq(b.ans(),b.round(b.ans()))),[b.ask('Ganze Zahl 1–100:')]),b.set('WerkB',b.ans()),
        *menu('Rechenart',join(v('WerkA'),' und ',v('WerkB'))),b.set('WerkOp',v('MenüWahl')),
        b.iff(eq('WerkOp',1),[b.set('Lösung',b.plus(v('WerkA'),v('WerkB'))),b.set('Text1',join(v('WerkA'),' + ',v('WerkB')))],[b.set('Lösung',b.times(v('WerkA'),v('WerkB'))),b.set('Text1',join(v('WerkA'),' × ',v('WerkB')))]),
        b.ask(join('Deine Aufgabe: ',v('Text1'),' = ?')),
        b.iff(b.eq(b.ans(),v('Lösung')),note('Richtig! Erkläre jemandem deinen Rechenweg.'),note(join('Dein Beispiel ergibt ',v('Lösung'),'. Erkläre den Rechenweg.')))]
def learnbook():
    return [
        *note(join(v('LernVersuche'),' Aufgaben. ',v('LernRichtig'),' richtig, ',v('Korrekturen'),' korrigiert. ',v('AnzahlWörter'),' Wörter gefunden.'))]
def profile_import():
    # Versioned local transfer. Parse and validate everything before any live state write.
    # HR1-XP-class-avatar-skills-unspent-gear-head-hand-feet-mode
    def part(i):return item('Profilteile',i)
    def digits(i,allowed,maxlen,minlen=1):
        return [b.set('ProfilTeil',part(i)),b.iff(either(b.lt(b.length(v('ProfilTeil')),minlen),b.gt(b.length(v('ProfilTeil')),maxlen)),[b.set('ProfilGültig',0)]),
            b.set('ProfilIndex',1),b.repeat(b.length(v('ProfilTeil')),[
                b.iff(not_(b.has(allowed,b.letter(v('ProfilIndex'),v('ProfilTeil')))),[b.set('ProfilGültig',0)]),
                b.change('ProfilIndex',1)])]
    def allowed_slot(i,choices):
        return either(b.eq(part(i),'leer'),*[both(b.eq(part(i),short),b.eq(b.letter(bit,part(7)),'1')) for short,bit in choices])
    validation=[
        b.set('ProfilGültig',1),b.clear('Profilteile'),b.set('ProfilTeil',''),b.set('ProfilIndex',1),
        b.repeat(b.length(v('ProfilEingabe')),[
            b.set('ProfilZeichen',b.letter(v('ProfilIndex'),v('ProfilEingabe'))),
            b.iff(eq('ProfilZeichen','-'),[b.add('Profilteile',v('ProfilTeil')),b.set('ProfilTeil','')],[b.set('ProfilTeil',join(v('ProfilTeil'),v('ProfilZeichen')))]),
            b.change('ProfilIndex',1)]),b.add('Profilteile',v('ProfilTeil')),
        b.iff(not_(either(both(b.eq(b.llen('Profilteile'),11),b.eq(part(1),'HR1')),both(b.eq(b.llen('Profilteile'),12),b.eq(part(1),'HR2')))),[b.set('ProfilGültig',0)]),
        b.iff(eq('ProfilGültig',1),[
            *digits(2,'0123456789',6),*digits(3,'123',1),*digits(4,'123',1),
            *digits(5,'0123',3,3),*digits(6,'0123456789',4),*digits(7,'01',6,6),*digits(11,'12',1),b.iff(b.eq(part(1),'HR2'),digits(12,'012345',1)),
            b.set('ProfilSumme',b.plus(b.letter(1,part(5)),b.plus(b.letter(2,part(5)),b.plus(b.letter(3,part(5)),part(6))))),
            b.iff(not_(both(b.eq(v('ProfilSumme'),b.floor(b.div(part(2),100))),b.lt(part(2),100000),
                allowed_slot(8,[('Brille',1),('Hut',5)]),
                allowed_slot(9,[('Stab',2),('Kompass',3),('Laterne',6)]),
                allowed_slot(10,[('Stiefel',4)]))),[b.set('ProfilGültig',0)])
        ])]
    apply=[b.set('XP',b.plus(part(2),0)),b.set('Stufe',b.plus(1,b.floor(b.div(v('XP'),100)))),
        b.set('Klasse',b.plus(part(3),0)),b.set('Gestalt',b.plus(part(4),0)),
        *[b.set(n,b.plus(b.letter(i,part(5)),0)) for i,n in enumerate(['SkillMathe','SkillSprache','SkillRoute'],1)],
        b.set('Skill',b.plus(part(6),0)),b.clear('Beute'),
        *[b.iff(b.eq(b.letter(i,part(7)),1),[b.add('Beute',name)]) for i,(_,name,_,_) in enumerate(GEAR,1)],
        b.set('KopfSlot',part(8)),b.set('HandSlot',part(9)),b.set('FußSlot',part(10)),b.iff(b.eq(part(1),'HR2'),[b.set('BlockStufe',b.plus(part(12),0))]),b.set('ProfilGeladen',1)]
    return [b.set('ProfilGeladen',0),b.set('ProfilEingabe',''),b.back('Profil'),b.set('Meldung','HR1-Profilcode oder HR2 eingeben (0 = neue Kampagne):'),
        b.until(either(eq('ProfilGeladen',1),eq('ProfilEingabe','0')),[
            b.ask(v('Meldung')),b.set('ProfilEingabe',b.ans()),
            b.iff(not_(eq('ProfilEingabe','0')),[
                b.set('ProfilGültig',0),b.iff(both(b.gt(b.length(v('ProfilEingabe')),20),b.lt(b.length(v('ProfilEingabe')),90)),validation),
                b.iff(eq('ProfilGültig',1),apply,[b.set('Meldung','Profilcode ungültig oder unvollständig. HR1/HR2 oder 0 eingeben:')])
            ])
        ]),b.clear('Profilteile')]
def inventory():
    return [b.set('Phase','Inventar'),*hud('bag'),b.set('HilfeWahl',-1),b.showlist('Beute',False),b.showvar('Skill',False),
        b.until(eq('HilfeWahl',0),[
            b.set('MenüErlaubt','|0|8|9|10|11|'),
            *[b.iff(b.contains('Beute',name),[b.set('MenüErlaubt',join(v('MenüErlaubt'),str(i)+'|'))]) for i,(_,name,_,_) in enumerate(GEAR,1)],
            b.iff(gt('Skill',0),[b.set('MenüErlaubt',join(v('MenüErlaubt'),'7|'))]),
            *menu('Rucksack',join('Kopf: ',v('KopfSlot'),' · Hand: ',v('HandSlot')),join('Füße: ',v('FußSlot'),' · Skillpunkte: ',v('Skill')),allowed=False),
            b.set('HilfeWahl',v('MenüWahl')),
            *[b.iff(both(eq('HilfeWahl',i),b.contains('Beute',name)),[b.set(slot,short)]) for i,(_,name,slot,short) in enumerate(GEAR,1)],
            b.iff(both(eq('HilfeWahl',7),gt('Skill',0)),[
                b.set('MenüErlaubt','|0|'),
                *[b.iff(lt(n,3),[b.set('MenüErlaubt',join(v('MenüErlaubt'),str(i)+'|'))]) for i,n in enumerate(['SkillMathe','SkillSprache','SkillRoute'],1)],
                *menu('Fertigkeit',join('Mathe ',v('SkillMathe'),'/3 · Sprache ',v('SkillSprache'),'/3'),join('Route ',v('SkillRoute'),'/3 · Punkte: ',v('Skill')),allowed=False),
                b.set('J',v('MenüWahl')),
                *[b.iff(both(eq('J',i),lt(n,3)),[b.change(n,1),b.change('Skill',-1)]) for i,n in enumerate(['SkillMathe','SkillSprache','SkillRoute'],1)]
            ]),b.iff(eq('HilfeWahl',8),workshop()),b.iff(eq('HilfeWahl',9),learnbook()),b.iff(eq('HilfeWahl',10),le.practice(globals())),b.iff(eq('HilfeWahl',11),le.profile_menu(globals()))
        ]),*resume_map()]
blockacademy=bm.install(globals())
init_hotseat,handoff=hs.install(globals())
guardian_challenge,guardian_workshop=gd.install(globals())
op.install(globals())
# Reuse native Scratch routines. All share the single game controller.
def install(name,fn,number):
    body=fn()
    b.procedure(name,body,40+(number%3)*510,40+(number//3)*1050)
    return lambda:[b.call(name)]
count_owners=install('Zähle blaue und rote Fahnen',count_owners,1)
levels=install('Aktualisiere Heldenstufe',levels,2)
bfs=install('Berechne erreichbare Stätten',bfs,3)
overview=install('Zeige die Weltkarte',overview,4)
question=install('Stelle eine Lernaufgabe',question,5)
hive_loop=install('Besuche Professorin Summse',hive_loop,6)
inventory=install('Öffne den Rucksack',inventory,7)
# Startup resets mutable lists, never source content. 
main=[b.visible(False),b.clear('Dein Programm'),b.showlist('Dein Programm',False),*[b.showvar(n,False) for n in ('BlockText','BlockStatus','BlockStufe','BlockX','BlockY','BlockZähler','BlockSchalter','BlockLampe')]]
for n in V:main.append(b.set(n,'Start' if n=='Phase' else 0))
for n,values in initial.items():
    if n in ('Besitz','Schutz','Ertrag','BeuteMarke','Gefunden','Beute','FragenBenutzt','Eltern','Distanz','FachBesitz','Warteschlange','Route','FrageZuletzt')+tuple(gd.LISTS):
        main.append(b.clear(n))
        if n=='Besitz':main += [b.repeat(32,[b.add(n,0)]),b.add(n,1),b.add(n,2)]
        elif n in ('Schutz','Ertrag','BeuteMarke')+tuple(gd.LISTS):main.append(b.repeat(34,[b.add(n,0)]))
        elif n=='FrageZuletzt':main.append(b.repeat(len(TASKS),[b.add(n,0)]))
b.procedure('Setze eine neue Partie zurück',main,3900,40,warp=True)
main=[b.call('Setze eine neue Partie zurück',warp=True)]
main += [*hud('start'),*hide_dialog(),b.set('Weiter',0),b.showvar('Text1',False),b.showvar('Text2',False),b.showvar('AnzahlWörter',False),b.showvar('Skill',False),b.showvar('Schritte',False),b.showvar('Schrittlimit',False),b.showvar('Profilcode',False),b.showvar('Meldung',False),b.showvar('Ortsinfo',False),b.showvar('MenüInfo',False),b.showvar('MenüInfo2',False),b.showvar('HainZeile1',False),b.showvar('HainZeile2',False),b.showlist('Gefunden',False),b.showlist('Beute',False),b.set('Runde',1),b.set('Blüte',1),b.set('Partei',1),b.set('Startpartei',1),b.showvar('AmZug',False),b.set('Stufe',1),b.set('Lernprofil',2),b.set('Musik',1),b.set('Held','Morgenfeder'),b.set('Gestalt',1),b.set('Klasse',1),b.set('KopfSlot','leer'),b.set('HandSlot','leer'),b.set('FußSlot','leer'),b.set('BOrt',33),b.set('ROrt',34),
    *reset_pos('BX','BY','BOrt'),*reset_pos('RX','RY','ROrt'),*menu('Start'),b.set('Modus',v('MenüWahl')),b.iff(eq('Modus',1),[b.set('Schnellstart',1)]),b.iff(eq('Modus',4),[b.set('Modus',1)]),b.iff(gt('Modus',4),[b.set('Hotseat',1),b.change('Modus',-4)]),b.iff(eq('Modus',3),[b.set('Modus',2),*profile_import()]),b.iff(eq('Modus',1),[b.set('Limit',4),b.replace('Besitz',3,1),b.replace('Besitz',4,1),b.replace('Besitz',5,2),b.replace('Besitz',6,2),*[b.replace('Schutz',i,1) for i in (3,4,5,6)],b.set('BOrt',4),b.set('ROrt',5),*reset_pos('BX','BY','BOrt'),*reset_pos('RX','RY','ROrt'),*count_owners()],[b.set('Limit',24)]),
    b.iff(eq('ProfilGeladen',1),hero_select(True),[b.iff(eq('Schnellstart',0),hero_select())]),
    b.iff(eq('Hotseat',1),[*init_hotseat(),*handoff()]),b.iff(eq('Modus',1),[*note('Erobere Orte mit Wissen. Die Buchstabiene am Kartenrand kannst du jederzeit besuchen – ohne Zugverlust.')],[*note('Wähle eine helle Stätte. Die Buchstabiene am Kartenrand kannst du jederzeit besuchen – ohne Zugverlust.')]),b.set('Meldung','Wähle eine Stätte. Dein Gegner wartet.'),b.set('Ortsinfo','Stätte · Biene · CODE'),*overview()]
# One player map interaction loop. Special selection 35 Hain, 36 bag, 37 view.
turn=[b.set('Auswahl',0),b.waituntil(gt('Auswahl',0)),b.set('Phase','Menü'),b.showvar('Meldung',False),b.showvar('Ortsinfo',False),b.showvar('AmZug',False),
      b.iff(eq('Auswahl',40),guardian_workshop(),[b.iff(both(eq('Auswahl',39),eq('Hotseat',1)),[*menu('Passen'),b.iff(eq('MenüWahl',1),[b.set('Phase','Gegenzug')],overview())],[b.iff(eq('Auswahl',35),hive_loop(),[b.iff(eq('Auswahl',36),inventory(),[b.iff(eq('Auswahl',38),[*blockacademy(),*overview()],[
        b.iff(eq('Auswahl',37),[b.iff(eq('Ansicht',0),[b.set('Ansicht',1),b.iff(eq('Partei',1),refresh_page('BX','BY'),refresh_page('RX','RY'))],[b.set('Ansicht',0),b.set('Seite',1),b.back('Übersicht')]),b.set('Phase','Karte'),b.showvar('Meldung'),b.iff(eq('Ansicht',0),[b.showvar('Ortsinfo')],[b.showvar('Ortsinfo',False)]),b.iff(eq('Hotseat',1),[b.showvar('AmZug'),b.showvar('Meldung',False)])],[
            b.set('Besuch',v('Auswahl')),b.set('Besitzer',item('Besitz',v('Besuch'))),
            b.iff(eq('Besitzer',v('Partei')),[
                b.iff(both(lt('Besuch',33),eq('BlockAbschluss',1),eq('BlockSchutzgeistbonus',0),eq('HonigGenutzt',0),b.eq(item('Schutz',v('Besuch')),1)),[
                    *menu('SchutzgeistCode',item('Namen',v('Besuch')),'Einmal pro Karte'),
                    b.iff(eq('MenüWahl',1),[b.set('BlockSchutzgeistbonus',1),b.set('HonigGenutzt',1),b.replace('Schutz',v('Besuch'),2)])
                ],[b.iff(both(lt('Besuch',33),allowed_honey(3),b.eq(item('Schutz',v('Besuch')),1)),[
                    *menu('SchutzgeistHonig',item('Namen',v('Besuch')),'Einmal je Runde'),
                    b.iff(eq('MenüWahl',1),[*honig(3),b.replace('Schutz',v('Besuch'),2)])
                ],[*active_start(),b.set('Ziel',v('Besuch')),*bfs(),b.iff(b.gt(item('Eltern',v('Besuch')),0),[*active_route(),*active_arrival()],[*note('Diese eigene Stätte ist durch fremdes Gebiet abgetrennt.')])])]),*overview()
            ],[
                *active_start(),b.set('Ziel',v('Besuch')),*subject_count(v('Partei')),*bfs(),
                b.iff(both(b.gt(item('Eltern',v('Besuch')),0),either(lt('Besuch',33),active_siege())),[
                    *active_route(),
                    b.set('Phase','Briefing'),b.set('Schutzgeist',item('Schutz',v('Besuch'))),b.iff(gt('Besitzer',0),[b.iff(eq('Schutzgeist',0),[b.set('Schutzgeist',1)])]),
                    b.set('Extra',0),b.set('HilfeWahl',0),b.set('Art',item('Typ',v('Besuch'))),b.set('BlockDuell',0),b.set('BlockFach',0),b.set('BlockLetzteProbe',0),b.set('GeistVorA',0),b.set('GeistVorB',0),b.set('GeistVariante',0),b.iff(b.gt(b.length(item('Geist am Ort',v('Besuch'))),9),[b.set('GeistVariante',b.rand(0,3))]),
                    *[b.iff(eq('Art',f),[b.set('BlockFach',n)]) for f,n in [(16,2),(2,3),(13,4),(5,5)]],
                    b.iff(both(is_math(),gt('SkillMathe',1)),[b.set('Extra',b.minus(v('SkillMathe'),1))]),b.iff(both(is_language(),gt('SkillSprache',1)),[b.set('Extra',b.minus(v('SkillSprache'),1))]),
                    b.iff(both(eq('HandSlot','Stab'),is_math(),lt('Extra',2)),[b.change('Extra',1)]),
                    b.iff(both(eq('KopfSlot','Hut'),eq('Art',8),lt('Extra',2)),[b.change('Extra',1)]),
                    b.iff(both(eq('HandSlot','Laterne'),gt('Art',8),lt('Art',14),lt('Extra',2)),[b.change('Extra',1)]),
                    b.set('Anzahl',b.plus(3,v('Schutzgeist'))),b.iff(eq('Modus',1),[b.change('Anzahl',-1)]),
                    b.iff(gt('Besuch',32),[b.set('Anzahl',5),b.set('Schutzgeist',1)]),b.set('Bedarf',b.minus(v('Anzahl'),1)),*hud('briefing'),
                    b.until(either(eq('HilfeWahl',1),eq('HilfeWahl',2)),[
                        b.set('MenüErlaubt','|1|2|'),
                        b.iff(allowed_honey(1),[b.set('MenüErlaubt',join(v('MenüErlaubt'),'3|'))]),
                        b.iff(both(allowed_honey(2),lt('Extra',2)),[b.set('MenüErlaubt',join(v('MenüErlaubt'),'4|'))]),
                        b.iff(both(gt('BlockFach',0),not_(b.gt(v('BlockFach'),v('BlockStufe'))),not_(b.gt(b.length(item('Geist am Ort',v('Besuch'))),3))),[b.set('MenüErlaubt',join(v('MenüErlaubt'),'5|'))]),
                        *menu('Briefing',item('Namen',v('Besuch')),join(v('Bedarf'),' von ',v('Anzahl'),' richtig · Korrekturen: ',b.plus(v('Extra'),1)),allowed=False),
                        b.set('HilfeWahl',v('MenüWahl')),
                        b.iff(eq('HilfeWahl',5),[b.set('BlockDuell',1),b.set('HilfeWahl',1)]),
                        b.iff(both(eq('HilfeWahl',3),allowed_honey(1)),example()),
                        b.iff(both(eq('HilfeWahl',4),allowed_honey(2),lt('Extra',2)),[*honig(2),b.change('Extra',1)])
                    ]),
                    b.showvar('Meldung',False),b.iff(eq('HilfeWahl',2),[*active_reset(),*overview()],[
                        b.set('Phase','Aufgabe'),b.set('Gewonnen',0),b.set('Treffer',0),b.set('Reparatur',0),b.clear('FragenBenutzt'),
                        b.set('Art',item('Typ',v('Besuch'))),b.set('EndeIndex',1),
                        b.repeat(v('Anzahl'),[
                            b.iff(gt('Besuch',32),[b.set('Art',0)]),*question(),
                            b.iff(eq('AntwortOK',0),[b.iff(lt('Reparatur',b.plus(1,v('Extra'))),[
                                b.change('Reparatur',1),*question(),b.iff(eq('AntwortOK',1),[b.change('Korrekturen',1)])])]),
                            b.iff(eq('AntwortOK',1),[b.change('Treffer',1),b.iff(both(lt('Besuch',33),b.lt(item('Ertrag',v('Besuch')),30)),[b.change('XP',10),b.replace('Ertrag',v('Besuch'),b.plus(item('Ertrag',v('Besuch')),10)),*levels()])]),b.change('EndeIndex',1)
                        ]),
                        b.set('Phase','Auflösung'),b.iff(b.gt(v('Treffer'),b.minus(v('Bedarf'),1)),[
                            b.replace('Besitz',v('Besuch'),v('Partei')),*gd.clear(globals(),'Besuch'),b.replace('Schutz',v('Besuch'),1),*active_arrival(),b.iff(eq('Partei',1),[b.iff(eq('ROrt',v('Besuch')),retreat(2,'ROrt','RX','RY'))],[b.iff(eq('BOrt',v('Besuch')),retreat(1,'BOrt','BX','BY'))]),b.set('Gewonnen',1),b.play('Fanfare'),*count_owners(),*reward(),
                            b.iff(gt('Besuch',32),[b.set('Sieg',v('Partei'))],[*report(join('Erobert: ',item('Namen',v('Besuch')),'!',v('Meldung')))])
                        ],[
                            *active_reset(),b.iff(eq('Schutzgeist',2),[b.replace('Schutz',v('Besuch'),1)]),*report(join('Rückzug. Noch nicht erobert: ',v('Treffer'),'/',v('Anzahl'),'. XP bleiben.'))
                        ]),*count_owners(),b.set('Phase','Gegenzug')
                    ])
                ],[*note('Dieser Ort ist derzeit nicht erreichbar. Nimm zuerst eine Stätte auf dem Weg ein.'),*overview()])
            ])
        ])
      ])])])])])]
def enemy_guard_attempt():
    # Limited real arithmetic solver for custom guardians: no access to the answer key.
    # Brokkolbert handles one operation, but overlooks the final addition in two-step rules.
    return [b.call('Eigener Schutzgeist erzeugt Aufgabe'),b.iff(eq('GeistOp',1),[b.set('GeistAntwort',b.plus(v('GeistA'),v('GeistB')))],[b.set('GeistAntwort',b.times(v('GeistA'),v('GeistB')))]),
        b.set('Meldung',join('Brokkolbert antwortet: ',v('GeistAntwort'))),b.showvar('Meldung'),b.wait(2.5),b.call('Eigener Schutzgeist prüft Antwort'),
        b.iff(eq('AntwortOK',1),[b.set('Meldung','Richtig!')],[b.set('Meldung',join('Falsch! Lösung: ',v('Lösung')))]),b.wait(1.8),b.showvar('Meldung',False),b.set('Phase','Gegnerprüfung')]
def enemy_attempt():
    return [b.set('Art',item('Typ',v('Besuch'))),b.iff(both(eq('EndeIndex',1),b.eq(b.length(item('Geist am Ort',v('Besuch'))),9)),enemy_guard_attempt(),[
        b.call('Erzeuge eine Standardaufgabe'),*question_art(),b.call('Brokkolbert gibt eine Antwort'),b.set('Meldung',join('Brokkolbert antwortet: ',v('AntwortText'))),b.showvar('Meldung'),b.wait(2.4),b.call('Prüfe eine Standardantwort'),*hide_dialog(),b.showvar('Text1',False),b.showvar('Text2',False),b.iff(eq('AntwortOK',1),[b.set('Meldung','Richtig!')],[b.set('Meldung',join('Falsch! Lösung: ',v('Lösung')))]),b.wait(1.2),b.showvar('Meldung',False)
    ]),b.change('GegnerVersuche',1),b.iff(eq('AntwortOK',1),[b.change('GegnerRichtig',1)])]
# Enemy decision: same BFS; legal frontier target. neutral preference with distance and random tie break.
enemy=[b.set('Akteur',2),b.set('Start',v('ROrt')),*subject_count(2),*bfs(),b.set('BestWert',-1000),b.set('BestZiel',0),b.set('I',1),
    b.repeat(34,[
        b.iff(both(b.gt(item('Eltern',v('I')),0),not_(b.eq(item('Besitz',v('I')),2)),either(lt('I',33),both(eq('I',33),can_siege(2)))),[
            b.set('Zielwert',b.rand(0,5)),b.iff(b.eq(item('Besitz',v('I')),0),[b.change('Zielwert',26)],[b.change('Zielwert',18)]),
            b.iff(eq('I',33),[b.change('Zielwert',60)]),
            b.change('Zielwert',b.times(-3,item('Distanz',v('I')))),
            b.change('Zielwert',b.times(.18,b.minus(64,item('X',v('I'))))),
            b.iff(either(eq('I',4),eq('I',5),eq('I',20),eq('I',21)),[b.change('Zielwert',8)]),
            b.iff(both(b.gt(item('FachID',v('I')),0),b.lt(item('FachID',v('I')),5),b.eq(item('FachBesitz',item('FachID',v('I'))),0)),[b.change('Zielwert',10)]),
            b.iff(b.eq(item('Schutz',v('I')),2),[b.change('Zielwert',-9)]),
            b.iff(eq('I',v('ROrt')),[b.change('Zielwert',-6)]),
            b.iff(b.gt(v('Zielwert'),v('BestWert')),[b.set('BestWert',v('Zielwert')),b.set('BestZiel',v('I'))])
        ]),b.change('I',1)]),
    b.iff(gt('BestZiel',0),[
        b.set('Ziel',v('BestZiel')),b.set('Phase','Reise Rot'),*route('RX','RY'),b.set('Besitzer',item('Besitz',v('Ziel'))),b.set('Schutzgeist',item('Schutz',v('Ziel'))),
        b.set('Phase','Gegnerprüfung'),b.set('Gewonnen',0),
        b.iff(both(gt('Besitzer',0),eq('Schutzgeist',0)),[b.set('Schutzgeist',1)]),
        b.set('Anzahl',b.plus(3,v('Schutzgeist'))),b.iff(eq('Modus',1),[b.change('Anzahl',-1)]),b.iff(eq('Ziel',33),[b.set('Anzahl',5),b.set('Schutzgeist',1)]),
        b.set('Treffer',0),b.set('Reparatur',0),b.set('EndeIndex',1),b.set('Besuch',v('Ziel')),b.set('GeistVorA',0),b.set('GeistVorB',0),b.set('GeistVariante',0),b.clear('FragenBenutzt'),
        b.repeat(v('Anzahl'),[*enemy_attempt(),b.iff(eq('AntwortOK',0),[b.iff(eq('Reparatur',0),[b.set('Reparatur',1),*enemy_attempt()])]),b.iff(eq('AntwortOK',1),[b.change('Treffer',1)]),b.change('EndeIndex',1)]),
        b.iff(b.gt(v('Treffer'),b.minus(v('Anzahl'),2)),[b.set('Gewonnen',1)]),
        b.iff(eq('Gewonnen',1),[b.replace('Besitz',v('Ziel'),2),*gd.clear(globals(),'Ziel'),b.replace('Schutz',v('Ziel'),1),b.set('ROrt',v('Ziel')),b.iff(eq('BOrt',v('Ziel')),retreat(1,'BOrt','BX','BY')),b.iff(eq('Ziel',33),[b.set('Sieg',2)]),*count_owners(),
            *report(join('Rot erobert: ',item('Namen',v('Ziel')),'!'))],
            [*reset_pos('RX','RY','ROrt'),b.iff(eq('Schutzgeist',2),[b.replace('Schutz',v('Ziel'),1)]),*report(join('Schutzgeist hält: ',item('Namen',v('Ziel')),'!'))])
    ],[*report('Brokkolbert findet keinen erreichbaren Ort.')]),
    *count_owners(),b.iff(both(eq('Sieg',0),either(eq('Blau',32),eq('Rot',32),not_(lt('Runde',v('Limit'))))),[
        b.iff(b.gt(v('Blau'),v('Rot')),[b.set('Sieg',1)],[b.iff(b.lt(v('Blau'),v('Rot')),[b.set('Sieg',2)],[b.set('Sieg',3)])])]),
    b.change('Runde',1),b.set('HonigGenutzt',0),*overview()]
b.procedure('Zeilen für den Dialog umbrechen',dialog_lines_body(),1550,3190,warp=True)
b.procedure('Spiele den menschlichen Zug',turn,550,3190)
b.procedure('Spiele Brokkolberts Zug',enemy,1060,3190)
def hotseat_next():
    return [b.set('HonigGenutzt',0),b.iff(not_(eq('Partei',v('Startpartei'))),[
        b.iff(either(eq('Blau',32),eq('Rot',32),not_(lt('Runde',v('Limit')))),[
            b.iff(b.gt(v('Blau'),v('Rot')),[b.set('Sieg',1)],[b.iff(b.lt(v('Blau'),v('Rot')),[b.set('Sieg',2)],[b.set('Sieg',3)])])]),
        b.change('Runde',1)]),
        b.iff(eq('Sieg',0),[b.call('Wechsle die aktive Partei'),*handoff(),*overview()])]
b.procedure('Hotseat Zugwechsel',hotseat_next(),3400,1500)
main += [b.until(gt('Sieg',0),[
    b.call('Spiele den menschlichen Zug'),b.iff(both(eq('Phase','Gegenzug'),eq('Sieg',0)),[b.iff(eq('Hotseat',1),[b.call('Hotseat Zugwechsel')],[b.call('Spiele Brokkolberts Zug')])])
 ]),*hud('end'),b.showvar('Meldung',False),b.showvar('Ortsinfo',False),b.showvar('AmZug',False),b.showlist('Beute',False),
# Compact, human-readable, versioned export. No private name, no hidden server.
]
profile_export=[b.set('Profilcode',join('HR1-',v('XP'),'-',v('Klasse'),'-',v('Gestalt'),'-',v('SkillMathe'),v('SkillSprache'),v('SkillRoute'),'-',v('Skill'),'-')),
*[b.iff(b.contains('Beute',name),[b.set('Profilcode',join(v('Profilcode'),'1'))],[b.set('Profilcode',join(v('Profilcode'),'0'))]) for _,name,_,_ in GEAR],
b.set('Profilcode',join(v('Profilcode'),'-',v('KopfSlot'),'-',v('HandSlot'),'-',v('FußSlot'),'-',v('Modus'))),
b.iff(gt('BlockStufe',0),[b.set('ProfilTeil','HR2'),b.set('ProfilIndex',4),b.repeat(b.minus(b.length(v('Profilcode')),3),[b.set('ProfilTeil',join(v('ProfilTeil'),b.letter(v('ProfilIndex'),v('Profilcode')))),b.change('ProfilIndex',1)]),b.set('Profilcode',join(v('ProfilTeil'),'-',v('BlockStufe')))]),
]
b.procedure('Zeige das Heldenprofil',profile_export,3400,2400)
def save_party_profile():
    return [b.call('Zeige das Heldenprofil'),b.iff(eq('Partei',1),[b.set('ProfilBlau',v('Profilcode')),b.set('ErgebnisBlau',join('Blau: ',v('XP'),' XP, ',v('LernRichtig'),' richtig.'))],[b.set('ProfilRot',v('Profilcode')),b.set('ErgebnisRot',join('Rot: ',v('XP'),' XP, ',v('LernRichtig'),' richtig.'))])]
main += [b.set('ProfilSichtbar',0),b.showvar('Profilcode',False),b.iff(eq('Hotseat',1),[*save_party_profile(),b.call('Wechsle die aktive Partei'),*save_party_profile(),b.call('Wechsle die aktive Partei'),b.back('Mehrspieler Ende'),b.iff(eq('Sieg',3),[b.set('Meldung','Unentschieden.')],[b.iff(eq('Sieg',1),[b.set('Meldung','Blau gewinnt!')],[b.set('Meldung','Rot gewinnt!')])]),*dialog_lines(join(v('Meldung'),' ',v('ErgebnisBlau'),' ',v('ErgebnisRot')))], [b.call('Zeige das Heldenprofil'),b.dynback(join('Finale ',v('Sieg'))),*dialog_lines(join(v('LernRichtig'),' richtige Antworten. ',v('Korrekturen'),' Korrekturen. ',v('AnzahlWörter'),' Wörter gefunden. ',v('XP'),' XP gesammelt.'))]),b.set('Phase','Ende')]
b.hat('event_whenflagclicked',main)
# Keyboard and touch navigation share exactly the same boundary checks.
PAN=[('left arrow',-1,'←'),('up arrow',-4,'↑'),('down arrow',4,'↓'),('right arrow',1,'→')]
def pan_ready(bb,key):
    page=lambda:bb.var('Seite')
    checks={
        'left arrow':lambda:bb.gt(bb.mod(bb.minus(page(),2),4),0),
        'right arrow':lambda:bb.lt(bb.mod(bb.minus(page(),2),4),3),
        'up arrow':lambda:bb.gt(page(),5),
        'down arrow':lambda:bb.lt(page(),14)
    }
    return bb.both(bb.eq(bb.var('Phase'),'Karte'),bb.both(bb.eq(bb.var('Auswahl'),0),bb.both(bb.eq(bb.var('Ansicht'),1),checks[key]())))
def pan_action(bb,key,delta):
    return [bb.iff(pan_ready(bb,key),[bb.change('Seite',delta),bb.dynback(bb.var('Seite'))])]
for key,delta,label in PAN:
    b.hat('event_whenkeypressed',pan_action(b,key,delta),400,900,{'KEY_OPTION':[key,None]})
# Selection shortcuts write only the input mailbox; no ownership/rules mutation.
for key,val in [('1',1),('2',2),('3',3),('h',-1)]:
    b.hat('event_whenkeypressed',[b.iff(both(eq('Phase','Auswahlfrage'),eq('KlickAntwort',0)),[b.set('KlickAntwort',val)])],400,1000,{'KEY_OPTION':[key,None]})
b.hat('event_whenkeypressed',[b.iff(eq('Musik',1),[b.set('Musik',0)],[b.set('Musik',1)])],420,1100,{'KEY_OPTION':['m',None]})
# Map rendering and input sprites: no ownership writes. View is pure projection.
def is_map(bb):return bb.either(bb.eq(bb.var('Phase'),'Karte'),bb.either(bb.eq(bb.var('Phase'),'Kartenmeldung'),bb.either(bb.eq(bb.var('Phase'),'Reise Blau'),bb.eq(bb.var('Phase'),'Reise Rot'))))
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
            q.iff(q.gt(q.length(q.item('Geist am Ort',i)),3),[q.iff(q.eq(boost(),2),[q.dynco(q.join(owner(),'-1-w'))],[q.dynco(q.join(owner(),'-0-w'))])],[q.iff(q.eq(boost(),2),[q.dynco(q.join(owner(),'-1'))],[q.dynco(q.join(owner(),'-0'))])]),
            q.iff(q.eq(q.var('Phase'),'Karte'),[
                q.iff(q.gt(q.item('Eltern',i),0),[q.new('looks_seteffectto',{'VALUE':8},{'EFFECT':['BRIGHTNESS',None]})],[q.new('looks_seteffectto',{'VALUE':-22},{'EFFECT':['BRIGHTNESS',None]})]),
                q.iff(q.bool('sensing_touchingobject',TOUCHINGOBJECTMENU=q.menu('sensing_touchingobjectmenu','TOUCHINGOBJECTMENU','_mouse_')),[q.set('Ortsinfo',q.join(q.item('Namen',i),q.join(' · Schutzgeist ',boost())))])
            ],[q.new('looks_cleargraphiceffects')]),q.visible(True)
        ],[q.visible(False)]),q.wait(.05)
    ])])
    q.hat('event_whenthisspriteclicked',[q.iff(q.both(q.eq(q.var('Phase'),'Karte'),q.eq(q.var('Auswahl'),0)),[q.set('Auswahl',i)])],400,40)
    targets.append(sprite(names[i-1],q,[landmark(i,o,g) for o in range(3) for g in (False,True)]+([landmark(i,o,g,True) for o in (1,2) for g in (False,True)] if types[i-1] in (2,*range(6,16)) else []),layer=i+1))
for side,x,y,co,name in [(1,'BX','BY',hero_cost,'Held'),(2,'RX','RY',[enemy_cost]+red_cost,'Baron Brokkolbert')]:
    q=B();xx=lambda:q.var(x);yy=lambda:q.var(y)
    q.hat('event_whenflagclicked',[q.visible(False),q.forever([
        q.iff(q.both(is_map(q),in_page(q,xx,yy)),[
            *draw_coord(q,xx,yy),q.iff(q.eq(q.var('Ansicht'),0),[q.new('looks_setsizeto',{'SIZE':38})],[q.new('looks_setsizeto',{'SIZE':58})]),
            q.iff(q.eq(q.var('Hotseat'),1),[q.iff(q.eq(q.var('Partei'),side),[q.dynco(q.join('',q.var('Gestalt')))],[q.dynco(q.join('',q.item('Andere Werte',hs.PERSONAL.index('Gestalt')+1)))])],([q.dynco(q.join('',q.var('Gestalt')))] if side==1 else [q.dynco(1)])),q.visible(True)
        ],[q.visible(False)]),q.wait(.035)])])
    targets.append(sprite(name,q,co,layer=40+side))
# Physical landmark for the exclusive word garden, close to the home castle.
q=B()
bee_body=circle(25,25,23,'#f5de93','#8c784c')+'<ellipse cx="17" cy="15" rx="9" ry="13" fill="#c6e1e9"/><ellipse cx="34" cy="15" rx="9" ry="13" fill="#c6e1e9"/><ellipse cx="25" cy="30" rx="17" ry="12" fill="#edb94e" stroke="#675740" stroke-width="2"/><path d="M17 20V40M29 19V41" stroke="#675740" stroke-width="5"/><circle cx="40" cy="27" r="2" fill="#263946"/>'
bee=asset('Summse',svg(50,50,bee_body),25,25)
q.hat('event_whenflagclicked',[q.visible(False),q.forever([
    q.iff(q.both(is_map(q),in_page(q,lambda:7,lambda:11)),[*draw_coord(q,lambda:7,lambda:11),
        q.iff(q.eq(q.var('Ansicht'),0),[q.new('looks_setsizeto',{'SIZE':55})],[q.new('looks_setsizeto',{'SIZE':80})]),q.visible(True)],[q.visible(False)]),q.wait(.05)])])
q.hat('event_whenthisspriteclicked',[q.iff(q.both(q.eq(q.var('Phase'),'Karte'),q.eq(q.var('Auswahl'),0)),[q.set('Auswahl',35)])],400,40)
targets.append(sprite('Buchstabenhain',q,bee,layer=43))
q=B()
q.hat('event_whenflagclicked',[q.visible(False),q.forever([q.iff(q.eq(q.var('Phase'),'Parcours'),[q.go(q.plus(-144,q.times(48,q.minus(q.var('PX'),1))),q.minus(74,q.times(40,q.minus(q.var('PY'),1)))),q.new('looks_setsizeto',{'SIZE':72}),q.visible(True)],[q.visible(False)]),q.wait(.025)])])
targets.append(sprite('Paketgans',q,hero_art('Postgans','#d0a252',3),layer=44))
# The map and touch garden project the same selected flower; no separate letter state.
q=B()
mini_costumes=[]
for flower,(letters,_,_) in enumerate(FLOWERS,1):
    mini=rect(1,1,44,142,'#3b5147',6,'#d7c58b')+txt(23,14,'BIENE '+str(flower),9,'#f8d77f',700,'middle')
    mini+=rect(9,20,28,25,'#f0be4d',5,'#a88034')+txt(23,38,letters[0],19,'#4d4934',700,'middle')
    for i,l in enumerate(letters[1:]):
        x=4+(i%2)*20;y=49+(i//2)*23
        mini+=rect(x,y,18,21,'#f3e7b6',4,'#ac9453')+txt(x+9,y+15,l,14,'#4d4934',700,'middle')
    mini+=txt(23,126,f'{letters[0]} ist Pflicht',7.4,'#fff2d6',600,'middle')+txt(23,138,'Antippen',8,'#f8d77f',700,'middle')
    mini_costumes.append(asset('Blüte '+str(flower),svg(46,144,mini),23,72))
q.hat('event_whenflagclicked',[q.go(-216,52),q.forever([q.iff(is_map(q),[q.dynco(q.join('Blüte ',q.var('Blüte'))),q.visible(True)],[q.visible(False)]),q.wait(.025)])])
q.hat('event_whenthisspriteclicked',[q.iff(q.both(q.eq(q.var('Phase'),'Karte'),q.eq(q.var('Auswahl'),0)),[q.set('Auswahl',35)])],400,40)
targets.append(sprite('HAIN',q,mini_costumes,layer=85))
for i,(label,col,y) in enumerate([('BEUTE','#695d86',40),('KARTE','#4b7480',-5),('CODE','#517a82',-50),('PASS','#8b6954',-95),('GEIST','#9b7a46',-140)],36):
    q=B()
    q.hat('event_whenflagclicked',[q.go(216,y),q.forever([q.visible(False),q.iff(q.both(q.eq(q.var('Phase'),'Karte'),q.eq(q.var('Hotseat'),1)) if i==39 else q.eq(q.var('Phase'),'Karte'),[q.visible(True),q.wait(.05)],[q.wait(.05)])])])
    q.hat('event_whenthisspriteclicked',[q.iff(q.both(q.eq(q.var('Phase'),'Karte'),q.eq(q.var('Auswahl'),0)),[q.set('Auswahl',i)])],400,40)
    targets.append(sprite(label,q,control_art(label,label,col),layer=50+i))
# Region panning and music also work on tablets without a keyboard.
for i,(key,delta,label) in enumerate(PAN):
    q=B();art=asset(label,svg(35,25,rect(1,1,33,23,'#456572',5,'#c6a864')+txt(17.5,18,label,18,'#fff2d6',700,'middle')),17.5,12.5)
    q.hat('event_whenflagclicked',[q.go(78+i*38,-166),q.forever([q.iff(pan_ready(q,key),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
    q.hat('event_whenthisspriteclicked',pan_action(q,key,delta),400,40)
    targets.append(sprite('Kartenpfeil '+label,q,art,layer=93+i))
q=B()
q.hat('event_whenflagclicked',[q.go(-216,-95),q.forever([q.iff(q.eq(q.var('Phase'),'Karte'),[
    q.iff(q.eq(q.var('Musik'),1),[q.costume('an')],[q.costume('aus')]),q.visible(True)],[q.visible(False)]),q.wait(.05)])])
q.hat('event_whenthisspriteclicked',[q.iff(q.eq(q.var('Phase'),'Karte'),[q.iff(q.eq(q.var('Musik'),1),[q.set('Musik',0)],[q.set('Musik',1)])])],400,40)
targets.append(sprite('MUSIK',q,[control_art('an','TON AN','#4b7480'),control_art('aus','TON AUS','#695d86')],layer=89))
# Full answer-card hit areas are native sprites; visible gold outline and arrow.
for choice in (1,2,3):
    q=B(); y=180-(165+20+(choice-1)*44)
    art=asset('Wählen',svg(434,40,'<rect x="1" y="1" width="432" height="38" rx="7" fill="#eacb87" fill-opacity=".08" stroke="#d7bb79" stroke-width="1"/><path d="M412 14l9 6l-9 6z" fill="#d7bb79"/>'),217,20)
    q.hat('event_whenflagclicked',[q.go(0,y),q.forever([q.iff(q.eq(q.var('Phase'),'Auswahlfrage'),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
    q.hat('event_whenthisspriteclicked',[q.iff(q.both(q.eq(q.var('Phase'),'Auswahlfrage'),q.eq(q.var('KlickAntwort'),0)),[q.set('KlickAntwort',choice)])],400,40)
    targets.append(sprite('Antwort '+str(choice),q,art,layer=110+choice))
# Visible hint action; the exact same helper is used by H / typed h.
q=B();hint_art=asset('Tipp',svg(112,33,rect(1,1,110,31,'#456572',7,'#c6a864')+txt(56,22,'Tipp',15,'#fff2d6',700,'middle')),56,16.5)
q.hat('event_whenflagclicked',[q.go(165,-147),q.forever([q.iff(q.eq(q.var('Phase'),'Auswahlfrage'),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
q.hat('event_whenthisspriteclicked',[q.iff(q.both(q.eq(q.var('Phase'),'Auswahlfrage'),q.eq(q.var('KlickAntwort'),0)),[q.set('KlickAntwort',-1)])],400,40)
targets.append(sprite('Tipp',q,hint_art,layer=116))
# One native continuation button for feedback and informational screens.
q=B()
button=asset('Weiter',svg(164,39,rect(1,1,162,37,'#e5c27a',8,'#ac9453')+txt(82,25,'Weiter  →',16,'#203744',700,'middle')),82,19.5)
retry=asset('Noch einmal',svg(164,39,rect(1,1,162,37,'#e5c27a',8,'#ac9453')+txt(82,25,'Noch einmal →',15,'#203744',700,'middle')),82,19.5)
start_button=asset('Start',svg(164,39,rect(1,1,162,37,'#e5c27a',8,'#ac9453')+txt(82,25,'Start  →',16,'#203744',700,'middle')),82,19.5)
q.hat('event_whenflagclicked',[q.go(144,-149),q.forever([q.iff(q.eq(q.var('Weiter'),1),[
    q.iff(q.both(q.eq(q.var('Phase'),'Aufgabe'),q.eq(q.letter(1,q.var('AufgabenKey')),'P')),[q.costume('Start')],[q.iff(q.both(q.eq(q.var('Phase'),'Rückmeldung'),q.both(q.eq(q.var('AntwortOK'),0),q.lt(q.var('Reparatur'),q.plus(1,q.var('Extra'))))),[q.costume('Noch einmal')],[q.costume('Weiter')])]),q.visible(True)
],[q.visible(False)]),q.wait(.025)])])
q.hat('event_whenthisspriteclicked',[q.iff(q.eq(q.var('Weiter'),1),[q.set('Weiter',2)])],400,40)
q.hat('event_whenkeypressed',[q.iff(q.eq(q.var('Weiter'),1),[q.set('Weiter',2)])],400,200,{'KEY_OPTION':['space',None]})
targets.append(sprite('Weiter',q,[button,retry,start_button],layer=119))
# Optional export, no further required acknowledgement at the end.
q=B()
code_art=asset('Profilcode',svg(164,39,rect(1,1,162,37,'#e5c27a',8,'#ac9453')+txt(82,25,'Profilcode',16,'#203744',700,'middle')),82,19.5)
q.hat('event_whenflagclicked',[q.go(144,-149),q.forever([q.iff(q.both(q.eq(q.var('Phase'),'Ende'),q.eq(q.var('Hotseat'),0)),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
q.hat('event_whenthisspriteclicked',[q.iff(q.eq(q.var('Phase'),'Ende'),[q.iff(q.eq(q.var('ProfilSichtbar'),0),[q.set('ProfilSichtbar',1),q.showvar('Profilcode')],[q.set('ProfilSichtbar',0),q.showvar('Profilcode',False)])])],400,40)
targets.append(sprite('Profilcode anzeigen',q,code_art,layer=118))
for side,label,x in [(1,'Blau',-114),(2,'Rot',114)]:
    q=B(); art=asset('Profil '+label,svg(190,39,rect(1,1,188,37,'#e5c27a',8,'#ac9453')+txt(95,25,'Profil '+label,16,'#203744',700,'middle')),95,19.5)
    def final_hotseat():return q.both(q.eq(q.var('Phase'),'Ende'),q.eq(q.var('Hotseat'),1))
    q.hat('event_whenflagclicked',[q.go(x,-149),q.forever([q.iff(final_hotseat(),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
    q.hat('event_whenthisspriteclicked',[q.iff(final_hotseat(),[q.iff(q.eq(q.var('ProfilSichtbar'),side),[q.set('ProfilSichtbar',0),q.showvar('Profilcode',False)],[q.set('Profilcode',q.var('Profil'+label)),q.set('ProfilSichtbar',side),q.showvar('Profilcode')])])],400,40)
    targets.append(sprite('Profil '+label,q,art,layer=118))
# Ambient music is independent of the controller and silent while learning.
q=B()
q.hat('event_whenflagclicked',[q.visible(False),q.forever([
    q.iff(q.both(is_map(q),q.eq(q.var('Musik'),1)),[
        q.new('sound_playuntildone',{'SOUND_MENU':q.menu('sound_sounds_menu','SOUND_MENU','Morgenfeder')})]),q.wait(.2)])])
q.hat('event_whenflagclicked',[q.forever([
    q.iff(q.both(is_map(q),q.eq(q.var('Musik'),1)),[q.new('sound_setvolumeto',{'VOLUME':18})],[q.new('sound_setvolumeto',{'VOLUME':0})]),q.wait(.1)])],400,40)
targets.append(sprite('Kartenmusik',q,asset('Musik',svg(1,1,''),0,0),[MUSIC],layer=120))
targets.extend(bm.sprites(globals()))
q=B()
q.hat('event_whenflagclicked',[q.visible(False),q.forever([q.iff(q.eq(q.var('Phase'),'Schutzgeistduell'),[q.go(182,112),q.dynco(q.join('',q.item('Geistform am Ort',q.var('Besuch')))),q.new('looks_setsizeto',{'SIZE':65}),q.visible(True)],[q.visible(False)]),q.wait(.05)])])
targets.append(sprite('Persönlicher Schutzgeist',q,[hero_art(str(i),'#a58cba',i) for i in (1,2,3)],layer=170))
# One sprite per distinct letter, with position/art per flower. The controller
# receives only a validated position; keyboard and touch share the mailbox.
for letter in sorted(set(''.join(f[0] for f in FLOWERS))):
    q=B();positions=[(flower,letters.index(letter)+1) for flower,(letters,_,_) in enumerate(FLOWERS,1) if letter in letters]
    costumes=[asset('Blüte '+str(flower),svg(480,360,hive_cell(pos,letter,*HIVE_POS[pos-1]))) for flower,pos in positions]
    def shown():return q.both(q.eq(q.var('Phase'),'Hain'),q.has(q.var('Blütenzeichen'),letter))
    def action():
        return [q.iff(q.both(shown(),q.eq(q.var('HainAktion'),0)),[
            *[q.iff(q.eq(q.var('Blüte'),flower),[q.set('HainAktion',pos)]) for flower,pos in positions]
        ])]
    q.hat('event_whenflagclicked',[q.go(0,0),q.forever([q.iff(shown(),[q.dynco(q.join('Blüte ',q.var('Blüte'))),q.visible(True)],[q.visible(False)]),q.wait(.025)])])
    q.hat('event_whenthisspriteclicked',action(),400,40)
    q.hat('event_whenkeypressed',action(),400,200,{'KEY_OPTION':[letter.lower(),None]})
    targets.append(sprite('Biene '+letter,q,costumes,layer=195))
for btn in HIVE_CONTROLS:
    value,label=btn[:2];key={8:'left arrow',9:'down arrow',10:'space',11:'0',12:'right arrow'}[value]
    q=B()
    def shown():return q.both(q.eq(q.var('Phase'),'Hain'),q.gt(q.var('Blütenlimit'),1)) if value==12 else q.eq(q.var('Phase'),'Hain')
    def hive_active():return q.both(shown(),q.eq(q.var('HainAktion'),0))
    q.hat('event_whenflagclicked',[q.go(0,0),q.forever([q.iff(shown(),[q.visible(True)],[q.visible(False)]),q.wait(.025)])])
    q.hat('event_whenthisspriteclicked',[q.iff(hive_active(),[q.set('HainAktion',value)])],400,40)
    q.hat('event_whenkeypressed',[q.iff(hive_active(),[q.set('HainAktion',value)])],400,200,{'KEY_OPTION':[key,None]})
    targets.append(sprite('Biene '+label,q,asset(label,svg(480,360,menu_button(btn))),layer=195+value))
# Native menu sprites only publish a validated selection. The controller applies it.
for value in range(16):
    costumes=[asset(kind,svg(480,360,menu_button(btn))) for kind,(_,buttons) in MENUS.items() for btn in buttons if btn[0]==value]
    if not costumes:continue
    q=B()
    def active():return q.both(q.eq(q.var('MenüAktiv'),1),q.both(q.eq(q.var('MenüWahl'),-1),q.has(q.var('MenüErlaubt'),f'|{value}|')))
    q.hat('event_whenflagclicked',[q.go(0,0),q.forever([q.iff(active(),[q.dynco(q.var('MenüArt')),q.visible(True)],[q.visible(False)]),q.wait(.025)])])
    def current():return q.both(active(),q.eq(('rep',q.new('looks_costumenumbername',fields={'NUMBER_NAME':['name',None]})),q.var('MenüArt')))
    q.hat('event_whenthisspriteclicked',[q.iff(current(),[q.set('MenüWahl',value)])],400,40)
    if value<10:q.hat('event_whenkeypressed',[q.iff(current(),[q.set('MenüWahl',value)])],400,200,{'KEY_OPTION':[str(value),None]})
    targets.append(sprite('Menü '+str(value),q,costumes,layer=180+value))
targets.extend(le.sprites(globals()))
stage=dict(isStage=True,name='Stage',variables={id:[n,0] for n,id in vars.items()},lists={lists[n]:[n,initial[n]] for n in L},broadcasts={},blocks={},comments={},currentCostume=0,costumes=backs,sounds=[],volume=80,layerOrder=0,tempo=60,videoTransparency=50,videoState='off',textToSpeechLanguage=None)
monitor=[]
for n,x,y,visible in [('Runde',5,4,False),('Blau',112,4,False),('Rot',220,4,False),('XP',5,4,False),('Stufe',140,4,False),('Honig',360,4,False),('Text1',25,180,False),('Text2',25,210,False),('AnzahlWörter',25,82,False),('Skill',320,105,False),('Schritte',8,26,False),('Schrittlimit',170,26,False),('Profilcode',8,273,False),('Meldung',5,24,False),('AmZug',5,24,False),('Ortsinfo',5,332,False),('BlockStufe',12,290,False),('BlockStatus',10,266,False),('BlockText',10,90,False),('BlockX',10,242,False),('BlockY',140,242,False),('BlockZähler',12,242,False),('BlockSchalter',160,242,False),('BlockLampe',305,242,False)]:
    monitor.append(dict(id=vars[n],mode='default',opcode='data_variable',params={'VARIABLE':n},spriteName=None,value=0,width=0,height=0,x=x,y=y,visible=visible,sliderMin=0,sliderMax=100,isDiscrete=True))
for n,x,y,mode in [('Aufgabe',5,4,'default'),('MenüInfo',25,75,'large'),('MenüInfo2',25,99,'large'),('HainZeile1',170,245,'large'),('HainZeile2',170,272,'large'),('FeedbackLösung',25,104,'large'),*[(n,25,142+i*30,'large') for i,n in enumerate(DIALOG_LINES)]]:
    monitor.append(dict(id=vars[n],mode=mode,opcode='data_variable',params={'VARIABLE':n},spriteName=None,value='',width=0,height=0,x=x,y=y,visible=False,sliderMin=0,sliderMax=100,isDiscrete=True))
monitor.append(dict(id=lists['Gefunden'],mode='list',opcode='data_listcontents',params={'LIST':'Gefunden'},spriteName=None,value=[],width=145,height=165,x=12,y=88,visible=False))
monitor.append(dict(id=lists['Beute'],mode='list',opcode='data_listcontents',params={'LIST':'Beute'},spriteName=None,value=[],width=280,height=108,x=90,y=202,visible=False))
monitor.append(dict(id=lists['Dein Programm'],mode='list',opcode='data_listcontents',params={'LIST':'Dein Programm'},spriteName=None,value=[],width=220,height=148,x=10,y=114,visible=False))
monitor.extend(le.monitors(globals()))
controller=sprite('Spielregie',b,asset('Regie',svg(1,1,''),0,0),SOUNDS,1)
project=dict(targets=[stage,controller]+targets,monitors=monitor,extensions=[],meta=dict(semver='3.0.0',vm='0.2.0',agent='Geistreiche native Scratch generator'))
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
out=ROOT/'Geistreiche.sb3'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    def put(name,data):
        info=zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,data)
    put('project.json',json.dumps(project,ensure_ascii=False,separators=(',',':')))
    for name,data in sorted(assets.items()):put(name,data)
with zipfile.ZipFile(out) as z:assert z.testzip() is None
print(f'{out}: {out.stat().st_size} bytes, {sum(len(t["blocks"]) for t in project["targets"])} blocks, {len(assets)} assets, {len(ALL_WORDS)} words')
print('SHA256',hashlib.sha256(out.read_bytes()).hexdigest())
bm.workshop_project(globals())
