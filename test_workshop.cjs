// The separate workshop uses real Scratch opcodes, never the teaching interpreter.
const fs=require('fs'),assert=require('assert/strict'),path=require('path');
const VMmod=require(process.env.SCRATCH_VM || 'scratch-vm');
const StorageMod=require(process.env.SCRATCH_STORAGE || 'scratch-storage');
const VM=VMmod.default||VMmod, Storage=StorageMod.ScratchStorage||StorageMod.default||StorageMod;
const vm=new VM();vm.attachStorage(new Storage());const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync(path.join(__dirname,'Geistreiche_Waechterwerkstatt.sb3')));
 const stage=rt.getTargetForStage(),v=Object.fromEntries(Object.values(stage.variables).map(v=>[v.name,v]));
 const num=n=>Number(v[n].value),find=n=>rt.targets.find(t=>t.getName()===n);
 const wait=async(f,ms=12000)=>{const end=Date.now()+ms;while(Date.now()<end){if(f())return;await sleep(20)}throw Error('timeout')};
 const click=n=>{const t=find(n);assert(t,n);rt.startHats('event_whenthisspriteclicked',null,t)};
 let answer='24';rt.on('QUESTION',q=>{if(q!=null)setTimeout(()=>rt.emit('ANSWER',answer),20)});
 vm.setTurboMode(true);vm.start();vm.greenFlag();
 await wait(()=>find('1 Günther').x===-134);assert.equal(find('1 Günther').y,48);
 click('2 Paketgans');await wait(()=>find('2 Paketgans').x===3&&find('2 Paketgans').y===63);
 click('3 Muffins');await wait(()=>num('Muffins')===12);
 click('4 Glühbirne');await wait(()=>num('Schalter')===1&&find('4 Glühbirne').currentCostume===1);await sleep(1100);
 click('4 Glühbirne');await wait(()=>num('Schalter')===0&&find('4 Glühbirne').currentCostume===0);
 for(let i=1;i<=3;i++){click('5 Drachen');await wait(()=>num('Drachen')===i);await sleep(1100)}
 click('6 Dein Wächter');await wait(()=>num('Wächterpunkte')===1);await sleep(2100);answer='25';click('6 Dein Wächter');await sleep(4700);assert.equal(num('Wächterpunkte'),1);
 vm.greenFlag();await wait(()=>num('Muffins')===0&&num('Drachen')===0&&num('Wächterpunkte')===0);
 console.log('PASS native events, coordinate movement, loop, both conditional branches, variables, quiz and green-flag reset');
 vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});
