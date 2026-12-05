// Headless Scratch VM test; no rendering/audio engine. VM path supplied via env or normal dependency resolution.
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const vm=new VM();vm.attachStorage(new Storage());
const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Hirnreiche.sb3')));
 const stage=rt.getTargetForStage(), v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),phase=()=>get('Phase'),scene=()=>stage.getCostumes()[stage.currentCostume].name;
 const find=n=>rt.targets.find(t=>t.getName()===n);
 const click=n=>{const t=find(n);assert(t,n);rt.startHats('event_whenthisspriteclicked',null,t)};
 const wait=async(f,ms=15000)=>{const end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(15)}throw Error('timeout '+phase()+' '+scene()+' round '+get('Runde')+' '+JSON.stringify(last))};
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.005)},u);
 vm.setTurboMode(true);vm.start();
 let mode='setup',error=null,last=[],setup=['1','Quatschbert','1','1'],hive=['Karte','KARTE','Sternkarte','xyz','0'],brief='1',wrong=0,questions=0;
 const answer=q=>{
   if(q==null)return;
   try {
     let a='';
     if(setup.length)a=setup.shift();
     else if(q.includes('Dein Wort'))a=hive.shift();
     else if(q.includes('Wächter')&&q.includes('1 Start'))a=brief;
     else if(q.includes('Deine Zahl')||q.includes('Wähle 1, 2 oder 3.')||q.includes('Wort, Zahl oder Ziffernfolge')){questions++;a=wrong-->0?'999':String(get('Lösung'))}
     else if(q.includes('Bitte 1, 2 oder 3'))a=String(get('Lösung'));
     last.push([String(q),a]);if(last.length>10)last.shift();
     console.log('Q',phase(),String(q).slice(0,120),'=>',a);
     setTimeout(()=>rt.emit('ANSWER',a??''),8);
   }catch(e){error=e}
 };
 rt.on('QUESTION',answer);vm.greenFlag();
 await wait(()=>phase()==='Karte'&&find('HAIN').visible);
 assert.equal(num('Runde'),1);assert.equal(num('BOrt'),33);
 click('HAIN');await wait(()=>phase()==='Karte'&&num('Honig')===2);
 assert.equal(num('XP'),2);assert.equal(num('AnzahlWörter'),2);assert.equal(num('Runde'),1);assert.equal(num('Rot'),0);console.log('PASS hive, duplicate case, invalid word, no turn');
 await wait(()=>find('Millionenwarte').visible);
 click('Millionenwarte');await wait(()=>phase()==='Karte'&&last.some(([q])=>q.includes('nicht erreichbar')));
 assert.equal(num('Runde'),1);
 await wait(()=>find('Zahlenzwergmine').visible);
 brief='2';click('Zahlenzwergmine');await wait(()=>phase()==='Briefing');await wait(()=>phase()==='Karte');assert.equal(num('BOrt'),33);assert.equal(num('BX'),1);assert.equal(num('Runde'),1);console.log('PASS cancel no turn and position reset');
 await wait(()=>find('Zahlenzwergmine').visible);brief='1';wrong=1;click('Zahlenzwergmine');
 await wait(()=>phase()==='Karte'&&num('Runde')===2,30000);
 assert.equal(Number(get('Besitz')[0]),1);assert.equal(Number(get('Schutz')[0]),1);assert.equal(num('Blau'),1);assert.equal(num('Rot'),1);assert.equal(num('Korrekturen'),1);assert.equal(num('XP'),22);
 console.log('PASS capture + repair + exactly one enemy turn');
 for(let round=2;round<=4;round++){
    await wait(()=>phase()==='Karte'&&find('KARTE').visible);
    // Find a neutral/foreign reachable neighbor via own BFS.
    const owners=get('Besitz'),start=num('BOrt'),q=[start],seen=new Set(q);let dest=0;
    while(q.length&&!dest){const i=q.shift();for(let j=1;j<=5;j++){const k=Number(get('N'+j)[i-1]);if(!k||seen.has(k))continue;seen.add(k);if(Number(owners[k-1])===1){q.push(k);continue}if(k<=32){dest=k;break}}}
    assert(dest);const name=get('Namen')[dest-1];console.log('travel',round,dest,name);
    await wait(()=>find(name).visible);click(name);
    await wait(()=>round===4?phase()==='Ende':phase()==='Karte'&&num('Runde')===round+1,35000);
 }
 assert.equal(num('Runde'),5);assert.equal(num('Blau'),4);assert.equal(num('Rot'),4);assert.equal(num('Sieg'),3);assert.equal(num('XP'),82);console.log('PASS full four-round school mission',JSON.stringify({questions,blue:num('Blau'),red:num('Rot'),XP:num('XP'),honig:num('Honig'),round:num('Runde')}));
 vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});
