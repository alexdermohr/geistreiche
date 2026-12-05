"""Static verification of the released Scratch artifact, not a second game engine."""
import hashlib, json, zipfile, collections, xml.etree.ElementTree as ET
from pathlib import Path
from content import WORDS, WORD_DISPLAY, LETTERS
p=Path(__file__).with_name('Hirnreiche.sb3')
with zipfile.ZipFile(p) as z:
    assert z.testzip() is None
    project=json.loads(z.read('project.json'))
    for name in z.namelist():
        if name.endswith('.svg'):ET.fromstring(z.read(name))
    targets=project['targets'];stage=targets[0];data={v[0]:v[1] for v in stage['lists'].values()}
    assert project['extensions']==[]
    for t in targets:
        for a in t['costumes']+t['sounds']:
            assert hashlib.md5(z.read(a['md5ext'])).hexdigest()==a['assetId']
    assert len(data['Namen'])==34 and len(set(data['Namen']))==34
    edges={i:[data['N'+str(j)][i-1] for j in range(1,6) if data['N'+str(j)][i-1]] for i in range(1,35)}
    assert all(i in edges[j] for i,ns in edges.items() for j in ns)
    def distances(start):
        ds={start:0};q=[start]
        for i in q:
            for j in edges[i]:
                if j not in ds:ds[j]=ds[i]+1;q.append(j)
        return ds
    assert len(distances(33))==34 and len(distances(34))==34
    assert distances(33)[34]==7
    assert set(edges[33])=={2,10} and set(edges[34])=={7,15}
    assert [data['Typ'][i-1] for i in edges[33]]==[data['Typ'][i-1] for i in edges[34]]
    assert 5 in edges[4]
    assert data['Wortliste']==WORDS and data['WortAnzeige']==WORD_DISPLAY
    assert set('see ente nett kresse erkennen erraten terrasse'.split())<=set(WORDS)
    assert all(len(w)>=3 and 'e' in w and set(w.upper())<=set(LETTERS) for w in WORDS)
    assert all(a.lower()==b for a,b in zip(WORD_DISPLAY,WORDS))
    assert len(set(WORDS))==len(WORDS)
    assert len(data['FrageLösung'])==len(data['FrageTyp'])==len(data['FrageAlternativen'])==176
    assert all(str(sol)==alt.split('|')[0] for sol,alt in zip(data['FrageLösung'],data['FrageAlternativen']))
    costumes={c['name'] for c in stage['costumes']}
    assert all(f'F{f}-{i}' in costumes for f in range(6,17) for i in range(1,17))
    assert all(f'V{f}-{i}-{hard}' in costumes for f in (3,4,5) for i in range(1,13) for hard in (0,1))
    # Each curated response presents its actual explanation on a native backdrop.
    assert all(f'FB F{f}-{i}-{ok}' in costumes for f in range(6,17) for i in range(1,17) for ok in (0,1))
    for target in [next(t for t in targets if t['name']=='HAIN')]:
        preview=ET.fromstring(z.read(target['costumes'][0]['md5ext']))
        letters=[n.text for n in preview.iter('{http://www.w3.org/2000/svg}text') if n.text in LETTERS and len(n.text)==1]
        assert ''.join(letters)==LETTERS
    assert any(t['name']=='Weiter' for t in targets)
    assert all(any(t['name']=='Menü '+str(i) for t in targets) for i in range(13))
    for letter in LETTERS:
        t=next(t for t in targets if t['name']=='Biene '+letter)
        art=ET.fromstring(z.read(t['costumes'][0]['md5ext']))
        assert [node.text for node in art.iter('{http://www.w3.org/2000/svg}text')]==[letter]
    assert all(any(t['name']=='Kartenpfeil '+arrow for t in targets) for arrow in '←↑↓→')
    assert any(t['name']=='Tipp' for t in targets)
    assert all(f'Block {n}-{p}' in costumes and f'Blocktest {n}-{p}' in costumes for n in range(1,6) for p in range(1,5))
    assert all(f'Blockbeispiel {n}' in costumes for n in range(1,7))
    assert {'Block 6-1','Blocktest 6-1'}<=costumes
    assert data['Dein Programm']==[]
    assert all(data[n]==[0]*34 for n in ('Wache am Ort','Wachname am Ort','Wachform am Ort'))
    assert len(data['BildA'])==len(data['BildB'])==len(data['BildC'])==36
    procs=[b['mutation']['proccode'] for t in targets for b in t['blocks'].values() if b['opcode']=='procedures_prototype']
    assert len(set(procs))==len(procs)==21
    calls=[b['mutation']['proccode'] for t in targets for b in t['blocks'].values() if b['opcode']=='procedures_call']
    assert set(calls)==set(procs)
    print('PASS assets, graph, words, question data, 72 visual scenes, 21 native routines')
    print('blocks',sum(len(t['blocks']) for t in targets),'assets',len(z.namelist())-1,'words',len(WORDS),'castle distance',distances(33)[34])
    print('sha256',hashlib.sha256(p.read_bytes()).hexdigest())
with zipfile.ZipFile(p.with_name('Hirnreiche_Waechterwerkstatt.sb3')) as z:
    assert z.testzip() is None
    w=json.loads(z.read('project.json'))
    assert w['extensions']==[] and len(w['targets'])==7
    assert sum(len(t['blocks']) for t in w['targets'])==146
    for t in w['targets']:
        assert not any(b['opcode']=='procedures_call' for b in t['blocks'].values())
        for a in t['costumes']+t['sounds']:
            assert hashlib.md5(z.read(a['md5ext'])).hexdigest()==a['assetId']
            if a['dataFormat']=='svg':ET.fromstring(z.read(a['md5ext']))
    print('PASS native six-figure workshop, 146 blocks, assets')
