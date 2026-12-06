"""Static verification of the released Scratch artifact, not a second game engine."""
import hashlib, json, zipfile, collections, xml.etree.ElementTree as ET
from pathlib import Path
from content import WORDS, WORD_DISPLAY, LETTERS
from flowers import FLOWERS, ALL_WORDS, ALL_DISPLAY
p=Path(__file__).with_name('Geistreiche.sb3')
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
    assert data['Wortliste']==ALL_WORDS and data['WortAnzeige']==ALL_DISPLAY
    assert len(FLOWERS)==12 and data['Blüten']==[f[0] for f in FLOWERS]
    assert all(len(set(letters))==7 and len({w.lower() for w in words})>=20 and set(pangram.upper())==set(letters) for letters,pangram,words in FLOWERS)
    assert len(ALL_WORDS)==len(set(ALL_WORDS))
    assert set('see ente nett kresse erkennen erraten terrasse'.split())<=set(WORDS)
    assert all(len(w)>=3 and 'e' in w and set(w.upper())<=set(LETTERS) for w in WORDS)
    assert all(a.lower()==b for a,b in zip(WORD_DISPLAY,WORDS))
    assert len(set(WORDS))==len(WORDS)
    assert all(len(data[n])==176 for n in ('Fragetext','Option 1','Option 2','Option 3'))
    assert len(data['FrageLösung'])==len(data['FrageTyp'])==len(data['FrageAlternativen'])==176
    assert all(str(sol)==alt.split('|')[0] for sol,alt in zip(data['FrageLösung'],data['FrageAlternativen']))
    costumes={c['name'] for c in stage['costumes']}
    assert 'Hain' in costumes and all(f'Hain {i}' in costumes for i in range(2,13))
    assert all(f'F{f}-{i}' in costumes for f in range(6,17) for i in range(1,17))
    assert all(f'V{f}-{i}-{hard}' in costumes for f in (3,4,5) for i in range(1,13) for hard in (0,1))
    # Each curated response presents its actual explanation on a native backdrop.
    assert all(f'FB F{f}-{i}-{ok}' in costumes for f in range(6,17) for i in range(1,17) for ok in (0,1))
    by_name={t['name']:t for t in targets}
    preview=by_name['HAIN']
    assert len(preview['costumes'])==12
    for i,(letters,_,_) in enumerate(FLOWERS,1):
        name='Blüte '+str(i)
        c=next(c for c in preview['costumes'] if c['name']==name)
        art=ET.fromstring(z.read(c['md5ext']))
        assert ''.join(n.text for n in art.iter('{http://www.w3.org/2000/svg}text') if n.text and len(n.text)==1 and n.text in letters)==letters
        for letter in letters:
            c=next(c for c in by_name['Biene '+letter]['costumes'] if c['name']==name)
            art=ET.fromstring(z.read(c['md5ext']))
            assert [n.text for n in art.iter('{http://www.w3.org/2000/svg}text')]==[letter]
    assert 'Weiter' in by_name and 'Biene Nächste Blüte' in by_name
    assert all('Menü '+str(i) in by_name for i in range(16))
    assert all(any(t['name']=='Kartenpfeil '+arrow for t in targets) for arrow in '←↑↓→')
    assert any(t['name']=='Tipp' for t in targets)
    assert not any(c.startswith(('Block ', 'Blocktest ', 'Blockbeispiel ')) for c in costumes)
    assert 'Dein Programm' not in data
    assert not any(v[0].startswith('Block') for v in stage['variables'].values())
    assert all(data[n]==[0]*34 for n in ('Geist am Ort','Geistname am Ort','Geistform am Ort'))
    assert len(data['BildA'])==len(data['BildB'])==len(data['BildC'])==36
    procs=[b['mutation']['proccode'] for t in targets for b in t['blocks'].values() if b['opcode']=='procedures_prototype']
    assert len(procs)>12
    for target in targets:
        definitions=[b['mutation']['proccode'] for b in target['blocks'].values() if b['opcode']=='procedures_prototype']
        calls=[b['mutation']['proccode'] for b in target['blocks'].values() if b['opcode']=='procedures_call']
        assert len(set(definitions))==len(definitions),target['name']
        assert set(calls)<=set(definitions),target['name']
    # Traverse the actual native solver's block graph, not its generator source.
    controller=next(t for t in targets if t['name']=='Spielregie')
    blocks=controller['blocks']
    reset=next(b for b in blocks.values() if b['opcode']=='procedures_prototype' and b['mutation']['proccode']=='Setze eine neue Partie zurück')
    assert reset['mutation']['warp']=='true'
    pending=[blocks[reset['parent']]['next']]; seen=set()
    while pending:
        k=pending.pop()
        if k is None or k in seen:continue
        seen.add(k); block=blocks[k]
        assert block['opcode'] not in ('control_forever','control_repeat_until','control_wait','control_wait_until','sensing_askandwait','procedures_call','event_broadcastandwait')
        pending.append(block['next'])
        pending.extend(i[1] for i in block['inputs'].values() if isinstance(i[1],str) and i[1] in blocks)
    proto=next(k for k,b in blocks.items() if b['opcode']=='procedures_prototype' and b['mutation']['proccode']=='Brokkolbert gibt eine Antwort')
    definition=blocks[blocks[proto]['parent']]
    pending=[definition['next']]
    seen=set()
    while pending:
        k=pending.pop()
        if k is None or k in seen:continue
        seen.add(k);block=blocks[k]
        assert block['opcode'] not in ('procedures_call','sensing_answer','sensing_askandwait')
        for field in ('VARIABLE','LIST'):
            if field in block['fields']:
                assert block['fields'][field][0] not in ('Lösung','FrageLösung','Akzeptiert','FrageAlternativen','Erklärung','AntwortOK','GeistAntwort'),block
        pending.append(block['next'])
        for inp in block['inputs'].values():
            if isinstance(inp[1],str) and inp[1] in blocks:pending.append(inp[1])
    assert len(seen)>100
    print('PASS native opponent solver has no answer-key or verdict access')
    print('PASS assets, graph, words, question data, 72 visual scenes, native routines')
    print('blocks',sum(len(t['blocks']) for t in targets),'assets',len(z.namelist())-1,'words',len(ALL_WORDS),'castle distance',distances(33)[34])
    print('sha256',hashlib.sha256(p.read_bytes()).hexdigest())
with zipfile.ZipFile(p.with_name('Geistreiche_Geistschmiede.sb3')) as z:
    assert z.testzip() is None
    w=json.loads(z.read('project.json'))
    assert w['extensions']==[] and len(w['targets'])==11
    assert any(t['name'].startswith('7 ') for t in w['targets'])
    for t in w['targets']:
        for a in t['costumes']+t['sounds']:
            assert hashlib.md5(z.read(a['md5ext'])).hexdigest()==a['assetId']
            if a['dataFormat']=='svg':ET.fromstring(z.read(a['md5ext']))
    print('PASS native workshop and route lab assets')
