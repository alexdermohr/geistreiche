// Real native Scratch VM smoke tests, not just JSON validation.
const fs=require('fs'),assert=require('assert/strict');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod,Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function game(hotseat,reader){
 const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 try{
  await vm.loadProject(fs.readFileSync(__dirname+'/Geistreiche_2_preview.sb3'));
  const stage=rt.getTargetForStage(),vars=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
  const get=n=>vars[n].value;
  const wait=async(f,ms=12000)=>{let end=Date.now()+ms;while(Date.now()<end){if(f())return;await sleep(10)}throw Error('timeout '+get('Phase')+' actor='+get('Spieler')+' click='+get('Klick')+' action='+get('Aktion'))};
  const phase=s=>wait(()=>get('Phase')===s);
  const click=async n=>{let t=rt.targets.find(t=>t.getName()===n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
  const dest=i=>rt.targets.find(t=>t.getName().startsWith('Ort '+i+' ')).getName();
  const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.025)},u);
  vm.setTurboMode(true);vm.start();vm.greenFlag();await phase('Start');
  await click(reader?'Ja':'Noch nicht');
  if(!reader){
    await phase('Lautstart');assert.equal(Number(get('Aufgabe')),21);
    await click('Antwort 2');await phase('Lautfeedback');assert.equal(Number(get('Richtig')),0);
    await click('Laut weiter');await phase('Lautstart');assert.equal(Number(get('Aufgabe')),21);
    for(let i=1;i<=3;i++){
      await click('Antwort '+i);await phase('Lautfeedback');assert.equal(Number(get('Richtig')),1);
      await click('Laut weiter');if(i<3){await phase('Lautstart');assert.equal(Number(get('Aufgabe')),21+i)}
    }
  }
  await phase('Modus');await click(hotseat?'Zwei Spieler':'Einzelspieler');
  if(hotseat){await phase('Start');await click('Ja')}
  await phase('Karte');assert.equal(Number(get('Leser')[0]),reader?1:0);
  assert.equal(Number(get('Spieler')),1);
  // Neutral, common central flower; opening never changes strategic turn.
  await click('Zentrale Buchstabiene');await phase('Blume');
  const indices=reader?[1,2,3,4,0]:[0,1,0,1]; // KARTE / MAMA
  for(const i of indices){let old=String(get('Wort'));await click('Blütenblatt '+i);await wait(()=>String(get('Wort')).length===old.length+1)}
  await click('Wort prüfen');await wait(()=>Number(get('Honig'))===1);
  await click('Zurück');await phase('Karte');assert.equal(Number(get('Spieler')),1);
  const owners=JSON.stringify(get('Besitz'));
  await click(dest(7));await sleep(150);assert.equal(get('Phase'),'Karte');assert.equal(JSON.stringify(get('Besitz')),owners);
  await click(dest(3));await phase('Brief');await click('Abbrechen');await phase('Karte');assert.equal(JSON.stringify(get('Besitz')),owners);
  await click(dest(3));await phase('Brief');await click('Herausforderung beginnen');await phase('Aufgabe');
  await click('Tipp');await wait(()=>Number(get('Honige')[0])===0);
  const correct=Number(get('Loesung')[Number(get('Aufgabe'))-1]);
  await click('Antwort '+correct);await phase('Feedback');assert.equal(Number(get('Besitz')[2]),1);assert.equal(Number(get('Ort')[0]),3);
  await click('Nächster Zug');
  if(hotseat){await phase('Uebergabe');assert.equal(Number(get('Spieler')),2);await click('Übergabe');await phase('Karte');
   assert.equal(Number(get('Honige')[1]),0);await click(dest(9));await phase('Brief');await click('Herausforderung beginnen');await phase('Aufgabe');
   const wrong=Number(get('Loesung')[Number(get('Aufgabe'))-1])%3+1;
   await click('Antwort '+wrong);await phase('Feedback');assert.equal(Number(get('Besitz')[8]),0);assert.equal(Number(get('Ort')[1]),2);
   await click('Nächster Zug');await phase('Uebergabe');await click('Übergabe');await phase('Karte');
   assert.equal(Number(get('Spieler')),1);assert.equal(Number(get('Runde')),2);
   for(let turns=0;turns<14;turns++){await click('Passen');await wait(()=>['Uebergabe','Ende'].includes(get('Phase')));if(get('Phase')==='Ende')break;await click('Übergabe');await phase('Karte')}
   await phase('Ende');assert.equal(Number(get('Sieg')),1);
  } else {await wait(()=>get('Phase')==='Karte'&&Number(get('Spieler'))===1&&Number(get('Runde'))===2,25000);assert.equal(Number(get('Zug')),3)}
  console.log('PASS',hotseat?'Hotseat complete':'Solo opponent turn',reader?'reader':'beginner');
 } finally {vm.stopAll();vm.quit()}
}
(async()=>{await game(true,true);await game(false,false)})().catch(e=>{console.error(e);process.exit(1)});
