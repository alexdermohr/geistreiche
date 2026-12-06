// Headless Scratch VM test; no rendering/audio engine. VM path supplied via env or normal dependency resolution.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const vm=new VM();vm.attachStorage(new Storage());
const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
 const stage=rt.getTargetForStage(), v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),phase=()=>get('Phase'),scene=()=>stage.getCostumes()[stage.currentCostume].name;
 const find=n=>rt.targets.find(t=>t.getName()===n);
 const click=n=>{const t=find(n);assert(t,n);rt.startHats('event_whenthisspriteclicked',null,t)};
 const wait=async(f,ms=15000)=>{const end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(15)}throw Error('timeout '+phase()+' '+scene()+' round '+get('Runde')+' '+JSON.stringify(last))};
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.005)},u);
 // Explicit fixture: force a wrong standard answer, not the verdict. The custom
 // guardian path remains real. This isolates player mechanics from enemy strength.
 const originalAnswerSet=rt._primitives.data_setvariableto;
 rt._primitives.data_setvariableto=(a,u)=>{if(phase()==='Gegnerprüfung'&&a.VARIABLE?.name==='AntwortText')return originalAnswerSet({...a,VALUE:'999999999'},u);return originalAnswerSet(a,u)};
 vm.setTurboMode(true);vm.start();
 let mode='setup',error=null,last=[],setup=['1'],hive=['KARTE','STERNKARTE','SEE','ENTE','NETT','KRESSE','ERKENNEN','ERRATEN','TERRASSE'],brief='1',wrong=0,questions=0;
 const answer=q=>{
   if(q==null)return;
   try {
     let a='';
     if(setup.length)a=setup.shift();
     else if(q.includes('Schutzgeist')&&q.includes('1 Start'))a=brief;
     else if(q.includes('Deine Zahl')||q.includes('Wähle 1, 2 oder 3.')||q.includes('Wort, Zahl oder Ziffernfolge')){questions++;a=wrong-->0?'999':String(get('Lösung'))}
     else if(q.includes('Bitte 1, 2 oder 3'))a=String(get('Lösung'));
     last.push([String(q),a]);if(last.length>10)last.shift();
     console.log('Q',phase(),String(q).slice(0,120),'=>',a);
     setTimeout(()=>rt.emit('ANSWER',a??''),8);
   }catch(e){error=e}
 };
 rt.on('QUESTION',answer);
 const menuPoll=driveMenus(rt,v,kind=>{if(kind==='Start')return setup.shift();if(kind==='Briefing')return brief;if(kind==='SchutzgeistHonig')return 1;throw Error('unexpected menu '+kind)},e=>{error=e});
 vm.greenFlag();
 const clickPoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible){if(phase()==='Rückmeldung')assert(stage.getCostumes()[stage.currentCostume].name.startsWith('FB ')||stage.getCostumes()[stage.currentCostume].name.startsWith('Reaktion '));click('Weiter');}if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1').visible){questions++;const solution=Number(get('Lösung'));click('Antwort '+(wrong-->0?(solution===1?2:1):solution));}}catch(e){error=e}},20);
 await wait(()=>phase()==='Karte'&&find('HAIN').visible);
 assert.equal(num('Runde'),1);assert.equal(num('BOrt'),4);assert.equal(get('Held'),'Morgenfeder');assert.equal(num('Gestalt'),1);assert.equal(num('Klasse'),1);assert(String(get('DialogText')).includes('jederzeit'));assert(find('HAIN').visible);click('KARTE');await wait(()=>phase()==='Karte'&&num('Ansicht')===1);await wait(()=>find('HAIN').visible);const regionBefore=num('Seite');const panDir=(regionBefore-2)%4===3?'←':'→';const panDelta=panDir==='←'?-1:1;
 await wait(()=>find('Kartenpfeil '+panDir).visible);click('Kartenpfeil '+panDir);await wait(()=>num('Seite')===regionBefore+panDelta);
 assert.equal(num('BOrt'),4);assert.equal(num('Runde'),1);const region=num('Seite');
 await wait(()=>find('MUSIK').visible);click('MUSIK');await wait(()=>num('Musik')===0);click('MUSIK');await wait(()=>num('Musik')===1);
 const ownBefore=JSON.stringify(get('Besitz'));
 click('HAIN');await wait(()=>phase()==='Hain'&&find('Biene E').visible&&find('Biene Prüfen').visible);
 async function typeWord(word,keyboard=false){
     for(const letter of word){
         const before=String(get('Eingabe'));
         await wait(()=>num('HainAktion')===0);
         if(keyboard){vm.postIOData('keyboard',{key:letter.toLowerCase(),isDown:true});await sleep(25);vm.postIOData('keyboard',{key:letter.toLowerCase(),isDown:false})}
         else click('Biene '+letter);
         await wait(()=>get('Eingabe')===before+letter&&num('HainAktion')===0);
     }
 }
 async function control(label,condition){
     await wait(()=>num('HainAktion')===0&&find('Biene '+label).visible);
     click('Biene '+label);
     await wait(()=>condition()&&num('HainAktion')===0);
 }
 await typeWord('KARTA');await control('Letzter weg',()=>get('Eingabe')==='KART');await typeWord('E');
 await control('Prüfen',()=>num('Honig')===1&&get('Eingabe')==='');
 await typeWord('KARTE',true);await control('Prüfen',()=>get('Meldung')==='Schon gefunden.'&&get('Eingabe')==='');
 assert.equal(num('Honig'),1);
 for(const word of hive.slice(1)){
     const old=num('Honig');await typeWord(word);await control('Prüfen',()=>num('Honig')===Math.min(3,old+1)&&get('Eingabe')==='');
 }
 await typeWord('ER');await control('Prüfen',()=>String(get('Meldung')).includes('Mindestens'));
 await control('Leeren',()=>get('Eingabe')==='');
 await typeWord('KART');await control('Prüfen',()=>get('Meldung')==='E fehlt.');
 await control('Leeren',()=>get('Eingabe')==='');
 await typeWord('EEE');await control('Prüfen',()=>String(get('Meldung')).includes('Nicht in unserer Wortliste'));
 assert.equal(num('Honig'),3);assert.equal(JSON.stringify(get('Besitz')),ownBefore);assert.equal(num('BOrt'),4);
 click('Biene Zur Karte');await wait(()=>phase()==='Karte'&&num('Honig')===3);
 assert.equal(num('Ansicht'),1);assert.equal(num('Seite'),region);click('KARTE');await wait(()=>phase()==='Karte'&&num('Ansicht')===0);assert.equal(num('XP'),3);assert.equal(num('AnzahlWörter'),9);assert.equal(get('Gefunden').length,9);assert.equal(num('Runde'),1);assert.equal(num('Rot'),2);console.log('PASS touch letters, keyboard letters, delete, clear, duplicate, invalid words, bounded honey and XP, unlimited finds, no turn');
 await wait(()=>find('Fox Market').visible);
 click('Fox Market');await wait(()=>phase()==='Karte'&&String(get('DialogText')).includes('nicht erreichbar'));
 assert.equal(num('Runde'),1);
 await wait(()=>find(get('Namen')[4]).visible);
 brief='2';click(get('Namen')[4]);await wait(()=>phase()==='Briefing');await wait(()=>phase()==='Karte');assert.equal(num('BOrt'),4);assert.equal(num('BX'),Number(get('X')[3]));assert.equal(num('Runde'),1);console.log('PASS cancel no turn and position reset');
 await wait(()=>find(get('Namen')[4]).visible);brief='1';wrong=1;click(get('Namen')[4]);
 await wait(()=>phase()==='Karte'&&num('Runde')===2,30000);
 assert.equal(Number(get('Besitz')[4]),1);assert.equal(Number(get('Schutz')[4]),1);assert.equal(num('Blau'),3);assert(num('Rot')<=2);assert.equal(num('Korrekturen'),1);assert.equal(num('XP'),33);
 console.log('PASS capture + repair + exactly one enemy turn');
 // Actual defensive purchase, followed by another visit. Previously unrewarded
 // words remain unique finds; only new words can replenish the spent honey.
 await wait(()=>find(get('Namen')[4]).visible);click(get('Namen')[4]);await wait(()=>phase()==='Karte'&&num('Honig')===0&&Number(get('Schutz')[4])===2);
 assert.equal(num('HonigGenutzt'),1);assert.equal(num('Runde'),2);
 await wait(()=>find('HAIN').visible);click('HAIN');await wait(()=>phase()==='Hain'&&num('HainAktion')===0);
 await typeWord('TERRASSE');await control('Prüfen',()=>get('Meldung')==='Schon gefunden.'&&get('Eingabe')==='');assert.equal(num('Honig'),0);assert.equal(num('XP'),33);
 await control('Nächste Blüte',()=>num('Blüte')===2);await typeWord('TROMPETEN');await control('Prüfen',()=>num('Honig')===1&&get('Eingabe')==='');assert.equal(num('XP'),34);assert.equal(num('AnzahlWörter'),10);
 await control('Zur Karte',()=>phase()==='Karte');assert.equal(num('Runde'),2);assert.equal(num('HonigGenutzt'),1);console.log('PASS spend, replenish, no repeated reward or extra turn');
 for(let round=2;round<=4;round++){
    await wait(()=>phase()==='Karte'&&find('KARTE').visible);
    // Find a neutral/foreign reachable neighbor via own BFS.
    const owners=get('Besitz'),start=num('BOrt'),q=[start],seen=new Set(q),candidates=[];
    while(q.length){const i=q.shift();for(let j=1;j<=5;j++){const k=Number(get('N'+j)[i-1]);if(!k||seen.has(k))continue;seen.add(k);if(Number(owners[k-1])===1){q.push(k);continue}if(k<=32&&Number(get('Typ')[k-1])!==16)candidates.push(k)}}
    const dest=candidates.sort((a,b)=>Number(get('Typ')[a-1])-Number(get('Typ')[b-1])||a-b)[0];
    assert(dest);const name=get('Namen')[dest-1];console.log('travel',round,dest,name);
    await wait(()=>find(name).visible);click(name);
    await wait(()=>round===4?phase()==='Ende':phase()==='Karte'&&num('Runde')===round+1,35000);
 }
 assert.equal(num('Runde'),5);assert.equal(num('Blau'),6);assert(num('Rot')<6);assert.equal(num('Sieg'),1);assert(num('XP')>=94);console.log('PASS full four-round school mission',JSON.stringify({questions,blue:num('Blau'),red:num('Rot'),XP:num('XP'),honig:num('Honig'),round:num('Runde')}));
 clearInterval(menuPoll);clearInterval(clickPoll);vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});