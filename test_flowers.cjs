// Real VM: all 12 flower scenes, unlock, cross-flower dedup and hotseat state.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),set=(n,x)=>{v[n].value=x},phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
 let setup=['6','8','Blau','1','4','7','8','Rot','3','5','7','1'],words=[],last='',err=null,observations=[];
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.002)},u);
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a='';
    if(setup.length)a=setup.shift();
    else if(q.includes('Dein Wort')){observations.push({flower:num('Blüte'),xp:num('XP'),honey:num('Honig'),msg:String(get('Meldung'))});a=words.shift()??'0'}
    else if(q.includes('Zug abgeben?'))a='1';
    setTimeout(()=>rt.emit('ANSWER',a),6);
 }catch(e){err=e}});
 const wait=async(f,ms=20000)=>{let end=Date.now()+ms;while(Date.now()<end){if(err)throw err;if(f())return;await sleep(8)}throw Error('timeout '+phase()+' round '+get('Runde')+' side '+get('Partei')+' '+last)};
 const click=async n=>{const t=find(n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
 const map=()=>phase()==='Karte'&&num('Auswahl')===0;
 const menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held','Startpartei'].includes(kind))return setup.shift();if(['Übergabe','Passen'].includes(kind))return 1;throw Error('unexpected '+kind)},e=>{err=e});
 const advancePoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible)rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}catch(e){err=e}},15);
 async function hive(entries){
   observations=[];await click('HAIN');await wait(()=>phase()==='Hain'&&num('HainAktion')===0);
   for(const entry of entries){
     if(entry==='0'){await click('Biene Zur Karte');await wait(map);continue}
     if(entry==='+'){
       if(num('Blütenlimit')===1){assert(!find('Biene Nächste Blüte').visible);continue}
       const next=num('Blüte')%num('Blütenlimit')+1;await click('Biene Nächste Blüte');await wait(()=>num('Blüte')===next&&num('HainAktion')===0);
     }else{
       if([...entry.toUpperCase()].some(l=>!String(get('Blütenzeichen')).includes(l))){assert([...entry.toUpperCase()].some(l=>!find('Biene '+l)?.visible));continue}
       for(const l of entry.toUpperCase()){const old=String(get('Eingabe'));await click('Biene '+l);await wait(()=>get('Eingabe')===old+l&&num('HainAktion')===0)}
       const before=String(get('Meldung'));await click('Biene Prüfen');await wait(()=>num('HainAktion')===0&&(get('Eingabe')===''||String(get('Meldung'))!==before));
       observations.push({flower:num('Blüte'),xp:num('XP'),honey:num('Honig'),msg:String(get('Meldung'))});
       if(get('Eingabe')!==''){await click('Biene Leeren');await wait(()=>get('Eingabe')===''&&num('HainAktion')===0)}
     }
   }
   await wait(()=>map()&&find('HAIN').getCostumes()[find('HAIN').currentCostume].name==='Blüte '+num('Blüte'));return observations
 }
 async function pass(side){await click('PASS');await wait(()=>map()&&num('Partei')!==side)}
 vm.setTurboMode(true);vm.start();vm.greenFlag();await wait(map);
 await hive(['+','Trompeten','Ente','0']);assert.equal(num('Blüte'),1);assert.equal(num('XP'),1);
 await pass(1);await hive(['Ente','0']);assert.equal(num('XP'),1);await pass(2);
 assert.equal(num('Runde'),2);
 const obs=await hive(['+','Ente','Trompeten','0']);assert.equal(num('Blüte'),2);assert.equal(num('XP'),2);assert.equal(num('Honig'),2);assert(obs.some(o=>o.msg.includes('Alle sieben')));
 await pass(1);assert.equal(num('Blüte'),1);assert.equal(num('XP'),1);await pass(2);assert.equal(num('Blüte'),2);
 // Explicit late-game fixture: verify all remaining curated pangrams in actual VM.
 set('Runde',12);const pangrams=['Trompeten','Schneemann','schneiden','Blumenbeet','Apfelsaft','Gartentor','Regenbogens','Bilderserie','Wasserhahn','Piraten','Flasche'];
 const entries=[];for(const p of pangrams.slice(1))entries.push('+',p);entries.push('0');
 await hive(entries);assert.equal(num('Blüte'),12);assert.equal(num('XP'),3);assert.equal(num('Honig'),3);assert.equal(num('AnzahlWörter'),12);
 assert.equal(new Set(get('Gefunden').map(w=>w.toLowerCase())).size,12);
 await hive(['+','Ente','0']);assert.equal(num('Blüte'),1);assert.equal(num('XP'),3);
 console.log('PASS twelve flowers, round unlock, independent player state, case-insensitive unique word finds, bounded rewards and all pangrams');
 clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});