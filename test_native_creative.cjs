// Native Scratch block edits, saved/reloaded as SB3, and actual game-controller effects.
const {driveMenus}=require('./menu_driver.cjs');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const M=require('scratch-vm'),S=require('scratch-storage'),VM=M.default||M,Storage=S.ScratchStorage||S.default||S;
const Zip=require(require.resolve('jszip',{paths:[path.dirname(require.resolve('scratch-vm'))]}));
const base=fs.readFileSync(process.argv[2]||path.join(__dirname,'Geistreiche.sb3'));
const grid='.#.#..#..#.###......#..#..###......';
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function edit(fields) {
 const z=await Zip.loadAsync(base),p=JSON.parse(await z.file('project.json').async('string'));
 const hero=p.targets.find(t=>t.name==='Held'),goose=p.targets.find(t=>t.name==='Paketgans');
 assert(hero&&goose);
 const proc=(t,name)=>{const entry=Object.values(t.blocks).find(b=>b.opcode==='procedures_prototype'&&b.mutation.proccode===name);assert(entry,name);return t.blocks[entry.parent]};
 const say=hero.blocks[proc(hero,'Meine Begrüßung').next];
 assert.equal(say.opcode,'looks_sayforsecs');
 say.inputs.MESSAGE=[1,[10,'Ich bin die erfinderische Eule!']];
 if(fields!==null){
   const b=goose.blocks,def=proc(goose,'Meine Route'),defId=Object.keys(b).find(k=>b[k]===def);
   function remove(k){if(!k||!b[k])return;const x=b[k];delete b[k];remove(x.next);for(const i of Object.values(x.inputs))if(typeof i[1]==='string')remove(i[1])}
   remove(def.next);def.next=null;
   const list=Object.entries(p.targets[0].lists).find(([_,x])=>x[0]==='GansWegpunkte')[0];
   let parent=defId;
   for(const [i,n] of fields.entries()){
     const id='child-waypoint-'+i;b[parent].next=id;
     b[id]={opcode:'data_addtolist',next:null,parent,inputs:{ITEM:[1,[typeof n==='number'?4:10,String(n)]]},fields:{LIST:['GansWegpunkte',list]},shadow:false,topLevel:false};
     parent=id;
   }
 }
 z.file('project.json',JSON.stringify(p));return z.generateAsync({type:'nodebuffer'});
}
async function run(fields,expected){
 const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 let mp,ap;
 try{
  await vm.loadProject(await edit(fields));
  const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
  const get=n=>v[n].value,num=n=>Number(get(n)),set=(n,x)=>{v[n].value=x},phase=()=>get('Phase');
  const find=n=>rt.targets.find(t=>t.getName()===n);
  const click=n=>{const t=find(n);assert(t?.visible,n+' invisible');rt.startHats('event_whenthisspriteclicked',null,t)};
  let error=null,heroSays=[],hold=true,pending=false;
  const wait=async(f,ms=20000)=>{const end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(12)}throw Error('timeout '+JSON.stringify([phase(),get('GansMeldung'),get('GansAnfrage'),get('PX'),get('PY'),get('Schritte'),get('MenüArt')]))};
  const ow=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>ow({...a,DURATION:Math.min(Number(a.DURATION),.005)},u);
  const os=rt._primitives.looks_sayforsecs;rt._primitives.looks_sayforsecs=(a,u)=>{if(u.target.getName()==='Held')heroSays.push(String(a.MESSAGE));return os({...a,SECS:Math.min(Number(a.SECS),.005)},u)};
  const random=rt._primitives.operator_random;rt._primitives.operator_random=a=>num('Art')===16&&Number(a.FROM)===9&&Number(a.TO)===16?9:random(a);
  rt.on('QUESTION',q=>{if(q!=null)setTimeout(()=>rt.emit('ANSWER',String(get('Lösung'))),8)});
  mp=driveMenus(rt,v,kind=>{if(kind==='Start'||kind==='Briefing')return 1;throw Error('unexpected '+kind)},e=>error=e);
  ap=setInterval(()=>{try{
   if(num('Weiter')===1&&find('Weiter')?.visible){
     if(hold&&phase()==='Aufgabe'&&stage.getCostumes()[stage.currentCostume].name.startsWith('Parcours '))pending=true;
     else if(!(phase()==='Rückmeldung'&&String(get('GansMeldung')).startsWith('Ziel erreicht')))click('Weiter');
   }
   if(phase()==='Auswahlfrage'&&num('KlickAntwort')===0&&find('Antwort 1')?.visible)click('Antwort '+num('Lösung'));
  }catch(e){error=e}},20);
  vm.setTurboMode(true);vm.start();vm.greenFlag();
  await wait(()=>phase()==='Karte'&&find('Held')?.visible);
  const beforeHero=JSON.stringify(['XP','Honig','Runde','BOrt','Besitz'].map(get));
  click('Held');await wait(()=>heroSays.includes('Ich bin die erfinderische Eule!'));
  assert.equal(JSON.stringify(['XP','Honig','Runde','BOrt','Besitz'].map(get)),beforeHero,'cosmetic edit must not change strategy');
  // Same final-round fixture as the existing real Parcours integration test.
  set('Besitz',[...Array(32).fill(0),1,2]);set('Schutz',Array(34).fill(0));get('Besitz')[19]=1;get('Schutz')[19]=1;
  set('BOrt',20);set('BX',Number(get('X')[19]));set('BY',Number(get('Y')[19]));set('ROrt',34);
  set('RX',Number(get('X')[33]));set('RY',Number(get('Y')[33]));set('Blau',1);set('Rot',0);set('Runde',4);
  const dest=28;await wait(()=>find(get('Namen')[dest-1])?.visible);
  click(get('Namen')[dest-1]);await wait(()=>pending);hold=false;click('Weiter');
  await wait(()=>phase()==='Parcours'&&find('Paketgans')?.visible);
  assert.equal(get('Raster'),grid,'deterministic real first maze');
  const before=JSON.stringify(['XP','Honig','Runde','Besitz'].map(get)),correct=num('LernRichtig'),attempts=num('LernVersuche');
  click('Paketgans');
  await wait(()=>num('GansAnfrage')===0&&String(get('GansMeldung')).startsWith(expected.message));
  assert.equal(num('Schritte'),expected.steps);
  assert.equal(num('PX'),1+(expected.node-1)%7);assert.equal(num('PY'),1+Math.floor((expected.node-1)/7));
  if(expected.node===35){
    await wait(()=>phase()==='Rückmeldung'&&num('AntwortOK')===1);
    assert.equal(num('LernRichtig'),correct+1);assert.equal(num('LernVersuche'),attempts+1);
  }else{
    assert.equal(phase(),'Parcours');assert.equal(num('LernVersuche'),attempts);
    assert.equal(JSON.stringify(['XP','Honig','Runde','Besitz'].map(get)),before);
    await wait(()=>find('Paketgans').x===-144+48*(num('PX')-1)&&find('Paketgans').y===74-40*(num('PY')-1));
  }
  console.log('PASS native edited hero, actual controller route',JSON.stringify({fields,message:get('GansMeldung'),node:expected.node,steps:expected.steps}));
 }finally{clearInterval(mp);clearInterval(ap);vm.stopAll();vm.quit()}
}
(async()=>{
 await run(null,{message:'Stopp: Mauer',node:1,steps:0});
 await run([8,9,16,17,18,19,26,33,34,35],{message:'Ziel erreicht',node:35,steps:10});
 await run([8,9,16,23,30,31,32,33,34,35],{message:'Ziel erreicht',node:35,steps:10});
 await run([8,9,10],{message:'Stopp: Mauer',node:9,steps:2});
 await run([9],{message:'Stopp: Kein Nachbarfeld',node:1,steps:0});
 await run([36],{message:'Stopp: Feld',node:1,steps:0});
 console.log('PASS standard hero remains optional, editable native greeting; two native solutions, wall, diagonal, invalid position');
})().catch(e=>{console.error(e);process.exit(1)});