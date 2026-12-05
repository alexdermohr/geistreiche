"""Two human players share the original Scratch controller.
Only the active party's personal variables/lists are live; the other party is
parked in a single inactive slot. Physical positions and map ownership remain
shared and never change perspective. No copy of the game rules.
"""
from guardians import PERSONAL as GUARD_PERSONAL
PERSONAL="""Held Klasse Gestalt XP Stufe Honig HonigGenutzt Skill SkillMathe SkillSprache SkillRoute KopfSlot HandSlot FußSlot Entdeckt AnzahlWörter LernRichtig LernVersuche Korrekturen BlockStufe BlockAbschluss BlockWächterbonus Blüte""".split()+GUARD_PERSONAL
PRIVATE=['Ertrag','BeuteMarke','Gefunden','Beute','FrageZuletzt']
VARS=['Hotseat','Partei','Startpartei','WechselIndex','WechselWert','AmZug']
LISTS=['Andere Werte','Wechselliste']+['Andere '+n for n in PRIVATE]

def install(g):
    b,v,eq,gt,item,join,choose=[g[k] for k in ('b','v','eq','gt','item','join','choose')]
    def swap():
        seq=[b.set('Phase','Übergabe'),b.showvar('AmZug',False)]
        for i,n in enumerate(PERSONAL,1):
            seq += [b.set('WechselWert',v(n)),b.set(n,item('Andere Werte',i)),b.replace('Andere Werte',i,v('WechselWert'))]
        # Variable-length lists: temporary list is empty again at boundary.
        for n in PRIVATE:
            other='Andere '+n
            seq += [b.clear('Wechselliste'),b.set('WechselIndex',1),b.repeat(b.llen(n),[
                b.add('Wechselliste',item(n,v('WechselIndex'))),b.change('WechselIndex',1)]),
                b.clear(n),b.set('WechselIndex',1),b.repeat(b.llen(other),[
                    b.add(n,item(other,v('WechselIndex'))),b.change('WechselIndex',1)]),
                b.clear(other),b.set('WechselIndex',1),b.repeat(b.llen('Wechselliste'),[
                    b.add(other,item('Wechselliste',v('WechselIndex'))),b.change('WechselIndex',1)]),b.clear('Wechselliste')]
        seq += [b.set('Partei',b.minus(3,v('Partei')))]
        return seq
    b.procedure('Wechsle die aktive Partei',swap(),3400,40)
    def initialize():
        defaults={'Held':'Rot','Klasse':1,'Gestalt':1,'Stufe':1,'Blüte':1,'KopfSlot':'leer','HandSlot':'leer','FußSlot':'leer'}
        seq=[b.clear('Andere Werte'),*[b.add('Andere Werte',defaults.get(n,0)) for n in PERSONAL]]
        for n in PRIVATE:
            seq += [b.clear('Andere '+n)]
            if n in ('Ertrag','BeuteMarke','FrageZuletzt'):
                seq += [b.repeat(b.llen(n),[b.add('Andere '+n,0)])]
        return seq+[b.call('Wechsle die aktive Partei'),b.back('Name'),b.ask('Rot: Dein Fantasyname:'),b.set('Held',b.ans()),
            b.back('Gestalt'),*choose('Rot: Gestalt 1 Eule, 2 Waschbär, 3 Gans',[1,2,3]),b.set('Gestalt',b.ans()),
            b.back('Klasse'),*choose('Rot: Klasse 1 Zahlenritter, 2 Wortmagier, 3 Entdecker',[1,2,3]),b.set('Klasse',b.ans()),
            *choose('Wer beginnt? 1 Blau, 2 Rot (bei Wiederholung wechseln)',[1,2]),b.set('Startpartei',b.ans()),
            b.iff(eq('Startpartei',1),[b.call('Wechsle die aktive Partei')])]
    def handoff():
        return [b.set('Phase','Übergabe'),b.set('Auswahl',0),b.showvar('Meldung',False),b.showvar('Ortsinfo',False),b.showvar('AmZug',False),*[b.showvar(n,False) for n in ('XP','Stufe','Honig','Profilcode')],
            b.showlist('Beute',False),b.showlist('Gefunden',False),b.showlist('Dein Programm',False),
            b.back('Übergabe'),b.iff(eq('Partei',1),[b.ask(join('BLAU – ',v('Held'),': Du bist dran. Enter = bereit.') )],[b.ask(join('ROT – ',v('Held'),': Du bist dran. Enter = bereit.'))])]
    return initialize,handoff
