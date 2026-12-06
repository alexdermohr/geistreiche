// Real native Scratch controller. Two explicit frontier fixtures; no result override.
// For unknown history questions only task selection and option guesses are seeded.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function play(math){
 let menuPoll,advancePoll;const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 try{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),set=(n,x)=>{v[n].value=x},phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n);
 const waitOp=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>waitOp({...a,DURATION:Math.min(Number(a.DURATION),.002)},u);
 let setup=['2','8','Prüfgans','3','6','7'],last='',err=null,observed=[],answers=[],lastKey='';
 const source=rt._primitives.operator_random;
 rt._primitives.operator_random=(a,u)=>{
   if(!math&&phase()==='Gegnerprüfung'&&Number(a.FROM)===0&&Number(a.TO)===7)return [4,6,7,5][Math.min(3,observed.length)];
   if(!math&&phase()==='Gegnerprüfung'&&Number(a.FROM)===1&&Number(a.TO)===3)return 2;
   return source(a,u);
 };
 // Record the actual answer before the common checker. No replacement.
 const op=rt._primitives.data_setvariableto;
 rt._primitives.data_setvariableto=(a,u)=>{
   const result=op(a,u);
   if(phase()==='Gegnerprüfung'&&a.VARIABLE?.name==='Meldung'&&String(get('Meldung')).startsWith('Brokkolbert antwortet: ')){
     const key=String(get('AufgabenKey'));
     if(key!==lastKey){lastKey=key;observed.push({key,art:num('Art'),variant:num('AltFrage'),a:num('A'),b:num('B'),d:num('D'),answer:get('AntwortText'),solution:get('Lösung')})}
   }
   return result;
 };
 rt.on('QUESTION',q=>{if(q==null)return;try{
    last=String(q);let a=setup.length?setup.shift():q.includes('1 Start')?'1':q.includes('Deine Zahl')?'999999':'';
    setTimeout(()=>rt.emit('ANSWER',a),5);
 }catch(e){err=e}});
 const wait=async(f,ms=20000)=>{let end=Date.now()+ms;while(Date.now()<end){if(err)throw err;if(f())return;await sleep(8)}throw Error('timeout '+phase()+' '+last)};
 menuPoll=driveMenus(rt,v,kind=>{if(['Start','Held'].includes(kind))return setup.shift();if(kind==='Briefing')return 1;throw Error('unexpected menu '+kind)},e=>{err=e});
 advancePoll=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter').visible)rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}catch(e){err=e}},15);
 vm.setTurboMode(true);vm.start();vm.greenFlag();await wait(()=>phase()==='Karte');
 // Player attempts site 1 from 2; Red has exactly one neutral neighboring target.
 const start=math?8:28,dest=math?7:20;
 const owners=Array(32).fill(0);owners[1]=1;owners[start-1]=2;owners.push(1,2);
 set('Besitz',owners);set('Schutz',Array(34).fill(0));get('Schutz')[1]=1;get('Schutz')[start-1]=1;
 for(const [loc,x,y,id] of [['BOrt','BX','BY',2],['ROrt','RX','RY',start]]){set(loc,id);set(x,Number(get('X')[id-1]));set(y,Number(get('Y')[id-1]))}
 set('Blau',1);set('Rot',1);
 const t=find(get('Namen')[0]);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t);
 await wait(()=>phase()==='Karte'&&num('Runde')===2,30000);
 assert.equal(num('Besuch'),dest);assert.equal(num('LernVersuche'),4);assert.equal(num('LernRichtig'),0);assert.equal(num('XP'),0);
 assert.equal(observed.length,num('GegnerVersuche'));assert.equal(new Set(observed.map(o=>o.key)).size,observed.length);
 if(math){
   assert.equal(num('GegnerVersuche'),3);assert.equal(num('GegnerRichtig'),3);
   for(const o of observed){assert.equal(o.art,2);assert.equal(Number(o.answer),o.variant===1?o.a*o.b:o.d/o.a);assert.equal(Number(o.answer),Number(o.solution))}
   assert.equal(Number(get('Besitz')[dest-1]),2);assert.equal(num('ROrt'),dest);
 }else{
   assert.equal(num('GegnerVersuche'),4);assert.equal(num('GegnerRichtig'),0);
   assert(observed.some(o=>o.answer==='weiß ich nicht'));
   assert(observed.every(o=>String(o.answer)!==String(o.solution)));
   assert.equal(Number(get('Besitz')[dest-1]),0);assert.equal(num('ROrt'),start);
 }
 console.log('PASS actual neutral challenge',math?'calculated answers and capture':'unknown questions, wrong guesses and retreat',JSON.stringify(observed));
 }finally{clearInterval(menuPoll);clearInterval(advancePoll);vm.stopAll();vm.quit()}
}
(async()=>{await play(true);await play(false);console.log('PASS real opponent answers, shared threshold, distinct repair, player statistics independent')})().catch(e=>{console.error(e);process.exit(1)});
