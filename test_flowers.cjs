// Real VM: all 12 flower scenes, unlock, cross-flower dedup and hotseat state.
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Hirnreiche.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),set=(n,x)=>{v[n].value=x},phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
 let setup=['5','Blau','1','1','Rot','3','2','1'],words=[],last='',err=null,observations=[];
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
 async function hive(entries){words=[...entries];observations=[];await click('HAIN');await wait(()=>observations.length>=entries.length&&map());return observations}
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
 await hive(entries);assert.equal(num('Blüte'),12);assert.equal(num('XP'),12);assert.equal(num('Honig'),12);
 assert.equal(new Set(get('Gefunden').map(w=>w.toLowerCase())).size,12);
 await hive(['+','Ente','0']);assert.equal(num('Blüte'),1);assert.equal(num('XP'),12);
 console.log('PASS twelve flowers, round unlock, independent player state, case-insensitive unique word rewards and all pangrams');
 vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});
