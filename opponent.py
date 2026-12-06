"""Offline opponent: receives the task's public operands/options, never its solution.
One-operation strategies miss some transfer steps. Small operands allow a second step. Unknown choices
are guessed; unknown open questions are honestly left unanswered.
"""
# A small independently authored lexicon of familiar school facts. Matching is
# against actual displayed option text, never the bank's correct option index.
FACTS=[
('Säugetier','Igel'),('Regenwurm','im feuchten Boden'),('Kaulquappe','ein Frosch'),
('Wachsen','Licht und Wasser'),('Fotosynthese','Licht'),('Schwimmhäute','zum Paddeln'),
('Bienen Blüten','für Nektar und Pollen'),('verdunstet','Wasserdampf'),
('0 °C','es kann gefrieren'),('Tag und Nacht','die Drehung der Erde'),
('sichtbare Wolken','Wassertröpfchen oder Eiskristallen'),('Norden','Süden'),
('Kartenlegende','Sie erklärt Kartenzeichen.'),('Land liegt Hamburg','Deutschland'),
('Fluss fließt durch Hamburg','Elbe'),('historische Quelle','ein alter Brief'),
('zeitlich zuerst','gestern'),('Klassenregeln','für ein faires Zusammenleben'),
('elektrischen Strom gut','Kupfer'),('Lampe im einfachen Stromkreis','bei geschlossenem Stromkreis'),
('magnetisch anziehbar','Eisen'),('Hebel','Kraft übertragen'),
('What is an owl','eine Eule'),('Guten Morgen','Good morning'),('grass usually','green'),
("'Apfel'",'apple'),("'left'",'links'),('On the table','auf dem Tisch'),
("'Monday'",'Montag'),("seven o'clock",'7 Uhr'),("'Hund'",'dog'),
("'Milch'",'milk'),("'rechts'",'right'),("'Schule'",'school'),
('behind','hinter'),('Mehrzahl von Maus','Mäuse'),('Häuser','Haus'),
('Schreibweise stimmt','Wasser'),('Frosch ... laut','quakt'),
('Wortfamilie erklärt die Schreibung von Bäume','Baum'),('Berg mit g','Berge'),
('Mondschein','nachts'),('Wer legt mehr hinein','Mia'),('Wer bekommt ihn','Gans'),
('Warum?','Es ist warm.'),('Dunkle Wolken','Regen'),
]
VARS=['GegnerWissen','GegnerVersuche','GegnerRichtig','GegnerFrage']
LISTS=['Fragetext','Option 1','Option 2','Option 3']
def install(g):
    b,v,eq,gt,lt,item,join,both,either,not_=[g[k] for k in ('b','v','eq','gt','lt','item','join','both','either','not_')]
    def answer(x):return b.set('AntwortText',x)
    def hard():return gt('Aufgabenstufe',0)
    # Bounded strategies, expressed only in terms of visible task inputs.
    def math():
        return [
            b.iff(eq('Art',1),[
                b.iff(eq('AltFrage',1),[b.iff(hard(),[b.iff(lt('C',5),[answer(b.plus(b.times(v('A'),1000),b.plus(b.times(v('B'),100),b.times(v('C'),10))))],[answer(b.plus(b.times(v('A'),1000),b.times(v('B'),100)))])],[answer(v('B'))])],
                    [b.iff(hard(),[b.iff(lt('B',7),[answer(b.plus(v('D'),300))],[answer(b.plus(b.times(v('A'),1000),b.plus(b.times(v('B'),100),300)))])],[answer(b.times(b.round(b.div(v('D'),1000)),1000))])])]),
            b.iff(eq('Art',2),[
                b.iff(eq('AltFrage',1),[answer(b.times(v('A'),v('B'))),b.iff(both(hard(),lt('C',5)),[b.change('AntwortText',b.times(-1,v('C')))])],[answer(b.div(v('D'),v('A'))),b.iff(both(hard(),lt('C',4)),[b.change('AntwortText',v('C'))])])]),
            b.iff(eq('Art',3),[
                b.iff(eq('AltFrage',1),[answer(b.times(v('A'),100)),b.iff(both(hard(),lt('B',50)),[b.change('AntwortText',v('B'))])],[
                    b.iff(eq('AltFrage',2),[b.iff(hard(),[b.iff(lt('B',5),[answer(b.minus(1000,v('D')))],[answer(b.minus(1000,b.times(v('A'),100)))])],[answer(b.times(v('A'),60))])],
                        [b.iff(hard(),[b.iff(lt('B',3),[answer(b.div(b.minus(v('D'),v('B')),2))],[answer(b.div(v('D'),2))])],[answer(b.plus(b.times(2,v('A')),v('B')))])])])]),
            b.iff(eq('Art',4),[
                b.iff(eq('AltFrage',1),[b.iff(hard(),[answer(b.times(v('A'),v('B')))],[answer(b.times(2,b.plus(v('A'),v('B'))))])],[answer(b.times(v('A'),v('B'))),b.iff(both(hard(),lt('A',6)),[b.change('AntwortText',-4)])])]),
            b.iff(eq('Art',5),[
                b.iff(eq('AltFrage',1),[b.iff(hard(),[answer(b.plus(v('A'),v('C')))],[answer(b.minus(v('C'),v('A')))])],[answer(b.plus(v('A'),v('C'))),b.iff(both(hard(),lt('B',6)),[b.change('AntwortText',v('B'))])])])]
    def knowledge():
        return [b.set('GegnerWissen',''),b.set('GegnerFrage',item('Fragetext',v('FrageIndex'))),
            *[b.iff(b.has(v('GegnerFrage'),pattern),[b.set('GegnerWissen',fact)]) for pattern,fact in FACTS],
            b.iff(eq('AntwortArt',1),[
                answer(b.rand(1,3)),
                *[b.iff(both(not_(eq('GegnerWissen','')),b.eq(item('Option '+str(i),v('FrageIndex')),v('GegnerWissen'))),[answer(i)]) for i in (1,2,3)]
            ],[b.iff(not_(eq('GegnerWissen','')),[answer(v('GegnerWissen'))],[answer('weiß ich nicht')])])]
    def solve():
        return [answer('weiß ich nicht'),b.iff(lt('Art',6),math(),knowledge())]
    b.procedure('Brokkolbert gibt eine Antwort',solve(),4800,50)
