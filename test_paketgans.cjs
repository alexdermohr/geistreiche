const {driveMenus}=require('./menu_driver.cjs');
const assert=require('node:assert/strict'),fs=require('node:fs');
const VMmod=require('scratch-vm'),StorageMod=require('scratch-storage');
const vm=new (VMmod.default||VMmod)();vm.attachStorage(new (StorageMod.ScratchStorage||StorageMod.default||StorageMod)());
const rt=vm.runtime,sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 await vm.loadProject(fs.readFileSync('Geistreiche.sb3'));
 const st=rt.getTargetForStage(),v=Object.fromEntries(Object.values(st.variables).map(v=>[v.name,v]));
 const get=n=>v[n].value,num=n=>Number(get(n)),phase=()=>get('Phase'),find=n=>rt.targets.find(t=>t.getName()===n),scene=()=>st.getCostumes()[st.currentCostume].name;
 let error=null;
 const wait=async(f,ms=20000)=>{const end=Date.now()+ms;while(Date.now()<end){if(error)throw error;if(f())return;await sleep(12)}throw Error('timeout '+phase()+' '+scene()+' '+get('MuffinRunde')+' '+get('PaketRouteStatus')+' Honig='+get('Honig')+' Tipp='+get('TippStufe')+' Aktion='+get('MuffinAktion')+' Meldung='+get('MuffinMeldung')+' Routefehler='+get('PaketWegfehler'))};
 const click=async n=>{const t=find(n);assert(t,n);await wait(()=>t.visible);rt.startHats('event_whenthisspriteclicked',null,t)};
 const orig=rt._primitives.control_wait;rt._primitives.control_wait=(a,u)=>orig({...a,DURATION:Math.min(Number(a.DURATION),.005)},u);
 const menu=driveMenus(rt,v,kind=>{if(kind==='Start')return 7;throw Error('unexpected '+kind)},e=>error=e);
 const adv=setInterval(()=>{try{if(num('Weiter')===1&&find('Weiter')?.visible)rt.startHats('event_whenthisspriteclicked',null,find('Weiter'))}catch(e){error=e}},15);
 const word=async(w,h)=>{for(const l of w){await wait(()=>num('HainAktion')===0);let before=get('Eingabe');await click('Blütenblatt '+l);await wait(()=>get('Eingabe')===before+l&&num('HainAktion')===0)}await click('Blume Prüfen');await wait(()=>get('Eingabe')===''&&num('HainAktion')===0);assert.equal(num('Honig'),h)};
 const action=async(name,condition)=>{await wait(()=>num('MuffinAktion')===0);await click(name);await sleep(100);await wait(()=>condition()&&num('MuffinAktion')===0)};
 vm.setTurboMode(true);vm.start();vm.greenFlag();
 await wait(()=>phase()==='Paketkarte'&&find('Zentrale Buchstabenblume').visible);
 assert.equal(scene(),'Paketkarte 0');assert.equal(num('PaketFertig'),0);
 await word('KARTE',1);await click('Paket Muffinbank');await wait(()=>phase()==='Muffinbank'&&num('MuffinRunde')===1);
 const task=()=>JSON.stringify(['MuffinRunde','MuffinKörbe','MuffinGesamt','MuffinAuftrag','MuffinSoll','LernVersuche','Runde','XP'].map(get));
 const before=task();await word('ENTE',2);assert.equal(task(),before);await word('SEE',3);assert.equal(task(),before);await word('NETT',3);assert.equal(task(),before);await word('KARTE',3);assert.equal(task(),before);
 assert.equal(num('XP'),0);assert.equal(get('Gefunden').length,4);
 for(const [k,h,level] of [[1,2,1],[1,2,1],[2,1,2],[3,0,3],[3,0,3]]){
   await action('Muffin Hilfe '+k,()=>num('Honig')===h&&num('TippStufe')===level);
   assert.equal(task(),before);
 }
 console.log('PASS three staged hints and repeat without payment or task mutation');

 async function pack(){
 for(const [r,counts] of [[1,[4,4,4,0]],[2,[4,4,4,0]],[3,[4,4,4,0]],[4,[4,4,4,0]]]){
   await wait(()=>phase()==='Muffinbank'&&num('MuffinRunde')===r&&num('AntwortOK')===0);
   assert(find('Zentrale Buchstabenblume').visible);
   for(let i=1;i<=4;i++)for(let n=0;n<counts[i-1];n++){const old=Number(get('MuffinKörbe')[i-1]);await action('Muffin Korb '+i,()=>Number(get('MuffinKörbe')[i-1])===old+1)}
   const attempts=num('LernVersuche');await click('Muffin Prüfen');await wait(()=>num('LernVersuche')===attempts+1);assert.equal(num('AntwortOK'),1);
 }
  }
 await pack();
 await wait(()=>phase()==='Paketkarte'&&num('PaketFertig')===1);
 assert.equal(scene(),'Paketkarte 1');assert.equal(num('LernRichtig'),4);assert.equal(num('PaketVorrat'),3);
 await click('Paket Brücke');await wait(()=>phase()==='Paketroute'&&find('Paketgansprogramm').visible);
 assert(find('Zentrale Buchstabenblume').visible);
 await click('Paket Zurück');await wait(()=>phase()==='Paketkarte'&&num('PaketVorrat')===3);
 assert.equal(num('PaketDorf'),0);assert.equal(num('PaketWeiler'),0);
 await click('Paket Weiler');await wait(()=>phase()==='Paketroute'&&find('Paketgansprogramm').visible);
 // Actual native custom-block mutation in the Scratch VM; not an editor UI test.
 const blocks=find('Paketgansprogramm').blocks._blocks;
 const proto=Object.values(blocks).find(b=>b.opcode==='procedures_prototype'&&b.mutation.proccode==='Meine Paketgansroute');
 const def=blocks[proto.parent];const first=blocks[def.next],iff=blocks[first.next],repeat=blocks[iff.inputs.SUBSTACK2.block];
 const times=blocks[repeat.inputs.TIMES.block];const old=times.fields.NUM.value;times.fields.NUM.value='1';find('Paketgansprogramm').blocks.resetCache();
 await click('Paketgansprogramm');await sleep(100);await wait(()=>num('PaketRouteStatus')===-1);assert.equal(phase(),'Paketroute');assert.equal(get('PaketWegfehler'),'Feld 5 gesperrt');
 times.fields.NUM.value=old;find('Paketgansprogramm').blocks.resetCache();
 await click('Paketgansprogramm');await wait(()=>num('PaketRouteStatus')===1||phase()==='Paketkarte');await wait(()=>phase()==='Paketkarte'&&num('PaketNebenort')===1);assert.equal(scene(),'Paketkarte 3');
 assert.equal(num('PaketWegschritte'),4);assert.equal(num('LernRichtig'),4);
 assert.equal(num('PaketVorrat'),0);assert.equal(num('PaketDorf'),2);assert.equal(num('PaketWeiler'),1);
 await wait(()=>!find('Paket Brücke').visible&&!find('Paket Weiler').visible);
 // No second delivery from the same package stock. Prepare a fresh shipment.
 await click('Paket Muffinbank');await pack();
 await wait(()=>phase()==='Paketkarte'&&num('PaketVorrat')===3);
 assert.equal(num('PaketDorf'),2);assert.equal(num('PaketWeiler'),1);
 await click('Paket Brücke');await wait(()=>phase()==='Paketroute'&&find('Paketgansprogramm').visible);
 await click('Paketgansprogramm');await wait(()=>phase()==='Paketkarte'&&num('PaketGeliefert')===1);
 assert.equal(num('PaketVorrat'),0);assert.equal(num('PaketDorf'),5);assert.equal(num('PaketWeiler'),1);
 assert.equal(scene(),'Paketkarte 4');assert.equal(num('LernRichtig'),8);
 await click('Paket Ende');await wait(()=>phase()==='Paketende');
 console.log('PASS actual limited stock, different distribution consequences, new shipment, restored world, native route edits, return and end');
 clearInterval(menu);clearInterval(adv);vm.stopAll();vm.quit();
})().catch(e=>{console.error(e);process.exit(1)});
