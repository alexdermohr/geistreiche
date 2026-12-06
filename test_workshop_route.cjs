// Real native Scratch: change the child's own block, execute it, observe the route.
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const JSZip=require(require.resolve('jszip',{paths:[path.dirname(require.resolve(process.env.SCRATCH_VM || 'scratch-vm'))]}));
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const file=fs.readFileSync(path.join(__dirname,'Geistreiche_Geistschmiede.sb3'));
async function editRoute(fields){
 const zip=await JSZip.loadAsync(file);
 const p=JSON.parse(await zip.file('project.json').async('string'));
 const b=p.targets.find(t=>t.name==='7 Wegfinder').blocks;
 const proto=Object.entries(b).find(([_,x])=>x.opcode==='procedures_prototype'&&x.mutation.proccode==='Meine Route')[0];
 const def=b[proto].parent;
 function remove(k){if(!k||!b[k])return;const x=b[k];delete b[k];remove(x.next);for(const i of Object.values(x.inputs))if(typeof i[1]==='string')remove(i[1]);}
 remove(b[def].next);b[def].next=null;
 const listId=Object.entries(p.targets[0].lists).find(([_,x])=>x[0]==='Wegpunkte')[0];
 let parent=def;
 for(const [i,n] of fields.entries()){
  const id='child-step-'+i;b[parent].next=id;
  b[id]={opcode:'data_addtolist',next:null,parent,inputs:{ITEM:[1,[typeof n==='number'?4:10,String(n)]]},fields:{LIST:['Wegpunkte',listId]},shadow:false,topLevel:false};
  parent=id;
 }
 zip.file('project.json',JSON.stringify(p));
 return zip.generateAsync({type:'nodebuffer'});
}
async function run(bytes, expected, checkControls=false){
 const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime;
 try{
  await vm.loadProject(bytes);
  const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
  const get=n=>v[n].value,num=n=>Number(get(n)),find=n=>rt.targets.find(t=>t.getName()===n);
  const wait=async(f,ms=5000)=>{const end=Date.now()+ms;while(Date.now()<end){if(f())return;await sleep(12)}throw Error('timeout '+JSON.stringify([get('Wegfehler'),get('Wegziel'),get('Wegschritte')]));};
  const click=n=>{const t=find(n);assert(t,n);assert(t.visible,n+' hidden');rt.startHats('event_whenthisspriteclicked',null,t);};
  const back=()=>stage.getCostumes()[stage.currentCostume].name;
  const waitOp=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>waitOp({...a,DURATION:Math.min(Number(a.DURATION),.002)},u);
  const sayOp=rt._primitives.looks_sayforsecs;rt._primitives.looks_sayforsecs=(a,u)=>sayOp({...a,SECS:Math.min(Number(a.SECS),.002)},u);
  let asked=0,answerKind='math',answerCorrect=true;
  rt.on('QUESTION',q=>{if(q!=null){asked++;const a=answerKind==='math'?String(get('Geistlösung')):String(get('Lösung '+num('Quiznummer')));setTimeout(()=>rt.emit('ANSWER',answerCorrect?a:'absichtlich falsch'),5)}});
  vm.setTurboMode(true);vm.start();vm.greenFlag();await sleep(100);
  if(checkControls){
   click('Rechengeist (B)');await wait(()=>asked===1&&get('Geistcode')==='WG1337292');await sleep(150);
   assert.deepEqual(get('Geistbauplan'),[get('Geistcode')]);
   answerKind='quiz';answerCorrect=false;click('Quizgeist (Q)');await wait(()=>asked===2&&String(get('Geistcode')).startsWith('WQ1|9|'));await sleep(150);
   assert.deepEqual(get('Geistbauplan'),[get('Geistcode')]);
   answerCorrect=true;click('Quizgeist (Q)');await wait(()=>asked===3);await sleep(150);
   assert.deepEqual(get('Geistbauplan'),[get('Geistcode')]);
  }
  click('Labor wechseln');await wait(()=>back()==='Routenlabor'&&find('7 Wegfinder').visible&&!find('1 Günther').visible);
  assert(!find('Quizgeist (Q)').visible);click('7 Wegfinder');
  await wait(()=>num('Wegziel')===1||get('Wegfehler')!=='');
  assert.equal(num('Wegziel'),expected.goal);
  assert.equal(get('Wegfehler'),expected.error);
  assert.equal(num('Wegschritte'),expected.steps);
  assert.equal(find('7 Wegfinder').x,expected.x);
  assert.equal(find('7 Wegfinder').y,expected.y);
  click('Labor wechseln');await wait(()=>back()==='Werkstatt'&&find('1 Günther').visible&&!find('7 Wegfinder').visible);
  assert(find('Quizgeist (Q)').visible);
  click('Labor wechseln');await wait(()=>back()==='Routenlabor'&&find('7 Wegfinder').visible);
  vm.greenFlag();await wait(()=>back()==='Werkstatt'&&!find('7 Wegfinder').visible&&num('Wegziel')===0&&num('Wegschritte')===0);
 }finally{vm.stopAll();vm.quit();}
}
(async()=>{
 await run(file,{goal:0,error:'Ziel fehlt',steps:2,x:30,y:-90},true);
 for(const [route,expected] of [
  [[2,3,6,9],{goal:1,error:'',steps:4,x:30,y:90}],
  [[4,7,8,9],{goal:1,error:'',steps:4,x:30,y:90}],
  [[2,1,4,7,8,9],{goal:1,error:'',steps:6,x:30,y:90}],
  [[2,5,8,9],{goal:0,error:'Feld 5 gesperrt',steps:1,x:-60,y:-90}],
  [[2,6,9],{goal:0,error:'Kein Nachbarfeld',steps:1,x:-60,y:-90}],
  [[2,3,4,7],{goal:0,error:'Kein Nachbarfeld',steps:2,x:30,y:-90}],
  [[2,'x'],{goal:0,error:'Ungültiges Feld',steps:1,x:-60,y:-90}],
  [[2,2.5],{goal:0,error:'Ungültiges Feld',steps:1,x:-60,y:-90}],
  [[0],{goal:0,error:'Ungültiges Feld',steps:0,x:-150,y:-90}],
  [Array(13).fill(2),{goal:0,error:'Zu viele Schritte',steps:0,x:-150,y:-90}]
 ]) await run(await editRoute(route),expected);
 console.log('PASS native route block edits: incomplete, two optimal paths, detour, blocked, diagonal, row wrap, nonnumeric, fractional, range, limit; touch B/Q, scene return and reset');
})().catch(e=>{console.error(e);process.exit(1)});
